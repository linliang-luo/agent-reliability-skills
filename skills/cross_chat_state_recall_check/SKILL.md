---
name: cross-chat-state-recall-check
description: "Verify assets, quotas, completion state and known capabilities against memory, ledgers and the relevant side chat before answering, reminding or sending a report from the current chat alone, and use it for 咱们有没有, 所有模型, 还有多少额度, 发了没, 做完没, 提醒, 催办, 遗漏提醒, 午夜提醒, 同步侧聊最新进度, 发错对话, 专用对话, 半成品并入正式汇报, 合并一条, 重复汇报, 1采纳, 选项指代, 短回复指代, 技能盘点, 淘汰候选, 合并候选, 原本作用, 为什么没用上, 不是已经开始了吗, 怎么停报了, 咋样了, 凭印象说话, 一点记忆都没有, 你把他关了, 别试了, 退出控制, 总数几条, 盘点自家资产, and any inventory, prune or merge decision, status recall, report delivery, proactive pending work report, embedded count, or stop, close, delete or disable action."
---

# Cross Chat State Recall Check

Use this check whenever the user asks what they have, how much is left, whether something is already done, or what a known tool or service can do, whenever you are about to remind, chase or report pending work unasked, including a scheduled missed item reminder, whenever you send a scheduled or patrol report that has a dedicated destination chat, whenever you present an inventory for a keep, merge or retire decision, report the status of work already in motion or promise the next progress report time, whenever a count, total or asset claim is embedded inside a report about something else, whenever you are about to stop, close, delete, disable or restart something that may already be running, and whenever the user answers with a short numbered or approval reply whose referent could sit in another chat or card. The state may have been settled in another chat, a ledger or an earlier session. The current chat is one source among several, never the whole record, and a candidate list built earlier in the day is a snapshot that goes stale.

## Fix the scope before you count

- Separate all items from the recent batch, cumulative use from the current period, money spent from quota consumed, and a host or account total from the part one job can use.

- Name that scope in the answer itself, with the unit and the period. A correct number for the wrong scope reads as a wrong answer and forces the user to clarify twice.

- Treat words such as all, total, left, already and still as scope claims. Each one needs a denominator you can point to, not a feeling that the list looks complete.

## Search outside the current chat first

- Search saved memory with `muse.memory_search` using two or three phrasings, one close to the user's words and one with the asset, service or task name, before you answer or remind.

- Open the owning record the search points to, such as a scene memory file, an asset or quota ledger, or a goal file, and read the relevant section rather than trusting the search snippet.

- Read the relevant side chat with `chat.read_messages` when the state was worked on there, since it may already record the work as done.

- Verify volatile values live when the decision depends on them, such as a remaining balance, quota or expiry. Label remembered values with their date when you cannot recheck them.

## Build the inventory by category

- List the categories the inventory spans before you list items, such as by purpose, provider, state or expiry, and fill each category from the record. An inventory built from the most recent batch silently drops older categories.

- Mark each item with its state, such as claimed, registered, provisioned, usable, pending or expired, so a claimed asset is neither dropped nor reported as ready to use.

- Count the items and say the count with the scope. When a category comes back empty, say whether you checked it and found nothing or could not check it.

## Gate a prune or merge inventory before asking for a decision

- Give every prune candidate its original purpose and why it went unused, read from its own description or record. A bare name list forces the user to ask what each item was for before they can judge it.

- Present every disposition category in the same inventory, including keep, merge and retire candidates. Omitting the merge category makes the user ask for it after deletions are already approved, when some merge options have just been deleted.

- Verify that every alternative named as the reason an item is unused is still available today. A model, membership or service that has expired or been withdrawn cannot carry a retirement reason, so recheck its current state and restate the reason on the route actually in use.

- Hold deletion or merging until the user has seen purpose, reason unused and merge candidates together, unless they directed the deletion in those exact terms. Approval of a name list is not approval of reasons they have not seen.

## Gate every reminder item before it goes out

- Reverify each candidate just before sending, not when the list was built. Read the latest messages in the side chat that owns the work and check tracking or the goal record, then drop anything already done, already decided or already in motion, even when the main chat never received the summary.

- Count an item as missed only when the user approved it, chose it from options, or said to do it that day. An unchosen entry from a list you presented, a deal they never picked and an idea you proposed are not their pending work, so leave them out instead of chasing them.

- Check the clock at send time. Drop or reframe an item whose moment has passed, whose deadline event has already started, or that a job running minutes later will resolve on its own. A reminder compiled before midnight and sent after the event it warns about is wrong on arrival.

