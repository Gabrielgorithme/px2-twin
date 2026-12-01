# Audit TRIG-16 #2 — REWORK
Branch `task/TRIG-16`, commit 43e7d0d (base 7c0d690), 2026-12-01, auditor AUD-W on WINDER.

The five findings of audit #1 are fixed, each with a test that fails without the fix. The reader is right
wherever the latch parts touch: checked this time against a second source, the CAD-01 STL meshes, which neither
the builder nor audit #1 opened. That same check shows two bands where `section(y)` is not the part and the doc
says nothing: the trigger band |y| 3.75..5.25 (the true section is up to 6.3 mm and 101 mm2 larger than the
outline returned) and the nut slot band (material returned where the CAD has air, 1.5 mm and 4.5 mm2 at y 0).
Both come from the snapshot, not from a bug in the reader; the reader and the doc pass them on to TRIG-14 as
valid ("take one y inside each band"). Three findings, all notes, doc lines and one request; no change to the
geometry the reader computes is asked for.

Commands run from the repository root with the task's interpreter (`python`), `PYTHONPATH=.`.
Provenance of my numbers: derived from CAD geometry (snapshot loops; CAD-01 meshes, STL chords about 0.03 mm).
Nothing simulated, nothing measured.

## What it has to do (A.1, my words)
No physics. Give TRIG-14 the as-built nut, sear and two trigger halves as geometry it can run: for any y, the
real x-z section of each part in frame B with the CAD pivot, and the same about the pivot. The parts are not
prisms, so the section changes with y; wherever the returned section is not the real one, the reader has to say
so, with the size of the difference, because the as-built run will take what it is given. It must also say how
wide each contact pair really overlaps in y, list what is not in the snapshot, compare the simulator's present
polygons with the CAD ones as drawings, and change nothing that ships.

## Assumptions: mine vs the builder's
Mine from the raw snapshot (`AUD-W.scratch/TRIG-16/indep.py`, own chaining, does not use the reader) and from
slices of the CAD-01 meshes placed with `transforms.json` (`mesh_x.py`, `mesh_x2.py`), before comparing.

| Item | Mine | Builder | Same? |
|---|---|---|---|
| Frame, units, pivots | B, mm; nut B(-185.9867, 16.0), sear B(-195.0898, 14.3135), trigger B(-215.8867, 6.0) | same | yes |
| Sear, all y | mesh and reader agree to 0.015 mm at y 0, 3, 5, 5.24; hole cut agrees (area 118.66 against mesh 118.62 at y 0) | hole cut as a rectangle 2√(0.8²-y²) x 2.5 | yes |
| Nut below z 19.6 (flank, shelf, bore), all y to 3.39 | mesh and reader agree to 0.013 mm | flat outline | yes |
| Trigger above z -8 for \|y\| < 3.75 (boss, tab, notch, sear corner) | agree to 0.032 mm; notch length follows 2√(2.1²-y²) | y 0 outline, notch by y | yes |
| Nut head, 1.5 < \|y\| < 3.4 | mesh section larger than the flat by 3.16 mm2, 0.51 mm (groove r 2.25) | "larger there", 1.878 mm2 from the slot wall face, 0.5 mm | yes in kind (see Checked) |
| Trigger blade, \|y\| < 3.75, below z -8 | narrows: 0.5 mm at y 1, 2.2 at y 3, 3.5 at y 3.7 | mid-plane section, "narrows", stated | yes |
| **Trigger, 3.75 < \|y\| < 5.25** | not a step: blends from the blade to the lobe. Lowest z -24.39 at y 3.76, -19.63 at 4.5, -17.78 at 5.2 | lobe outline, lowest z -17.67, over the whole band, no note | **no: finding 1** |
| **Nut slot, \|y\| < 1.5** | floor is round across y (Fillet5 R 1.5 = half the 3.0 slot): z 22.54 at y 0, rising to the wall face edge z 24.05 at \|y\| 1.5 | flat outline minus the wall face at every y, no note | **no: finding 2** |
| Neighbours in the zone | TriggerSpringSupport-1 sits 0.20 mm above the trigger boss | not named | **no: finding 3** |
| Nut-sear, saved pose | sear vertex B(-190.2231, 16.9307) 0.01402 mm inside the nut shelf line, 0.00098 mm2 | same | yes |
| Sear-trigger, saved pose | 0.04226 (closed form 0.042264), R 0.25 corner in R 1.25 | same | yes |
| y widths at those places | mesh boundary passes through both points at every y probed: nut to ±3.39, sear to ±5.24, trigger 0.01..5.24 both halves | 6.80 and 10.50 | yes |

