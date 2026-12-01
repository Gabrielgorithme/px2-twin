# Audit TRIG-16 #1 — REWORK
Branch `task/TRIG-16`, commit 36336b2 (base ff4cc35), 2026-12-01, auditor AUD-M on MSI.

Five findings, all in the new files, all small. The reader's core is sound: areas, arcs, bands, pivots,
figures and the bit-identity claim all reproduce. What fails is what the doc tells TRIG-14 about the
contacts and the sections: one reported gap is false, the mid-plane slice it recommends is an invalid
polygon, one returned layer outline crosses itself, and the sear section is called exact while a hole
is left full of material.

All commands run from the repository root with the task's interpreter (`python` below).
Every number of mine is derived from the CAD geometry of the snapshot (nothing simulated, nothing measured).

## What it has to do (A.1, my words)
No physics. Turn `latch_polygons.parts` of `data/cad_snapshots/2026-12-01_asbuilt.json` into geometry
the latch simulation can take for the as-built case (TRIG-14): for nut, sear and both trigger halves,
each y layer with its true outline in frame B and the y band it is valid in, the CAD pivot, and the
same outline about the pivot. The parts are 2.5D stacks, so the reader must give a different section
at different y (trigger lobe vs blade, nut string slot, spot-face notch for |y| < 2.1, sear blind hole
for |y| < 0.8, counterbores of the right half). It must not smooth over what the snapshot gives only
as points, must show its area against the CAD exact area, must say how wide each contact pair really
overlaps in y, must list what the snapshot does not hold, and must compare the simulator's present
polygons with the CAD outlines as drawings only. It must change nothing that ships.

