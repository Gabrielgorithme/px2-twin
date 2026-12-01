# CAD-10 Cable-anchor envelope and limb width room (read-only)
Branch `task/CAD-10`, 1 work commit before audit #1 and the rework commits after it, 2026-12-01, MSI. Revision 2: answers audit `ops/audits/CAD-10.1.md` (REWORK, five findings). The first report is in `ops/reports/_archive/CAD-10_v1_2026-12-01.md`.

SolidWorks was not opened and the lock was not taken: everything comes from the export pack and from CAD-02's merged snapshot.

## Result

**Outputs.**
- `data/cad_snapshots/2026-12-01_anchor_envelope.json` (revision r2).
- `docs/cad/anchor_envelope.md`, with one top view `docs/cad/anchor_envelope_top.png`.
- Tools: `data/cad_exports/tools/cad10/` (README gives the order; `run_chain.sh` runs it all).

**Provenance.** Geometry is read from the CAD (pack `2026-11-30_v1`; CAD-02 snapshot `2026-12-01_asbuilt.json`). Poses through the stroke are `simulated` (`draw_force` with STR-02's picks at c76c4d3; STR-02 is in rework, not audited). The mechanism at full draw is CAD-02's placement, derived from CAD geometry, not a SolidWorks solve. Post size, 0.5 mm clearance, 3.0 mm pose margin and hole-wall rule are `assumed`. Nothing is `measured`.

| STR-02 anchor | Verdict | Key numbers | Nearest point a post can take |
|---|---|---|---|
| B(−165, −15), max energy | **Not feasible** | 8.42 mm outside. Its cable crosses both body-plate stacks, the BoltGuide, the bolt strip and the other cable at the same z in 288 of 288 states | B(−171.5, ±21.0), each post on its own cam's side, 36.6 mm away: a different anchor, needs a new STR solve. At full draw its flange is 0.64 mm (−Y) from the front-pin dowel |
| B(−115, 45), max fill | **In free space, no carrier** | 7.41 mm inside (4.41 with the pose margin). Clean cable, 2.28 mm above the lower limb. Mechanism at full draw 42.7 mm away | Itself. Needs a bracket from the OutPlateV2 face, 32.5 mm reach. Not buildable until one is drawn and sized |
| B(−95, 60) | **Outside** by 4.47 (7.47 with the margin) | Its own cam sweeps the post from pin x −162.1 to full draw | **B(−102.5, 60.2)**, moved 7.47 mm, flange 3.50 mm from the cam sweep, between the limbs, clean cable |
| B(−95, 75) | **Outside** by 2.54 (5.54 with the margin) | Own cam from pin x −153.6 | **B(−100.5, 75.4)**, moved 5.55 mm, flange gap 3.51, between the limbs, clean cable |
| B(−95, 67.5), not an STR-02 pick | Outside by 3.3–3.5 (6.3–6.5) on its two neighbours' cam paths | No solve exists at this anchor | B(−101.3, 67.8) or B(−101.4, 68.5), depending on the path |

- **Carriers as drawn.** Only the Tensioner ears, and only along the knob slot: a 5.0 mm line per side, B(−188.19, ±27.68/27.78) to B(−192.97, ±26.23/26.33). Today's knob is at the forward end.
- **Anywhere else on the ear is a new Tensioner:** 27.7 mm² per side, and a new hole there breaks into today's slot in 26.8 mm² of it.
- **Handles: none.** Body plates and between the limbs: no material, new bracket.
- **Free z band for the cable: 16.80 to 23.89.** Track 21.18 (Load) / 21.30 (Preload); knob groove 20.00; limb faces 16.80 and 30.00; primary string from 23.89.
- **Real gaps of today's cable (3D):** lower limb 2.52 mm (Load) and 2.77 (Preload); primary string 1.20 (Preload, at the cam); Tensioner ear 0.75; upper limb 7.43–7.67.
- **Limb width.** Unchanged from revision 1 and confirmed by the audit: the tip clamps accept 25.0 mm with 0.1 mm of room; a 30 mm strip grows outward only; parts to change are LimbClamp ×4, LimbClampSpacer ×4, M4x12 ×8, the limb parts; retainers and rear holders bear on 22.4 / 22.3 mm.

**New in this revision, beyond the five findings.**
1. **CAD-02's snapshot is merged and is now used.** The first revision and the audit both took it as not merged. Its cam, string and knob values agree with the pack to 0.0012 mm. Its full-draw placement and pin paths are in the envelope.
2. **The front-pin hardware stands outboard of the body plates at cable height:** to y +15.5 and y −21.5, z 14.0–20.0, along the whole front slot. It cuts the body-plate region back to y ≥ +23.5 and y ≤ −29.5 along the pin's travel, and it is why the first revision's B(−165, +22.5) does not work.
3. **Every test is now made for the pair of posts** (point and mirror), because the mechanism is not symmetric.
4. **A bracket on the OutPlateV2 face has a narrow seat:** z 20.0–23.0 on the rail (3.0 mm) or z 9.0–14.0 between the slots, because of the pin hardware.
5. **Today's design at full draw:** the −Y M6 nut under the CableKnob is 3.29 mm from the rear-pin dowel end (mesh to mesh). Nothing touches.

**Noticed, in my lane, not edited (read-only).** Requests filed: STR-1796097306 (corrected below), VIS-1796097310, CAD-1796097315.
1. `TopCylLimbRetainer-2` duplicates `BottomCylLimbRetainer-1` (same transform, 100 % overlap, a stray 8.53 g).
2. OutPlateV2 pivot holes: Ø3.0 on +Y, Ø2.5 on −Y. Latch zone, reported only.
3. Today's knob screw is at the forward end of its slot (no forward travel), and the R 7.5 flange overhangs the ear's top flat by 1.04 mm.
4. `draw_force` with the CAD strings ends 2.12 mm and 0.63° from the CAD Load pose; the limbs differ by 5.37 mm at mid-span.
5. The pack mesh `PreloadSecondaryString_PX2__Default.stl` has its cam end 231.7 mm too far forward (x to +188.8 in B). Not used here.

## Answers to audit CAD-10.1

| # | Finding | What was done | Number now | Where |
|---|---|---|---|---|
| 1 | Nearest points had no margin (flange 0.5 mm from the cam sweep; pose error 2.1 mm) | A 3.0 mm pose margin is grown onto every moving footprint before a point is recommended. `posemargin.py` computes the sim-to-CAD difference and fails if the margin does not cover it. The edge points are kept, labelled "no margin" | Cam footprint differs by 2.30 mm, clamp stack 2.12 mm: margin 3.0. Recommended points: flange gap 3.50–3.51 mm. Anchors move 5.55–7.47 mm, not 2.5–4.5 | `anchors2.py`, json `anchors.envelope_and_nearest[*].recommended_nearest`, `pose_margin`; doc §1, §3 |
| 2 | "Outside the limb sweep" was true of the post centre only | The limb footprint (sim sweep and CAD Load/Preload limbs) is grown by R 8.0 before it is subtracted. The body-plate region means "whole flange clear of the limbs"; the between-the-limbs region means "some flange over a limb" | Nearest flange-clear point for all B(−95, …): B(−110.7, 43.2), 23.0–35.5 mm away, centre 11.0 mm from the limb footprint. Reported as "this is the max-fill anchor again" | `carriers.py`, `anchors2.py` key `recommended_nearest_flange_clear_of_limbs`; doc §1, §3 |
| 3 | Ear region ignored the knob slot | As drawn = the slot axis (5.0 mm line). The area is reported as "needs a new Tensioner", with the wall rule applied to the slot | 26.84 of 27.74 mm² (+Y) break into the slot; 0.00 mm² keep a 3.0 mm wall to it. The areas differ from the audit's 17.0 because the ear outline is now taken at z 15 (full outline), not mid-chamfer at z 17.5 | `knobslot.py`, `carriers.py`; doc §3 |
| 4 | Clearances not the CAD's | `passes.py` now gives true 3D gaps (axis to mesh, less the cable radius). z bounds and real gaps are in separate rows. Knob, slot and ear numbers come from `knobslot.py`; doc tables from `doc_tables.py` | (a) 1.20 (b) 2.52 / 2.77 (c) 1.70 is called a z bound (d) Tensioner ear 0.75 (e) areas by script (f) ranges from the json (g) groove 20.00 everywhere (h) slot 11.1 × 6.1 | json `z_band.free_band_for_cable`, `what_todays_cable_passes`; doc §2 |
| 4h | "3.02 mm, shank in contact" | Not adopted as written. The knob axis is on the centre of the slot's end radius. The radius is 3.05 (half the 6.10 width); 3.02 is the chord of the mesh facets. The M6 shank has 0.05 mm, so it is at the end wall, as the audit says in substance | 0.00 mm from the end-radius centre | `knobslot.py` |
| 5 | B(−95, 67.5) run on the (−95, 75) path, unlabelled | Labelled "not an STR-02 pick" and run on both neighbours' paths | 3.52 / 6.52 outside on the 60 path; 3.29 / 6.30 on the 75 path | `anchors2.py`, key `label`, `is_str02_pick` |
| – | Dead variable `own_mov_tip` | Removed. The cable is now tested against its own tip clamps at every state | Never closer than 6.96 mm in XY (max fill, at brace) | `anchors.py`, key `own_tip_clamps` |
| – | Section step not halved | Chain rerun with the static step at 0.125 mm | see Acceptance | `compare_runs.py` |
| – | Groove height of a moved post | Recommended at z 21.18, with the bounds that follow | 2.88 to the lower limb, 1.21 to the primary string | json `new_post_groove_height`; doc §2 |
| – | Bracket for B(−115, 45) | Stated as not buildable until drawn; request to STR and CAD | 11.5–13.9 N·m into a 2.0 mm plate (`simulated` force) | doc §1 |

## Acceptance
- **Read-only; pack first; CAD-02 cited if merged: PASS.**
  - SolidWorks not opened. `find <OneDrive PX2> \( -name "*.SLDPRT" -o -name "*.SLDASM" -o -name "*.SLDDRW" \) -newermt "2026-11-30 07:05"` prints nothing; `PX2.SLDASM` is still 2026-11-30 07:04:33.
  - CAD-02 is merged: cited in json `cad02_cited`, differences ≤ 0.0012 mm (`build_snapshot.py` fails above 0.005).
- **Regions per carrier: PASS.** Tensioner (slot axis as drawn; new-Tensioner area), handles (none), body plates, between the limbs; both sides; bounding part, material, z, holes within 5 mm. The 0.100 mm asymmetry is kept and explained (the Tensioner sits at y −0.050). `carriers.py`, `knobslot.py`; doc §3.
- **Free z band: PASS for Load, Preload, the simulated stroke and CAD-02's full-draw placement.** `passes.py`, `fulldraw.py`; doc §2, §2b. Limit: the full-draw placement is one pose and not a SolidWorks solve.
- **Three moved anchors: PASS.** Inside or outside, in the way, nearest point with margin, what the cable crosses, for the pair of posts. B(−165, −15) is reported not feasible. `anchors.py`, `anchors2.py`, `search165.py`; doc §1.
- **Limb width room: PASS.** Unchanged. `limbw.py`, `contact.py`; doc §4.
- **Provenance; sources; pytest green: PASS.**
  - `python -m pytest -q`: exit 0, no failure line (log `CAD.scratch/pytest_cad10_r2_final.txt`, run on the final tree; the tools are not imported by any test).
  - Reproduction: see the last section of this report.

## Assumptions
- **Post.** Today's CableKnob: flange R 7.5 (CAD). Keep-out R 8.0 = 7.5 + 0.5 clearance, `assumed`. Groove at z 20.00 as today's, `assumed` for moved posts (21.18 recommended).
- **Pose margin 3.0 mm,** `assumed`, sized on a `simulated`-against-CAD difference of 2.30 mm. It is applied to the cams, clamp stacks and limbs, not to static parts or to the mechanism placement (those keep 0.5 mm).
- **New hole on the ear.** M6 clearance R 3.2 + 3.0 mm wall, `assumed`.
- **Post height band.** z 18.25–23.0. Static parts sectioned every 0.25 mm.
- **Moving parts.** CAD Load meshes of the cam and tip clamp stack re-posed on the `draw_force` path, `simulated`. Every third state for the sweeps, every state for the cable checks.
- **Limb footprint.** Sim centreline plus a 45 mm rigid extension, ±2.5 mm, united with the CAD Load and Preload limbs.
- **Mechanism.** CAD-02's full-draw transforms on the pack meshes; front-pin hardware swept along the straight slot and the top of the arc. Derived from CAD geometry.
- **Bolt path.** No bolt part in the CAD: the strip |y| ≤ 3.40 from the string at the nut forward.
- **STR-02 picks.** From `docs/strings/map.md` §5 at c76c4d3. STR-02 is in rework; if the picks move, `runsims.py` needs the new values and the chain reruns in about 8 minutes.
- **−Y side.** The +Y stroke mirrored. The 0.100 mm is in the static regions only.

## Alternatives considered
- **Margin on the recommended points: 2.1 mm (the axle offset), 3.0 mm, or the limb's 5.37 mm everywhere.** 2.1 mm does not cover the footprint difference once the 0.63° is counted (2.30 mm). 5.37 mm is a limb-shape difference and would be applied to cams for no reason. Chosen: 3.0 mm on everything that moves, with both limb footprints (simulated and CAD) in the keep-out.
- **Finding 5: label, or solve.** A solve needs string lengths only STR's optimiser gives. Chosen: label, and bracket the point on both neighbours' paths.
- **Mechanism: report it beside the envelope, or put it in.** Put in. Otherwise the "nearest clean" point for B(−165, −15) would have been a collision.

## What I did not do or check
- **No SolidWorks solve at full draw.** CAD-02's placement is used as given. Its own open points (closer bushing orientation, no interference check) carry over.
- **Between stow and full draw** only the front pin's travel is swept. The lever's swing is not: it stays under z 13.2 in the two poses, so it does not reach a post, but it could reach a bracket that hangs below the plate top. No bracket is drawn.
- **Bracket design, strength and stiffness.** Not done.
- **The cam path at a moved post.** The cable from each recommended point is checked on the pick's path with a recomputed tangent. A real re-solve is STR's.
- **The second pick at B(−95, 75)** (6 mm limb, Ls 64.05) and the 0.77 % anchors. Not run.
- **Tolerance of the pose margin.** 3.0 mm covers the one comparison that exists (full draw, CAD strings). The sim-to-CAD difference at other draw positions is unknown: the Preload configuration has its own strings.
- **The −Y side through the stroke** is a mirror of +Y.
- **The pack README** was not edited for the wrong Preload cable mesh; it is an audited artefact with its own builder. Request CAD-1796097315.

## For the next lane
- **STR-03.**
  - B(−165, −15): not feasible. If the direction is wanted, re-solve at B(−171.5, ±21.0) or further out, and expect a tight fit to the front pin on −Y. (Request STR-1796097306 said B(−165, +21.0); that was before the mechanism was added. Corrected by a second request.)
  - B(−115, 45): free space, clean cable, no carrier. Not buildable until a bracket exists. Its seat on the plate face is z 20.0–23.0 or z 9.0–14.0.
  - B(−95, 60) and B(−95, 75): use B(−102.5, 60.2) and B(−100.5, 75.4), both between the limbs, and re-solve there. STR-02's rework keep-out (42.57 mm from the axle path) is stricter and excludes these too (35.4–36.6 mm).
  - New posts: groove at z 21.18.
  - Limb width above 25 mm: the parts in doc §4.
- **CAD (later edit tasks).** Stray `TopCylLimbRetainer-2`; Ø3.0 / Ø2.5 pivot holes (after TRIG-10); knob flange overhang and slot end; the Preload cable mesh; a bracket for B(−115, 45) if STR-03 picks it.
- **VIS.** Do not draw `PreloadSecondaryString` in Preload from pack v1.
- **Everyone.** Snapshot keys: `z_band`, `carriers`, `anchors`, `limb_width`, `full_draw`, `pose_margin`, `cad02_cited`. Polygons are GeoJSON-like in B (x, y).

## Reproduction and convergence
- **Reproduction.** The chain was run twice from empty folders with the committed tools (`bash data/cad_exports/tools/cad10/run_chain.sh <tools/cad10> <python>`, about 8 minutes each; folders `CAD.scratch/cad10_r5` and `cad10_r6`). All 12 json outputs, `sims.json` included, are byte-identical between the two runs (`cmp`), and so is the figure. The committed snapshot and figure are those of the second run.
- **Convergence of the static section step** (0.25 mm against 0.125 mm, `CAD10_DZ=0.125`, `compare_runs.py cad10_r6 cad10_r6dz`):
  - region areas change by at most 3.1 mm² of 13 925 (0.02 %);
  - envelope distances by at most 0.01 mm;
  - recommended points by at most 0.08 mm (the B(−95, 67.5) point on the 75 path, in y);
  - no inside/outside or clean/not-clean verdict changes.
- **Sweep sampling** (every third state): the audit checked every state against every third and found the distances identical to 0.01 mm. Not redone.
- **PC.** Nothing abnormal. No SolidWorks call was made, so no hang to report.
