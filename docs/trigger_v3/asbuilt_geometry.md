# As-built latch geometry from the CAD-02 snapshot (TRIG-16)

Geometry only. No contact is solved, no rule is evaluated, no pass or fail is written here.
Source: `data/cad_snapshots/2026-12-01_asbuilt.json` (CAD-02, merged), key `latch_polygons.parts`.
Reader: `px2_twin/sims/latch_contact/asbuilt_geometry.py`. Tests: `test_asbuilt_geometry.py` (15).
Figures and `asbuilt_geometry_tables.json` regenerate with `python docs/trigger_v3/make_asbuilt_geometry.py`.

Provenance: every coordinate is **CAD** (the snapshot's label: read from the model, nothing measured).
Areas, chord-error bounds, y overlaps, gaps and outline distances computed here are **derived** from that
geometry. Nothing here is simulated, measured or validated.

## 1. What the reader returns

`load_asbuilt()` returns `{"NutV2-1", "Sear-1", "TriggerLeft-1", "TriggerRight-1"}`, each a `Part` with

| Item | What | Snapshot key |
|---|---|---|
| `pivot_B` | pivot in B (x, z) | `latch_polygons.parts.<part>.pivot_B` (nut B(-185.9867, 16.0) = `nut_pivot.value_B`) |
| `faces` | every planar y face: y, outward normal, outer loop, hole loops, CAD exact area | `.layers[i]` (`.y`, `.outward_normal_y`, `.loops`, `.face_area_mm2_net_of_holes_all_faces_at_this_y`) |
| `bands` | solid y bands, each with the outline valid in it, holes, removed regions, features | `.stack.bands[k]` (limits); outline = the bounding face named per band below |
| `features` | sear blind hole, trigger spot face, right-half counterbores | `.stack.blind_hole`, `.stack.spot_face`, annular faces `.layers[2..3]` of TriggerRight + `.counterbores` |
| `section(y)` | exact section at any y (notch length law, counterbores) | as above |
| `to_pivot(pts)`, `loop_in_pivot_frame(loop)` | same outlines in the part's pivot frame | B axes, origin at `pivot_B`, angle 0 = the saved Load pose. This is the simulator's `*_poly_rel_B` convention |

Loops are chained and oriented ccw from the snapshot's unordered edges. Lines and arcs are kept exact
(centre, radius, signed sweep; direction fixed by the arc's `pm` and cross-checked against `ccw` and
`span_deg`). `Loop.points(chord)` discretises arcs only on request (default sagitta 0.001 mm).
Edges the snapshot gives as points only (`polyline`, spline fillet run-outs) are flagged per loop
(`Loop.exact`, `Loop.polyline_edges`), and `Loop.chord_error_bound()` states the largest chord error the
reader can bound: the sagitta of each chord on the sharpest circle through the neighbouring sample triples
(assumption: a fillet run-out bends no more sharply between samples than at them). Joint gaps above
0.001 mm are closed with a straight line and reported (`Loop.gaps`).

### Bands as built

| Part | y band (mm) | width | Outline (key) | Outline area mm2 | Lowest z B | Holes / removed / features |
|---|---|---|---|---|---|---|
| NutV2-1 | -3.40..-1.50 | 1.90 | face y -3.4 (`layers[0]`) | 118.373 | 10.5348 | bore d3.0 |
| NutV2-1 | -1.50..+1.50 | 3.00 | same, minus the slot wall face y ±1.5 (`layers[1]`, `stack.bands[1]` REMOVED) | 118.373 - slot | 10.5348 | bore; string slot removed |
| NutV2-1 | +1.50..+3.40 | 1.90 | face y +3.4 (`layers[3]`) | 118.373 | 10.5348 | bore d3.0 |
| Sear-1 | -5.25..+5.25 | 10.50 | face y ±5.25 (`layers[0]`) | 129.732 | 6.3085 | bore d3.0; blind hole d1.6 in y -0.8..0.8 |
| TriggerLeft-1 | 0..2.10 | 2.10 | face y 0 (`layers[0]`), with the spot-face notch | 669.983 | -42.9349 | pivot, 2 x tap-drill d2.55; spot face (notch 4.2 long at y 0, 0 at y 2.1) |
| TriggerLeft-1 | 2.10..3.75 | 1.65 | face y 0, notch closed by `spot_face.tab_top_edge_without_the_notch_B_xz` | 674.183 | -42.9349 | pivot, 2 x d2.55 |
| TriggerLeft-1 | 3.75..5.25 | 1.50 | face y 5.25 (`layers[2]`), upper lobe only | 352.582 | -17.6706 | pivot, d2.5 |
| TriggerRight-1 | -5.25..-3.75 | 1.50 | face y -5.25 (`layers[0]`), upper lobe only | 352.570 | -17.6705 | pivot; counterbore d5.8 y -5.25..-2.25 |
| TriggerRight-1 | -3.75..-2.10 | 1.65 | face y 0 (`layers[4]`), notch closed | 674.183 | -42.9349 | pivot, 2 x d3.1; both counterbores d5.8 (lower one y -3.75..-0.75) |
| TriggerRight-1 | -2.10..0 | 2.10 | face y 0 with notch | 669.983 | -42.9349 | pivot, 2 x d3.1; lower counterbore to y -0.75; spot face |

Band outline rule (no outline is typed): for each `stack.bands[k]` the outline is the face at a band limit
whose outward normal points away from the band, the largest if two qualify (blade band: y 0 face, 652.7
mm2, against the 3.75 blade flat, 119.1 mm2). A band whose limit faces point into it is a removed region
(the nut slot). The rule's result is checked against `stack.bands[k].outline_area_mm2` (test
`test_band_outline_areas_match_the_stack_summary`). Counterbore spans: from the annular face along its
outward normal to the nearest face carrying a circle or arc of the same centre and radius (-5.25 face for the
upper one, the -3.75 blade flat for the lower one).

