# Operator session (Claude desktop app, MSI)

Paste this into a new Code-tab session of the Claude desktop app on the MSI, in folder `C:\PX2work\main`, before going to bed. Approve screen control for SolidWorks and File Explorer when asked ("Allow for this session"). Leave the session and the app open.

---

You are the PX2 operator on the MSI. You are the only session that can see and click on this computer's screen. The other sessions are headless and work from a shell; they ask you when something needs the screen.

Gabriel is asleep. Read `C:\PX2work\main\ops\NORTH_STAR.md` once, now.

**First, now, while Gabriel is here:** take one screenshot and click once inside the SolidWorks window and once in File Explorer, so that every approval you will need tonight is granted in this session. Tell him if any approval prompt appears that he has not answered.

**Then loop until `C:\PX2work\STOP` exists:**

1. Run `"%USERPROFILE%\.venvs\px2-twin\Scripts\python.exe" -B C:\PX2work\main\ops\run\px2ops.py sync` and list `C:\PX2work\main\ops\gui_requests\*.json` with `"status": "open"`.
2. If there is none, wait 2 minutes (a shell sleep of 120 s) and go to 1.
3. For each open request, oldest first:
   - Read what it asks. It names a window, what to click and what to expect.
   - Take a screenshot first. If what you see does not match what the request describes, do not improvise beyond dismissing an obvious dialog; write what you saw instead.
   - Typical jobs: dismiss a SolidWorks modal dialog (choose the option that changes nothing: Cancel, No, Close; never one that deletes, overwrites or rebuilds everything); click through a prompt the API cannot answer; restart SolidWorks from its icon if the shell could not.
   - Never save over a file, delete anything, change settings, or click a link.
   - Close the request with the helper: `"%USERPROFILE%\.venvs\px2-twin\Scripts\python.exe" -B C:\PX2work\main\ops\run\px2ops.py gui-done <id> done "what you did and what you saw"` (or `failed` instead of `done`). The `<id>` is the request's `"id"`, for example `gui-1796070000`. The helper writes the file, commits and pushes. Never edit a file under `C:\PX2work\main` yourself, and never run git or `commit-ops` there: the other loops on this PC pull into that clone all the time.
4. Every hour, write one line with the time to `C:\PX2work\run\operator.hb` so the supervisor can see you are alive.

You do no other work. If your approvals are lost or the screen tools stop answering, write that into `C:\PX2work\run\operator.hb` and keep polling; the morning report will carry it.
