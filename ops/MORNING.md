# PX2 — 2026-11-30 23:40

Sessions have run without a limit failure since 23:00; one task is merged (CAD-00), the drift detector (CORE-01) is in audit since 23:22, and the fatigue study in progress says the 1.0 % limb strain default has about no life margin unless your strips are epoxy.

## Needs you

1. **Which resin are the 5 mm pultruded strips: polyester/vinylester or epoxy?** (G-05; a supplier name or datasheet is enough.) STR-05, literature, `assumed`, not submitted or audited yet: mean 1e5-cycle tension strain of polyester/vinylester E-glass pultrusion is 0.88 to 1.10 % (SAND97-3002 p.116), so 1.0 % at full draw sits on the mean life curve, not under it. Epoxy: 1.20 % at 1e6 cycles. With a factor 10 on life the limit would be 0.80 % (range 0.70 to 1.23). Fully reversed loading (limb ringing after the shot, dry fire): 0.78 % at 1e5. Options: (a) keep 1.0 % and accept a life nearer 1e4 to 1e5 shots; (b) go to 0.80 %, which on the frozen geometry costs roughly a third of the 19.8 J stored (my estimate, energy taken as strain squared, not simulated) and puts the 11 J floor out of reach without a fatter curve; (c) epoxy strips. I have not changed the default. STR-03 must now give each build's life and one alternative at 0.80 % with its cost; I decide after STR-05 has passed audit, and I would keep 1.0 % only if the resin or the audit supports it.
2. **The 5-hour usage limit stops the run.** Hit at about 21:47, 41 minutes after the start; every session on both PCs failed until 23:00. Options: (a) accept stop-and-go nights; (b) fewer lanes, which is what I did (BAL and VIS paused); (c) raise the plan or enable extra usage, which only you can do. I would do (b) tonight and you decide on (c).
3. **Your name and school e-mail address are still on three pushed commits** (55db063 on `task/DRY-01`; f1af6b6 and c73846a on `task/STR-01`). None is on `main`. DRY-01's rework started at 23:22; STR-01's has not started (the STR lane is finishing STR-05 first). All commits since 21:36 carry the `px2-winder` noreply identity (checked at 23:36 on every branch). After the rewrite the old commits stay retrievable by SHA on GitHub until GitHub support purges them. Options: ask for the purge, or accept it. I would ask. G-04.
4. **How do you rip the 25 mm strip to 20 mm: one edge, or both?** (G-03.) STR-01 (simulated, E assumed, not audited yet): 517 N at the nut at E 35, 591 N at E 40 with the twin's scaled section; one edge ripped 611 N, both edges 644 N at E 40, over the 600 N overload the trigger, nut and carriage are sized for. Until you answer, the string pick must hold 600 N at E 40 with the rectangular section.
5. **G-01 limb hang test**: 20 mm strip, 200 mm overhang, 2 kg, expect 7 to 8 mm at E 35 GPa (assumed).
6. **Midarm pair is 0.5 mm off centre in the CAD** (plates at y −2.0..0.5 and 0.5..3.0, no gap; the twin has them symmetric with a 1 mm gap), A. Handles about 0.05 mm off. Intended? Not corrected on either side: CAD-02 will name the cause, TRIG-05 runs the nut closing with both geometries.
7. **Drills D3 (modal dialog in SolidWorks) and D4 (network off on Winder) were not run**; you closed BOOT-05 without them. If SolidWorks hangs in a way kill-and-restart does not clear, the CAD lane files a GUI request and waits. BOOT-04 closes when DRY-01 is done. G-02 (test plate on the Genmitsu) unchanged.

## Done since you left

