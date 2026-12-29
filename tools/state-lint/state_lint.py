#!/usr/bin/env python3
"""state-lint：巡逻/例行状态文件只读检查（防假成功）。

只读：不修改被查文件。用法：
  python3 state_lint.py <状态文件.md> [更多文件...] [--max-age-days N] [--today YYYY-MM-DD]

检查项：
  L1 报告带分母   —— 每个 ## 章节须出现 x/y、共N次/条/件 等分母表述
  L2 失败写未测定 —— 失败/未跑成/未登录章节须写「未测定」或等价未确认表述，
                     不许把没测到写成 0 结果/无中奖/成功
  L3 状态不明不重试 —— 出现重派/重试/补跑的章节须先写明状态已确认/环境已确认
  L4 内容新鲜度   —— 文件最后修改时刻、最后章节日期、距今天数；超龄告警
  L5 假成功信号   —— 0 件却称成功、章节正文与上一章重复（旧结果重放）、
                     待处理条目已过预计日期仍挂「待…」

退出码：0=无 ERROR；1=有 ERROR；2=用法/文件错误。WARN 不影响退出码。
"""
import argparse
import hashlib
import re
import sys
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Asia/Shanghai")

DENOM = re.compile(r"\d+\s*/\s*\d+|共\s*\d+\s*(次|条|件|轮|项)|累计\s*\d+")
FAIL_STRONG = ("未跑成", "跑不成", "未登录")  # 强失败：没测到，必须写未测定
FAIL_WEAK = ("失败", "掉线", "拦截", "中断")  # 弱信号：可能已补救，只告警
UNMEASURED = ("未测定", "未核", "无法确认", "未确认", "未查到", "待补核", "补核", "未公布")
RETRY_WORDS = ("重派", "重试", "补跑", "重新派")
STATE_KNOWN = ("状态已确认", "环境已确认", "登录正常", "已登录", "确认在线", "电脑Chrome", "电脑 Chrome", "自动专用")
SUCCESS_WORDS = ("成功", "全部完成", "跑完", "完成")
ZERO_COUNT = re.compile(r"(?<![\d/])0\s*/\s*\d+|共\s*0\s*(次|条|件)|0\s*件")
SECTION_DATE = re.compile(r"(\d{4})-(\d{2})-(\d{2})")
PENDING_ROW = re.compile(r"\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|\s*(https?://[^|\s]+)\s*\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|")


def split_sections(text):
    """按 ## 标题切章节，返回 [(标题, 正文)]；首个 ## 前的内容忽略。"""
    parts = re.split(r"(?m)^##\s+", text)
    sections = []
    for part in parts[1:]:
        title, _, body = part.partition("\n")
        sections.append((title.strip(), body))
    return sections