## Assumptions: mine vs the builder's
Mine were taken from the snapshot with my own reader (`AUD-M.scratch/indep.py`, does not import the
builder's module) before reading the builder's code, doc or report.

| Item | Mine (from the snapshot) | Builder | Same? |
|---|---|---|---|
| Frame, units | B, x-z in mm, y lateral; pivot frame = translation only (sim `_place_b` at 0 deg) | same | yes |
| Pivots | nut B(-185.9867, 16.0), sear B(-195.0898, 14.3135), trigger B(-215.8867, 6.0); a d3.0 bore on each | same | yes |
| Segments | unordered and unoriented in the file; arcs need `pm` or `ccw`/`span_deg` to fix direction | chained, direction from `pm`, cross-checked | yes |
| Face areas, 14 faces | mine against CAD: within 0.0015 mm2 on exact loops, 0.0144 on spline loops | 0.0004 / 0.0133 | yes |
| Nut bands | solid -3.4..3.4, slot removed for \|y\| < 1.5 above z 24.05; slot wall face lies 1.879 mm2 outside the +-3.4 flat | same, 1.878 | yes |
| Trigger bands | blade outline for \|y\| < 3.75, lobe for 3.75..5.25; lobe outline = y 0 outline within 0.02 mm above z -14 (no edge break on the lobe perimeter) | same | yes |
| Sear | one band; blind hole d1.6 x 2.5, flat floor, a void for \|y\| < 0.8 | carried as a feature, **not cut from the section** | **no: finding 4** |
| Nut-sear in the saved pose | outlines **interfere**: sear vertex B(-190.2231, 16.9307) is 0.0140 mm inside the nut shelf line, overlap 0.00098 mm2 over x -190.35..-190.21 | gap 0.0949 at B(-191.3723, 16.9297), copied from `nut_sear_contact` | **no: finding 1** |
| Sear-trigger in the saved pose | trigger corner arc R 0.25 inside the sear's concave R 1.25: exact gap 1.25 - 0.25 - 0.95774 = 0.0423 | 0.0418 | **no: finding 5** |
| Blade flat y -3.75 (right half) | its spline polylines end on the r 1.25 circle of the left half's hole, 1.65 mm inside the r 2.9 counterbore | closed with two lines; loop returned crosses itself | **no: finding 3** |

## Findings
| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| 1 | **Doc §4 reports a nut-sear gap that the reader's own outlines contradict.** The table gives 0.0949 mm at `nut_sear_contact.nut_point_B` and the text below says "the gaps above are those of the pose saved in the CAD". With the outlines this reader returns, nut and sear overlap in that pose: the sear's lower nose vertex B(-190.2231, 16.9307) (end of its 0.2 chamfer) is 0.0140 mm inside the nut shelf line (-191.3723, 16.9297)-(-189.8725, 16.9493), 1.15 mm from the point the doc names. The sear-trigger row was computed from the outlines; the nut-sear row was copied from a snapshot key and not checked. The snapshot value is known wrong (request CAD-1796096124, VIS-07 found the same 0.0140). The y result is not affected: 6.80 mm at the real touching place too. Wanted: compute the nut-sear closest approach from the outlines as for sear-trigger, give both numbers and say the snapshot key is superseded, name the surfaces (sear chamfer vertex on the nut shelf line), keep "free pose, not latched". Add a test that the gap column equals the distance of the returned outlines. | distance 0.0, overlap 0.00098 mm2, depth 0.0140 mm, against 0.0949 in the doc | `python -c "from shapely.geometry import Polygon,Point; from px2_twin.sims.latch_contact import asbuilt_geometry as g; P=g.load_asbuilt(); n=Polygon(P['NutV2-1'].section(3.0).outer.points(1e-5)); s=Polygon(P['Sear-1'].section(0).outer.points(1e-5)); print(n.distance(s), n.intersection(s).area, n.exterior.distance(Point(-190.2231,16.9307)))"` prints `0.0 0.00098 0.0140` |
| 2 | **`section(y)` of both trigger halves is an invalid polygon for \|y\| < 0.0093, y = 0 included**, which is the first trigger slice doc §6 and the report tell TRIG-14 to take. Cause: `_spot_face.notch_loop_at_y` scales the notch by `h / full_half`; `full_half` comes from corners rounded to 1e-4 (2.09998) while r is 2.1, so near y 0 the scale is above 1 and the notch mouth overshoots the tab corner by 2e-5 mm and comes back (a zero-width spike; at y = 0 also zero-length segments). `Section.polygon()` hands that to shapely unrepaired. In my probes distance/intersection/difference/union still returned values, but GEOS gives no guarantee on invalid input and a contact search is exactly the kind of overlay that raises `TopologyException`. No test checks validity. Wanted: clamp the scale to 1 and drop zero-length segments; a test that every returned loop and every `section(y).polygon()` at the band limits and mid-bands `is_valid`. | invalid at y 0, 0.005, 0.009; valid from 0.0095; spike 2e-5 mm at B(-226.2015, 7.5352) | `python -c "from shapely.geometry import Polygon; from px2_twin.sims.latch_contact import asbuilt_geometry as g; P=g.load_asbuilt(); print([(n,y,P[n].section(s*y).polygon().is_valid) for n,s in (('TriggerLeft-1',1),('TriggerRight-1',-1)) for y in (0.0,0.009,0.0095)])"` |
| 3 | **The outline returned for the layer TriggerRight-1 y -3.75 crosses itself, and the reader does not say so.** The two spline polylines of that face end at B(-218.8725, -32.8709) and B(-217.444, -34.6051), both at r 1.2500 from the screw axis B(-218.5814, -34.0865): that is the left half's tap-drill circle, 1.65 mm inside the r 2.9 counterbore arc of this face. `_chain` joins them to the arc ends with two straight lines (1.6985 and 1.7052 mm) that run through the counterbore void; the loop self-intersects at B(-219.81, -31.51). `Loop.exact` is False and the gap is reported, but "closed by a line" is not what happened: the outline is wrong over about 1.7 mm on each side of the counterbore. The area still agrees to 0.006 mm2 only because the sliver is thin, and the test tolerance for this face is 3.018 mm2 (2.8 % of the face, 500 times the difference seen), so that test cannot fail for this layer. Doc §2 is also wrong about the left half: its 0.7283 mm joint is at the blade's back edge, B(-231.2984, -23.9875) to (-231.0886, -23.2901), 16 mm from the screw hole, and it is the polyline overshooting the end of the R 45.5 arc, not stopping short of it. Acceptance 1 asks for every y layer with its outline; this one is not a usable outline. Far from the latch zone (z -32), so it changes no contact, but it is returned without a warning. Wanted: trim or extend the points-only edge to the arc it must meet (both circles are exact in the file) or flag the loop as not simple (`Loop.simple` False, stated in the doc table), correct the sentence in §2, and file the polyline ends with CAD. | 2 closing lines 1.6985 / 1.7052 mm; polyline ends at r 1.2500 against arc r 2.9; `is_valid` False; tolerance 3.018 mm2 | `python -c "from shapely.geometry import Polygon; from px2_twin.sims.latch_contact import asbuilt_geometry as g; f=g.load_asbuilt()['TriggerRight-1'].face(-3.75); print(Polygon(f.outer.points()).is_valid, [round(x,4) for x in f.outer.gaps if x>1e-3], [(s.p0.tolist(), s.p1.tolist()) for s in f.outer.segs if s.kind=='line'])"` |
| 4 | **The sear section is not exact for \|y\| < 0.8: the blind hole is recorded but its material is not removed.** `Part.section` is documented as "Exact section at y", doc §1 says "exact section at any y" and §6 tells TRIG-14 that `s.polygon()` is "the solid section with the nut slot and the holes cut". `section(0).polygon()` of the sear has the same area as `section(3)` (122.6612 mm2) and contains the midpoint of the hole axis B(-205.6527, 11.6402), which is air in the CAD. The hole is a flat-bottomed cylinder with its axis in the mid-plane, so its section at y is a rectangle 2·sqrt(0.8² - y²) wide and 2.5 deep along `axis_into_material_B_xz`: 4.0 mm2 at y 0. That is the same law the reader already applies to the spot face, so it is computable from the snapshot. The test `test_sear_blind_hole_is_a_feature_of_the_mid_plane_layer` asserts the floor centre is "inside the material", which holds only because the hole is not cut. The acceptance line ("carried as a feature of the sear's mid-plane layer") is met to the letter; the claim of exactness is not, and the sear band carries no note (the trigger blade and nut head limits do). The snapshot also gives 1.167 mm of material between the hole floor and the sear outline, in the tail that bears on the trigger 3.4 mm away, and marks it "for TRIG to judge": the doc is silent on it. Wanted: cut the hole in `section(y)` for \|y\| < 0.8 (or state in the docstring, the band note, doc §1 and §6 that it is not cut), and quote the 1.167 mm with its key, as a number, no rule. | sear area y 0 = y 3 = 122.6612 mm2; void 1.6 x 2.5 = 4.0 mm2 at y 0 not removed; floor to outline 1.167 mm (`stack.blind_hole.material_behind_the_floor`) | `python -c "from shapely.geometry import Point; from px2_twin.sims.latch_contact import asbuilt_geometry as g; S=g.load_asbuilt()['Sear-1']; a=S.section(0.0).polygon(); print(a.area, S.section(3.0).polygon().area, a.contains(Point(-205.6527,11.6402)), [b.note for b in S.bands])"` |
| 5 | **The sear-trigger gap in doc §4 moves with the discretisation.** 0.0418 mm at the default chord 1e-3, 0.0422 at 1e-4, 0.0423 at 1e-5 and 1e-6. Exact from the two arcs the reader holds: trigger corner R 0.25 about B(-206.6867, 7.9905) inside the sear's concave R 1.25 about B(-205.8134, 7.5973), 1.25 - 0.25 - 0.95774 = 0.04226. The reader keeps exact arcs and then reports a number from 0.001 mm chords; the error is 1 % of the value, in one direction (chords of a concave arc cut into the gap). The point moves by 0.01 mm. The doc also does not say which surfaces the two points lie on: it is the trigger's R 0.25 corner in the sear's R 1.25 inside radius, which is what TRIG-14 needs to know before it reads a contact there. Wanted: the exact value (or chord 1e-5), and the surfaces named. | 0.0418 reported, 0.0423 exact | `python -c "from shapely.geometry import Polygon; from px2_twin.sims.latch_contact import asbuilt_geometry as g; P=g.load_asbuilt(); print([round(Polygon(P['Sear-1'].section(0).outer.points(c)).distance(Polygon(P['TriggerLeft-1'].section(3.0).outer.points(c))),5) for c in (1e-3,1e-4,1e-5,1e-6)])"` |

For the rework: findings 1, 2 and 4 are what TRIG-14 would trip on. 3 and 5 are corrections of what the
doc states. None needs a change outside the three new files and the doc.

## Checked and fine
- **Scope and gaming (F).** `git diff --name-status ff4cc3578c01 HEAD`: 9 files, all `A`. No existing file,
  test, threshold, check or preset touched. Commits carry only px2-winder@users.noreply.github.com. No
  credential or personal data in the diff. Nothing in `px2_twin` imports the reader.
- **Bit-identity (acceptance 6).** I ran the five presets on a `git archive` of the base and of the head
  in scratch (`python -m px2_twin.cli run --preset <p> --out <f>`). SHA-256 of the result without
  `timings_ms`: equal on both sides for all five, and equal to the builder's values (d32c177df7ce056b,
  264dfe107e6abb1c, 88186bfc6677b9ed, 42b46c08ce3ed894, f03b7e3058a06274).
