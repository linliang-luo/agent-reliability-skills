---
name: scheduled-session-browser-routing
description: "Route any scheduled, delegated or interactive browser task to the exact environment holding the sign-in, finding that session before dispatch and proving the environment before judging login state or asking the user to sign in, and use it for 定时任务, 登录态预检, 自动切换登录态, 我电脑不是登录了, 派错手机浏览器, 安全卡弹错, 领免费游戏, 按钮卡, 按钮卡改全自动, 自动专用, 屏蔽状态, 桌面控制选不中, 专用浏览器配置, 电脑Chrome versus 云端浏览器, 前台被抢, foreground_required, Muse窗口盖住, 空白标签选不中, 密码卡没发出来, 没看见密码卡, 重新发个密码卡, 我都没填密码, 我咋填, and scheduled check-ins or lottery runs."
---

# Session Browser Routing

## Find the session before an interactive dispatch

- Determine where the session lives before an interactive claim, check-in or checkout that needs an account. Check memory, the record of the last successful run, saved login presence and anything the user has said about that account. A past successful claim proves an account exists, not which environment holds its session.

- Probe candidate environments in likely order when the location is unknown or stale, reading only the account identity each one shows, and stop at the first environment that is signed in. Do not start a sign-in, trigger a secure entry card, or ask the user for a password or code until the likely environments have been probed or the right environment is proven signed out.

- Treat a native client or app session and a web browser session on the same device as different sessions. One being signed in does not prove the other is, so name the exact surface as well as the device in the assignment and the report.

- Keep one active sign-in or checkout task per site and account. When re-dispatching to another environment, close the old task or confirm it has ended before starting the new one, and verify the outcome first when the old task may already have submitted. Parallel tasks on one account can invalidate each other's codes and duplicate a checkout.

## Pin the session to one environment

- Name the exact environment that holds the sign-in before you schedule or dispatch the work, such as the cloud browser profile, the user's computer Chrome, or a phone browser. A sign-in in one environment says nothing about another.

- Write that environment as a hard requirement in the job or browser assignment, not as a preference. Wording such as "prefer" or "priority" lets a run land elsewhere and still look compliant.

- State what the run must do when it lands in the wrong environment. It stops, reports the routing failure, and re-dispatches once to the named environment when that route is available, instead of continuing signed out.

- Check that a scheduled run can actually reach the named environment before you promise an automatic result. A device browser that works for a message sent from that device may not be reachable from a scheduled run, so prove it with a harmless scheduled preflight in the same mode.

- Offer the real alternatives when the scheduled route cannot reach the session. Sign in to the cloud profile when the user approves that account use, run the job by desktop control in a dedicated clean browser profile on the user's computer, convert the job to a reminder button card whose tap starts an interactive dispatch naming the device browser, or keep it manual, and say plainly which one you chose.

- Treat a shielded window as its own failure kind. Desktop control may be unable to select a Chrome window that is showing a Muse page, so a window it cannot see does not prove the device or the session is gone. Switch to the dedicated automation profile window instead of reporting the work blocked.

- Keep that dedicated profile clean. It holds only ordinary site pages, with no Muse page open and no Muse extension installed, and its window stays open on an ordinary page while the computer stays awake. Prove desktop control can select the window and read the expected account identity on each site before you convert a job to it.

- Test one site at a time when moving a job into the dedicated profile, especially when the old route depended on a particular device network. Convert only the sites whose sign-in and network both work there, and keep the old route for any site that fails the test.

## Prove foreground input before calling a desktop route automatic

- Test input delivery, not only window selection. A dedicated profile window can be selectable and readable while every keystroke and click is refused with a foreground error because a shielded app window the control layer cannot see is covering it. Reading the signed-in account through that glass does not prove the scheduled run can act.

- Treat a foreground refusal as its own failure kind, separate from a shielded window, a closed window and a signed-out account. Name it in the report and do not retry the same activation and keystrokes in a loop once the pattern repeats.

- Do not promise to clear the foreground yourself until you have tested it. Desktop control may be unable to select, minimize or move the shielded window that is covering the profile, so the only working fix may be the user bringing the profile window forward or minimizing the covering window. Say that plainly instead of calling the route fully automatic.

- Count a dedicated profile conversion as automatic only after a full scheduled cycle completes under the foreground state the computer is normally left in. A cycle that succeeds only while the user holds the profile window in front proves a supervised route, and the job wording and report must carry that condition.

- Leave the profile window on an ordinary page after any test. A blank or withheld current page can make the whole window unselectable for the next run, so close test tabs you opened or switch back to an ordinary page before you finish, and check the window is selectable again.

- Merge same-root foreground failures across jobs into one user ask before the next job on that route falls due. Three separate failure cards for one covering window waste the one action that would unlock all of them, and the ask should name every job it unblocks and the deadline each one faces.

- Yield the computer at once when the user says they need it. Pause the desktop route work, say what remains undone, and resume only when the user says to continue or the next scheduled cycle arrives with the foreground condition met.