**Two limits of a 2.5D description, both stated in the bands' notes:**
- *Trigger blade.* The y 0 outline is the mid-plane section. The blade's edges carry VarFillet1 (0 to 5 mm),
  Fillet7 R20 and 0.5 chamfers, so toward |y| 3.75 the section narrows to the flat (119.1 / 106.4 mm2
  against 317.4 mm2 of outline). The band uses the mid-plane section (`stack.not_prismatic`).
- *Nut head (found here).* The ±3.4 faces are flats, not the section. The slot wall face at |y| 1.5 reaches
  **1.878 mm2 outside the ±3.4 outline**, at x -183.055..-179.290, z 24.052..28.227: the string groove is
  r 2.25 at |y| 1.5 and r 2.75 at the flat (R0.5 edge fillets, `edge_treatments` Fillet1/Fillet4). The
  section of the head for 1.5 < |y| < 3.4 is therefore larger than the band outline there; the fillet surfaces
  are not in the snapshot. This is in the head above z 24.05, 7 mm above the nut-sear contact at z 16.93.
  Requested from CAD (request CAD-1796096197).

## 2. Areas: returned outline against the CAD exact area

Area of the returned loops (outer minus holes; exact segment area for every arc), against
`face_area_mm2_net_of_holes_all_faces_at_this_y`. Tolerance per face (the test fails above it) =
`area_error_bound`: perimeter x 0.71e-4 for coordinates rounded to 1e-4 mm, plus 2/3 x chord length x
chord-error bound on point-only edges, plus g²/2 per joint gap g closed by a line, plus 0.0005 for the
snapshot's own rounding to 1e-3 mm2.