- **Tests.** Own file 15 passed. Full suite on the head copy: 188 passed, exit 0.
- **Tests fail when the feature is broken.** Nine mutations injected through a pytest plugin
  (`AUD-M.scratch/audm_mut.py`), each caught: one-face reader (6 tests fail), mid-plane-only reader (6),
  arcs replaced by chords (2), large arcs taking the other way round (reader raises), holes dropped
  (reader raises), pivot moved 1 mm (3), notch kept at all y (2), blind hole dropped (1), slot not
  removed (1).
- **Reproduction (C).** `make_asbuilt_geometry.py` rerun on the head copy: `asbuilt_geometry_tables.json`
  and the three PNG files are byte-identical to the committed ones.
- **Areas (acceptance 2).** My independent reader agrees with the CAD exact area on all 14 faces (table
  above). Arc direction from `pm` agrees with `ccw` and `span_deg` on every arc (no mismatch above 2e-3 mm
  at end or mid point). Hole radii: 1.5 pivots, 1.275 / 1.25 left tap drill, 1.55 and 2.9 right.
- **Check cases (acceptance 3).** Expected values are read from other snapshot keys, none typed. Flank
  R 5.4652 about the bore; lobe z min -17.6706 / -17.6705; blade -42.9349; notch law 2·sqrt(2.1² - y²) x 1.0
  is the exact section of a cylinder whose axis lies in the mid-plane; notch scaled about the mouth
  centre B(-224.1244, 7.226), which is right.
