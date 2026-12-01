# Audit STOW-01 #1 — REWORK
Branch `task/STOW-01`, commit `5b3aa9af1dc9` (base `2fd628998836`, `git diff 2fd628998836 HEAD`: 9 new files, no existing file changed), 2026-12-01, AUD-W on WINDER. All numbers below are `simulated` on CAD geometry unless marked `assumed`; nothing measured.

## What it has to do (A.1, my words)
After the latch the lever goes forward; the midarm pushes the rear pin (D2) forward along the straight rear slot (z 6.0) from the catch to the stow. The front pin, C(20, 11), leaves the z 17 straight at the tangent point and runs down an R 17 arc for 104°. The carriage is rigid (pitch 22.825, one degree of freedom) and ends nose-down at about −55°, so that the whole carriage sits at or below z 23.0 (string underside 24.0) when the string flies over it. On the way back (bow at brace), nothing but the seat may touch the string before the hook seats. The crank/midarm toggle must stay at least about 1 mm off dead centre, and the front slot must clear the stowed lever. The sim is pure path geometry. What sets the stowed pose in the hardware is the slot end caps, with the sliders' play in the slots and in the caps.

## Assumptions: mine vs the builder's
| Item | Primary source (mine) | Builder | Status |
|---|---|---|---|
| Linkage, pin paths, arc (c −15.2097, R 17, 104.0001°), pitch, pivot, crank 86.4 / midarm 125.4 | `2026-12-01_asbuilt.json` | same, table §3.1 | agree |
| Catch / arc centre | CAD is fixed metal: arc centre −15.2097 → catch rear pin −35.2097 | sim derives it from the `draw_force` brace (−15.2473); listed with numbers, CORE-32 requested | agree, listed |
| Plate | PlateSliderV3 face placed with the CAD component transform (`comps.json`, row-vector T) puts the holes on the CAD stow pins to 1e-4 mm; PlateSliderV3_M has the same outline (Hausdorff 0.004 mm) | sim uses the 11-29 outline + 9 mm bar, listed (Hausdorff 3.75) | agree, listed |
| Highest carriage part at stow | plate (dowels ≤ z 10, sliders on pins; SliderSpacer and M3x20 Countersunk do not move with the carriage) | plate | agree |
| String at brace | CAD Preload `Line10` x −38.983 straight along y 0..107, z 25.5; secondary cables at \|y\| ≥ 27 | same; cables not mentioned (they are clear) | agree |
| **What stops the stow** | **slot end caps: rear cap (−17.7297, 6), R 2.1, slider end R 2.05 → rear-pin stop −19.1797 centred, −19.2297 with the slider on a wall; front cap R 2.133. The rear cap engages first (CAD saved pose is 0.002 mm past it)** | sim: arc end; doc §8: "both caps stop the carriage at the stow pose within 0.002 mm"; doc §6: play applied with the front pin held at 104°, **no stop** | **differs → finding 1** |
| Slot play | ±0.05 per pin from the CAD 4.1 / 4.2 (`assumed` uniform) | same | agree |