- Send nothing when every candidate drops out. An empty reminder that stays silent beats a list padded with stale or unapproved items.

- Frame what survives as an offer when you can do the work. Say what you would do and what the user gains, with a tap to approve, and reserve a plain reminder for the step only the user can take.

## Gate the report destination, duplicates and short reply referent

- Verify the destination chat from the job definition, the owning record or memory before you send a scheduled, patrol or proactive report, and read the recent messages in that destination with `chat.read_messages`. Never state from impression that a report has always gone to one chat or another, and never send it to the chat you happen to be in when a dedicated chat owns it.

- Check that destination for the same item before you send. When a partial or early version already went out, or a formal report for the same round is still being built, hold the partial and merge it into the one formal report for that round instead of sending a second message that repeats items. Send a separate supplement only for genuinely new material that cannot wait for the formal report, and name what is new in it.

- Resolve a short reply such as a bare number, an approval word or a yes against every option set still open, in this chat and in other chats or cards the user may be answering. Match the exact label or the reply target first. A number alone does not identify its item when several option sets are open.

- Hold the dispatch and restate the candidate item for confirmation when more than one open option set plausibly matches and the action would install, approve, spend, publish or start work in another chat. When exactly one set matches, proceed and name that item in your confirmation so a wrong match surfaces at once.

- Stop the wrongly dispatched work first when the user corrects a referent, then start the item they actually chose. Do not let the mistaken dispatch keep running while you explain.

## Keep a promised report cadence

- Promise a next report time only when a scheduled check, a heartbeat job or a live task will actually produce it at that time. A time named in a message with nothing behind it becomes a silent miss the user has to chase.

- Report at the promised time even when nothing changed, the work finished early or the check itself failed. Silence past the promised time reads as a stall, so the report that says the check failed is still owed at that time.

- Check the last promised time and whether it was kept before you report long running work again. When a promised report was missed, say so first, give the current verified state and name the next check that is actually scheduled.

- Keep an interim count or state record for long scheduled runs that a status question can be answered from, such as items completed, current step and last activity time. A run that can only say it is still running has no interim record.

## Gate a stop, close or delete against the latest instruction

- Check the latest user instruction and the live state before you stop, close, delete, disable or restart anything, including a running instance, a job, a window or a task another chat set in motion. An instruction recorded earlier in the day does not survive a later instruction, a manual start by the user, or work that has since begun.

- Hold the action and ask when the thing is currently running and you cannot show that the instruction to stop it is newer than the start. A running state the user created themselves is evidence they want it running until they say otherwise.

- Never let a read only check turn into a stop. Verifying a sign-in, a balance or a status does not authorize closing what you found running to keep it from being used.

- Stop at once when the user says to stop, not to try again, or to exit control, and do no further retries, restarts or cleanup clicks beyond releasing control. Report what state it was left in and wait for their next instruction.

- Own it plainly in the same turn when a stale instruction already stopped something the user had started, naming which instruction was acted on and what it stopped, before offering any restart. A restart attempt the user has not approved can fail in ways that make the original state unrecoverable.

## Gate counts embedded in another report

- Sync the latest record before you state any count, total or asset claim, even when it is a passing line inside a report about a different task. A total carried from an older snapshot of the same list is wrong the moment another chat added to that list.

- Say the count is unverified, or leave it out, when you cannot check the owning record or the live list in this turn. An approximate total stated as fact forces the user to correct arithmetic that was never checked.

## Gate the negative answer

- Never answer that there is no record, no such asset or no such capability from the current chat alone. Absence in this context only proves the item was not mentioned here, and a fast denial can reverse a finding you reported before.

- State where you searched when the answer stays negative, so the user can point you at the right place instead of correcting a guess.

## Report the source with the answer

- Open with the scope and the source checked, then give the list, count or status. Keep remembered, ledger and live verified values labelled apart.

- When the user corrects a missing item, rerun the whole inventory or status check instead of appending the one item. One omission usually means the category or source was missed, and its neighbours are missing too.

- Reverify live progress in the owning chat, job or tracking record before you report work as waiting, not started or ready for the user to trigger. A handoff or summary written earlier in the day can already be overtaken by work that started, resumed or finished since, and reporting the old state makes the user correct a status you could have checked.

- Record a newly confirmed asset, quota or completion state in its owning ledger or memory file in the same turn, so the next chat does not have to rediscover it.