| Part | y | Key (`latch_polygons.parts.`) | Reader mm2 | CAD mm2 | Diff mm2 | Tolerance mm2 | Loops | Chord error bound mm | Largest joint gap mm |
|---|---|---|---|---|---|---|---|---|---|
| NutV2-1 | -3.40 | `NutV2-1.layers[0]` | 111.3042 | 111.304 | +0.0002 | 0.0049 | exact | 0 | 0 |
| NutV2-1 | -1.50 | `NutV2-1.layers[1]` | 11.1999 | 11.200 | -0.0001 | 0.0015 | exact | 0 | 0 |
| NutV2-1 | +1.50 | `NutV2-1.layers[2]` | 11.1999 | 11.200 | -0.0001 | 0.0015 | exact | 0 | 0 |
| NutV2-1 | +3.40 | `NutV2-1.layers[3]` | 111.3042 | 111.304 | +0.0002 | 0.0049 | exact | 0 | 0 |
| Sear-1 | -5.25 | `Sear-1.layers[0]` | 122.6634 | 122.663 | +0.0004 | 0.0050 | exact | 0 | 0 |
| Sear-1 | +5.25 | `Sear-1.layers[1]` | 122.6634 | 122.663 | +0.0004 | 0.0050 | exact | 0 | 0 |
| TriggerLeft-1 | 0 | `TriggerLeft-1.layers[0]` | 652.7005 | 652.702 | -0.0015 | 0.0134 | exact | 0 | 0 |
| TriggerLeft-1 | +3.75 | `TriggerLeft-1.layers[1]` | 119.1509 | 119.145 | +0.0059 | 0.4080 | points: 4 polyline edges | 0.0084 | 0.7283 |
| TriggerLeft-1 | +5.25 | `TriggerLeft-1.layers[2]` | 340.6047 | 340.618 | -0.0133 | 0.1107 | points: 3 polyline edges | 0.0092 | 0 |
| TriggerRight-1 | -5.25 | `TriggerRight-1.layers[0]` | 319.0808 | 319.084 | -0.0032 | 0.0939 | points: 3 polyline edges | 0.0076 | 0 |
| TriggerRight-1 | -3.75 | `TriggerRight-1.layers[1]` | 106.3627 | 106.369 | -0.0063 | 3.0177 | points: 4 polyline edges | 0.0072 | 1.7052 |
| TriggerRight-1 | -2.25 | `TriggerRight-1.layers[2]` | 18.8731 | 18.873 | +0.0001 | 0.0025 | exact | 0 | 0 |
| TriggerRight-1 | -0.75 | `TriggerRight-1.layers[3]` | 18.8731 | 18.873 | +0.0001 | 0.0025 | exact | 0 | 0 |
| TriggerRight-1 | 0 | `TriggerRight-1.layers[4]` | 647.8193 | 647.821 | -0.0017 | 0.0136 | exact | 0 | 0 |

The blade flats at |y| 3.75 are the weak loops: their spline run-outs next to the screw hole (left: tap drill
r 1.25; right: counterbore r 2.9) stop 0.73 / 1.71 mm short of the arc (`unreliable_spline_edges` 1 and 2 in the
snapshot). The closing line makes the area bound wide (3.0 mm2), yet the actual difference is 0.006 mm2. These
flats are not the band outline (see §1); nothing in the latch zone depends on them.

## 3. Check cases (tests, expected values read from other snapshot keys)

| Case | Reader result | Expected from | Test |
|---|---|---|---|
| NutV2 lower flank R 5.4652 about the bore | one arc r 5.4652, centre 0.000 mm from `pivot_B`, sweep 122.009°; also present in the slot band | `nut_pivot.discrepancy_1mm.shape_comparison.cad_lower_flank` | `test_nut_lower_flank_is_the_cad_arc_about_the_bore` |
| Trigger upper lobe at \|y\| 5.25, lowest z -17.67 | section at \|y\| 5.24: z min -17.6706 (left), -17.6705 (right) | `stack.bands[1].lowest_z_B` | `test_trigger_upper_lobe_and_blade_by_y` |
| Blade on the y 0 face down to z -42.94 | section at \|y\| 0.01 and 3.74: z min -42.9349 | `stack.bands[0].lowest_z_B`, `trigger_finger.lowest_point_B` | same |
| Spot-face notch for \|y\| < 2.1 only | notch point (mid of mouth and floor centres) outside the section at \|y\| 0, 1.05, 2.0; inside at 2.12 and 3.0; notch area = 2√(2.1²-y²) x 1.0 at each y to 0.001 mm2 | `stack.spot_face` (`cylinder.r`, `D1@Cut-Extrude3`, centres) | `test_spot_face_notch_only_below_its_y_limit` |
| Sear blind hole d1.6, mouth B(-206.527, 12.534), floor B(-204.779, 10.746) on the mid-plane layer | feature of `section(0)`, y -0.8..0.8; absent at \|y\| 4.99; mouth on the outline (< 0.01 mm), floor inside the material | `stack.blind_hole` | `test_sear_blind_hole_is_a_feature_of_the_mid_plane_layer` |

