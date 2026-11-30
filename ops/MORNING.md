# PX2 — 2026-11-30 21:33

Thirty minutes in: two tasks are submitted (DRY-01, STR-01) and both are back in rework for the same reason, a personal identity on commits made on Winder; nothing is merged yet, and the VIS loop is paused after a crash.

## Needs you

1. **Your name and school e-mail address are on three pushed commits** (55db063 on `task/DRY-01`; f1af6b6 and c73846a on `task/STR-01`), made by lane sessions on Winder. None is on `main`. Both branches are being rewritten under `px2-winder@users.noreply.github.com`. The old commits stay retrievable by SHA on GitHub until GitHub support purges them. Options: ask GitHub support to purge the three SHAs, or accept it. I would ask for the purge. Also check on Winder: `git config --global --get user.email`. If it is your school identity, that is the likely cause (the helper's own commits from Winder are clean). I did not touch global settings. Board item G-04.
2. **How do you rip the 25 mm strip to 20 mm: one edge, or both?** (G-03.) STR-01 (simulated, E assumed): the twin's scaled section gives 517 N at the nut at E 35 and 591 N at E 40. One edge ripped is +3.4 % (611 N at E 40), both edges +9.0 % (644 N at E 40), over the 600 N overload the trigger, nut and carriage are sized for. Until you answer, the string pick (STR-03) must hold 600 N at E 40 with the stiffer, rectangular section.
3. **G-01 limb hang test** matters more now: the frozen build is 9 N under the overload at E 40 (591 N, simulated). 20 mm strip, 200 mm overhang, 2 kg, expect 7 to 8 mm at E 35 GPa (assumed).
4. **BOOT-05 (drills D1 to D5, operator session) is not done.** No task that edits the CAD starts before it (CAD-03 to CAD-07). CAD-00 to CAD-02 are read-only and run without it. I would do the drills.
5. **Midarm pair is 0.5 mm off centre in the CAD** (plates at y −2.0..0.5 and 0.5..3.0, no gap; the twin has them symmetric with a 1 mm gap), and A. Handles is about 0.05 mm off centre. Intended? Not corrected on either side yet: CAD-02 will name the mate or dimension behind it and TRIG-05 will run the nut closing with both geometries.
6. BOOT-04 closes when DRY-01 is done. BOOT-06 closes if the "bootstrap test" push reached your phone at about 21:16. G-02 (test plate on the Genmitsu) unchanged.

## Done since you left

Nothing merged. CAD-00 (backup, open, baseline) is finished and merges at the next tick: backup zip of 157 files, testzip OK, in `C:\PX2work\run\CAD.scratch\` (the OneDrive root named in the task is outside PX2 and was refused).

## In progress

- CORE: DRY-01 in rework (document correct, 29 tests pass on both PCs; commit identity only, [audit](audits/DRY-01.1.md)). CORE-01 drift detector in progress since 21:22; it already reports the midarm and handle offsets above. Queue: new CORE-07 (identity guard, priority 0), CORE-04, new CORE-08.
- STR: STR-01 submitted at 21:25, pulled back from audit at 21:30 for the commit identity; its content was not judged. Its numbers (simulated, E 35 assumed): 517.0 N, 19.76 J, strain 1.0004 %, stroke 145.60 mm, fill factor 0.2625. The R9-class aim (41 J at 517 N) needs 0.545. At full draw 92 % of the axle load is axial. STR-05 (fatigue) in progress.
- TRIG: TRIG-01 in progress since 21:06, nothing pushed.
- BAL: BAL-01 in progress since 21:06, nothing pushed. It asked CAD for masses and inertias; added to CAD-01.
- VIS: VIS-01 in progress in the original session (viewer skeleton and mesh pipeline pushed on `task/VIS-01`). Loop paused, see Problems.
- CAD: CAD-00 finished; CAD-01 (export pack) next. SolidWorks is running on the MSI.
- Auditors: AUD-M audited DRY-01 in 11 min. AUD-W's audit of STR-01 was voided by the pull-back.

## Problems

1. **Personal identity on Winder commits** (item 1 above). Machine-wide for lane sessions there: CORE and STR both did it; the VIS-01 commits pushed at 21:28 are clean. Cause not visible from the MSI. Measures: STR-01 sent back before a verdict; every Winder task carries the check to run before pushing; new task CORE-07 makes the helper refuse such commits at submit and at merge; until it is merged each tick checks all branches.
2. **VIS loop crashed on Winder at 21:27:10** (PermissionError on its heartbeat file) and was restarted while its first session was still running. New sessions were started in the same clone at 21:27, 21:29 and 21:30; the second committed the first one's work and stopped. I paused the VIS loop at 21:33 so the running session can finish and submit VIS-01. It comes back when VIS-01 is submitted, or at 00:30 at the latest. The heartbeat crash can happen to any loop on either PC; `loop.py` is not fixed.
3. One permission denial on the MSI (CAD-00, zip to the OneDrive root). Correct refusal, handled by the lane.
4. `python -m pytest -q` prints no pass count because `pyproject.toml` already sets `-q`; lanes count dots. Suite time: 190 s on the MSI at 29 tests, 338 s on Winder at 36 tests (STR-01).
5. No operator session is confirmed; nobody can act on a GUI request tonight. None is open.
6. Health files are 10 to 15 min old; 8 loops alive plus VIS paused. Disk free: MSI 222 GB, Winder 367 GB.

## Decisions taken for you

- STR-01 moved from auditing back to rework before a verdict, so that the personal address could not reach `main`. The audit in progress was lost.
- CORE lane may edit `ops/run/px2ops.py` for CORE-07 only (identity check in submit and merge). Audited like any task. To undo: remove the path from the lane on the board.
- VIS loop paused (Problem 2).
- STR-03 tightened: the pick must stay at or under 600 N at the nut at E 40 with the rectangular section, and now waits for STR-06 (real section in the draw model).
- CAD-00 no longer waits for BOOT-05 (tick 1); CAD-03 does.
- The twin's default preset stays `frozen_2026_11_29` until the drift detector has passed audit and is clean on CAD-02's snapshot.

## Usage

No failure on a limit. Since 21:06: 9 lane session starts on Opus 5.5 (3 of them the short VIS restarts), 1 audit and 2 supervisor ticks on Fable 5.2. Plan meters are not readable from here ([usage log](health/usage.md)).
