# Audit STR-14 #2 — REWORK

Branch `task/STR-14`, commit `2851367f188c5720113cfa0225433e17e011fd08` (base `7d03203bb36b`). Auditor AUD-W2 on WINDER, 2026-12-01. Re-audit after STR-14.1 (AUD-M2).

Provenance of every number below:
- Forces, energies and hand forces are `simulated`: draw_force 1.3.0 and carriage_statics on this branch, E 35 GPa `assumed`. They are my scratch runs and are not audited.
- Geometry is read from the CAD export (`data/cad_exports/2026-11-30_v1`: `LeftCam__Default.stl`, `transforms.json`) and from CAD-11's read (branch `task/CAD-11`, unaudited).
- Nothing is measured.

Conventions:
- `PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`. Commands run from the repository root.
- My scripts are in `C:\PX2work\run\AUD-W2.scratch\s\` and are reproduced in Appendix A.
- Coordinates are in the cam frame: LeftCam part x-y, origin on the axle. For LeftCam, `transforms.json` gives T = axle B(−69.259, 47.317) and z_B = z_part + 23.279. I checked this frame.

## What it has to do (A.1, my words)

Each cam is a rigid two-layer pulley on an axle at the tip of a pair of fibreglass beam-columns:
- **Primary layer** (groove z_B 25.51): pays string off to the nut.
- **Cable layer** (groove z_B 21.29): takes cable up toward the CableKnob post.

A fatter draw curve means shaping the cable-to-primary lever history, so that more energy sits under the same peak force. It must:
- hold 0.77 % strain at full draw;
- hold 517 N and 120 N of hand force at the ArmSpacer, with the string on the hooks;
- stay taut at brace;
- brace where the frozen carriage can catch it, behind x −38.01.

The deliverable is two or more variants as lines and arcs in frame B, ready for a CAD attempt. Each track must end in a cord anchor that:
- can be machined;
- lets the cord eye be fitted;
- carries the higher cable tension;
- fits inside the *real* part: its bore, its pockets, its holes and its other hubs.

## Assumptions: mine vs the builder's

| Item | Primary source | Builder | Match |
|---|---|---|---|
| Cam frame, z mapping | `transforms.json` LeftCam: R33 = +1, T = axle | same | yes |
| Primary track and dead end | CAD-11: R33, flat, R6 to 132.079°, straight 23.046, R8 hub; dead end to the R7.5 axle hub | same, unchanged | yes |
| **Today's cable anchor** | CAD-11 §1: the cable groove continues past the fixed point (5.534, −14.684) onto the **R7.5 axle hub**. CAD-11 json: **Cut-Revolve2 = "full 360° groove round the R8 hub centred (−8.115, 21.332), cable layer"**. Mesh: a free-standing boss there at the cable layer (R8 flanks, groove bottom R6.5 at z_B 21.29) | "today's R8 anchor hub at (12.835, −11.415) and its full-circle groove (Cut-Revolve2)" | **no.** (12.835, −11.415) is the centre of the twin's R8 *track* arc: it is 7.999 from the fixed point. Inherited from audit STR-14.1 F3, which mislabelled it. See F1 |
| **Through holes** | Mesh: two Ø6.97 holes through the whole part (z_B 19.08–27.48), on the axes of the two full-circle hubs: **H1 (−8.115, 21.332)** and **H2 (16.351, −7.859)** | not mentioned | **no** (F1) |
| Bore | Mesh: R 4.96–5.00 at every z, a Ø10 bore. The 5.983 of audit STR-14.1 is where the cable lobe is cut back on the far side, not the bore | Uses 5.983 and says the mesh gives 4.967 | Builder's mesh read is right. Using 5.983 is conservative by 1.0 mm on every wall. Fine |
| Catch seat −38.01, stow path, plate outline | HANDOFF §3.3, handoff CSV, snapshot `plate_outer_C` | same | yes |
| Hand force | Gabriel: 120 N at the ArmSpacer, string on the hooks (SUP (b), STR-12) | `hand_on_hooks`, y 10.0 / 8.1, whole travel to the rear stop | yes. Reproduces STR-12's 127.07 / 121.46 / 84.80 N (test) |
| Strain 0.77 % | at full draw (Gabriel, SUP (a)) | full draw; rear stop beside it | yes |
| Stack allowance | Gabriel: widen the stack if needed (~4.5 mm in the reading); show 25 and 30 mm | 30 mm = +5.0 mm, "0.5 mm over" | see F2 |
| E | 35 (30–40) `assumed` | same | yes |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| 1 | **The new cable-layer geometry of A, C and D was laid out against a misread of today's part, and each variant runs into a through hole the proposal does not mention.** Acceptance line 3 asks for geometry "ready for a CAD attempt", and audit STR-14.1 asked for anchors "inside the cable layer's real room". STR-14.1's F3 is therefore not fully fixed. (a) Doc §3 and `geometry.*.cable.replaces` place today's Cut-Revolve2 anchor hub at (12.835, −11.415). It is at (−8.115, 21.332), per CAD-11 json and the mesh. The proposal never says what happens to that boss. (b) Two Ø6.97 holes run through both layers, at H1 (−8.115, 21.332) and H2 (16.351, −7.859). The doc says "the primary layer is not touched", so as written the holes stay, and they cut the new cable layer. (c) The anchor is described as "today's anchor feature (Cut-Revolve2) moved". But today's Cut-Revolve2 is a free-standing boss whose groove opens outward: the mesh shows the R6.5 groove-bottom ring at z_B 21.29 as an island separate from the cable lobe. The proposal encloses the hub's groove in a lobe with 2.0 mm of wall outside the cord (`LOBE_WALL_MM`). A full-circle revolve groove cannot be cut inside a closed lobe, and the doc gives no face-cut depth and no way for the cord eye to get into the channel. | **A** (R17): the grooved arc passes **1.14 mm** from H2's centre. The hole cuts the groove from 27.5 to 34.1 mm from the fixed point. The cable leaves at 10.0 → 33.28 mm, so over the end of the draw it leaves where the groove has no floor. **C** (R13): the hub centre is **5.18 mm** from H1. The hole spans 1.69–8.68 mm from the hub centre, through the hub's core (groove bottom R6.5), which carries the cable's 466 N (E 35, 30 mm). **D** (R11, the pick): the lead ends at (−5.2419, 20.4334), **3.01 mm** from H1's centre, inside the R3.49 hole. The hub's cord band (6.5–9.5 about the hub) overlaps the hole by **1.98 mm**. The lobe (R11.5 about the hub, which is 11.01 from H1) contains the hole's centre and overlaps today's R8 boss by 8.5 mm. The hub core keeps 1.0 mm to the hole (7.52 − 6.5). | `PY C:\PX2work\run\AUD-W2.scratch\s\holes.py` (Appendix A.2): prints, for each variant, the distance from cord centreline to hole centre and from hole edge to cord surface. Holes and boss: `PY C:\PX2work\run\AUD-W2.scratch\s\scan.py` (A.1): the loops at c(−8.1, 21.3) and c(16.4, −7.9) of area 38 (R 3.49) appear at every z from 19.1 to 27.3; the ring at c(−8.1, 21.3), r 16.3–29.3 (R 6.5) at z 21.3 is the free boss. CAD-11: `git show origin/task/CAD-11:data/cad_snapshots/2026-12-01_cam_grooves_hooks.json \| grep Cut-Revolve`. Picture: `C:\PX2work\run\AUD-W2.scratch\s\sections.png` (`plot.py`) |
| 2 | **The 30 mm rows are over Gabriel's ~4.5 mm, but they are not labelled outside his allowance, and §1 calls them inside it.** SUP (c): "A row whose limb stack needs more than Gabriel's ~4.5 mm of widening says how much and is labelled outside his allowance." The rows say how much and "0.5 mm over". But `stack_label` gives 30 mm its own wording, "30 mm asked by name", not the "OUTSIDE" label. §1's headline reads "**Inside Gabriel's stack allowance**, … four 30 × 5 limbs store 14.9–16.0 J", which contradicts the doc's own label. The 11 J floor conclusion ("no row inside the allowance reaches it") also rests on 30 mm counting as inside. | `widened`/rows: `stack.widening_per_limb_mm` 5.0 for A/C/D at 30 mm against `STACK_ALLOWANCE_MM` 4.5. | `PY -c "import json;m=json.load(open('docs/strings/cam_proposal_metrics.json'));print([(r['case'],r['stack']) for r in m['rows'] if r.get('width')==30.0 and r.get('case') in ('A','C','D')])"`; `grep -n allowance docs/strings/cam_proposal.md` |

What the rework needs:
1. Place the anchors against the real part:
   - Cut-Revolve2 at (−8.115, 21.332), and today's cable dead end on the R7.5 axle hub.
   - For each variant, say what happens to today's R8 boss and to holes H1 and H2: kept, made blind in the primary layer only, filled, or avoided by moving the arc or hub. If their purpose is unknown, file a request to CAD and say which choice the geometry assumes.
   - Recheck walls and cord support against whatever stays. A (groove over H2) and C (hub core through H1) are broken as drawn. D needs its lead and hub moved clear of H1, or H1 removed from the cable layer.
2. Specify the anchor's construction so that the CAD can build it and the eye can be fitted. Either a free boss with an open groove, as today (then check the boss against the disc, the arc and the free cable), or a face-cut channel with its depth and opening face stated.
3. Either label the 30 mm rows "outside his allowance (+5.0, 0.5 over)" as SUP (c) says, or reword §1 so that it does not call them inside. One sentence, once, in place (Gabriel's standing instruction on loops).

## Earlier findings (STR-14.1)

| # | Status | Evidence |
|---|---|---|
| F1 catch | **Fixed.** | `valid` rejects a brace less than 1.0 mm behind −38.01 (test `test_valid_rejects_a_brace_the_frozen_carriage_cannot_catch`). B is dropped. Regenerated plate sweep: A 7.868, C 6.183, D 7.779 mm clearance, 0 hits; B 0 mm with 6 hits, as in STR-14.1 |
| F2 hand on widened rows | **Fixed.** | Every row has the hook-held hand force. Widened rows are sized to the first cap and report E 30/35/40. A direct (unscaled) solve of D at 38.35 mm, dLp 65.744 gives peak 433.785 N, ΔU 19.7978 J, hand 120.000 N, rear stop 504.146 N, identical to the E·I-scaled row to 1e-10. Re-sized at that width: 433.65 N, 19.790 J, 119.96 N. "Hand binds first at every E" is correct, because both caps scale with E·I |
| F3 terminations | **Partly fixed:** every new track now has a lead and anchor, but on the wrong reference and through existing holes (F1 above) | see F1 |
| F4 test ignores `cam_polylines` | **Fixed.** | With `if cam_polylines is None:` → `if True:` in a scratch copy, `test_cam_polylines_is_used` **fails** (ds 23.37–24.41 against 17.0 ± 0.001) |

## Out-of-scope observations (do not change the verdict)

- **O1. Audit STR-14.1's F3 coordinate was wrong.** I made the same check against CAD-11's json. (12.835, −11.415) is the twin's R8 cable-track arc centre, not the anchor. The builder took it from that audit. The supervisor may want to know that an auditor's misread propagated.
- **O2. The anchor carries more load.** Cable tension at full draw for D:
  - 502 N at 30 mm, 651 N widened, 745 N at E 40 widened, against 356 N today.
  - The new hub's wall to the bore is 2.77 mm on the 5.983 figure, or 3.78 mm on the true R5.0 bore.
  
  The hub boss, the lobe root and the cord eye were not stress-checked, by the builder or by me. That is listed as not done, and it is not in the acceptance. The CAD step should do it before cutting.
- **O3. The Ø10 bore.** At R5.0 the bore is presumably the bearing seat for the 6X25 axle part at the same transform. Every groove wall in doc §3 gains 1.0 mm on the true bore. The doc already says this.
- **O4. A sits at its own brace margin.** Tp is 10.1 N at E 30 against 10 N. The doc states it, and A is not the pick.

## Checked and fine

- **Reproduction (C).** I ran `python -m px2_twin.sims.string_opt.cam_variants report` (4 processes, scratch copy of HEAD). The result is bit-identical to `docs/strings/cam_proposal_metrics.json`: **27,680 values, 0 differences**.
- **Convergence (D).** `_conv_job('D', k)`, k = 1 → 4 (draw step, RK4, polyline step, carriage samples all refined):

  | Quantity | k = 1 | k = 4 |
  |---|---|---|
  | peak | 333.96562 N | 333.96576 N |
  | ΔU | 15.24204 J | 15.24173 J |
  | hand | 92.38647 N | 92.3879 N |
  | brace Tp | 32.03599 N | 32.03598 N |
  | brace x | −42.64436 | −42.64434 |
  | rear stop | 388.13592 N | 388.13611 N |
  | \|W − ΔU\| | 1.75 mJ | 1.68 mJ |

  This matches the report's table. ΔU moves down while hand and peak move up, so the drift is mixed in direction. I checked that `solve` takes the polyline step from the preset, so the refinement reaches the cam.
- **Gaming (F).**
  - `git diff 7d03203 HEAD --stat -- tests px2_twin/core data` is empty.
  - The only change outside the new `string_opt` files is draw_force's `cam_polylines` argument. With None the path is unchanged; `test_default_cam_is_bit_identical` covers it.
  - The fixture edit in this task's own `test_valid_rejects_slack_and_track_end` only adds `brace_x`, which the stricter `valid` needs. Its assertions are unchanged.
  - The new rules (catch, anchor walls) only tighten.
- **Margins.** D is not tuned to a limit:
  - brace Tp 27.5 N at E 30 against 10;
  - catch margin 4.63 mm against 1.0;
  - groove wall 3.5 mm (4.5 on the true bore) against 2.0;
  - rotation 104.1° against 120°.
  
  The family was searched past D, to R9.5, so D is not on the edge of the searched range.
- **Anchor arithmetic for D.**
  - The fixed point (−10.517, 3.2237) is at R11.
  - The lead direction (0.2931, 0.9561) is tangent there, length 18.0.
  - The hub centre is 8.000 from the lead end, and the lead is perpendicular to that radius.
  - The hub is 18.248 from the axle.
  - The hub and the axle are on the same side of the lead, so the cord bends one way only.
  
  The arithmetic is right; its placement against the part is not (F1).
- **SUP 14:55 (a) and (b).** Full-draw sizing, with the rear-stop strain beside each row (0.820–0.848 %). The hook-held hand force is named as STR-12's method computed with main's carriage_statics. The test reproduces STR-12's case to 0.005 N.
- **Provenance (H).** Every figure is `simulated` or `assumed`. Nothing is called validated. The CAD-11 dependency is labelled unaudited.
- **Full suite** on WINDER at 2851367, `PY -m pytest -q -p no:warnings -p no:cacheprovider`:
  - exit code 0;
  - 449 tests, all passed (449 dots, no F, E, s or x);
  - this matches the builder's 449.
  
  Acceptance line 4 holds.

## Not checked, and why

- **SolidWorks.** Not a CAD task, and WINDER has no SolidWorks lock. The purpose of holes H1 and H2 is not known from the export or from CAD-11's face read, which does not include them. That is why F1 asks the builder to state an assumption or file a request rather than fix them.
- **Cam stress:** the anchor hub, the lobe root and the bore wall under 500–750 N of cable. Not in the acceptance; not run by the builder or by me.
- **The cable from the cam to the post,** the Tensioner and the CableKnob at the higher tension. Not run by either of us.
- **The return path** for a brace 2.9–4.7 mm behind the seat (STR-03 (b)), and the plate sweep against today's PlateSliderV3. Only the 2026-11-29 outline was used.
- **Convergence of A and C** and of the widened rows. I spot-checked D only; A and C are in the builder's file, and the generator reproduces bit for bit.
- **The −y cam.** CAD-11 says it is a mirror with identical faces, so H1 and H2 mirror with it. Not inspected separately.

## Appendix A — scripts

A.1 `sec.py` / `scan.py`: section `LeftCam__Default.stl` at z_B (z_part = z_B − 23.278953), polygonize with shapely, and print each loop's area, centroid and radius range from the axle. `scan.py` steps z_B 19.1 → 27.3 by 0.2.

A.2 `holes.py`: loads `geometry.{A,C,D}` from `docs/strings/cam_proposal_metrics.json` and measures the grooved arc, the lead and the hub cord ring (R8 about the hub) against H1 (−8.1149, 21.3320) and H2 (16.351, −7.859), with hole radius 3.49. Output:

```
A  H2: arc centreline 1.14 from the hole centre -> hole edge to cord surface -3.85 (overlap)
C  H1: hub ring 2.82 -> -2.17 (overlap); the hole centre is 5.18 from the hub centre
D  H1: lead 3.01, hub ring 3.01 -> -1.98 (overlap); the hole centre is inside the lobe (11.01 < 11.5)
```