## Findings
| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| 1 | **The slot-play study pushes the rear pin through its own end cap, and the stowed-height margin it reports does not exist.** `stow_check.py:slot_play` (doc §6, report headline, request CORE-1796127966) keeps the front pin at 104° for every play case. To get there the rear pin has to go up to 0.131 mm past the stop that the CAD's rear slot cap and slider allow. With the caps as stops (CAD dimensions: slider end R 2.05 in an R 2.1 cap), the rear cap engages first and the carriage stops less tilted. At the stow, tilt moves **11.3° per mm** of rear-pin stop position and the stowed top **3.3 mm per mm**, so the nominal 0.19 mm margin is used by 0.058 mm of rear-stop position. The strict rule ("whole stowed carriage ≤ 23.0", handoff 3.3 req. 1) is broken inside the builder's own ±0.05 play set. The doc instead says "stowed top 22.782..22.819 (margin ≥ 0.181)". The same through-the-cap poses produce the crank-margin minimum **0.996** (frozen lever, "0.004 below the 1.0 limit"; also sent to CORE) and the midarm relief "**≥ 2.49 mm**" (sent to CAD). Both are poses the hardware cannot reach. This is acceptance 4 (stops / TravelLimit evaluated "with the number that would be needed") and acceptance 1 (slots set against the as-built). | CAD arc centre, as-built lever, 9 play cases: stowed top **22.80..23.23; 3 of 9 > 23.0** (23.056 at dz −0.05/dr +0.05, 23.063 at dz +0.05/dr 0, 23.228 at dz +0.05/dr +0.05), tilt down to −53.82°. Sim's brace arc: 22.79..23.11, 1 of 9 > 23.0. No play, rear pin at its cap: 22.807, tilt −55.086. Rear pin past the cap in the builder's poses: up to +0.131 mm. Crank margin with the caps: **≥ 1.090** (as-built) / **≥ 1.040** (frozen), not 1.046 / 0.996. Midarm zone top with the caps: max **2.10** (CAD arc) / 2.27 (brace arc), not 2.49. My own route (plate from the CAD transform, pose from rear-pin x, shapely) gives the same 23.2278. | Block A below: `python repro_F1.py` (uses the branch's own `independent.py`). Sensitivity: `C:\PX2work\run\AUD-W.scratch\sens.py`, own route `stop_study.py` |
| 2 | **No test can see a stow check that never fails.** The 17 new tests compare values with the independent route, and the builder's 13 mutations never touch the verdicts. Five mutations of `sim.py` that turn a collision or a stowed-height breach into a PASS survive all 18 stow tests and `test_golden.py::test_end_to_end_golden_presets`. In particular, the penetration branch of `stow_return_clearance` (`clr = -sqrt(area)`) is reached by no test, because the nominal clearance is > 0 wherever \|tilt\| > 2°. A sign error there would ship. Acceptance 8 is met by the letter ("each new test fails under a named mutation"). It is not met in what it is for: a green suite with checks that cannot fail is the case-law failure (North Star §7). | Survive (19/19 pass): A1 `stow_return_clearance` status always PASS; A2 penetration reported positive; A3 `stow_top_height` status always PASS; A4 `stow_crank_margin` status always PASS; A7 `stow_lever_floor` status always PASS. Caught: A5 stowed top only within brace + 20 (the rejected shortcut), A6 tilt window 2 → 3°. Inputs that must FAIL exist: `cad_baseline` gives `stow_top_height` 23.88 FAIL and `stow_crank_margin` −0.72 FAIL; a plate bump or a raised `lever_top_z_B` covers the other two. | Block B below; results in `C:\PX2work\run\AUD-W.scratch\my_mutations.json` (~90 s per mutation on Winder) |

What finding 1 needs (nothing re-sized here): model the caps as stops in the play study (or say plainly that it ignores them), correct §6, §8, the report headline and the two requests (crank 0.996, midarm 2.49), and report the stowed-height exceedance with alternatives. Alternative I computed, for the CAD lane and Gabriel: make the **front cap the only stop** (rear cap ≥ 0.12 mm further forward, so that even a slider on a wall, today stopped at −19.2297, never reaches it). Stowed top is then 22.77..22.84 over the same 9 cases, but the rear pin reaches −19.110 and the crank margin falls to **1.020 (as-built lever) / 0.970 (frozen lever)**. The rear cap protects the toggle and the front cap protects the height: a design trade, not a stow-sim fix (`C:\PX2work\run\AUD-W.scratch\front_stop.py`). Other routes to list: less play at the rear stop (cap radius matched to the slider end), more stow tilt, a detent. Which wall each pin bears on depends on forces the sim does not have: the midarm pushes the rear pin up (crank pin 10.5 mm below the slot line, so dz → +0.05), and gravity upright pushes the front pin inward (dr → −0.05, top 22.894). Canted, inverted or rattling, dr = 0..+0.05 is reachable.

### Block A: finding 1
```python
# run from anywhere; set the path to the clone
import math, sys; sys.path.insert(0, r"C:\PX2work\wt\AUD-W")
from dataclasses import replace
from px2_twin.core.engine import load_preset
from px2_twin.sims.stow_kinematics import independent as I
inp = replace(I.inputs_from(load_preset("asbuilt_2026_12_01"), -38.047285114515624), arc_centre_x=-15.2097)  # None = sim's brace arc
rings, _ = I.asbuilt_plate_rings_C()
CAP_X, CAP_R, END_R, HALF_FLAT = -17.7297, 2.1, 2.05, 1.5   # asbuilt slots.end_caps_B rear_slot_front_end; asbuilt_2 sliders.stadium
for dz in (-0.05, 0.0, 0.05):
    stop = CAP_X + math.sqrt(max((CAP_R - END_R) ** 2 - dz * dz, 0.0)) - HALF_FLAT
    for dr in (-0.05, 0.0, 0.05):
        j = replace(inp, rear_offset_z=dz, front_offset_r=dr)
        free = I.pose(j, 1.0)                                   # the builder's play pose (front pin at 104 deg)
        ps = free if free.rear[0] <= stop else I.pose_at_phi(j, I.phi_for_rear_x(j, stop))
        print(dz, dr, round(free.rear[0] - stop, 4), round(I.stowed_top(j, rings, ps), 4), round(ps.tilt_deg, 3), round(I.crank_margin(j, ps), 4))
```

### Block B: finding 2
Copy `px2_twin`, `data`, `pyproject.toml` and `tests/test_golden.py` to a scratch tree. Apply each replacement alone to `px2_twin/sims/stow_kinematics/sim.py`, then run `python -m pytest -q -p no:cacheprovider px2_twin/sims/stow_kinematics tests/test_golden.py::test_end_to_end_golden_presets` (runner: `C:\PX2work\run\AUD-W.scratch\my_mutations.py`):
- A1 `status="PASS" if min_clr > 0.0 else "FAIL",` → `status="PASS",`
- A2 `clr = -float(placed.intersection(str_circle).area ** 0.5)` → `clr = float(placed.intersection(str_circle).area ** 0.5)`
- A3 `status="PASS" if stow_zone_clear and stowed_top <= sw.zmax_mm else "FAIL",` → `status="PASS",`
- A4 `status="PASS" if reach_margin >= lim.crank_min_reach_margin_mm else "FAIL",` → `status="PASS",`
- A7 `status="PASS" if slot_bottom_min_under_lever >= sw.lever_top_z_B else "FAIL",` → `status="PASS",`

## Checked and fine
- **C, reproduce.** `docs/stow/stow_check.py` regenerated into scratch (output path patched): JSON identical to the committed `stow_check.json` (14 s).
- **Own independent route** (no import of `independent.py`, `asbuilt_plate.py` or `sim.py`; plate placed by the CAD component transform; pose from rear-pin x): stowed top 22.8005; check 2 (\|tilt\| > 2°) 3.5650 vs builder 3.5641 (sim arc) and 3.5947 vs 3.5938 (CAD arc); crank 1.0752 / 1.1252 and 1.0377 / 1.0877; stowed tilt −55.1091; whole-outline clearance at the catch −0.005 (sim arc) / +0.032 (CAD arc). The lip clearance at the catch, from the snapshot `hook_arcs_in_C` true arcs, is ≈ 0.84 (lower r 0.5 tip) and ≈ 1.24 (upper r 0.82 lip), consistent with the builder's 0.864 non-seat minimum (tessellated vertex). Near the catch the string enters the rear-opening notch by a near-horizontal slide (tilt −2° → 0 over the last 4.5 mm), so a brace error of a few mm forward or back moves the lower-lip clearance by < 0.08 mm.
- **D, convergence.** `stow_steps` 90/180/360/720/1440/2880: top 22.7971 constant; check 2 3.785 → 3.624 → 3.624 → 3.584 → 3.584 → 3.574; floor 3.971 → 3.932 → 3.923; crank constant. No check moves by its margin; the only moves are sample-minimum, toward the exact value. Upstream `draw_force` steps halved twice (draw_step, RK4 steps, cam polyline): brace −38.047285 → −38.047269 → −38.047268; stow outputs move < 2e-5 mm. Both presets give the same brace (they differ only by the lever in this zone, as stated).
- **B, rule as written.** Check 2 is coded exactly as the handoff text (\|tilt\| > 2°). The builder found and reported that its minimum is the window edge, and gave the non-seat minimum over the whole motion. Crank margin: stow is the worst pose of the lever travel (\|Q − P\| is largest there). Rule 1 on the plate is the whole carriage (no other carriage part is higher at stow).
- **G, reality.** The PlateSliderV3 and _M outlines are identical, so one outline for both y sides holds. The brace string is straight along y at the hook planes. The drawn Load string is ≥ 83.5 mm away during the tilt. The cables never come within \|y\| < 27. The closer-rod path sits 2.098 mm (half-slot 2.1) from the CAD MidPlate closer-branch walls everywhere, inside the pocket. The front-arc outer wall R 19.166 matches.
- **F, gaming.** No test, threshold, check or preset changed (`git diff` base..HEAD touches only new files). Test bounds that carry known offsets (0.05 mm on the stowed pose, 0.06 on check 2) are documented with their origin.
- **Bit-identity.** No code or preset that `stow_kinematics` depends on changed between base and HEAD, so outputs are identical on all **seven** presets (the report's table lists six; `asbuilt_2026_12_01_gabriel_limits` is identical by construction).
- **H, provenance.** No "validated"; checks labelled `simulated`; play and the midarm-zone carry labelled `assumed`. Requests CORE-1796127966, VIS-1796127975 and CAD-1796127984 are filed and processed (SUP tick 14:09: CORE-18 line, CORE-32, VIS-03 line, CAD-03 line). Commits are all px2-winder@users.noreply.github.com. New files are LF (`git ls-files --eol`).
- The 18 stow tests pass on an isolated copy of the branch (30 s).

## Not checked, and why
- Full suite (425 tests, ~30 min under load) not rerun: the diff changes no existing file. The stow package tests and `test_golden` were rerun on an isolated copy.
- The builder's 13 mutations were not rerun; I ran 7 of my own instead (finding 2).
- No force model: which wall each pin bears on at the stop (finding 1 uses the builder's own ±0.05 play set and states the force directions qualitatively). Machining tolerance of the cap positions is given only as a sensitivity (3.3 mm of top per mm of rear-stop position), not as a band.
- Front-cap stop geometry is approximated (slider axis tangent to the arc). It is used only for the alternative, not for finding 1, whose binding stop is the rear cap.
- SolidWorks not opened (VIS task, no lock): everything is from the committed snapshots and CAD-09 raw exports.
- The closer bushing ("2x1 Oblong Slider Trimmed", flat 1.8) swept against the closer pocket: only the centre-to-wall distance was checked.
- Carriage roll/tilt about x between the plates (y play), and string deflection when the hook meets it at brace tension.
- `comps.json` boxes give SliderBody_MidPlateV2 up to z 23.60 (boxes can be loose). Not resolved: it concerns the body plates, not the stow rule value.

## Out of scope (does not change the verdict)
- `2026-12-01_asbuilt.json` `slots.midplate_slot_loops[1]` and `[3]` (face y 3.5 / 7.5) list the closer-branch upper-wall spline (flagged `unreliable_spline_edges: 1`, listed twice) running through the merged front-slot region, 0.036 mm from the front pin centre at the catch (−15.2097, 17.0). Probably an artefact of reading the merged pocket; if it were a real edge the front pin could not reach the catch. For CAD to confirm (`C:\PX2work\run\AUD-W.scratch\which_edge.py`).
- `_curvature_min_radius` returns None at ≥ 1440 steps (builder listed it; output only, no check).
- The report says 5 commits; there are 6 (3f61435 included).