## Findings
| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| 1 | **`section(y)` of both trigger halves for 3.75 < \|y\| < 5.25 is the outer face outline, and the part is not that anywhere in the band except at the face.** The CAD has no step at 3.75: outside the small blade flat (119 mm2) the blade runs on above 3.75 and blends into the lobe face through the fillets. The reader returns the lobe outline for the whole 1.5 mm, the band carries no note, doc §1 lists "two limits of a 2.5D description" (blade below 3.75, nut head) and not this one, the band table says "upper lobe only", §6 tells TRIG-14 to take a y in 3.75..5.25, and `test_trigger_upper_lobe_and_blade_by_y` asserts lowest z -17.67 at \|y\| 3.76, where the mesh has -24.39. The snapshot's `stack.bands[1]` says the same thing, so the reader follows its source; but it is the reader's doc that calls the band usable, and the snapshot's own `not_prismatic` text points to the CAD-01 mesh for what it does not hold. Not only the finger: above z -8 the neck behind the pivot is 1.24 mm off at B(-219.70, -3.86). The sear corner B(-206.92, 8.09), the boss and the rear tab are right at every y (0.03 mm), so §4 stands. The true section lies between the two outlines the reader has (lobe outline inside it, y 0 outline outside it, to 0.46 mm2 of mesh noise). Wanted: a note on this band as on the blade band (valid at \|y\| 5.25 only; between the lobe outline and the y 0 outline elsewhere; not in the snapshot); a third limit in doc §1 with numbers, the band table and §6 corrected; the test keeps checking the reader's rule but its comment no longer says the part is the lobe there; a request to CAD for the section in this band (not in CAD-12's list). Either outline may be offered to TRIG-14 as a bracket; inventing an interpolated one is not asked for. | left half, mesh minus reader, mm2 / largest outline distance mm: y 3.76 +101; 3.8 +88.5 / 6.29 at B(-222.70, -23.27); 4.0 +64.5; 4.5 +32.8 / 2.23; 5.0 +10.1; 5.2 +2.0 / 0.14. Lowest z mesh / reader: -24.39 / -17.67 at 3.76, -19.63 / -17.67 at 4.5. Above z -8: 1.24 mm at 3.8, 0.69 at 4.5, 0.24 at 5.0. Right half the same (+88.8 / 6.41 at -3.8) | `python C:\PX2work\run\AUD-W.scratch\TRIG-16\mesh_x2.py` (zone rows, lowest z by y; figure `mesh_vs_reader.png` beside it, lower middle panel); `python C:\PX2work\run\AUD-W.scratch\TRIG-16\neighbours.py` (bracket) |
| 2 | **`section(y)` of the nut for \|y\| < 1.5 has material where the CAD has the slot.** The reader removes the slot wall face loop (y ±1.5) at every y of the band. The slot floor is not flat across y: it is 1.5 mm deeper on the mid-plane than at the walls (z 22.54 at y 0 against the wall face's lower edge z 24.05; nut `edge_treatments` Fillet5 R 1.5, half the 3.0 slot width). The band's note is empty, doc §1 gives the band as "same, minus the slot wall face", §6 says `s.polygon()` "cuts the holes and the nut slot", and the report takes the floor for a straight line ("the intersection of the slot floor line with the r 2.75 groove arc"). The doc's nut head limit covers 1.5 < \|y\| < 3.4 only. Same class as finding 4 of audit #1 (4.0 mm2 of sear left solid). It is in the head, x -183.06..-179.23, z 22.54..24.09, 5.6 mm above the nut-sear place; below z 19.6 the band is right to 0.013 mm. CAD-12 item 5 already asks CAD for the mid-plane section, so no new request; what is missing is the statement. Wanted: a note on the slot band (floor between the walls not in the snapshot; the returned section is right at \|y\| 1.5 and too full toward y 0, by how much), doc §1 limit and §6 sentence corrected. | reader-only material, mm2 (deepest z of it): y 0: 4.46 (22.54); 0.5: 4.13 (22.63); 1.0: 3.12 (22.93); 1.3: 2.04 (23.31); 1.45: 1.09 (23.67). Largest outline distance 1.50 mm at y 0. Section area reader 101.97 at every y, mesh 97.79 at y 0 | `python C:\PX2work\run\AUD-W.scratch\TRIG-16\mesh_x2.py` (block "nut slot band"; figure upper left panel) |
| 3 | **The list of what the snapshot lacks for the as-built run (doc §4, §6, report) is short of three items.** (a) the trigger section for 3.75 < \|y\| < 5.25 (finding 1); (b) the nut slot floor, which is asked from CAD but not named as a limit of the section returned (finding 2); (c) TriggerSpringSupport-1, a part of the Slider subassembly in the middle of the zone: box x -217.70..-211.35, y ±5.50, z 10.18..16.59 in the saved pose, that is 0.20 mm above the top of the trigger boss (z 9.975) and 2.6 mm behind the sear tail (x -208.76). The doc lists "the sear and trigger springs (seats by shape only)" and not the part that holds one of them; an as-built latch run that turns the trigger and the sear has it as a neighbour. Acceptance 4 asks for each part the snapshot does not hold to be listed, acceptance 7 for what the snapshot lacks for the run. Wanted: the three items added, (c) with its box and "not in `latch_polygons`", in the request to CAD or by reference to CAD-12 item 4, which names its seat. | box of TriggerSpringSupport-1 as above; trigger boss top z 9.975; sear x min -208.76 | `python C:\PX2work\run\AUD-W.scratch\TRIG-16\neighbours.py` (first block) |

For the rework: one note per band (two bands), about ten doc lines, one request. The mesh numbers above may be
quoted from this audit, labelled "CAD-01 mesh, STL chords 0.03 mm". `trimesh` is in the Winder venv but not in
`ops/run/requirements.lock.txt`: a committed test must not need it unless it is added the way CLAUDE.md says.

## Earlier findings (audit #1), each rerun with that audit's command
| # | Was | Now |
|---|---|---|
| 1 | nut-sear gap 0.0949 copied from a key | `pair_table` computes it: interference, depth 0.014017 (my raw-loop value 0.014015), 0.00098 mm2; snapshot value kept as superseded. Command prints `0.0 0.00098 0.0140` and the doc agrees |
| 2 | trigger `section(y)` invalid for \|y\| < 0.0093 | prints True six times. My own run: 1503 random and limit y per part, 6012 sections, 0 invalid |
| 3 | TriggerRight y -3.75 loop crossed itself | prints `True [] []`. Independent of the trim rule: the raw polylines cross the r 2.9 circle 0.0010 and 0.0026 mm from the arc ends, and the left half's polyline passes 0.0003 mm from the R 45.5 arc end, so the trims cut at the right places; areas +0.0113 and +0.0057 mm2 against the CAD |
| 4 | sear hole not cut | prints `118.66 122.66 False [note]`. Raw keys: floor - mouth = 2.5000 along the axis, axis square to the tail face (8e-6), rectangle 4.0000 mm2 inside the sear, 1.1667 behind the floor. Mesh at y 0, 0.4, 0.7: area within 0.05 mm2 |
| 5 | sear-trigger gap moved with the chord | 0.04226 at chord 1e-5 and 1e-6; closed form 0.042264 |

## Checked and fine
- **Scope and gaming (F).** `git diff --name-status 7c0d6901a804 HEAD`: 9 files, all `A`. No existing file, test,
  threshold, check or preset touched. 11 commits, all px2-winder@users.noreply.github.com. Between the two issues
  the builder's own tests lost 7 lines: the assertion audit #1 called wrong, and the slot balance, which keeps its
  1e-6 with the slivers counted. No tolerance widened. Area tolerances are derived bounds (largest 0.1386 mm2
  against a largest difference of 0.0133).
- **Bit-identity (acceptance 6).** Five presets on `git archive` copies of base and head,
  `python -m px2_twin.cli run --preset <p> --out <f>`, SHA-256 without `timings_ms`: equal on both sides and equal
  to the builder's and audit #1's values (d32c177df7ce056b, 264dfe107e6abb1c, 88186bfc6677b9ed, 42b46c08ce3ed894,
  f03b7e3058a06274).
- **Tests.** Own file 22 passed. Full suite on the head: exit 0, no F or E (it took over 20 minutes, see below).
- **Tests fail when the feature is broken.** Five mutations through a plugin (`audw_mut.py` in my scratch): no
  trim 2 tests fail; no hole cut 1; slivers kept 2; outer-face band at every y 7; gap taken from the snapshot key 3.
- **Reproduction (C).** `make_asbuilt_geometry.py` rerun on the head copy: tables and three PNG byte-identical.
- **Contact widths (acceptance 4) against the mesh.** At the nut shelf point, the sear vertex, the sear's R 1.25
  and the trigger corner the mesh boundary passes through the point (0.000 to 0.005 mm) at every y probed across
  the full width of each part. No edge break shortens 6.80 or 10.50. The R 0.25 corner arc is in all four trigger
  faces (y 0 and ±5.25, both halves).
- **Counterbore spans** (not checked in audit #1): mesh area steps between y -0.70 and -0.80 and between -2.20 and
  -2.30 match the reader's (-0.75, -2.25) to 0.08 mm2. Left half screw holes: void at every y where the part
  exists, as the reader has them.
- **Nut head for 1.5 < |y| < 3.4.** The stated limit is real and the 0.5 mm is right (mesh 0.51). The area the
  note gives (1.878 mm2, the wall face outside the flat) is not the whole excess: the mesh section is 3.16 mm2
  larger than the flat from |y| 1.6 to 3.0. Worth quoting with finding 2; not a finding of its own.
- **Overlay (acceptance 5).** Three figures opened: to scale, equal aspect, frame B, pivots marked, each set about
  its preset's pivot. My own densification (0.02 mm, CAD chord 1e-4) gives legacy nut 0.250 / 0.605, at z 16
  0.500 / 1.534, v3 nut 0.997 / 2.593, legacy sear 0.064 / 0.204, v3 sear 4.506 / 10.522, legacy trigger
  0.714 / 2.093, v3 trigger 1.378 / 8.487: the doc's values within 0.005. No pass, fail or rule in the doc.
- **Doc numbers.** Sear solid areas by y, 129.732 / 125.732 outline, hole wall 2.62 mm from the sear point
  nearest the trigger, mouth 1.0000 from the end of the tail flat: all reproduce.
- **Provenance (H).** CAD and derived only; the trim rule and the chord bound are stated as assumptions.

## Out of scope (does not change the verdict)
- Sear tail, for TRIG-14 and TRIG-09: the wall between the blind hole and the tail radius is 0.201 mm at the mouth
  (hole edge 0.2 from the end of the flat), and 1.167 mm behind the floor. Both under the 2 mm look-closely line,
  in the part that holds the nut, 2.6 mm from the sear-trigger place.
- Trigger rear tab: the d4.2 spot face takes the whole 4.2 mm tab top at y 0, so its two walls start at the tab's
  own corners (the mouth corners are vertices of the tab outline). What bears there is not established.
- TRIG-14's acceptance text still quotes the nut-sear 0.095 mm of the snapshot key; TRIG-16 and CAD-12 supersede
  it (interference 0.0140 in the saved, free pose).
- NutV2 is 6.8 wide between MidPlateV2 faces at y ±3.5 in the CAD-01 boxes: 0.1 mm a side. For whoever looks at
  nut tilt in y.
- WINDER was slow during this audit: the full suite took over 20 minutes with 46 python processes alive.
  Recorded with the helper.

## Not checked, and why
- The CAD itself: no SolidWorks on WINDER. The second source here is the CAD-01 mesh pack of 2026-11-30; that the
  four parts did not change between that export and the CAD-02 read is inferred from the agreement (0.013 to
  0.032 mm on every y face and at mid-plane), not from the part files.
- Anything under the STL chord (about 0.03 mm): the 0.0140 interference and the 0.0423 gap rest on the snapshot
  loops alone, as before.
- The true shape of the trigger between 3.75 and 5.25 beyond six slices, and of the nut slot floor beyond six:
  enough to show the size of the difference, not a section to model from.
- Whether TriggerSpringSupport-1 is reached by the trigger or the sear when they turn: box distances only, no
  sweep. That is TRIG-14's run.
- The chord-error bound's assumption on the spline polylines, and the blade section between y 0 and 3.75 in
  detail (stated limit; I checked only its size against the mesh).
- The notch-clamp and chord-1e-3 mutations of the builder's list: not rerun (closures and default arguments,
  not patchable from a plugin); the fuzz of 6012 sections and the chord sweep cover the same ground.
- The pivot-frame convention against `sim._place_b`: taken from audit #1, not reread.
- Sections D (solver steps) and E as rules on the parts: no solver and no rule in this task. What I saw of the
  parts is under "Out of scope".
