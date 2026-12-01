# Audit STR-14 #1 — REWORK

Branch `task/STR-14`, commit `0523798df25ab879f166c9f20f3bff3c62f0cae3` (base `c0b86d2e37bb`). Auditor AUD-M2 on MSI, 2026-12-01. First audit.

Every number below is `simulated` (draw_force 1.3.0 on this branch, E 35 GPa `assumed`, forces scale with E), or read from the CAD (export pack `data/cad_exports/2026-11-30_v1`, handoff stow CSV, CAD-11's unaudited branch). These are my scratch runs, not audited. Nothing is measured. `PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`, run from the repository root. My scripts are in `C:\PX2work\run\AUD-M2.scratch\str14\` on MSI. The commands below are self-contained.

## What it has to do (A.1, my words)

Each cam is a rigid two-layer pulley on an axle fixed to the tip of a stacked pair of fibreglass limbs (beam-columns, clamped at B(−286.43, 72.74)). Drawing the string rearward pays primary cord off the primary track (z 25.51) and takes cable up on the cable track (z 21.29). The cable's other end is on the CableKnob post B(−188.187, ±27.677). T_s = T_p·d_p/d_s.

A fatter curve stores more energy under the same peak. That means a d_p/d_s history that raises force early and flattens it late, while every constraint still holds:
- 517 N nominal and 600 N overload at the nut, and the rear stop on the hooks;
- 0.77 % limb strain;
- 120 N hand force at the ArmSpacer over the whole stroke (the crank's leverage changes along the stroke, so a fatter curve costs hand force mid-stroke);
- taut strings at brace;
- **a brace the carriage can still catch**;
- grooves that cover every wrapped angle from brace to rear stop;
- a cam that fits between its neighbours through its rotation;
- cords that are anchored.

The deliverable is two or more such variants as lines and arcs, with groove ends and the axle in frame B, ready for a CAD attempt.

## Assumptions: mine vs the builder's

| Item | Primary source | Builder | Match |
|---|---|---|---|
| Primary track | CAD-11 (branch, unaudited): R33, flat 6.879, R6 to 132.079°, straight 23.046, R8 hub to −21.794°; guided 108.264. Agrees with the STR-02.2 mesh read (131.82°, 23.03, groove bottom 6.51) | CAD-11's track, scaled by s_p | yes |
| Today's cam as baseline | Twin snapshot track (R6 to 61.9°). Valid only if no string leaves past 132.079° | Snapshot track | yes: today's rows leave at s ≤ 63.06 of 63.733 (the end of the real R6); the cable stays on R28 (≤ 33.5 of 61.0) |
| String | STR-11: 164.81 per half, kink y 3.5236 | same | yes |
| Strain target | Gabriel: 0.77 % "at full draw". Every cocking stroke goes to the rear stop to latch (HANDOFF §1) | Sized at full draw; rear stop reported | see O1 |
| Hand force | Gabriel: 120 N at the ArmSpacer | carriage_statics, R 216.77 | yes, on stock widths only (F2) |
| **Catch** | HANDOFF §3.3: frozen stow, catch with rear pin at −35.21, hooks seat the string at x −38.01. STR-03 board line (b): the brace sits behind −38.01 with a stated margin | Not run; "the brace moves" | **no** (F1) |
| Cord terminations | CAD: both grooves continue past the fixed points to a dead end (primary: R10 → line 9.386 → R4 → R7.5 axle hub, open end (0.5638, 7.4788); cable: R8 anchor hub with full-circle groove Cut-Revolve2) | Fixed point only, no dead end | **no** (F3) |
| Cam z band and neighbours | CAD-01 export: LeftCam z 19.079–27.479; ExtLimbClamp 0.40 mm above and below (reach R 11.54); limbs z 30.0–55.0 and −8.2–16.8 | Not checked | checked here, fine in plan (see below); O4 on z |
| E | 35 (30–40) `assumed` | same | yes |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| 1 | **Variant B braces where the frozen carriage cannot catch it.** B is labelled valid and offered as the best route (24.5 J). The doc lists the catch as "not checked" and gives only the stroke. Consequence: only one buildable variant (A) is left against acceptance line 2's "at least two cam variants". The search's validity rules omit the catch, and the catch is the constraint that binds: primary scaling moves the brace forward. | B: brace string x **−30.999**, **7.011 mm forward** of the hook seat −38.01 (A −42.740, 4.730 behind; today's build −37.859). The frozen stow plate (snapshot `plate_outer_C` on `stow_path_frozen_design.csv`) **passes through B's brace string**: 6 samples at tilt −3.5° to −2.1° before seating (from rear pin −29.47), overlap up to 4.21 mm² of the Ø3 section. The same method gives 3.68 mm clearance at the handoff brace −38.0 (handoff: 3.79) and 7.87 mm for A. Re-splitting B's strings toward the catch (dLs −8 / −16 / −24, strain re-sized) gives brace −37.39 / −35.77 / −34.02, still forward, and every one fails work = ΔU. Same family: s_p 1.15/h 15 brace −36.54 and s_p 1.3/h 17 −33.68 (both forward); s_p 1.0/h 13 −40.91 (behind). The twin's stow_kinematics would not catch this: it puts the catch at whatever brace draw_force returns (`x_catch = brace_x − hx`). In the CAD that means moving the front-slot arc (frozen centre B(−15.21, 0)) and the stow slide, which is a body and lever change, not a cam change. | `PY -c "from px2_twin.core.cad_import import load_snapshot as L; from px2_twin.core.engine import load_preset as P; from px2_twin.sims.string_opt import cam_variants as cv; from px2_twin.sims.draw_force.sim import SIM; d=cv._design(P(cv.PRESET),30.0,'stadium',70.1836,0.0); o,_=SIM.solve_at_string_x(d,L(),[],length_kink_y=cv.LENGTH_KINK_Y,cam_polylines=cv.polylines(cv.primary_segments(1.3),cv.cable_chain(13.0,13.0))); print(o.brace.x_B, -38.01-o.brace.x_B)"` → −30.999 −7.011. Plate sweep: Appendix 1. |
| 2 | **Hand force is not reported on the widened-limb rows, and it breaks Gabriel's 120 N there.** These rows are the doc's route to the 11 J floor (§1, report "For the next lane"). §2's "what limits it, hardest first" leaves out hand force and says peak force "only binds if the limbs are made wider than 30 mm". Hand force is a rule of the task (acceptance line 2) and Gabriel's 2026-12-01 cap. It was checked only on the stock-width rows. | B at 46.45 mm (517 N, 24.54 J): **130.3 N** at E 35 (target 120), 148.9 N at E 40. A at 35.80 mm (517 N, 19.29 J): 117.2 N at E 35, **134.0 N** at E 40. Hand/peak ratio: today's build 0.222, A 0.227, B 0.252. A fatter curve costs hand force per newton of peak. Across pass 3 (s_p 1.3–1.6, h 13/17) and beyond (s_p 1.9, 2.2), widened to the first of 517 N or 120 N at E 35, **hand force binds first for every s_p ≥ 1.3 cam**. B then stores 22.60 J, not 24.5 J. Rear stop on the hooks for the widened rows: A 611.5 N, B 600.9 N at E 35. | `PY -c "from px2_twin.core.cad_import import load_snapshot as L; from px2_twin.core.engine import load_preset as P; from px2_twin.sims.string_opt import cam_variants as cv; r=cv.size_strain(dict(kind='variant',s_p=1.3,h_s=13.0,h_e=13.0),P(cv.PRESET),L(),46.4544,'stadium',0.0,hand=True); print(r['peak_N'],r['dU_J'],r['hand_N'],r['ov_peak_N'])"` → 516.9 24.54 130.27 600.9. A: same with `s_p=1.0,h_s=17.0,h_e=17.0`, width 35.8026 → 517.0 19.29 117.23. |
| 3 | **The new tracks have no cord termination, and A's cable track runs through today's anchor.** Acceptance line 3 asks for groove ends, ready for a CAD attempt. In the CAD each groove runs past the fixed point to a dead end that anchors the cord (CAD-11 `open_end_2`; cable anchor hub with a full-circle groove). The variants stop at a "fixed point" with no anchor. Today's cable anchor carries most of T_s, which is about 350 N at full draw. | A: the R17 cable pitch circle passes **0.18 mm** from the centre of today's cable anchor hub (R8 at (12.835, −11.415), 17.18 from the axle). The groove would cut through the hub and its loop groove, so today's anchor cannot stay, and no replacement is drawn. B: R13 cable circle, groove bottom R11.5. In the cable layer's z band the axle bore is R 5.00–5.98 (LeftCam mesh), so 5.5–6.5 mm of radial room is left, against today's R8 (Ø16) anchor hub. An internally tangent hub with a 1.5 mm wall fits only up to R 2.8–3.3, with 6.6 mm of wrap at brace. B's primary (×1.3) omits today's dead-end path. The CAD precedent is a concave R4 lead to an axle-hub wrap. | `PY -c "import math; print(math.hypot(12.835,-11.415))"` → 17.18 against pitch 17.0. Geometry in `docs/strings/cam_proposal_metrics.json` → `geometry.A.cable`, `geometry.B.cable` (fixed_point, radius_from_axle_min_max). Bore: Appendix 2. |
| 4 | **The new tests do not fail when the feature is broken.** With `cam_polylines` silently ignored, all five tests in `test_cam_variants.py` pass. Every proposal number goes through this argument. The two equality tests (CAD-11 primary vs snapshot, flat lever law vs today) pass trivially when both runs use the snapshot cam. | Mutation: `if cam_polylines is None:` → `if True:` in `draw_force/sim.py` `_solve`: **5 passed**. Example of a test that would catch it (my numbers, solved): variant A at dLp 51.0 / 30 mm gives peak 428.11 N, ΔU 15.970 J, d_s = 17.000 ± 1e-5 over the draw. | In a scratch copy: `git archive HEAD px2_twin data pyproject.toml \| tar -x -C <dir>`; make that edit in `<dir>/px2_twin/sims/draw_force/sim.py`; with `PYTHONPATH=<dir>`: `PY -m pytest -q px2_twin/sims/string_opt/test_cam_variants.py` → 5 passed. |

What the rework needs:
1. Add the catch to `valid` (brace ≤ −38.01 − margin, stated) and replace or drop B. The one-track cam s_p 1.0 with an R13 cable circle passes the catch; see O3.
2. Report hand force, and the rear-stop force at E 30/35/40, on every widened row. Say which cap binds.
3. Draw the dead end and anchor of every new or scaled track, inside the cable layer's real room (bore R 5.00–5.98 in that z band).
4. Add a test that fails if `cam_polylines` is ignored.

## Out-of-scope observations (do not change the verdict)

- **O1. Rear stop vs full draw.** Every cocking stroke reaches the rear stop (latch, HANDOFF §1 step 4), where the variants sit at 0.834 % (A) and 0.820 % (B). The builder reported this and left it to STR-03. Consequence, computed here: sized to 0.77 % at the rear stop, **A's brace Tp falls to 1.57 N (1.34 N at E 30)**, invalid on its own 10 N margin. Its ΔU is 13.16 J, fill 0.243. B: 13.49 J, Tp 19.1 N. A survives only under the full-draw reading. Whoever settles the reading should see this.
- **O2. A sits just inside a self-chosen limit.** At 30 mm, A's brace Tp is 10.07 N at E 30 against the 10 N margin this task chose: 0.07 N inside. The physical margin is better expressed in string length: Tp falls 1.56 N per mm of primary, so A goes slack about 7.5 mm past its sizing. Today's build: about 17 mm. B: about 29 mm. Suggest stating the brace margin in mm of string (creep, tolerance).
- **O3. An unsearched one-track cam beats A.** Primary unchanged with an R13 cable circle (s_p 1.0, h 13), 30 mm limbs, sized to 0.77 %:
  - fill 0.288, ΔU 15.61 J, 379.1 N, hand 86.8 N;
  - brace Tp 24.5 N, brace −40.91 (2.90 mm behind the catch);
  - at 517 N (40.2 mm limbs): 21.28 J, hand 118.4 N at E 35, 135.3 N at E 40.

  Pass 3 searched s_p ≥ 1.3 only. Simulated, my run, not audited. It shares F3's anchor problem (R13).
- **O4. 30 mm limbs need the stack widened.** CAD-01 export: limbs z 30.0–55.0 and −8.2–16.8, cam 19.079–27.479, gaps 2.52 / 2.28 mm. A 30 mm limb on the same centres overlaps the cam by 0.02 / 0.22 mm. Gabriel allows about 4.5 mm of stack widening, which covers 30 mm. The widened rows need +10.8 mm (35.8) and +21.5 mm (46.5) per limb, far beyond that. The doc says this for the widened rows only.
- **O5. A's fill matches today's build.** A's fill (0.265) equals today's build at 1.0 % (0.266). A's gain is only against today's cam at 0.77 %, which is slack. A fill gain over today's build needs a cam like O3's or B's, and B fails the catch.
- **O6. B's active primary is only the hub.** In B the string leaves only on the R10.4 hub (s 113.1–120.7; the hub starts at 112.8). The scaled R42.9, flat, R7.8 and straight only store cord. If B-like cams are kept, a CAD redraw can make the cam much smaller.
- **O7. A rests on unaudited geometry.** A uses CAD-11's straight and R8 hub, which are unaudited and unmerged. CAD-11 agrees with the STR-02.2 auditor's mesh read to 0.26° and 0.016 mm.
- **O8. Two trivial wording points.**
  - "15.3–16.0 J with every cam searched": the data give 15.03–16.10 over all solved rows, 15.33–16.10 over taut rows.
  - B widened at the bolt: "16.0 J" in §1 and "15.9 J" in the table (15.95).

## Checked and fine

- **Reproduction.** I ran `cam_report.run` (the generator) with the output sent to scratch. The result is bit-identical to `docs/strings/cam_proposal_metrics.json`: 12,716 values, 0 differences.
- **Convergence (D).** Steps halved twice together: draw step 0.5 → 0.125, RK4 60 → 240, cam polyline 0.025 → 0.00625, carriage samples 300 → 1200. Values hold:

  | Row | Quantity | Base step | Quarter step |
  |---|---|---|---|
  | A | peak | 428.1077 N | 428.1076 N |
  | A | ΔU | 15.9696 J | 15.9692 J |
  | A | hand | 97.070 N | 97.079 N |
  | A | brace Tp | 11.7480 N | 11.7480 N |
  | B, today's cam, today's build | every quantity | | within 0.0004 J and 0.0013 N |

  Conservation |W − ΔU| ≤ 1.3 mJ throughout. No one-directional drift.
- **Doc numbers.** Every number in the doc's tables matches the metrics, at E 30 / 35 / 40.
- **Today's cam is the real part.** Today's-cam rows run on the part's real track (above).
- **"With today's cam, 0.77 % is not buildable" holds, also on CAD-11's real tracks.** I ran CAD-11's primary (straight and hub) with the cable R8 + R28 to 56.528 + R5, at 0.77 %, 30 mm, dLs −16 … +24: slack throughout. At dLs −24 the strings are taut (Tp 7.5 N), but the cable has 1.6 mm of wrap, under the 3 mm track rule.
- **Cam envelope in plan.** I checked this; the builder had not.
  - The cam sits in z 19.079–27.479 between the ExtLimbClamps, 0.40 mm gap each side. The clamps reach R 11.54 and the LimbClamps R 15.50; both are outside the cam's z band.
  - No fixed part in the cam's z band comes within 82 mm of any variant's axle path from brace to full draw. B's R 44.4 primary fits in plan.
- **Brace string plane.** Between x −60 and +5 at z 24–27, the only part is the BoltGuide face at x −16.0. No variant's brace touches anything.
- **Gaming (F).** No test, threshold, preset, snapshot or limit changed. The only modified file is `draw_force/sim.py`: one argument, version, docstring. The None path is the old line, unchanged. The 10 N brace margin is stricter than the twin's > 0. The 120° rotation limit and 65 % efficiency are labelled `assumed`.
- **Geometry arithmetic.** For A's cable: fixed point (−12.2533, −11.7838) = R17 at −136.119°; groove end (16.976, 0.895); length 41.283. Cable length 167.90 = Ls 172.018 − s_fix 4.119. The leaving range 12.0–35.3 mm includes over-travel. A's primary margin to the groove end is 108.264 − 89.66 = 18.6 mm. Chains are G1 and convex.
- **Machinability.**
  - Lines and arcs only.
  - Smallest wrapped pitch radii: R6 (A primary), R7.8 (B), R13 and R17 cable circles. Cord bend D/d is no worse than today's R5 and R6.
  - Groove section unchanged at 3.0 × 1.5.
  - Nothing needs an inside corner under R 1.05 on the tracks themselves.
- **Provenance (H).** Everything is `simulated` or `assumed`, nothing measured, no "validated".
- **Full suite.** 391 passed on MSI, exit 0 (end of Appendix 2).

## Not checked, and why

- **SolidWorks.** Not a CAD task; no lock was taken. CAD-11's read is used as read, plus a cross-check against the STR-02.2 mesh read. I did not re-read the cam sketches.
- **The catch, beyond F1.** Checked against the 2026-11-29 snapshot plate outline and the handoff stow CSV, not against today's PlateSliderV3 in a SolidWorks solve. The verdict on B rests on the 7.01 mm offset, not on the overlap area.
- **The cable from the cam to the post through the draw** (wrap side, clearance to the Tensioner and riser). Not done. The post itself is more than 110 mm from the cam.
- **Cam stress.** Walls round the bore and hubs, the M3 clamp screws, cam mass and inertia, and their effect on launch efficiency and dry fire. Not in this task's acceptance. Not done.
- **Other states and sides.** The −y side, the two-support limb root (STR-10), the hook inner face (y 8.1), and the nut kink on CAD-11's hook read. Not run by the builder or by me.
- **Return path (STR-03 line b).** Not run for A's brace 4.7 mm behind the catch; that is not "far behind".
- **The search between grid points**, and rising lever laws. Not searched by either of us, beyond O3 and the six pass-3-plus points (s_p 1.0 to 2.2) I ran.

## Appendix 1 — plate vs brace string on the frozen stow path (F1)

Run from the repository root with `PYTHONPATH=.`; needs shapely (already in the venv). Reads `plate_outer_C` from the 2026-11-29 snapshot and the handoff's `data/stow_path_frozen_design.csv` (OneDrive, read-only).

```python
import csv, math, numpy as np
from shapely.geometry import Polygon, Point
from px2_twin.core.cad_import import load_snapshot
poly = np.array(load_snapshot().plate_outer_C, float)
poly = poly[np.r_[True, np.hypot(*np.diff(poly, axis=0).T) > 1e-9]]
rows = list(csv.DictReader(open(r"C:\Users\gabri\OneDrive\PX2\Handoff_2026-11-29\data\stow_path_frozen_design.csv")))
for name, bx in (("handoff", -38.0), ("build", -37.859), ("A", -42.740), ("B", -30.999)):
    s = Point(bx, 25.5).buffer(1.5, 64); hits = []; clr = 1e9
    for r in rows:
        th = math.radians(float(r["tilt_deg"])); R = np.array([[math.cos(th), -math.sin(th)], [math.sin(th), math.cos(th)]])
        P = Polygon(np.array([float(r["rear_pin_x"]), 6.0]) + poly @ R.T)
        if abs(float(r["tilt_deg"])) > 2.0:
            clr = min(clr, P.distance(s))
            if P.intersection(s).area > 0: hits.append((float(r["tilt_deg"]), float(r["rear_pin_x"]), P.intersection(s).area))
    print(name, bx, round(clr, 3), len(hits), hits[:1], max([h[2] for h in hits], default=0))
```
Output on MSI:
- handoff 3.682 mm clearance, 0 hits;
- build 3.569 mm, 0 hits;
- A 7.868 mm, 0 hits;
- **B 0.000 mm, 6 hits** (tilt −3.5 to −2.1°, from rear pin −29.47), overlap up to 4.21 mm².

## Appendix 2 — cam bore and z bands (F3, O4, envelope)

`data/cad_exports/2026-11-30_v1`: `transforms.json` (Load, `p_B = p_part @ R + T`) and `meshes/LeftCam__Default.stl`. Radius measured from the axle B(−69.259, 47.317).

LeftCam minimum radius by z band:

| z band | Min radius |
|---|---|
| 19.0–20.5 | 5.000 |
| 20.5–23.0 | 5.983 |
| 23.0–24.5 | 6.330 |
| 24.5–27.5 | 4.961 |

LeftCam overall: z 19.079–27.479, r ≤ 33.564.

Neighbours:

| Part | z | Radius from axle |
|---|---|---|
| ExtLimbClamp-1 | 27.879–35.879 | ≤ 11.536 |
| ExtLimbClamp-2 | 10.679–18.679 | ≤ 11.536 |
| LimbClamp-1 | 27.879–62.5 | ≤ 15.502 |
| LimbClamp-2 | −15.942–18.679 | ≤ 15.502 |
| 25mm Limb-1 | 30.0–55.0 | from 11.294 |
| 25mm Limb-2 | −8.2–16.8 | from 11.294 |

Fixed parts in z 18.6–28.0 nearest the variant axle paths (brace → full draw): IgliCoating-1 at 81.9 mm, then SliderBody_MidPlateV2-1 at 84.6 mm.

Full suite on MSI (`PY -m pytest -q -p no:warnings`, this commit):
391 tests run, 391 passed (391 dots, no F/E/x), exit code 0. Took about 45 min single-threaded on MSI at 8 % total CPU; not abnormal. Acceptance line 4 ("no threshold or test edited; full suite green") holds.
