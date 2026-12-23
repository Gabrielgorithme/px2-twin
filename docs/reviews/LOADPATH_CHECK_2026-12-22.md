# LOADPATH_CHECK: trying to prove findings 1 to 4 wrong (12-22)

**Verdict.** Finding 1 is half right: the twist is real and nobody checked it, but the shape of the parts stops the rotation, so it is no strength risk and no reason to hold the cutting. Finding 2 stands. Findings 3 and 4 have correct arithmetic but don't show a problem.

Labels: CAD = measured in `data/meshes/px2_2026-12-21`; sim = simulated; **mine** = my own estimate today, not audited.

## Finding 1: riser halves rotating on the M4x18

**Twist per half, derived separately (mine, on sim loads).** Limb-root forces from `docs/fe/riser/loads.py`, taken about the middle of the four screws: latched -33 N·m (E 40), shot at string stop about +77, dry fire about +217. The Tensioner pull adds 4 to 10. This agrees with their 29 / 80 / 228. The sign flips between latched and the shot, which they did not say.

**What stops the rotation (CAD).** The front of each half wants to move outward, the rear inward.
- Front: a 55 mm long 45° rib, top and bottom, sits in the RiserClamp and HandleMiddle grooves. The faces are drawn touching (0.00 mm), not "a few hundredths" apart. The Tensioner's countersunk screws also tie the two fronts together.
- Rear: the screw shanks touch after about 0.05 mm (4.1 holes). After that the two halves meet: the gap between them is 0.5 mm.
- There are no dowels.

**How far it moves.** Contact balance with three freedoms and assumed stiffnesses (mine):

| Case | Rotation, mrad | Limb tip moves, mm | Worst M4x18 shear, u in 12.9 |
|---|---|---|---|
| Shot, 4 screws per half, 3.5 kN each | 0.7 | 0.15 | 0 |
| Shot, 4 screws, no clamping at all | 2.3 | 0.5 | 0.13 |
| Shot, inner 2 only, no clamping | 3.5 | 0.7 | 0.20 |
| Dry fire, 4 screws, 3.5 kN | 3.5 | 0.75 | 0.17 |
| Dry fire, inner 2 only, no clamping | 6.1 | 1.3 | 0.39 |
| Dry fire, looser ribs, stiffness x0.3 | 11 | 2.5 | 0.14 |

- **Is friction needed?** Not for strength. It only keeps the joint from shifting. A dry fire does shift it.
- **What a shift does:** no cam lean, because the rotation axis is parallel to the cam axles. Both sides move alike, so little aim change is expected. One side alone moves its cam by about 1 mm. Re-check alignment after a dry fire.
- **New, and worth one check:** the two Tensioner M4x12 also resist the twist. In a dry fire that takes them from u 0.47 (`docs/dryfire/rejudge/table.md`) to about 0.8 to 0.95 in 12.9 (mine, stiff-screw model, so probably high). If they gave way, the ribs would take over.
- **Already decided?** No. FE-RISER only has the straight-push sum (3.79 against 6.3 kN). FE-RISER2 bonds the seats. The lock has nothing on this joint's screws or torque. Gabriel's prototype runs on the inner screws only (`run2/specs/HANDLES.md:4`).
- **Grade:** `docs/procurement/shopping_list.csv:30` already asks for M4x18 in 12.9, 8 pieces. `screws_from_kits.csv` K12 says "as drawn". The two files disagree.

**Smallest honest step:** no CAD change and no contact solve. Fit all eight in 12.9 at about 3 N·m, mark a line across the joint, and add the twist to the Tensioner-screw hand check. A 0.5 mm shim between the halves would cut the rotation (1.5 mrad in a dry fire), but it could keep the ribs from seating, so I don't advise it.

## Finding 2: cam bore tolerance
- Sources check out. R6 on Ø10 is 9.975 to 9.984, asked for "any re-made cam" (`CAM_BEARING_2026-12-14.md:59`). `BOW-PAPER.md:96` puts it in the drawing note "only if a new cam is made", and new cams are coming. `docs/mfg/MACHINING_NOTES.md` has no cam-bore line.
- Against it: his present cams hold their bearings, and the tools list never assigns the H7 reamer to this bore.
- Missed by them: the lock wants the bore "≥ Ø10" for his 10 mm expanding pin (`run2/lock/2_build.md:64`). R6 is 0.016 to 0.025 mm under that, so the note must settle both.

## Finding 3: string and cable 4.2 mm apart
- Arithmetic holds: 2.03 N·m at the shot (I get the same from `fe_balanced.json`), about 5 in a dry fire, 12 % more at one clamp bore.
- Mostly covered: the bearing choice is closed (Gabriel 12-20), the shopping list already says a dry fire goes past its rating, and turning the cams by hand after one is already the rule. Only the offset itself is new.

## Finding 4: knob screw fatigue
- Arithmetic holds: ±166 to ±232 MPa against ±256 at 25 000 cycles.
- That is a pass, on an upper bound. At the worst value the same curve gives about 34 000 shots (mine), so "cracks after thousands" and "replace every 1000" have no basis. Replacing the screws after a dry fire is already decided (Gabriel 12-22).

## Verdicts
| Finding | Verdict | Recommendation |
|---|---|---|
| 1 | Stands as an unchecked load, falls as a risk to settle before cutting | Eight screws, 12.9, 3 N·m, a witness line; add the twist to the Tensioner-screw check |
| 2 | Stands | One line in the machining notes before the cams are cut, agreed with the expanding pin |
| 3 | Falls as a new risk; the moment is real | One note in the bearing row, nothing to cut or change |
| 4 | Falls | Record the pass; drop the 1000-shot rule |

**Not known:** real clamping, real rib fit after machining, and the stiffnesses I assumed. The ribs' own stress was not solved.