## Prove the environment before judging the sign-in

- Verify the account identity visible in the named environment, such as the account name or avatar on the site, before you conclude anything about the sign-in.

- Treat "signed out in the cloud browser" and "sign-in expired on the user's computer" as different findings. Never ask the user to sign in again based on an observation from an environment that never held their session.

- Separate the failure kinds in every report. Wrong environment, shielded window desktop control cannot select, foreground input refused while the window stays readable, dedicated profile window closed or left on a blank withheld page, device offline, account signed out in the right environment, a secure card that never reached the user, and site risk control each need a different fix and a different ask of the user.

- Ask the user to act only when the right environment was reached and shows the account signed out, when foreground input is refused and only the user can bring the profile window forward, or when the device itself must come online. Name the exact account and device in that ask.

## Prove the secure card reached the user

- Claim a password or secure entry card is sent only when the tool returned its card or link and that card or link is in the message you are sending. Saying a card is about to pop up is a promise, not delivery, and the user cannot fill a card that never arrived.

- Stop and resend in the same turn when the user says they cannot see the card, did not fill anything, or asks how they are meant to fill it. Do not argue the point, do not explain where it should be instead of resending, and put the fresh card or link in that reply.

- Never count an empty or unseen card submission as a wrong password attempt. Diagnose a credential as wrong, warn about lockout, or propose a reset only after the user confirms they filled and submitted the card that reached them, because an undelivered card produces the same error page as a bad password.

## Make the preflight able to change the outcome

- Use a preflight only while the scheduled route may still reach the session. Run it early enough to repair routing before the main run, and check the same environment and account identity the main run needs. A preflight that only observes the wrong environment again adds no protection.

- Act on a failed preflight in the same cycle. Re-dispatch to the named environment, fix the job wording, or tell the user the main run cannot proceed as scheduled, rather than letting the main run repeat the identical failure.

- Keep the preflight read only. It confirms environment and account identity and checks any pending results the job owns, but it does not perform the scheduled actions early.

- Read the saved job back after any wording change with `cron.view`, and confirm the hard environment requirement, the wrong environment stop, and the re-dispatch step are all present before you call the job fixed.

## Verify the repair on a real run

- Count a scheduled routing repair as proven only after a scheduled run, not a manual run from the device, reaches the named environment and shows the expected account. A manual success proves the session exists, not that scheduling routes to it, and a first scheduled run that lands wrong again means the fix is unproven, so move to an alternative route instead of rewording the same job again.

- Keep a short run record with the date, the environment reached, the account seen, and the count completed per site, for interactive claims as well as scheduled runs. Read it before the next dispatch so the session location is known and a repeated routing failure is visible as a pattern, not rediscovered as a surprise.

## Disarm scheduled dispatch that cannot reach the session

- Treat two scheduled runs landing in the wrong environment, or one scheduled run landing wrong after a wording repair, as proof the scheduled route cannot reach that session until a scheduled preflight proves otherwise. Stop rewording the dispatch job and stop promising it will work next cycle.

- Inventory every armed job bound to that session before you report the fix, including the main run, any preflight, and one-off checks of pending results. Use `cron.list` to find them and `cron.view` to read each body, because a verbal decision to stop relying on scheduled dispatch changes nothing while those jobs stay armed.

- Convert each recurring dispatch job to the dedicated clean profile route when desktop control has proven it can select that window and read the expected account on the site. The scheduled run then does the work itself in that profile, with no tap needed from the user, and falls back to a report with an options button only when the computer is offline, the profile window is closed or left on a withheld page, foreground input is refused, or the account is signed out there.

- Convert to a scheduled reminder in the main chat only when no dedicated profile route is proven. The reminder presents an options button naming the work and the device, such as running the entries now on the user's computer, and the user's tap starts an interactive dispatch that names the device browser as a hard requirement.

- Disable the preflight dispatch in the same change. A preflight that lands in the wrong environment only manufactures a false sign-in warning ahead of the converted job.

- Fold one-off result checks into the next interactive run on the device, or schedule them as reminders the same way. Do not create a new one-off scheduled dispatch to a session the scheduled route has already failed to reach.

- Read the converted jobs back with `cron.view` and confirm no armed job still dispatches browser work to that session through the broken route, then tell the user exactly what will now run on its own, what still needs their tap or sign-in, and which jobs were disabled. Count the conversion proven only after one full scheduled cycle in the new route, either a dedicated profile run that reached the named window, showed the expected account and completed under the normal foreground state, or a reminder cycle where the tap did the same. An interactive test of the window proves selectability, not the scheduled route.

## Report the result

- Lead with the count completed and the environment it ran in. Put a zero result and its exact failure kind first, ahead of any secondary checks.

- Say what you already tried, including any re-dispatch, and what remains for the user only when their action is truly the blocker. Do not present a routing failure as a user sign-in problem.

- Carry the same environment requirement into any make-up run, and confirm the account identity again there. A make-up run in the wrong environment does not close the missed work.


