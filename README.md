# Agent Reliability Skills

**Checklists that stop AI agents from confidently reporting stale, partial, or invented results.**

A collection of production-tested [Agent Skills](https://agentskills.io) (SKILL.md format, works with Claude Code, Codex, and other skill-aware agents) plus two small stdlib-only Python tools. Each skill was distilled from a real failure mode of a long-running personal agent: answering from memory instead of current state, reporting a partial read as complete, recommending a "free" service without verifying its terms, or asking the user to do a step the agent could do itself.

## Skills

| Skill | Failure it prevents |
|---|---|
| `cross_chat_state_recall_check` | Answering counts/status from the current chat alone when the state was settled elsewhere |
| `x_post_read_completeness_check` | Verdicts from a post body without reading comments, lists, and linked sources to a counted coverage |
| `free_service_claim_check` | Recommending free/trial services without verifying provisioned state, recurring terms, and eligibility gates |
| `agent_earn_candidate_check` | Recommending paid agent tasks/bounties without verifying window, scoring, eligibility, and fees |
| `batch_approval_draft_check` | Writing standing rules or publishing batches before showing the exact draft for approval |
| `client_config_delivery_check` | Delivering importable configs/subscription links untested against the target client |
| `daily_routine_completion_check` | Reporting daily check-ins/rewards done without verifying against the inner task denominator |
| `giveaway_entry_check` | Entering giveaways without reading exact requirements or checking DMs for wins |
| `paper_citation_audit` | Delivering academic papers with unverified citations, footnotes, or formatting |
| `scheduled_session_browser_routing` | Running scheduled browser work in the wrong signed-in environment |
| `self_service_before_asking_check` | Asking the user to click/sign in/paste before exhausting routes the agent can do itself |
| `social_publishing_landing_check` | Publishing promotional posts without verifying the destination link actually landed |
| `video_replication_delivery_audit` | Delivering replicated/edited video without a frame-by-frame audit against the original |
| `market-quotes` | Real-time quotes and daily K-line history for A-shares, HK and US stocks/indices (scripts included) |

## Tools

- `tools/state-lint/state_lint.py` — read-only lint for agent state/ledger files: catches stale entries, missing denominators, and silent-failure patterns before a report goes out. Python stdlib only.

## Install

Copy any folder under `skills/` into your agent's skills directory (for example `~/.claude/skills/` or your Codex skills folder), or point your agent at this repo and let it pick the skills it needs. Each skill is self-contained Markdown; `market-quotes` additionally ships Python scripts (stdlib for the main quote path).

## Design principles

1. **Verify before verdict.** Counts, balances, and statuses are checked against the owning record or live source, never recalled.
2. **Counted coverage.** "Read the comments" means a number against a denominator, not a feeling.
3. **Negative answers need a search.** "There is none" is only said after naming where you looked.
4. **The user approves drafts, not directions.** Exact text and destination are shown before anything is written or published.

## Contributing

Issues and PRs welcome — especially new failure modes with a reproducible example. Keep skills self-contained and free of personal data, credentials, and machine-specific paths.

## License

MIT
