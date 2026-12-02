# Spec for STR-14: what Run 1's board said

Frozen copy made on 2026-12-02 from `ops/BOARD.json` (commit f3cedb7d), so that nobody has to open that 477 kB file.
These lines are background and constraints learned in Run 1. Your acceptance lines are the ones in your prompt; where the two differ, your prompt and `run2/DESIGN_LOCK.md` win.
Mentions of lanes, requests, the helper, `ops/reports/<ID>.md` as an output, or the supervisor describe Run 1's process: ignore the process, keep the engineering.

## Board task STR-14: Cam redesign proposal: a fatter draw curve under the same peak force (geometry in the twin first)

Outputs named by the board: docs/strings/cam_proposal.md; cam geometry variants under px2_twin/sims/string_opt/ (new files)

- Gabriel 2026-12-01 (ops/requests/done/gabriel-answers-2026-12-01.md): a cam redesign proposal is wanted, with numbers. Step 1 (this task): cam geometry in the twin; step 2 (a later CAD task) tries the CAD; if the CAD is too hard Gabriel applies the geometry. The frozen cam stays the baseline until he accepts (North Star section 3); no preset or baseline is edited
- at least two cam variants against today's cam on the CAD string: stored energy, peak force at the nut, mean/peak ratio, limb strain (target 0.77 %), hand force at the ArmSpacer (target 120 N), with 25 and 30 mm limbs; each figure labelled simulated or assumed
- each variant given as machinable 2D geometry (lines and arcs, groove ends, axle position) in frame B, ready for a CAD attempt; what CAD-11's read of the groove ends constrains is cited
- no threshold or test edited; targeted tests green
- SUP 2026-12-01 14:55 (audit STR-14.1 O1, F2, O4). (a) Gabriel's 0.77 % is judged at full draw, as he wrote (gabriel-answers-2026-12-01.md); the rear-stop strain is stated beside it on every row and no variant is re-sized to the rear stop. (b) The hand force of every row is the cocking value with the string on the hooks (STR-12); if STR-12 is not merged, the report says which curve it used. A widened row is sized to the first of 517 N, 120 N at E 35 and 0.77 %, and says which binds, at E 30/35/40. (c) A row whose limb stack needs more than Gabriel's ~4.5 mm of widening says how much and is labelled outside his allowance
- SUP 2026-12-01 20:20 (unpark after audit STR-14.3; this is its one unpark). Narrow fix, same approach: the H2 boss (Cut-Revolve1, R6.45 pitch, hole d6.97 at cam (16.351, -7.859)) is the post that carries the PRIMARY string's end eye (CAD-02 string read, strings.Load.primary.sketch.Sketch2: construction 5.550 + 6.450 lines end 0.0004 mm from H2; legs 10.119 tangent to R6.45). Each variant either keeps H2 and routes the cable lobe clear of it by the cord radius plus the margin the doc already uses, or moves the primary post to a stated point with the part material that holds it at the primary tension through the whole rotation, the primary path re-solved to it. The 'primary dead end to the axle hub' is not used unless the report shows the cord can be taken there. Also: E's 600 N overrun at the rear stop at E 40 (STR-14.3 O2) stays on every E row. Request CAD-1796146663 is closed: the answer is in CAD-02's snapshot, no CAD read is needed. Before filing a request about a part feature, grep data/cad_snapshots/* (STR-14.3 O3). No threshold or test edited
- Gabriel 2026-12-02 08:30 (request SUP-1796196717): Gabriel unfreezes the cam design for the build (STR-03, CAD-06) and keeps the 0.77 % limb strain limit. Narrow close-out of audit STR-14.4: F1, primary-eye post clearance robust over a stated string-length/creep band (or the largest achievable band plus a clean geometry tweak that widens it); F2, a mutation test for the lobe check; O1, the lug figure is the combined 48 MPa class value including the out-of-plane term; O2, the solid-core boss is in the CAD list. Nothing else is reopened.

State at the end of Run 1: `rework`, 4 audit(s). Last note: Gabriel 08:30 (request SUP-1796196717) authorises this unpark: cam design unfrozen for the build, 0.77 % strain kept. Narrow close-out of audit STR-14.4 only: F1 robust primary-eye post clearance over a stated string-length/creep band (or largest achievable band + clean geometry tweak); F2 lobe-check mutation test; O1 combined lug bending ~48 MPa incl. out-of-plane term; O2 solid-core boss in the CAD list. STR-03 now waits for this task.

Run 1 files on `main` (read the last audit first):
- `ops/audits/STR-14.1.md` (19 kB)
- `ops/audits/STR-14.2.md` (15 kB)
- `ops/audits/STR-14.3.md` (14 kB)
- `ops/audits/STR-14.4.md` (12 kB)
