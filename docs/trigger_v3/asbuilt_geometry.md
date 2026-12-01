# As-built latch geometry from the CAD-02 snapshot (TRIG-16)

Geometry only. No contact is solved, no rule is evaluated, no pass or fail is written here.
Source: `data/cad_snapshots/2026-12-01_asbuilt.json` (CAD-02, merged), key `latch_polygons.parts`.
Reader: `px2_twin/sims/latch_contact/asbuilt_geometry.py`. Tests: `test_asbuilt_geometry.py` (23).
Figures and `asbuilt_geometry_tables.json` regenerate with `python docs/trigger_v3/make_asbuilt_geometry.py`.

Provenance: every coordinate is **CAD** (the snapshot's label: read from the model, nothing measured).
Areas, chord-error bounds, y overlaps, gaps and outline distances computed here are **derived** from that
geometry. Nothing here is simulated, measured or validated.

Revised after audit TRIG-16.1 (2026-12-01): the nut-sear row of §4 is now computed from the outlines (they
interfere by 0.0140 mm in the saved pose; the snapshot's 0.0949 is superseded), the sear blind hole is cut from
`section(y)`, the points-only edges of the blade flats are trimmed to the exact vertices, every returned loop and
section is a valid polygon (tested), and the gaps are given at a chord of 1e-5 mm with their closed form.

Revised after audit TRIG-16.2 (2026-12-01): two bands where `section(y)` is not the part are now said in the
reader (`Band.exact` / `Section.exact` False, band note) and in §1 below: the trigger for 3.75 < |y| < 5.25 (lobe
outline, true only at the face; bracketed from outside by `bracket_outer`) and the nut slot band |y| < 1.5 (slot
floor round across y, not in the snapshot). TriggerSpringSupport-1, a neighbour not in `latch_polygons`, is added to
§4. The geometry the reader computes is unchanged.

## 1. What the reader returns

`load_asbuilt()` returns `{"NutV2-1", "Sear-1", "TriggerLeft-1", "TriggerRight-1"}`, each a `Part` with

| Item | What | Snapshot key |
|---|---|---|
| `pivot_B` | pivot in B (x, z) | `latch_polygons.parts.<part>.pivot_B` (nut B(-185.9867, 16.0) = `nut_pivot.value_B`) |
| `faces` | every planar y face: y, outward normal, outer loop, hole loops, CAD exact area | `.layers[i]` (`.y`, `.outward_normal_y`, `.loops`, `.face_area_mm2_net_of_holes_all_faces_at_this_y`) |
| `bands` | solid y bands, each with the outline valid in it, holes, removed regions, features | `.stack.bands[k]` (limits); outline = the bounding face named per band below |
| `features` | sear blind hole, trigger spot face, right-half counterbores | `.stack.blind_hole`, `.stack.spot_face`, annular faces `.layers[2..3]` of TriggerRight + `.counterbores` |
| `section(y)` | section at any y: band outline with the local cuts at that y (spot-face notch and sear blind hole, both 2√(r²-y²) wide; counterbores). `s.outer` carries the cuts; `s.polygon()` also cuts the holes and the nut slot. `s.exact` is False where the snapshot does not hold the true section, with the reason in `s.note`; `s.bracket_outer` is an outline known to contain it where there is one. Not exact: every trigger band and the nut head and slot bands (four limits, below); the sear is exact | as above |
| `to_pivot(pts)`, `loop_in_pivot_frame(loop)` | same outlines in the part's pivot frame | B axes, origin at `pivot_B`, angle 0 = the saved Load pose. This is the simulator's `*_poly_rel_B` convention |

Loops are chained and oriented ccw from the snapshot's unordered edges. Lines and arcs are kept exact
(centre, radius, signed sweep; direction fixed by the arc's `pm` and cross-checked against `ccw` and
`span_deg`). `Loop.points(chord)` discretises arcs only on request (default sagitta 0.001 mm).
Edges the snapshot gives as points only (`polyline`, spline fillet run-outs) are flagged per loop
(`Loop.exact`, `Loop.polyline_edges`), and `Loop.chord_error_bound()` states the largest chord error the
reader can bound: the sagitta of each chord on the sharpest circle through the neighbouring sample triples
(assumption: a fillet run-out bends no more sharply between samples than at them).

Joints. On the two blade flats (|y| 3.75) three points-only edges do not end on the exact vertex they must meet
(the snapshot's `max_joint_gap_mm`, 0.7283 and 1.7052). In each case the tessellated edge runs *past* the face's
real corner, and that corner (the end of an exact arc of the same loop) lies on the polyline to within the loop's
chord-error bound. The reader cuts the polyline there and ends it on the exact vertex (`Loop.trims`: vertex, gap,
length dropped, distance of the vertex from the polyline; `Loop.snapshot_gaps` keeps the raw gaps). No number is
invented: points beyond the real corner are dropped. A joint that could not be trimmed this way would be closed
by a straight line and reported in `Loop.gaps`; there is none. `Loop.simple` says whether the returned outline is
a valid ring; all 30 loops are (test `test_every_returned_loop_is_simple`).

| Loop | Exact vertex B | Snapshot joint gap mm | Polyline length dropped mm | Vertex to polyline mm | What was dropped |
|---|---|---|---|---|---|
| `TriggerLeft-1.layers[1]` (y +3.75) | (-231.0886, -23.2901), start of the R 45.5 arc | 0.7283 | 0.7283 (1 point) | 0.0003 | the polyline from B(-229.8254, -19.0788) overshot the arc's end, to B(-231.2984, -23.9875). Blade back edge, 16 mm from the screw hole |
| `TriggerRight-1.layers[1]` (y -3.75) | (-219.8353, -31.4716), end of the R 2.9 counterbore arc | 1.6985 | 1.6989 (2 points) | 0.0010 | the polyline ran on inside the counterbore to B(-218.8725, -32.8709), which is on the left half's r 1.25 tap-drill circle |
| same | (-216.2804, -35.8516), other end of that arc | 1.7052 | 1.7053 (2 points) | 0.0025 | same, to B(-217.444, -34.6051) |

Before this (first issue of this doc) the three joints were closed with straight lines; on the right half those
lines ran through the counterbore void and the loop crossed itself at B(-219.81, -31.51). The polyline ends are
filed with CAD (request CAD-1796098357, from the auditor).

### Bands as built

| Part | y band (mm) | width | Outline (key) | Outline area mm2 | Lowest z B | Holes / removed / features |
|---|---|---|---|---|---|---|
| NutV2-1 | -3.40..-1.50 | 1.90 | face y -3.4 (`layers[0]`) | 118.373 | 10.5348 | bore d3.0 |
| NutV2-1 | -1.50..+1.50 | 3.00 | same, minus the slot wall face y ±1.5 (`layers[1]`, `stack.bands[1]` REMOVED). **Right at \|y\| 1.5 only**: the slot floor is round across y (limit 4 below) | 118.373 - slot | 10.5348 | bore; string slot removed |
| NutV2-1 | +1.50..+3.40 | 1.90 | face y +3.4 (`layers[3]`) | 118.373 | 10.5348 | bore d3.0 |
| Sear-1 | -5.25..+5.25 | 10.50 | face y ±5.25 (`layers[0]`); for \|y\| < 0.8 `section(y)` cuts the blind hole into it | 129.732 (125.732 at y 0) | 6.3085 | bore d3.0; blind hole d1.6 x 2.5 in y -0.8..0.8 (`stack.blind_hole`) |
| TriggerLeft-1 | 0..2.10 | 2.10 | face y 0 (`layers[0]`), with the spot-face notch | 669.983 | -42.9349 | pivot, 2 x tap-drill d2.55; spot face (notch 4.2 long at y 0, 0 at y 2.1) |
| TriggerLeft-1 | 2.10..3.75 | 1.65 | face y 0, notch closed by `spot_face.tab_top_edge_without_the_notch_B_xz` | 674.183 | -42.9349 | pivot, 2 x d2.55 |
| TriggerLeft-1 | 3.75..5.25 | 1.50 | face y 5.25 (`layers[2]`), upper lobe. **Right at \|y\| 5.25 only**: inside the band the true section lies between this and `bracket_outer` = the y 0 outline, notch closed (674.184 mm2, lowest z -42.9349) (limit 2 below) | 352.582 | -17.6706 | pivot, d2.5 |
| TriggerRight-1 | -5.25..-3.75 | 1.50 | face y -5.25 (`layers[0]`), upper lobe; same limit and bracket | 352.570 | -17.6705 | pivot; counterbore d5.8 y -5.25..-2.25 |
| TriggerRight-1 | -3.75..-2.10 | 1.65 | face y 0 (`layers[4]`), notch closed | 674.183 | -42.9349 | pivot, 2 x d3.1; both counterbores d5.8 (lower one y -3.75..-0.75) |
| TriggerRight-1 | -2.10..0 | 2.10 | face y 0 with notch | 669.983 | -42.9349 | pivot, 2 x d3.1; lower counterbore to y -0.75; spot face |

Band outline rule (no outline is typed): for each `stack.bands[k]` the outline is the face at a band limit
whose outward normal points away from the band, the largest if two qualify (blade band: y 0 face, 652.7
mm2, against the 3.75 blade flat, 119.1 mm2). A band whose limit faces point into it is a removed region
(the nut slot). The rule's result is checked against `stack.bands[k].outline_area_mm2` (test
`test_band_outline_areas_match_the_stack_summary`). Counterbore spans: from the annular face along its
outward normal to the nearest face carrying a circle or arc of the same centre and radius (-5.25 face for the
upper one, the -3.75 blade flat for the lower one).

Exactly on a limit shared by two bands, `section(y)` returns the band nearer the mid-plane (nut ±1.5: the slot
band; trigger ±3.75: the blade band). Slice inside the bands.

**Sear blind hole (`stack.blind_hole`).** A flat-bottomed d1.6 hole 2.5 deep, axis in the mid-plane, square to the
sloped tail face B(-198.7366, 20.1501)-(-207.2415, 11.8349), mouth centre 1.000 mm from that face's lower end
(so the hole's edge is 0.200 mm from where the R 5 tail radius starts). Its section at y is a rectangle
2√(0.8²-y²) x 2.5, cut into the outline by `section(y)`:

| y mm | 0 | 0.2 | 0.4 | 0.6 | 0.79 | ≥ 0.8 |
|---|---|---|---|---|---|---|
| Solid section mm2 (bore cut) | 118.6612 | 118.7882 | 119.1971 | 120.0154 | 122.0307 | 122.6612 |

Material behind the floor, as numbers and no rule: 1.849 mm along the hole axis and **1.167 mm** least distance
from the floor edge to the sear outline (`stack.blind_hole.material_behind_the_floor`, derived by CAD-02; the
reader's outlines give 1.167, tested). The hole wall is 2.62 mm from the point of the sear nearest the trigger (§4); the void spans 1.6 of
the sear's 10.5 mm of width. Whether it is acceptable is for the as-built run and the part-sanity look of
TRIG-14; nothing is judged here.

**Four limits of a 2.5D description, each stated in the band's note (`exact` False).** Sizes below that are not in
the snapshot are quoted from audit TRIG-16.2, which sliced the CAD-01 STL meshes placed with `transforms.json`
(labelled *CAD-01 mesh, STL chords 0.03 mm*). Everywhere the latch parts touch, the reader agrees with that mesh to
0.03 mm at every y (nut below z 19.6, sear, trigger boss, rear tab, notch and sear corner); the limits are away
from those places.
1. *Trigger blade, |y| < 3.75.* The y 0 outline is the mid-plane section. The blade's edges carry VarFillet1 (0 to
   5 mm), Fillet7 R20 and 0.5 chamfers, so toward |y| 3.75 the section narrows to the flat (119.1 / 106.4 mm2
   against 317.4 mm2 of outline). The band uses the mid-plane section, the largest one (`stack.not_prismatic`).
   CAD-01 mesh: the blade below z -8 is 0.5 mm narrower at y 1, 2.2 at y 3, 3.5 at y 3.7.
2. *Trigger, 3.75 < |y| < 5.25 (found by audit TRIG-16.2).* The snapshot's `stack.bands[1]` gives the lobe face
   outline for the whole band, and so does `section(y)`; but the CAD has no step at 3.75: outside the small blade
   flat the blade runs on above 3.75 and blends into the lobe face through the fillets. The lobe outline is the
   section **at |y| 5.25 only**. The true section lies between the lobe outline (inside it) and the y 0 outline
   with the notch closed (outside it; `bracket_outer`, tested to contain the lobe outline). CAD-01 mesh minus
   reader, left half: |y| 3.76 +101 mm2, lowest z -24.39 against -17.67; 3.8 +88.5 mm2, largest outline distance
   6.29 mm at B(-222.70, -23.27); 4.0 +64.5; 4.5 +32.8 / 2.23 mm, lowest z -19.63; 5.0 +10.1; 5.2 +2.0 / 0.14 mm.
   Right half the same (+88.8 mm2 / 6.41 mm at -3.8). Above z -8 the neck behind the pivot is off by 1.24 mm at
   B(-219.70, -3.86) at |y| 3.8, 0.69 at 4.5, 0.24 at 5.0. The sear corner B(-206.92, 8.09), the boss and the rear
   tab are right at every y (0.03 mm), so §4 stands. No interpolated section is offered; requested from CAD
   (CAD-1796107146, §4).
3. *Nut head, 1.5 < |y| < 3.4 (found here).* The ±3.4 faces are flats, not the section. The slot wall face at
   |y| 1.5 reaches **1.878 mm2 outside the ±3.4 outline**, at x -183.055..-179.290, z 24.052..28.227: the string
   groove is r 2.25 at |y| 1.5 and r 2.75 at the flat (R0.5 edge fillets, `edge_treatments` Fillet1/Fillet4). The
   section of the head there is therefore larger than the band outline; CAD-01 mesh: by 3.16 mm2 and 0.51 mm from
   |y| 1.6 to 3.0 (the 1.878 mm2 of the wall face is not the whole excess). The fillet surfaces are not in the
   snapshot. In the head above z 24.05, 7 mm above the nut-sear contact at z 16.93. Requested from CAD
   (CAD-1796096197 item 5, carried by CAD-12).
4. *Nut slot floor, |y| < 1.5 (found by audit TRIG-16.2).* `section(y)` removes the slot wall face loop (y ±1.5,
   lower edge z 24.0518) at every y of the band, so it is right at |y| 1.5 only. The floor between the walls is
   not a y face and is not in the snapshot; `edge_treatments` D1@Fillet5 = 1.5 mm, half the 3.0 slot width, which
   rounds it fully (assumed from the radius; the mesh shows it). The returned section is **too full toward y 0**:
   CAD-01 mesh, material returned where the CAD has the slot, mm2 (its deepest z): y 0 4.46 (22.54); 0.5 4.13
   (22.63); 1.0 3.12 (22.93); 1.3 2.04 (23.31); 1.45 1.09 (23.67); largest outline distance 1.50 mm at y 0;
   section area reader 101.97 at every y, mesh 97.79 at y 0. In the head, x -183.06..-179.23, z 22.54..24.09,
   5.6 mm above the nut-sear place; below z 19.6 this band is right to 0.013 mm. Asked from CAD in
   CAD-1796096197 item 5 (carried by CAD-12: "the mid-plane section and the slot").

## 2. Areas: returned outline against the CAD exact area

Area of the returned loops (outer minus holes; exact segment area for every arc), against
`face_area_mm2_net_of_holes_all_faces_at_this_y`. Tolerance per face (the test fails above it) =
`area_error_bound`: perimeter x 0.71e-4 for coordinates rounded to 1e-4 mm, plus 2/3 x chord length x
chord-error bound on point-only edges, plus g²/2 per joint gap g closed by a line, plus 0.0005 for the
snapshot's own rounding to 1e-3 mm2.

| Part | y | Key (`latch_polygons.parts.`) | Reader mm2 | CAD mm2 | Diff mm2 | Tolerance mm2 | Loops | Chord error bound mm | Largest joint closed by a line mm |
|---|---|---|---|---|---|---|---|---|---|
| NutV2-1 | -3.40 | `NutV2-1.layers[0]` | 111.3042 | 111.304 | +0.0002 | 0.0049 | exact | 0 | 0 |
| NutV2-1 | -1.50 | `NutV2-1.layers[1]` | 11.1999 | 11.200 | -0.0001 | 0.0015 | exact | 0 | 0 |
| NutV2-1 | +1.50 | `NutV2-1.layers[2]` | 11.1999 | 11.200 | -0.0001 | 0.0015 | exact | 0 | 0 |
| NutV2-1 | +3.40 | `NutV2-1.layers[3]` | 111.3042 | 111.304 | +0.0002 | 0.0049 | exact | 0 | 0 |
| Sear-1 | -5.25 | `Sear-1.layers[0]` | 122.6634 | 122.663 | +0.0004 | 0.0050 | exact | 0 | 0 |
| Sear-1 | +5.25 | `Sear-1.layers[1]` | 122.6634 | 122.663 | +0.0004 | 0.0050 | exact | 0 | 0 |
| TriggerLeft-1 | 0 | `TriggerLeft-1.layers[0]` | 652.7005 | 652.702 | -0.0015 | 0.0134 | exact | 0 | 0 |
| TriggerLeft-1 | +3.75 | `TriggerLeft-1.layers[1]` | 119.1507 | 119.145 | +0.0057 | 0.1386 | points: 4 polyline edges, 1 trimmed | 0.0084 | 0 (snapshot 0.7283, trimmed) |
| TriggerLeft-1 | +5.25 | `TriggerLeft-1.layers[2]` | 340.6047 | 340.618 | -0.0133 | 0.1107 | points: 3 polyline edges | 0.0092 | 0 |
| TriggerRight-1 | -5.25 | `TriggerRight-1.layers[0]` | 319.0808 | 319.084 | -0.0032 | 0.0939 | points: 3 polyline edges | 0.0076 | 0 |
| TriggerRight-1 | -3.75 | `TriggerRight-1.layers[1]` | 106.3803 | 106.369 | +0.0113 | 0.1045 | points: 4 polyline edges, 2 trimmed | 0.0072 | 0 (snapshot 1.7052, trimmed) |
| TriggerRight-1 | -2.25 | `TriggerRight-1.layers[2]` | 18.8731 | 18.873 | +0.0001 | 0.0025 | exact | 0 | 0 |
| TriggerRight-1 | -0.75 | `TriggerRight-1.layers[3]` | 18.8731 | 18.873 | +0.0001 | 0.0025 | exact | 0 | 0 |
| TriggerRight-1 | 0 | `TriggerRight-1.layers[4]` | 647.8193 | 647.821 | -0.0017 | 0.0136 | exact | 0 | 0 |

The blade flats at |y| 3.75 are the weak loops (`unreliable_spline_edges` 1 and 2 in the snapshot): three of
their points-only edges overshoot the real corner and are trimmed (§1, Joints). With no joint closed by a line the
tolerance of the right half's flat is 0.10 mm2 (it was 3.02 mm2, which that layer could not fail); the difference
is +0.011 mm2. All 14 faces: every loop simple. These flats are not band outlines; nothing in the latch zone
depends on them.

## 3. Check cases (tests, expected values read from other snapshot keys)

| Case | Reader result | Expected from | Test |
|---|---|---|---|
| NutV2 lower flank R 5.4652 about the bore | one arc r 5.4652, centre 0.000 mm from `pivot_B`, sweep 122.009°; also present in the slot band | `nut_pivot.discrepancy_1mm.shape_comparison.cad_lower_flank` | `test_nut_lower_flank_is_the_cad_arc_about_the_bore` |
| Trigger upper lobe at \|y\| 5.25, lowest z -17.67 | section at \|y\| 5.24: z min -17.6706 (left), -17.6705 (right) | `stack.bands[1].lowest_z_B` | `test_trigger_upper_lobe_and_blade_by_y` |
| Blade on the y 0 face down to z -42.94 | section at \|y\| 0.01 and 3.74: z min -42.9349 | `stack.bands[0].lowest_z_B`, `trigger_finger.lowest_point_B` | same |
| Spot-face notch for \|y\| < 2.1 only | notch point (mid of mouth and floor centres) outside the section at \|y\| 0, 1.05, 2.0; inside at 2.12 and 3.0; notch area = 2√(2.1²-y²) x 1.0 at each y to 0.001 mm2 | `stack.spot_face` (`cylinder.r`, `D1@Cut-Extrude3`, centres) | `test_spot_face_notch_only_below_its_y_limit` |
| Sear blind hole d1.6, mouth B(-206.527, 12.534), floor B(-204.779, 10.746) on the mid-plane layer | feature of `section(0)`, y -0.8..0.8; absent at \|y\| 4.99; mouth on the outer-face outline (< 0.01 mm); cut from the section for \|y\| < 0.8: the hole's mid-axis point is outside the solid at y 0, ±0.4, 0.79 and inside at 0.81 and 3.0; area removed = 2√(0.8²-y²) x 2.5 to 0.001 mm2 (4.000 at y 0) | `stack.blind_hole` | `test_sear_blind_hole_is_a_feature_of_the_mid_plane_layer`, `test_sear_blind_hole_is_cut_from_the_section_inside_its_y_band` |

A reader that draws each part from one face fails these tests (first issue: 5 failed with `Part.section`
monkeypatched to the outer-face band at every y; the auditor's own one-face mutation: 6 failed, audit TRIG-16.1).

## 4. Pairs: y bands and real overlap (geometry, saved Load pose)

Closest approach of the outlines this reader returns, in the pose saved in the CAD (`pair_table`,
`closest_approach`): located at a chord of 1e-5 mm, then recomputed from the exact lines and arcs the two points
lie on. Nut, sear and trigger are rotationally free in that pose (CAD-01): **it is not a latched pose and nothing
here is a contact solution.** The y columns are the bands in which each part has material at its point.

| Pair | Where the outlines are closest, and on what | Distance in the saved pose mm | Part A material there, y | Part B material there, y | Overlap, y | Common width mm |
|---|---|---|---|---|---|---|
| nut-sear | the sear's lower nose **vertex** B(-190.2231, 16.9307) (end of its 0.2 chamfer, between the lines to B(-191.1343, 17.0235) and B(-190.0215, 17.0950)) against the nut's **shelf line** B(-191.3723, 16.9297)-(-189.8725, 16.9493) | **the outlines interfere**: gap 0, depth **0.0140** (closed form, point to line: 0.014017), common area 0.00098 mm2 over x -190.345..-190.206 | nut -3.40..+3.40 (the slot does not reach z 16.93) | sear -5.25..+5.25 | -3.40..+3.40 | **6.80** (CAD-02: 6.8) |
| sear-trigger | the trigger's **convex corner arc R 0.25** about B(-206.6867, 7.9905), point B(-206.9151, 8.0922), inside the sear's **concave inside radius R 1.25** about B(-205.8134, 7.5973), point B(-206.9537, 8.1094) | gap **0.0423** (0.042261 at chord 1e-5; closed form 1.25 - 0.25 - 0.957736 = 0.042264) | sear -5.25..+5.25 (the blind hole is in the tail's top face, not here) | trigger -5.25..+5.25 (both halves; the corner is in the upper lobe, present in every band) | -5.25..+5.25 | **10.50** |
| nut-closer | the closer bushing is **missing** from `latch_polygons` | n/a | nut -3.40..+3.40 | not in the snapshot | not computable | **missing** |

The snapshot's own nut-sear summary is **superseded** by the row above: `nut_sear_contact.min_gap_mm_in_saved_pose`
0.0949 at `nut_point_B` B(-191.3723, 16.9297) / `sear_point_B` B(-191.3823, 17.0241) is not the closest approach of
the outlines the same snapshot holds; that place is 1.149 mm from the vertex that is 0.0140 mm inside the nut
(already with CAD: request CAD-1796096124; VIS-07 found the same 0.0140). The y result does not change: 6.80 mm at
the snapshot's place and at the real one. Tests: `test_pair_gaps_are_the_distances_of_the_returned_outlines`
(against shapely on the returned outlines, and no other pair of sections closer),
`test_pair_gaps_do_not_move_with_the_discretisation` (closed form; chord 1e-6 gives the same to 5e-6 mm),
`test_doc_and_tables_carry_the_pair_numbers_of_the_reader`.

What the two rows say about the drawings, for TRIG-14 (no rule evaluated): in the saved pose both pairs meet on
a corner, the sear on the nut with a chamfer vertex on a flat, the trigger on the sear with an R 0.25 corner in
an R 1.25 inside radius. The first thing the as-built run has to show is whether that is still so in the latched
pose (North Star §7, trigger v1).

Missing parts, not drawn from the handoff, requested from CAD (CAD-1796096197): the closer bushing (only the
rod axis `full_draw_pose.pins_B.closer_rod` B(-175.4719, 17.0) and the text `full_draw_pose.closer_bushing_warning`
exist), the nut stop (`nut_stop_angles.status` "not read": none in the CAD, empty d3.0 hole B(-184.7863, 19.8156)),
the pivot pins with their y extents, the sear and trigger springs (the blind hole and spot face are seats by shape
only), the nut head section under its fillets and the nut slot floor (§1 limits 3 and 4; item 5 of that request).
Requested in CAD-1796107146 (audit TRIG-16.2): the trigger section for 3.75 < |y| < 5.25 (§1 limit 2), and the
neighbour below.

**TriggerSpringSupport-1, a neighbour in the latch zone, not in `latch_polygons`.** A part of the Slider
subassembly (`A. Slider-1/TriggerSpringSupport-1`) that holds the trigger spring. It is in the CAD-01 trigger-zone
envelope, not in the CAD-02 snapshot: `data/cad_snapshots/2026-11-30_trigger_zone_envelope.json` `neighbours[10]`,
box x -217.702..-211.345, y ±5.5, z 10.180..16.585 (Load pose of 2026-11-30; that the Slider had not moved by the
CAD-02 read is inferred, not read). Its y -5.5 face outline (exact lines and arcs, a d4.0 hole) against the
reader's outlines in the saved pose (`make_asbuilt_geometry.py`, tables key `neighbour_trigger_spring_support`):

| Against | Distance mm |
|---|---|
| trigger y 0 outline (the boss, every band of both halves: the boss top is z 10.000 at every y) | 0.383 |
| sear ±5.25 outline (tail, x min -208.759) | 3.501 |

The support's box bottom is 0.180 mm above the boss top (10.180 against 10.000; audit TRIG-16.2 gives 0.20 from
the mesh boss top 9.975); the outlines are closest elsewhere, 0.383 mm. An as-built run that turns the trigger and
the sear has it as a neighbour; whether either reaches it over its travel is for that run (no sweep here).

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

Take one y inside each band of §1 (nut: |y| < 1.5 and 1.5..3.4; sear: |y| < 0.8 and 0.8..5.25; each trigger half:
|y| < 2.1, 2.1..3.75, 3.75..5.25), not on a limit. Check `s.exact`: only the sear is exact. Where it is False the
section is not the part (§1, four limits): the contact places are right to 0.03 mm at every y, but a result that
depends on the trigger's 3.75..5.25 band is run on both `s.outer` (lobe) and `s.bracket_outer` (y 0 outline) and
the worse governs; a result that depends on the nut head above z 22.5 states that the slot floor is too full by up
to 4.46 mm2 toward y 0. `s.outer` is the outline with the spot-face notch and the sear
blind hole cut at that y; `s.polygon()` also cuts the holes and the nut slot (as its wall face loop: §1 limit 4) and is one valid polygon at every y
(tested at the limits, 1e-6 and 0.005 beside them, and mid-band). In the nut slot band the cut leaves slivers of
about 1e-5 mm2 each along arcs the slot wall face shares with the flat; `polygon()` drops pieces under 0.001 mm2
and keeps their total (0.00018 mm2) in `s.slivers_dropped_mm2`.

To state in that run:
- the string bears on the nut groove, which is r 2.25 between the slot walls and r 2.75 on the ±3.4 outline this
  reader returns: 0.5 mm on the string's lever arm about the nut pivot until CAD delivers the head section. Say
  which radius was used;
- the saved pose is not latched and the outlines interfere by 0.0140 mm there (§4): the run finds its own pose;
- the sear tail has 1.167 mm behind the blind hole floor (§1).

What the snapshot lacks for that run: §4 list (closer bushing, nut stop, pins, springs, nut head fillet section, nut
slot floor, trigger section for 3.75 < |y| < 5.25, TriggerSpringSupport-1 in this format and in the CAD-02 pose),
plus a latched pose, the slider/carriage outlines in this format, and a sear-trigger contact (only the closest
approach derived here).
