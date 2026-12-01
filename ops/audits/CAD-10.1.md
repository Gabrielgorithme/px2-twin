# Audit CAD-10 #1 — REWORK
Branch `task/CAD-10`, commit 7f2af0e (base c759cb6), 2026-12-01, AUD-M on MSI. SolidWorks not opened by this audit (the export pack was enough); the lock was not taken.

The main conclusions hold and I reproduced them: B(−165, −15) is not feasible, B(−115, 45) is in free space but has no carrier, the B(−95, …) anchors are inside their own cam's sweep, the z band is right, and the 30 mm parts list is right. The rework is for five things STR-03 would otherwise build on: recommended points with no margin, an "outside the limb sweep" that is not, an ear region that ignores the knob slot, clearances in the doc that are not the CAD's (one of them optimistic), and one anchor checked on another anchor's cam path.

Reproduction scripts are in `C:\PX2work\run\AUD-M.scratch\cad10\` (`lib.py`, `repro_f1_f2.py`, `repro_f3.py`, `repro_f4.py`, `own.py`); the rerun of the builder's chain is in `rerun\`. Below, `PY` is `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`, `TOOLS` is `data/cad_exports/tools/cad10` in the clone, `S` is the scratch folder.

## What it has to do (A.1, my words)
Each cam has a second track that winds a cable whose other end is fixed to the body. Today that end is a grooved knob bolted through a slot in a Tensioner ear, one per side. STR-02 wants to move that fixed end, because with the cams frozen it is the only thing that changes the draw curve. This task has to say, from the CAD and without touching it:
1. where a post of that kind can stand at all (there must be air for the post at cable height through the whole motion, and something to bolt it to);
2. between which heights a cable can run from the cam track to such a post without touching the limbs, the primary string, the bolt or the body;
3. for STR-02's three candidate positions, whether the post and its straight cable are clear, and if not, the nearest position that is;
4. how wide a limb the holders take as drawn, and which parts change for a 30 mm strip.

STR-03 picks an anchor and a limb width from this file, so a wrong "feasible" here becomes a design.

## Assumptions: mine vs the builder's
Mine are read from `data/cad_exports/2026-11-30_v1` (transforms and meshes) with my own slicing and 3D distance code, before opening the builder's report.

| Item | Mine (CAD pack) | Builder | Verdict |
|---|---|---|---|
| Frame, units | B, mm; Load world = B; Preload shifted x +231.724 by the manifest | same | agree |
| Knobs | axis B(−188.187, +27.677) and (−188.187, −27.777), z 18.00–22.00, flange R 7.5, groove floor R 6.0, torus centred z **20.00** | same, groove z 19.99 | 0.01 mm, see finding 4 |
| Why the 0.100 mm | the whole Tensioner sits at y −0.05 (bbox −35.27 … +35.17, slots at +26.95 / −27.05) | kept, not explained | agree; worth one line |
| Cable today (Load) | straight leg (−174.86, 32.81, z 20.03) → (−79.78, 69.48, z 21.17), Ø3.0; same side as its cam, never crosses y 0 | z 20.0 → 21.17 | agree |
| Secondary track z | 21.17 Load, 21.29 Preload (string mesh rings) | 21.18 / 21.30 (cam sections) | agree |
| Primary string z | 23.89–26.89 Load, 24.00–27.00 Preload | same | agree |
| Limb faces z | lower −8.20 … 16.80, upper 30.00 … 55.00; STR's 4.3 / 42.5 are the centres | same | agree |
| Cam body z, tip clamp gap | 19.08–27.48; 18.68–27.88 (Load) | same | agree |
| Body at cable height | plates \|y\| ≤ 12.5 solid to z 23.00; BoltGuide \|y\| ≤ 3.40, z 20.39–25.34, groove floor 23.23 at x −120 | same | agree |
| What stands at the three anchors | nothing: no part crosses the vertical through (−165, ±15), (−115, ±45), (−95, ±60 … ±75) in Load or Preload | "no material, needs a bracket" | agree |
| Ear | z 12.90–18.00; knob axis 6.95 mm from the ear edge, so the R 7.5 flange overhangs 0.55 | same | agree |
| Knob slot | 11.1 × 6.1 mm, about 17° to x, centre (−190.58, ±26.95 / −27.05); screw axis 3.02 mm from the forward end wall (M6 shank touching) | 11.1 × 6.3, 3.05 | agree in substance; **its consequence for the region is finding 3** |
| Loads | not a load task. Cable force 355–429 N (STR-02, simulated, unaudited) matters for a bracket only | same, not checked | agree |
| Moving parts through the stroke | only two CAD poses exist; anything between is the twin | CAD meshes re-posed on `draw_force`, `simulated`; 2.1 mm / 0.63° off the CAD Load pose | agree with the method; **the offset is not carried into the recommendations, finding 1** |
| STR-02 picks | map.md §5 at c76c4d3: (−165, −15) 195.49 / 171.66; (−115, 45) 217.57 / 76.79; (−95, 75) 206.50 / 49.05; (−95, 60) 196.50 / 61.80 | same values in `runsims.py`; cam rotation 117.85° for max fill against STR's 117.9° | agree. No pick exists at (−95, 67.5): finding 5 |

## Findings
| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| 1 | **The "nearest feasible" points handed to STR-03 have no margin.** They are the nearest points of the feasible set, so they lie on its edge: the post flange is 0.5 mm (the assumed clearance, nothing more) from the pick's own cam sweep. The builder's own sim-to-CAD pose offset is 2.1 mm and 0.63° (I get up to 2.82 mm between the sim limb centreline and the CAD Load limb). Doc §5 says "the margins in §1 (2.5 mm and up) are larger than this offset": that is true of how far the anchors are *outside*, not of the points recommended instead. The report tells STR-03 the B(−95, …) anchors "must move about 2.5–4.5 mm rearward"; with the stated pose error they must move at least 4.6–6.6 mm, before any real clearance. Standard F: a nominal on the limit. | B(−99.47, 60.11), B(−98.29, 67.62), B(−97.53, 75.19), B(−98.29, 64.69): distance from the post centre to the nearest occupied point **8.00 mm** each = R 7.5 + 0.5. Sweep sampling is not the cause: every state against every third gives the same 8.00. | `cd S\rerun; set PYTHONPATH=TOOLS; PY ..\repro_f1_f2.py` |
| 2 | **"Outside the limb sweep" is true of the post centre only.** `anchors2.py` takes `post.difference(limb sweep)` and `carriers.py` takes `post.intersection(strip).difference(lsw0)`: both subtract the sweep from the region of post *centres* without the post radius. The alternative given in doc §1 for the (−95, 67.5) and (−95, 75) rows, "Outside the limb sweep: B(−98.3, 64.7)", has its centre on the edge of the sweep, so up to 7.5 mm of flange is over the limbs in XY and the post still has to live between the limbs (bracket in z 16.80–18.00 under the knob). The same holds along the whole limb-side edge of the "Body plates" region (17 642 / 17 675 mm²), which doc §3 describes as "outside the limb sweep". | B(−98.29, 64.69): post centre to own limb sweep **0.00 mm**. B(−99.47, 60.11): 0.01 mm. | same command, last column |
| 3 | **The Tensioner-ear region ignores the knob slot that is already there.** The region is "ear outline shrunk by 6.2 mm" (`earfill = Polygon(ear.exterior)` fills the slot). Almost everywhere in it, a new M6 hole breaks into the existing slot, and nowhere does it keep the builder's own 3.0 mm wall to it. What the CAD accepts as drawn is the slot's travel, which is a 5.1 mm line, and today's screw is already at its forward end (the doc says so in §5 but does not draw the consequence in §1 and §3). STR-03 is told "x −199.9 … −187.4, y 24.6 … 28.4": that is 12.4 × 3.8 mm of positions, of which the part needs a new Tensioner for all but the line. | R 3.2 hole overlaps the slot in **16.92 of 17.03 mm²** (+Y), 16.59 of 16.71 (−Y); wall to the slot under 3.0 mm in 17.03 of 17.03. Screw-axis locus in the slot: (−188.16, 27.70) → (−193.00, 26.20) on +Y, (−188.16, −27.80) → (−193.00, −26.30) on −Y. | `set PYTHONPATH=TOOLS; PY S\repro_f3.py data\cad_snapshots\2026-12-01_anchor_envelope.json` |
| 4 | **Clearances and sizes in the doc and report that are not what the CAD or the json gives.** (a) is optimistic. They come from `passes.py`, which samples z every 0.5 mm and reports the grid level as the material face, and from numbers typed into the doc without a generator. | (a) Doc §2 "in Preload, the primary string passes 1.7 mm above it": the string bottom is 24.00 and the cable top 22.80, so **1.20 mm** (my 3D distance: 1.20). (b) "1.99 mm above the lower limb at x −114 … −104": **2.52 mm** Load, 2.77 Preload. (c) "Clearances today: 1.69 mm to the lower limb at the knob end": there is no limb under the cable at the knob end; the limb is under it only at x −114 … −104, where the gap is 2.52. 1.69 is the groove height less the limb face, a bound, and should be called that. (d) "it passes over nothing static": it runs 0.74 mm over the Tensioner ear on its way into the groove. (e) Ear area "17.0 mm² (+Y) and 16.7 (−Y)", "the two ear regions differ by 0.3 mm² in area": the json key `area_new_hole_mm2` is **16.3 on both sides**; 17.03 and 16.71 are the areas of the json polygons after `simplify(0.25)`. The two ears are the same shape 0.100 mm apart. (f) Doc −Y range "x … −187.5, y −28.5 … −24.8": json −187.43 and −24.73. (g) Groove z 19.99 in `z_band.cableknob`, 20.0 in `z_band.cable`: the torus is centred on z 20.000 (rings at 19.862 / 20.138). (h) Slot "about 11.1 × 6.3": 11.1 × 6.1. "3.05 mm from the end wall": 3.02, which is the screw axis, so the shank is in contact. Neither has a script in `tools/cad10`. | (a)–(d): `PY S\repro_f4.py S\rerun\passes.json`. (e)–(f): `PY -c "import json;c=json.load(open('data/cad_snapshots/2026-12-01_anchor_envelope.json'))['carriers'];[print(k,v['area_new_hole_mm2'],v['x_range'],v['y_range']) for k,v in c.items() if 'ear' in k]"`. (g)–(h): `PY S\repro_f3.py …` and the knob mesh z levels. |
| 5 | **B(−95, 67.5) is not checked on its own cam path.** `anchors2.py` runs it as `('hand_-95_75', (-95.0, 67.5))`: the cam path, string lengths and limb sweep are those of the (−95, 75) pick. Doc §1 says "Own cam from pin x −164.6 to full draw" and the report "their own LeftCam". STR-02 has no solved pick at 67.5, so the row is an interpolation and has to be labelled as one, or solved. | "3.3 mm outside", "pin x −164.6", nearest B(−98.3, 67.6): all on the (−95, 75) path (Lp 206.50, Ls 49.05). | `grep -n "67.5" TOOLS/anchors2.py` |

What I would change, for the lane (none of it needs SolidWorks):
- 1: give each nearest point with a stated margin that covers the 2.1 mm pose offset (shrink the feasible set by it before taking the nearest point), and say in the STR-03 line how far the anchors really move.
- 2: subtract the limb sweep grown by the post radius, or reword to "post centre outside; the flange is not".
- 3: report the slot locus as the as-drawn region, and the 12.4 × 3.8 mm area as "needs a new Tensioner", with the wall rule applied to the slot.
- 4: section at the true faces (or use the mesh z extents) in `passes.py`; put the ear areas, slot size and end-wall distance through a script; one groove z.
- 5: label the 67.5 row, or run a solve at that anchor.

## Checked and fine
- **Reproduction (C).** The 12 scripts rerun in an empty folder in the README's order; `build_snapshot.py` gives a json byte-identical to the committed one (`cmp`), and the figure is byte-identical too.
- **pytest.** `PY -m pytest -q` in the clone: 130 passed, exit 0.
- **Gaming (F).** The diff adds 19 files and changes none: no test, threshold, check or preset touched. No frozen file touched.
- **Read-only.** No `.SLDPRT/.SLDASM/.SLDDRW` under OneDrive PX2 is newer than 2026-11-30 07:05 once the `~$` lock files are left out; `PX2.SLDASM` is still 07:04:33. The `~$` files date from 03:34 on 2026-12-01, after CAD-10 was submitted (03:32), and belong to the session that started CAD-09. Clone clean after my runs.
- **B(−165, −15) not feasible.** Independent: the plates are solid from z 8.1 to 23.00 at \|y\| ≤ 12.5, the cable is at z 18.5–22.7, the primary string starts at 23.89. Nothing can pass. The +Y cable to a −Y post crosses both plate stacks in every state.
- **B(−115, 45) in free space.** No part on its vertical in either pose; CAD Load limb footprint 11.17 mm from the post centre (3.7 mm from the flange); the pick's own limb never comes within 23.2 mm, its cam and clamps within 30.2 mm, the CAD cam and clamp poses within 15.4 mm. 7.41 mm inside the envelope, as reported.
- **The cable against its own cam-side clamp stack.** `anchors.py` defines `own_mov_tip` and never uses it, so the builder's "clean cable" did not test the limb-tip clamps of the same side. I did, in 3D, every fourth state, for all six cases: the clamp stack never comes within 8.9 mm of the cable axis. The claim stands; the dead variable should go.
- **Sweep sampling (D).** Every state against every third: distances to the cam and clamp sweeps identical to 0.01 mm for all five anchors.
- **z band.** Every value in the doc §2 table re-read from the meshes, apart from finding 4. OutPlate material at x −120: 0–3.9, 8.1–14.9, 19.1–23.0. BoltGuide groove floor 23.23 at x −120.
- **Limb width.** Retainers z 24.65–52.40 and −5.60–22.15, so 22.4 mm of bearing; tip clamp slot 25.0 with the spacer at 0.1 mm and the M4x12 at z 55–62; inward, riser at 16.80 / 30.06 and cam at 19.08 / 27.48. Outward, the only parts in z −13.2 … −8.2 and 55 … 60 over the limb footprint are the tip-clamp hardware, which moves with the limb. The parts list for 30 mm follows.
- **Side observations confirmed.** `TopCylLimbRetainer-2` has the transform of `BottomCylLimbRetainer-1` exactly. The OutPlateV2 holes at the nut and sear pivots are Ø3.0 on +Y and Ø2.5 on −Y.
- **Provenance (H).** Geometry "read from the CAD", stroke poses `simulated`, post size and wall rule `assumed`, nothing `measured`, no "validated".

## Not checked, and why
- **SolidWorks itself.** Everything here is the 2026-11-30 export pack. A CAD edit after 07:04 would not be seen; the file dates say there is none.
- **The `draw_force` poses.** I used the builder's `sims.json` as it reruns. I did not audit `draw_force` or STR-02's picks; STR-02 is in rework and its picks may move.
- **Full-draw placement of the carriage and lever** (CAD-02 not merged). The lever plates reach y 16.9, and a post at \|y\| 20.5–24.4 has its flange inside that. Their sweep is not in the pack. The builder says the same.
- **B(−165, +22.5) as the nearest clean point.** I checked that it is free and that its cable stays on its own side. I did not search finer than the builder's 2.5 mm grid; the true nearest on that side is about y +20.5.
- **The second pick at B(−95, 75)** (6 mm limb, Ls 64.05). It has another cam path. Neither the builder nor I ran it.
- **The cam path at a moved-again post.** Moving a post 2.5–6.6 mm changes the solve. Only STR can redo that.
- **The −Y side through the stroke.** Mirrored from +Y; the 0.100 mm is kept in the static regions only.
- **Convergence of the section step** (0.25 mm in z for static parts). Not halved. The post band has no feature thinner than that in the parts I looked at, but I did not prove it.

## Outside the task's scope (does not change the verdict)
- **A bracket for B(−115, 45) is the real question, not the air around it.** 355–429 N at 32.5 mm from the OutPlate face is 11.5–13.9 N·m into a 2.0 mm plate that offers a 3.9 mm rail at cable height. The doc says the strength is not checked; I would not let STR-03 treat this anchor as buildable until a bracket has been drawn and sized. Suggest a line on STR-03 and a small CAD/STR task.
- **Height of a moved post's groove.** The checks keep today's groove at z 20.0 against a track at 21.18. Over today's 116 mm cable that is 0.6°. At the B(−95, …) points the cable is 14.5–19.1 mm long at full draw (tangent to post centre), so the same 1.19 mm is 3.6–4.7°. A new post should put its groove at 21.18; the gap to the lower limb then becomes 2.88 mm and the gap to the primary string stays 1.21.
- **Export pack.** `PreloadSecondaryString_PX2__Default.stl` has its cam end at x +130 … +189 in B, 231.7 mm from the Preload cam (the knob end is right). CAD-10 did not use it (`passes.py` recomputes the tangent), but the pack README does not warn about it and VIS will draw it. For the CAD lane.
- **Today's knob.** The flange overhangs the ear by 0.55 mm and the screw is hard against the forward end of its slot. Both as drawn, both worth a look when the Tensioner is next edited.