A reader that draws each part from one face fails five of the tests (checked by monkeypatching `Part.section`
to return the outer-face band at every y: 5 failed, see the report).

## 4. Pairs: y bands and real overlap (geometry, saved Load pose)

| Pair | Where | Gap in saved pose mm | Part A material at that point, y | Part B material at that point, y | Overlap, y | Common width mm |
|---|---|---|---|---|---|---|
| nut-sear | `nut_sear_contact.nut_point_B` B(-191.3723, 16.9297) / `sear_point_B` | 0.0949 (`min_gap_mm_in_saved_pose`) | nut -3.40..+3.40 (the slot does not reach z 16.93) | sear -5.25..+5.25 | -3.40..+3.40 | **6.80** (CAD-02: 6.8) |
| sear-trigger | closest approach of the sear and trigger outlines, derived here (the snapshot gives no sear-trigger contact): sear B(-206.9483, 8.1199), trigger B(-206.9107, 8.1015) | 0.0418 | sear -5.25..+5.25 | trigger -5.25..+5.25 (both halves; the point is in the upper lobe, present in every band) | -5.25..+5.25 | **10.50** |
| nut-closer | the closer bushing is **missing** from `latch_polygons` | n/a | nut -3.40..+3.40 | not in the snapshot | not computable | **missing** |

Missing parts, not drawn from the handoff, requested from CAD (CAD-1796096197): the closer bushing (only the
rod axis `full_draw_pose.pins_B.closer_rod` B(-175.4719, 17.0) and the text `full_draw_pose.closer_bushing_warning`
exist), the nut stop (`nut_stop_angles.status` "not read": none in the CAD, empty d3.0 hole B(-184.7863, 19.8156)),
the pivot pins with their y extents, the sear and trigger springs (the blind hole and spot face are seats by shape
only), the nut head section under its fillets.

The gaps above are those of the pose saved in the CAD. Nut, sear and trigger are rotationally free there (CAD-01):
this is not a latched pose.

## 5. Simulator outlines against the CAD outlines (drawings only)

![nut](asbuilt_overlay_nut.png)
![sear](asbuilt_overlay_sear.png)
![trigger](asbuilt_overlay_trigger.png)

The simulator has two polygon sets: **legacy** (from the 2026-11-29 baseline snapshot via `cad.latch.*_poly_rel`,
used by `frozen_2026_11_29`, `cad_baseline`, `asbuilt_2026_11_30`, `frozen_cad_nut_z16`) and **v3**
(`trigger_v3_candidate`, profile spec `trigger_v3_candidate.json` from `trigger_v3.py`). Each is drawn at angle 0
about the pivot the preset gives (sim.py `_resolve_latch_geometry`, `design.latch.nut_pivot_B`). Distances in mm:
"vertices" = from the simulator's own vertices to the CAD outline (the CAD-02 audit's method); "sim→CAD" and
"CAD→sim" = from each outline densified to 0.05 mm to the other. Second block: the same simulator outline moved to
the CAD pivot.

