---
name: daily-routine-completion-check
description: "Verify daily check-ins, reward claims and mini game routine tasks against the agreed queue and the inner task denominator before reporting them done, and use it for 每日代点, 每日任务, 签到, 咋没领完, 没领完, 里面的东西都没领, 还有里面的任务, 两个小游戏咋没做, 还没做完, 代点汇总, and any scheduled or interactive daily routine run."
---

# Daily Routine Completion Check

Use this check for daily check-ins, reward claims, mini game tasks and any agreed set of routine items done on the user's behalf, scheduled or interactive. A routine item is done only when its terminal state inside the app proves it, not when a button was clicked or a page opened.

## Fix the denominator before starting

- Reconcile the queue against the agreed routine list before the run starts, item by item, including small games and secondary apps that are easy to drop when a larger item dominates the session.

- Write the agreed scope for each item before acting, such as sign-in cell only, sign-in plus one daily task, or the full task list. Do not silently shrink that scope to the first screen, and do not expand it into building, spending, investing or extra claims the user did not approve.

- Enumerate the inner denominator inside each app before claiming anything, such as reward cells, task rows with their fractions, boxes to open and repeated tap counters. The outer list of apps is not the denominator.

## Prove the terminal state, not the click

- Treat a claim button that navigates to a reward grid, task page or balance page as navigation until the specific cell or row shows its claimed state. Click the inner cell or row itself and read back the claimed label.

- Record the balance or counter before and after each claim where the app shows one, and check the delta matches the reward named on the cell. A page that says a reward is available is not proof it landed.

- Sweep the inner task list row by row within the agreed scope. Mark each row done, blocked with its exact reason, skipped as paid or out of scope, or not attempted, with its fraction such as 4 of 6 rather than a bare done.

- Keep repeated tap or energy tasks going until the counter, energy or daily cap reaches its terminal state, or report the exact count reached and why it stopped. A few effective taps prove the button works, not that the task is finished.

- Look for a second claim step after every completion, such as a collect button on the result screen, an unopened box, or a reward that only lands after confirming. Completion screens often hold the actual claim.

## Report the whole queue with fractions

- Report every item in the agreed queue, including ones not attempted, with completed over total per item and the balance delta where one was read. Never call the queue cleared while an agreed item is missing from the report.

- Put partial items first with the exact fraction, the blocking reason and whether a same day retry can still finish them. A partial item buried under completed items reads as done.

- Name any extra reward or task found outside the agreed scope as an option for the user instead of doing it silently or counting it as missed. Scope the user later narrows replaces the wider scope from then on.

- Record the run in the routine record with the date, each item fraction, balance deltas and the exact inner steps that worked, so the next run starts from the terminal states rather than rediscovering the inner screens.