- CAD-00: backup, open, baseline. Merged 21:49. Zip of 157 SolidWorks files, testzip OK, in `C:\PX2work\run\CAD.scratch\`; to be copied to `OneDrive\PX2\_backups` (your choice of 23:30) at the next CAD session. [report](reports/CAD-00.md)
- BOOT-05: drills. D1 pass (SolidWorks killed, restarted by the CAD session at 23:16, logged 23:32), D2 pass on Winder (loop back in 27 s), D5 pass after a fix to `loop.py` (a killed session backed off 1800 s instead of 120 s). D3, D4 not run. [report](reports/BOOT-05.md)
- BOOT-06: phone push confirmed received.

## In progress

- CORE: **CORE-01 (drift detector) submitted 23:22, in audit with AUD-W.** DRY-01 rework (commit identity only) started 23:22. Queue: CORE-07 (identity guard, priority 0), CORE-04, CORE-08.
- STR: STR-05 (fatigue) running, nothing pushed yet; its two findings are item 1. Then STR-01 rework (identity only); STR-01's numbers (simulated, E 35 assumed): 517.0 N, 19.76 J, strain 1.0004 %, stroke 145.60 mm, fill factor 0.2625 (R9-class aim needs 0.545). New task STR-07: life in shots of the picked build including the after-shot reversal, once BAL-04 exists.
- TRIG: TRIG-01 (step-independent break detection) in progress, last push 23:31, not submitted.
- CAD: CAD-01 (export pack, read-only) running since 23:15 in its first real session. CAD-03 (first CAD edit) now waits only for CAD-02.
- BAL: BAL-01 in progress since 21:06, nothing pushed. Paused since 23:05. BAL-04 now also reports the reversed limb strain per shot, with a bolt and in dry fire.
- VIS: VIS-01 skeleton and mesh pipeline on `task/VIS-01` (21:28). Paused since 21:33.
- Auditors: AUD-W on CORE-01; AUD-M idle.

## Problems

1. **Usage limit**, item 2. 73 minutes lost (21:47 to 23:00), three supervisor ticks failed.
2. **Personal identity on Winder commits**, item 3. Open for 2 h 10 min; neither task can reach `main` from rework or doing.
3. **Operator session**: its heartbeat file was last written at 23:01 (resumed, approvals granted, 0 GUI requests open). I cannot tell from here whether it is still polling; no GUI request is open, so nothing waits on it.
4. **STR-05 needed 10 session starts** (most of them limit failures); one real session hung more than 120 s on a regex over a 400 kB single-line PDF text and was killed. No wip note was left by the earlier sessions.
5. The MSI loops (restarted 23:15) run `loop.py` from before the 23:28 backoff fix until their next restart; effect only if a session is killed after a limit failure. The VIS loop crash of 21:27 (heartbeat file) is fixed in `d7f4e49`, running on Winder since 21:36.
6. `python -m pytest -q` prints no pass count (`pyproject.toml` already sets `-q`). Suite: 190 s on the MSI, 338 s on Winder.
7. Machines at 23:36: health files 6 min (MSI) and 14 min (Winder) old, all listed loops alive. Disk free: MSI 220 GB, Winder 372 GB.

## Decisions taken for you

- **23:40: limb strain default left at 1.0 % for now**, against STR-05's unaudited 0.80 %. STR-03 must show the 0.80 % alternative and each build's life; CORE-02 keeps the target as one sourced value. Decision after STR-05's audit and your answer on the resin.
- **23:05: BAL paused, VIS kept paused, for usage.** BAL comes back at 01:00 if no session has failed on the limit since 23:00, VIS at 02:30. If the limit is hit again before 04:00, CORE is paused too once CORE-07 is submitted. To undo: put the two loops back in `ops/run/pcs.json`.
- STR-01 pulled back from audit before a verdict, so the personal address could not reach `main` (21:31).
- CORE lane may edit `ops/run/px2ops.py` for CORE-07 only.
- STR-03 tightened: at or under 600 N at the nut at E 40 with the rectangular section; waits for STR-06.
- The twin's default preset stays `frozen_2026_11_29` until the drift detector has passed audit and is clean on CAD-02's snapshot.

## Usage

Limit hit once, at about 21:47; reset 23:00; this window ends 04:00. No failure on the limit seen since 23:00. Since 23:00: supervisor ticks at 23:00, 23:15 and 23:35 on Fable 5.2 (1.54 and 1.04 USD list price for the first two), one audit on Fable (CORE-01, running), lane sessions on Opus 5.5 for CAD-01, CORE-01, DRY-01, STR-05 and TRIG-01. Lanes paused: BAL, VIS. Plan meters are not readable from here ([usage log](health/usage.md)).