| Part | Sim set (presets) | Sim pivot B | CAD outline | vertices mean / max | sim→CAD mean / max | CAD→sim mean / max | At CAD pivot: sim→CAD mean / max |
|---|---|---|---|---|---|---|---|
| nut | legacy (frozen_2026_11_29, cad_baseline, asbuilt_2026_11_30) | (-185.990, 17.000) | NutV2 ±3.4 flat | **0.249 / 0.600** | 0.213 / 0.600 | 0.209 / 0.599 | 0.480 / 1.539 |
| nut | legacy (frozen_cad_nut_z16) | (-185.990, 16.000) | NutV2 ±3.4 flat | 0.501 / 1.538 | 0.479 / 1.538 | 0.471 / 1.379 | 0.480 / 1.539 |
| nut | v3 (trigger_v3_candidate) | (-185.990, 16.000) | NutV2 ±3.4 flat | 0.998 / 2.598 | 0.899 / 2.598 | 0.654 / 2.386 | 0.899 / 2.595 |
| sear | legacy | (-195.093, 14.313) | Sear ±5.25 | 0.063 / 0.204 | 0.065 / 0.204 | 0.064 / 0.190 | 0.065 / 0.205 |
| sear | v3 | (-195.436, 9.590) | Sear ±5.25 | 4.506 / 10.522 | 4.143 / 10.522 | 3.600 / 7.742 | 2.144 / 6.345 |
| trigger | legacy | (-215.890, 6.000) | y 0 face (whole part) | 0.714 / 2.088 | 0.911 / 2.123 | 0.932 / 2.448 | 0.909 / 2.120 |
| trigger | legacy | (-215.890, 6.000) | \|y\| 5.25 face (lobe) | 6.232 / 25.569 | 6.796 / 25.569 | 0.880 / 5.905 | 6.796 / 25.569 |
| trigger | v3 | (-215.890, 6.000) | y 0 face (whole part) | 1.378 / 8.487 | 1.739 / 8.487 | 1.188 / 6.171 | 1.738 / 8.490 |
| trigger | v3 | (-215.890, 6.000) | \|y\| 5.25 face (lobe) | 4.228 / 25.568 | 6.919 / 25.568 | 1.300 / 6.173 | 6.919 / 25.568 |

Reading of the drawings (no rule implied):
- The CAD-02 audit number reproduces: legacy nut at z 17, 0.249 / 0.600 mm here against 0.25 / 0.61 (0.252 /
  0.605 in `nut_pivot.discrepancy_1mm.comparison`), the small difference from the CAD outline's discretisation.
  Moving that nut to the CAD bore (z 16, as `frozen_cad_nut_z16` does) makes it worse, 0.50 / 1.54: the legacy nut
  is a different nut, as CAD-02 found (flank R 6.750 vs R 5.4652).
- The CAD sear is the legacy sear (0.065 mean, 0.20 max). The CAD trigger is close to the legacy trigger at the
  rear tab and pivot boss but differs along the finger blade (up to 2.1 mm; the CAD front edge is the concave R 26
  arc) and has the spot-face notch the simulator does not.
- The v3 candidate's sear (pivot B(-195.436, 9.590), 4.7 mm below the CAD sear pivot) and its trigger nose are not
  in the CAD at all: CAD-02 is the pre-v3 mechanism. An as-built latch run is a run of that mechanism, not of v3.

## 6. For TRIG-14

```python
from px2_twin.sims.latch_contact.asbuilt_geometry import load_asbuilt
P = load_asbuilt(); s = P[name].section(y); poly_rel_B = P[name].to_pivot(s.outer.points()); pivot_B = P[name].pivot_B
```

Slice y at the band limits of §1 (nut ±1.5, ±3.4; sear ±5.25; trigger 0, ±2.1, ±3.75, ±5.25; both trigger
halves). `s.polygon()` gives the solid section with the nut slot and the holes cut. What the snapshot lacks for that
run: §4 list (closer bushing, nut stop, pins, springs, nut head fillet section), plus a latched pose (the saved pose is
not one), the slider/carriage outlines in this format, and the sear-trigger contact (only derived here).
