# PX2 — 2026-11-30 23:08

The run lost 73 minutes (21:47 to 23:00) to the 5-hour usage limit; sessions work again since 23:00, one task is merged (CAD-00), and BAL and VIS are paused to make the allowance last.

## Needs you

1. **The 5-hour usage limit stops the run.** It was hit at about 21:47, 41 minutes after the start (the window had opened at 18:00 and included the bootstrap). Every session on both PCs failed until 23:00. With six lanes, two auditors and a supervisor tick every 20 minutes it will be hit again; I cannot read the meters. Options: (a) accept stop-and-go nights; (b) keep fewer lanes running, which is what I did (BAL and VIS paused, see Decisions); (c) raise the plan or enable extra usage, which only you can do. I would do (b) tonight and you decide on (c).
2. **Your name and school e-mail address are still on three pushed commits** (55db063 on `task/DRY-01`; f1af6b6 and c73846a on `task/STR-01`). None is on `main`, both tasks are held in rework, but neither branch has been rewritten yet: the limit stopped the lanes first. After the rewrite the old commits stay retrievable by SHA on GitHub until GitHub support purges them. Options: ask for the purge, or accept it. I would ask. Also check on Winder: `git config --global --get user.email`. Board item G-04.
3. **The operator session stopped at 21:48** (usage limit) and has not been restarted. No GUI request is open, but none would be handled. **BOOT-05 (drills D1 to D5) is not done**, so no task that edits the CAD can start (CAD-03 to CAD-07). I would restart the operator and do the drills.
4. **How do you rip the 25 mm strip to 20 mm: one edge, or both?** (G-03.) STR-01 (simulated, E assumed, not audited yet): 517 N at the nut at E 35, 591 N at E 40 with the twin's scaled section. One edge ripped is +3.4 % (611 N at E 40), both edges +9.0 % (644 N), over the 600 N overload the trigger, nut and carriage are sized for. Until you answer, the string pick (STR-03) must hold 600 N at E 40 with the rectangular section.
5. **G-01 limb hang test**: 20 mm strip, 200 mm overhang, 2 kg, expect 7 to 8 mm at E 35 GPa (assumed). The frozen build is 9 N under the overload at E 40 (591 N, simulated).
6. **Midarm pair is 0.5 mm off centre in the CAD** (plates at y −2.0..0.5 and 0.5..3.0, no gap; the twin has them symmetric with a 1 mm gap), A. Handles about 0.05 mm off. Intended? Not corrected on either side: CAD-02 will name the cause, TRIG-05 runs the nut closing with both geometries.
7. BOOT-04 closes when DRY-01 is done. G-02 (test plate on the Genmitsu) unchanged.

## Done since you left

- CAD-00: backup, open, baseline. Merged 21:49. Zip of 157 SolidWorks files, testzip OK, kept in `C:\PX2work\run\CAD.scratch\` (the OneDrive root named in the task is outside PX2 and was refused). [report](reports/CAD-00.md)
- BOOT-06: phone push confirmed received.

## In progress

Nothing was submitted between 21:33 and 23:00. Lane loops were in a 30-minute backoff at 23:00 and restart by themselves between about 23:13 and 23:24.

- CORE: CORE-01 (drift detector) in progress since 21:11, nothing pushed. DRY-01 in rework for the commit identity only ([audit](audits/DRY-01.1.md)). Queue: CORE-07 (identity guard, priority 0), CORE-04, CORE-08.
- STR: STR-05 (fatigue) in progress since 21:26, nothing pushed. STR-01 in rework for the commit identity only; its numbers (simulated, E 35 assumed): 517.0 N, 19.76 J, strain 1.0004 %, stroke 145.60 mm, fill factor 0.2625 (R9-class aim needs 0.545).
- TRIG: TRIG-01 in progress since 21:06, nothing pushed. About 40 minutes of real work so far.
- CAD: CAD-01 (export pack) claimed at 21:49, every start failed on the limit; real work begins at about 23:21.
- BAL: BAL-01 in progress since 21:06, nothing pushed. Paused at 23:05.
- VIS: VIS-01 skeleton and mesh pipeline pushed at 21:28 on `task/VIS-01`. Paused since 21:33. Whatever the first session wrote after 21:28 is uncommitted in `wt\VIS` on Winder.
- Auditors: both idle, nothing waits for audit.

## Problems

1. **Usage limit**, item 1. Three supervisor ticks failed (21:49, 22:08, 22:32), so nothing was decided or reported for 93 minutes.
2. **Personal identity on Winder commits**, item 2. Open for 1 h 45 min. Each tick checks all branches; at 23:02 only the three known commits show it, and neither task can reach `main` from rework.
3. **Operator session down**, item 3.
4. **VIS loop crash at 21:27** (PermissionError replacing its heartbeat file) restarted the loop over a running session. Same code runs every loop on both PCs; `loop.py` is not fixed and no lane owns it.
5. `python -m pytest -q` prints no pass count (`pyproject.toml` already sets `-q`). Suite: 190 s on the MSI, 338 s on Winder.
6. Machines: health files 9 min old at 23:00, all loops alive. Disk free: MSI 222 GB, Winder 372 GB.

## Decisions taken for you

- **23:05: BAL paused, VIS kept paused, for usage.** The allowance goes to TRIG, STR, CAD and CORE first. BAL comes back at 01:00 if no session has failed on the limit since 23:00, VIS at 02:30. If the limit is hit again before 04:00, CORE is paused too once CORE-07 is submitted. To undo: put the two loops back in `ops/run/pcs.json`.
- STR-01 pulled back from audit before a verdict, so the personal address could not reach `main` (21:31).
- CORE lane may edit `ops/run/px2ops.py` for CORE-07 only.
- STR-03 tightened: at or under 600 N at the nut at E 40 with the rectangular section; waits for STR-06.
- CAD-00 no longer waits for BOOT-05; CAD-03 does.
- The twin's default preset stays `frozen_2026_11_29` until the drift detector has passed audit and is clean on CAD-02's snapshot.

## Usage

Limit hit once, at about 21:47; reset 23:00; next window ends 04:00. Before the limit: 9 lane session starts on Opus 5.5, 1 audit and 2 supervisor ticks on Fable 5.2. During it: about 35 failed starts, cost 0. Lanes paused: BAL, VIS. Plan meters are not readable from here ([usage log](health/usage.md)).
