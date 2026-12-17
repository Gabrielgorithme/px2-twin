# BOLT-190: the lightest bolt is 190 gr, not 154 gr (Gabriel 12-17)

Tier 1, no SolidWorks, no CAD. Gabriel 12-17: "Both 190g bolt and study of oval (or slot shaped) boss" (DESIGN_LOCK,
"Lightest bolt 190 gr").

## Why
The cam H1 root (the R0.5 fillet at the foot of the R8 cable-hook boss, trial-13 cam, FE-1212) is at fatigue factor
0.90 at 154 gr (E37-SWITCH F1, 25 000 cycles, 358.9 MPa allowed) and reaches 1.0 at about 185 gr; about 190 gr once
LIMB-PATH's +1.5 % cable force is counted (estimate). The coordinator's 12-17 chart (docs/bolt/bolt_190/, simulated,
stress scaled linearly on peak cable force) gives 180 gr: 46.9 m/s, 12.81 J, 80.0 % against 154 gr: 49.5 m/s, 12.25 J,
76.5 %.

## What to do
1. Find every place where 154 gr is a design case: twin builds and presets, shot rows and their tables, the effort /
   verdict rows at 154 gr (E37-SWITCH's verdict table `docs/e37_switch/verdicts.md` and the rows behind it), the bench
   sheet, the shopping list if bolts or inserts are listed. Switch them to 190 gr. 250 and about 400 gr stay as they are.
2. Re-run the shot model (px2_twin shot_dynamics, today's state: p2_sized, E37, as-built tip, today's take-up) at
   190 gr, and the rows that depend on the shot (cam H1 root, string, axle, tip, limb, every row that had a 154 gr
   value).
3. Confirm the cam H1 root factor is at least 1.0 at 190 gr, computed the same way as E37-SWITCH F1 (and with the FE
   field scaling the twin uses). If it is not, report the exact bolt mass that gives 1.0; do not change any limit.
4. Tests: a test that pins a 154 gr result stays as a regression row (154 gr is still a valid computation); add the
   190 gr rows beside it. Do not change any threshold or pinned number; list in the handoff every test you would want
   changed and why (the coordinator decides).

## Rules
No limit lowered, no check redefined. Numbers labelled simulated / hand / estimate. The twin's look stays the same
(locked since 12-09); only the default bolt mass of the design case changes. Tier 1: leave `established` /
`superseded` empty in the result block.

## Handoff
docs/handoffs/BOLT-190.md: plain summary first (H1 factor at 190 gr, speed, energy, efficiency), then a table of every
row old (154 gr) -> new (190 gr) with its file, and ## Decisions.