- **y overlaps (acceptance 4).** Nut-sear 6.80 mm holds at the snapshot point and at the real touching
  place. Sear-trigger 10.50 mm holds: at B(-206.91, 8.10) the y 0 face and both ±5.25 faces pass through
  the point (distance 0.0000), so no edge break shortens it there. Nut-closer listed as missing. The
  request CAD-1796096197 exists on the board with the six items the report names.
- **Overlay (acceptance 5).** Figures opened: outlines to scale, equal aspect, frame B, pivots marked,
  each simulator set drawn about the pivot its preset gives (`design.latch.nut_pivot_B` is what `sim.py`
  uses, line 1828). My own discretisation gives legacy nut 0.250 / 0.605 mm (doc 0.249 / 0.600, CAD-02
  0.25 / 0.61) and legacy sear 0.064 / 0.204 (doc 0.063 / 0.204). No pass, fail or rule in the doc.
- **Nut head.** The builder's unrequested finding is real: slot wall face 1.879 mm2 outside the ±3.4 flat,
  groove r 2.25 at |y| 1.5 against r 2.75 at the flat. Stated in the band note and requested from CAD.
- **Provenance (H).** "CAD" and "derived", the vocabulary of the merged CAD-02 snapshot; nothing is called
  simulated, measured or validated. The chord-error bound is stated as resting on an assumption.

## Out of scope (does not change the verdict)
- For TRIG-14: in the saved pose the sear touches the nut with the vertex at the end of its chamfer on
  the nut shelf line, and the trigger touches the sear with an R 0.25 corner. Both are corner contacts
  in a free pose. Whether they stay so in the latched pose is the first thing the as-built run should
  show (NORTH_STAR §7, trigger v1).
- For CAD: the points-only edges of the y -3.75 face of TriggerRight-1 end on the left half's r 1.25
  circle (finding 3). Filed as a request to CAD.
- The string bears on the nut groove, which is r 2.25 between the flats and r 2.75 on the outline the
  reader returns: 0.5 mm on the string's lever arm about the nut pivot until CAD delivers item 5 of
  its request. TRIG-14 should state which radius it used.

## Not checked, and why
- The CAD itself. I did not open SolidWorks: the task is a reader of a merged snapshot, and CAD-02's
  content was audited separately. So "the snapshot is right" is taken as given except where the
  outlines contradict its own summary keys (findings 1 and 3).
- The spline polylines against the true fillet run-outs, and the chord-error bound's assumption (edge no
  sharper between samples than at them). The snapshot holds points only.
- The trigger blade section between y 0 and the 3.75 flat, and the nut head under its fillets: not in
  the snapshot; the builder says so and I checked only that it is said.
- Counterbore y spans (-5.25..-2.25 and -3.75..-0.75): checked for consistency with face normals and
  radii, not against feature depths, which the snapshot does not give.
- The depth of the left half's tapped holes: not in the snapshot.
- Distances of the v3 rows of the overlay table: regenerated identically, not recomputed independently
  (only the legacy nut and sear were).
- Convergence in the sense of section D beyond finding 5: there is no solver in this task.
- Sections D (solver steps), E (part sanity) as rules on the parts: the task evaluates no rule and
  designs no part. What I saw of the parts is under "Out of scope".