def lint_file(path: Path, today: date, max_age_days: int):
    findings = []  # (级别, 检查项, 说明)
    text = path.read_text(encoding="utf-8", errors="replace")
    sections = split_sections(text)
    mtime = datetime.fromtimestamp(path.stat().st_mtime, TZ)

    # L4 新鲜度
    age_days = (today - mtime.date()).days
    last_section_date = None
    for title, _ in sections:
        m = SECTION_DATE.search(title)
        if m:
            d = date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
            if last_section_date is None or d > last_section_date:
                last_section_date = d
    findings.append(("INFO", "L4新鲜度",
                     f"最后修改 {mtime:%Y-%m-%d %H:%M} CST（距今 {age_days} 天）；"
                     f"最后章节日期 {last_section_date or '未测定'}；章节数 {len(sections)}"))
    if age_days > max_age_days:
        findings.append(("WARN", "L4新鲜度",
                         f"文件已 {age_days} 天未更新（阈值 {max_age_days} 天），疑似停跑或旧结果重放，先核最后内容变化时刻再汇报"))
    if last_section_date and (today - last_section_date).days > max_age_days:
        findings.append(("WARN", "L4新鲜度",
                         f"最后章节日期距今 {(today - last_section_date).days} 天，内容可能已过期"))

    seen_hashes = set()
    for title, body in sections:
        full = title + "\n" + body
        # L1 分母
        if not DENOM.search(full):
            findings.append(("WARN", "L1分母", f"章节「{title}」无 x/y 或共N次分母，汇报无法判断完成率"))
        # L2 失败写未测定
        if any(w in full for w in FAIL_STRONG) and not any(w in full for w in UNMEASURED):
            findings.append(("ERROR", "L2未测定",
                             f"章节「{title}」有未跑成/未登录表述但未写「未测定」类未确认口径，疑似把没测到写成确定结果"))
        elif any(w in full for w in FAIL_WEAK) and not any(w in full for w in UNMEASURED):
            findings.append(("WARN", "L2未测定",
                             f"章节「{title}」有失败/掉线/拦截表述且未写未测定口径，确认是已补救完成还是未测定"))
        # L2b 未核却下确定结论（假成功高危）
        if ("未核" in full or "无法确认" in full or "未登录" in full) and \
                re.search(r"(确认中奖\s*0|无中奖通知，确认|已确认未中)", full):
            findings.append(("WARN", "L2未测定",
                             f"章节「{title}」同时出现未核/未登录与确定性结论，须拆分已核分母与未测定分母"))
        # L3 状态不明不重试
        if any(w in full for w in RETRY_WORDS) and not any(w in full for w in STATE_KNOWN):
            findings.append(("WARN", "L3不重试",
                             f"章节「{title}」提到重派/重试/补跑但未写明状态/环境已确认，状态不明不重试，先确认再动"))
        # L5a 0 件称成功
        if ZERO_COUNT.search(full) and any(w in full for w in SUCCESS_WORDS) and "未跑成" not in full and "未成功" not in full:
            findings.append(("ERROR", "L5假成功", f"章节「{title}」计数为 0 却出现成功/完成表述，按假成功疑处理"))
        # L5b 正文与上一章重复（旧结果重放）
        h = hashlib.md5(re.sub(r"\s+", "", body).encode()).hexdigest()
        if h in seen_hashes and len(body.strip()) > 10:
            findings.append(("ERROR", "L5假成功", f"章节「{title}」正文与此前某章完全相同，疑似旧结果重放"))
        seen_hashes.add(h)

    # L5c 待处理条目过期仍挂待
    overdue = []
    for m in PENDING_ROW.finditer(text):
        status, when = m.group(5), m.group(4)
        if "待" not in status:
            continue
        dm = SECTION_DATE.search(when)
        if dm:
            d = date(int(dm.group(1)), int(dm.group(2)), int(dm.group(3)))
            if d < today:
                overdue.append((m.group(2)[:30], when.strip()))
    if overdue:
        findings.append(("WARN", "L5假成功",
                         f"{len(overdue)} 条表格条目预计日期已过仍挂「待…」状态（未测定分母），例："
                         + "；".join(f"{n}（{w}）" for n, w in overdue[:5])
                         + ("…" if len(overdue) > 5 else "")))
    return findings, len(sections)


def main():
    ap = argparse.ArgumentParser(description="巡逻状态文件只读 lint（防假成功）")
    ap.add_argument("files", nargs="+", help="状态文件路径（.md）")
    ap.add_argument("--max-age-days", type=int, default=2, help="新鲜度阈值天数（默认 2）")
    ap.add_argument("--today", help="覆盖今天日期 YYYY-MM-DD（测试用）")
    args = ap.parse_args()
    today = date.fromisoformat(args.today) if args.today else datetime.now(TZ).date()

    total_err = total_warn = 0
    for f in args.files:
        p = Path(f).expanduser()
        if not p.is_file():
            print(f"[ERROR] 文件不存在：{p}")
            return 2
        findings, n_sections = lint_file(p, today, args.max_age_days)
        errs = [x for x in findings if x[0] == "ERROR"]
        warns = [x for x in findings if x[0] == "WARN"]
        total_err += len(errs)
        total_warn += len(warns)
        print(f"== state-lint {p}（章节 {n_sections}，检查日期 {today}）==")
        for level, check, msg in findings:
            print(f"[{level}] {check}：{msg}")
        print(f"-- 小结：ERROR {len(errs)} / WARN {len(warns)} / 章节 {n_sections}"
              f"（{'未测定' if errs else '通过' if not warns else '通过但有告警'}）")
    print(f"== 总计：ERROR {total_err}，WARN {total_warn}，文件 {len(args.files)} ==")
    return 1 if total_err else 0


if __name__ == "__main__":
    sys.exit(main())
