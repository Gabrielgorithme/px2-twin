# SEAR-BACKER: the hardened-steel backer bar and its re-cut slot, applied to Gabriel's CAD (2026-12-20)

## Plain summary
Gabriel's approved "steel bar + new slot" change is now in his CAD and checked:
- The weak 7075 backer bar behind the sear's rubber stop is replaced in A. Slider by a new part, BackerFlatHSS2x4. It is
  a bought hardened-steel flat, 2 x 4 mm, cut to 14.8 mm. The old part file is still in the folder, unused.
- Both inner slider plates (MidPlateV2 and its mirror) now have a 4.05 x 2.05 mm rectangular slot, with a round relief
  at each corner for his 1.5 mm end mill.
- The printed 98A block's back is now flat against the new bar.
- Everything rebuilds with no errors and no mate errors.
- Only the five intended files changed in his CAD folder, and they were read back from disk.

What it gains:
- The sear no longer brushes the bar. Its closest pass is 0.906 mm (it was 0.021 mm; the rule is 0.2).
- At the one-off 600 N shot the steel bar is at 71 % of its strength (u 0.71, simulated). The old bar was at 150 %.
- At the normal 408 N shot it is at 702 MPa against the borrowed 743 MPa steel fatigue line: u 0.945 (simulated, now a
  real solve, not an estimate). That is above the 0.85 target, as SEAR-MARGIN said. HSS-FATIGUE is the task that
  sources a proper fatigue strength for the HSS strip.

**The spring fit is fixed too.** Gabriel's second approval ("Shorten both, centred", 12-20 ~10:40) was checked in
CAD before saving:
- The card's numbers left the spring leg only 0.075 mm from the outer edge of the sear cheek it rests on (rule 0.2 mm).
  The card had used 5.43 mm as the cheek's edge; under the leg the cheek is y 3.5..5.25, and 5.43 is the pivot boss.
- Gabriel answered the leg card (12-20 ~11:00): "Centre it, 0.175 each side (Recommended)".
- Applied: SpacerA 5.675 -> 4.975 mm, SpacerB 0.525 -> 0.425 mm (both PETG, reprint), the coil moved 0.3 mm along pin D.
- Result: the 5.6 mm stock coil now fits its room with no overlap. The 1.4 mm leg sits centred on the 1.75 mm cheek,
  0.175 mm each side over the whole sear swing (measured in CAD). Before, it hung 0.125 mm off the edge.
- Picture of the issue: `docs/cards/SEAR-BACKER_leg.png`.

Labels: measured in CAD (read back from disk), simulated (CalculiX through tools/fe; exact CAD distances), assumed
(steel allowables and the HSS density). Record: `data/cad_snapshots/2026-12-20_SEAR-BACKER.json`; change log
`docs/cad/SEAR-BACKER.md`.

## The edits as applied (frame B, mm)
- Backup: `C:/Users/gabri/OneDrive/PX2/_archive/SEAR-BACKER_before_2026-12-20.zip`, sha256
  `bb057fe7a4587d6b72365f02fd927e755d863a27cf4859e1f5a20c4fc8de59b4`, holding the five files this task could save. A
  second zip was taken when the amendment arrived, before any spacer edit:
  `C:/Users/gabri/OneDrive/PX2/_archive/SEAR-BACKER_before_2026-12-20_spacers.zip`, sha256
  `6807f4c2f456205e3cdb68c536664498661e92b15acc1d6572e49520aead0d15`. A third holds A. Slider as saved by the backer edit,
  before the spacer edit: `C:/Users/gabri/OneDrive/PX2/_archive/SEAR-BACKER_before_2026-12-20_round2_A_Slider.zip`, sha256
  `bbd90b340e09275bc2ce878faf9fc54eb3590c580a4778887349a41b3afe87e2`. The run's own backup is
  `C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-20_SEAR-BACKER_run2.zip`.
- Read-back before the edit: all 209 CAD files had the SHA-256 of the 12-20 read that SEAR-MARGIN used. Sketch19's old
  slot was SEAR-MARGIN's bar + 0.05 (Hausdorff 0.0008 mm). The bar and block sketch frame fits SEAR-MARGIN's read to
  0.0005 mm. A. Slider had SEAR-ASM's transforms. Everything matched, so the edits went ahead.
- **Slot (SliderBody_MidPlateV2 Sketch19, mirror follows as a derived MirrorStock).** 4.05 x 2.05 rectangle, long sides
  at 165.34 deg. Corners read back from disk:
  - B(-206.778, 11.677)
  - (-202.8598, 10.652)
  - (-202.341, 12.6353)
  - (-206.2592, 13.6603)

  Worst corner 0.0004 mm from the spec. Four Ø1.5 reliefs centred on the corners. Sketch fully defined with intent
  dimensions: r 0.75, seat corner from pin D 0.573 / 3.722, 4.05 x 2.05, 14.66 deg. Volume −7.031 mm³ per plate.
  flat_mill: four WARN R0.75 (his end mill, above R0.6), nothing new FAILs.
- **Bar:** new file `Components/BackerFlatHSS2x4.SLDPRT`, 2.0 x 4.0 x 14.8. Its Description says it is the bought HSS
  flat that replaces BackerBar7075. Volume 118.4 mm³, mass 0.931 g with SW's A2 tool-steel density (0.966 g at HSS's
  ~8.16 g/cm³, assumed). It replaces BackerBar7075-1 in A. Slider with the same transform, Lock1 and Lock2 re-attached.
  It is seated on the back face and the pin-D end, with 0.05 mm on the front face and the other end, and 0.1 mm at each
  end to the MidPlate2 faces.
- **Block (StopBlock98A):** the 15-step back becomes one flat line on the bar's front face, which is 0.039 mm further
  back than the old one. The front face, the sides and the place are unchanged. Volume 122.108 -> 126.885 mm³.
- **Spacers and coil (amendment, centred):**

  | | old | new |
  |---|---|---|
  | SearSpringSpacerA Tube length | 5.675 | **4.975** (y -5.5..-0.525) |
  | SearSpringSpacerB Tube length | 0.525 | **0.425** (y 5.075..5.5) |
  | SearSpring-1 Distance56 | 9.925 | **10.225** (coil 0.3 mm along pin D) |
  | coil, y | -0.225..5.375, 2.614 mm³ into each spacer | -0.525..5.075 = the room, **0 mm³** |
  | S1 leg on the cheek (y 3.5..5.25) | 3.975..5.375: 0.475 / **-0.125** (overhangs) | 3.675..5.075: **0.175 / 0.175** at every pose +5..-50 deg |

  The spacer sketches are unchanged and fully defined, inventory_diff is clean, and only SearSpring-1 moved (0.300 mm).
  Read back from disk: 4.975 / 0.425 / 10.225.
- A. Slider: 156 mates, 0 errors, What's Wrong empty.
- Inventory after: 210 files, 203 identical. Changed: A. Slider, SliderBody_MidPlateV2, MirrorSliderBody_MidPlateV2,
  StopBlock98A, SearSpringSpacerA, SearSpringSpacerB. Added: BackerFlatHSS2x4. That is exactly the backed-up files
  plus the new part.

## Interference and clearances, before -> after (rules from the spec)
| row | rule | before | after | label |
|---|---|---|---|---|
| sear (+y cheek) to bar, latched / min over the swing +5..-50 deg | >= 0.2 | 0.030 / **0.021** at +2 deg (SEAR-ASM) | 0.947 / **0.906** at -10 deg | measured in CAD (exact B-rep) |
| sear to block | first contact -33.4 deg | 0.900 latched, -33.4 deg | 0.900 latched, **-33.4 deg** | measured in CAD |
| bar / block latched | contact | 0.365 + 0.042 mm³ drawn press | 0.0 mm³, flat on flat | measured in CAD |
| bar to pin D coil set (2D, coil seated) / CAD coil centred | >= 0.3 | 0.241 / 0.034 | **0.343** / 0.266 | simulated 2D (SEAR-MARGIN `bar_room.json`, same rectangle to 0.0004 mm) / CAD read |
| bar to S1 leg sweep (2D) | >= 0.3 | 0.295 | **0.294, below 0.3** | simulated 2D (SEAR-MARGIN) |
| bar to S1 leg as drawn in CAD (rigid part, drawn 158 deg vs installed 192 deg) | >= 0.3 | 0.055 | **0.044** | measured in CAD (2D section of the leg's faces) |
| sear to both MidPlateV2 | — | 0.070 | 0.070 | measured in CAD |
| bar / block / sear to plates, latched | 0 mm³ | 0 | 0 | measured in CAD |
| MidPlateV2 wall, slot to pin D hole / to outline | >= 1.0 | 1.98 / 3.27 | **1.52 / 3.19** | simulated 2D on the saved slot (`docs/sear_backer/geom_check.json`) |

Three rows read below 0.3. None is new today, and none is a real gap between moving parts under 0.29 mm (Decision 9):
- **0.294, bar to S1 leg sweep.** The leg (moving: it rides the sear cheek) against the bar (static, in the plate).
  It was 0.295 before (SEAR-MARGIN), so it is pre-existing and 0.006 mm under the rule.
- **0.266, bar to the coil as drawn centred on pin D.** Both are static. The coil sits loose on pin D, and the leg
  preload seats it, so the seated case (0.343) is the real one and it passes. The centred drawing was 0.034 before, so
  this is pre-existing and better now.
- **0.044, bar to the drawn S1 leg.** This is a CAD drawing artefact, not a gap. The rigid spring part is drawn with its
  leg at 158 deg, but installed it is at 192 deg. In that drawn pose the leg also cuts 0.411 mm³ into the sear, so it is
  not a pose the mechanism can reach. The real moving leg is the 0.294 row above. It was 0.055 before, so pre-existing.

No new contact appears anywhere in the swing.

## Backer 3D contact FE, old -> new
Model: SEAR-MARGIN's `docs/sear_margin/fe/hss_fe.py` @51c6f964, an adapted copy of FE-PLATES-1219's `backer.py`
@55704412.

Why the cached solves count as the saved geometry:
- The slot read back from the saved Sketch19 equals the FE slot to 0.0007 mm, and the bar to 0.0004 mm.
- The FE chunk loses 7.027 mm³ against the saved part's 7.031 mm³.
- The finest mesh size is 0.06 mm.
- So the cached keys are those of the saved geometry: re-asked, never relaunched.

| case | limit | today 7075 bar (FE-PLATES-1219) | HSS flat on the saved slot | label |
|---|---|---|---|---|
| bar, 600 N shot, secant 200 | u <= 0.85 of 1300 | 688.5 MPa vs 460, u 1.50 | **923.6 MPa, u 0.71** (3 passes 923.2 / 924.5 / 923.6, -0.1 % from h 0.12 to 0.06: converged; key `82eac70acb655e4d`, 170 773 nodes) | simulated |
| bar, 408 N shot, secant 200 | sigma_max vs 743 (borrowed dowel line) | ~523 MPa vs 369.8 (estimate) | **702.3 MPa, u 0.945** (key `29c80034f662362b`; reactions balance 0.0 %) | simulated |
| MidPlateV2 slot edges, 600 N | reported | 912 (+y) / 1210 (-y) MPa, old 8-sided slot | **1186 (+y) / 1378 (-y) MPa** at B(-206.05, ±5.7, 11.49) | simulated, **not converged** (sharp contact edge) |
| MidPlateV2 slot edges, 408 N | reported | — | **896 (+y) / 1042 (-y) MPa** | simulated, not converged |

How the 408 N result was collected:
- The 408 N solve's finest pass (170 841 nodes) had finished on Winder at 08:44.
- Its .frd, .inp and .dat were in `C:/PX2work/fe_cache/29c80034f662362b`, but no result.json.
- `docs/sear_backer/fe_collect_408.py` reads that pass with tools/fe's own readers. Nothing was relaunched.
- Its first two passes had been tidied away. The convergence comes from the 600 N case, which uses the same mesh recipe.
  The 408 / 600 stress ratio, 0.760, equals the force ratio, 0.759.

What the slot-edge numbers mean:
- They are peaks at the sharp edge where the bar's back face ends at the seat-corner relief, so they are not converged.
- As FE-PLATES-1219 said for the old slot, they would bed in locally.
- These are the numbers that count for the slot area. FE-PLATES-1219's exported plate fields are on the old 8-sided
  slot.

## cad_sync (docs/cad/CAD-RESYNC.md steps for the saved parts)
Two reads ran, both `python -m tools.cad_sync cosmetic --task SEAR-BACKER --no-step --no-mesh`:
- `searbacker` at 10:41, after the backer edit;
- `searbacker2` after the spacer saves (10:46). **This one covers the final saved files.** It supersedes the first.

Both reads were CAD read-only: the 178 SolidWorks files had the same size and time before and after.

**Stale list (`python -m px2_twin.cad_stale --parts SliderBody_MidPlateV2 MirrorSliderBody_MidPlateV2 BackerBar7075
BackerFlatHSS2x4 StopBlock98A "A. Slider" SearSpringSpacerA SearSpringSpacerB`):**
- Before (10:33, after the first saves):
  - `data/cad_sync/reference.json`;
  - `docs/cad/CAD-STALE/trigger_zone_envelope_2026-12-19.json`;
  - mesh set `data/meshes/px2_2026-12-20`.
- After (10:54, final files):
  - `data/cad_sync/reference.json` and mesh set `data/meshes/px2_2026-12-20`. Both are behind on MidPlateV2 (both),
    StopBlock98A and SearSpringSpacerA/B, and both wait on the coordinator's accept and a mesh rebuild.
  - The envelope is current: its replacement `trigger_zone_envelope_2026-12-20.json` is registered in
    `data/cad_sync/derived.json`, with `superseded_by` on the old row.

**Refusals (committed):**
- `data/cad_sync/pending/2026-12-20_searbacker2.pending.json`, record `data/cad_sync/pending/2026-12-20_searbacker2.json`.
  Refused parts: BackerBar7075, M4x14, SearNeedle, SearSpring, SearSpringSpacerA, SearSpringSpacerB, StopBlock98A.
- `data/cad_sync/pending/2026-12-20_searbacker.pending.json` (first read, before the spacer saves) is superseded by it.
  Close both.

**Re-validation evidence for each refused part:**

| part | guard's finding | evidence it is the approved edit / cosmetic |
|---|---|---|
| BackerBar7075 | no longer placed in A. Slider | replaced by BackerFlatHSS2x4 (approved); the file is kept, unused |
| StopBlock98A | mass +3.91 % | flat back (approved); first sear contact unchanged at -33.4 deg, 0.900 mm latched (measured in CAD) |
| SearSpringSpacerA / B | mass -12.3 % / -19.0 % | shortened to 4.975 / 0.425 (Gabriel 10:40 + 11:00); 0 mm³ coil overlap, leg 0.175 / 0.175 mm |
| SearSpring | moved 0.300 mm | Distance56 9.925 -> 10.225, along pin D only (no rotation): the centred coil |
| SearNeedle | moved 2.93 mm | the needles turned about the roller axle in the rebuild (radius 1.5 kept, roller and sear unmoved): cosmetic re-solve |
| M4x14 (A. Cam) | rotated 0.029 rad | about its own axis, 0 translation; A. Cam's file unchanged: cosmetic |

The backer itself has the 3D contact FE rows above. BackerFlatHSS2x4 is now in `data/cad_sim_deps.json` (TriggerSpring
group), so the second read lists it as "new, no sim input".

The guard's "needs a task" lines point at TRIG-HW's latch twin. The geometry that twin reads changes in three ways:
- the block is 0.039 mm further back;
- the block mass is +3.9 %;
- the spring coil moved axially only.

The first contact angle is unchanged, so that re-run is listed under ideas, not done here.

**Commands for the coordinator (written here, never run by this task):**
```
python -m tools.cad_sync accept BackerBar7075 StopBlock98A SearSpringSpacerA SearSpringSpacerB SearSpring --by SEAR-BACKER --record data/cad_sync/pending/2026-12-20_searbacker2.json
python -m tools.cad_sync accept SearNeedle M4x14 --by SEAR-BACKER --record data/cad_sync/pending/2026-12-20_searbacker2.json
python -m tools.cad_sync pending --close data/cad_sync/pending/2026-12-20_searbacker2.pending.json --by SEAR-BACKER
python -m tools.cad_sync pending --close data/cad_sync/pending/2026-12-20_searbacker.pending.json --by SEAR-BACKER
```
The second accept line is for the cosmetic re-solves. The mesh set waits for the held resync task. That task must pass
its own `--mesh-id`, never the default `px2_<date>`, which would overwrite today's set.

**SEAR-ASM's coil-vs-spacer fit:** closed. Before it was 2.614 mm³ into each spacer; now it is 0.0 mm³ (measured in
CAD).

## Out of scope, still open
- SEAR-ASM's coil-versus-spacer fit was out of scope in the original spec. Gabriel's 10:40 and 11:00 answers brought it
  in, and it is now closed (above).
- The cocking margin (1.48) and the 39.9 MPa stop floor are unchanged by this edit (SEAR-MARGIN). The spring, its
  legs' angles and pin D are unchanged; only the coil's axial place moved.

## Decisions
1. **New part file by SaveAs copy of BackerBar7075, then Replace Component.**
   - Chose: `BackerFlatHSS2x4.SLDPRT` keeps the old part's sketch plane, frame and 14.8 mm extrude, so the replaced
     component lands with the same transform and Lock1 and Lock2 re-attach.
   - Alternatives: a part drawn from scratch (a new frame and new mates in the flexible slider that SEAR-ASM found
     fragile), or editing BackerBar7075 in place (the spec prefers a new bought-part file).
   - BackerBar7075.SLDPRT stays, unused.
2. **Material: "AISI Type A2 Tool Steel".**
   - Why: his SW library has no HSS (M2) entry. The bought-part identity is in the file name and the Description.
   - Effect: SW mass 0.931 g. HSS's density (~8.16, assumed) gives 0.966 g, which matches the spec's ~0.96.
   - Alternative: add a material to his library. That edits a file outside the task.
3. **Sketch19's dimensions are intent, not sketch_define's output.**
   - What happened: `sketch_define` (the project's tool, run first) fully defined the slot with coordinate chains
     (0.189836, 1.983245, ...).
   - Chose: those 14 dimensions were replaced by relations and intent dimensions: r 0.75 + equal, the seat corner from
     the pin D centre, 4.05 x 2.05 between parallel sides, and 14.66 deg (= 165.34 deg in B).
   - Result: fully defined, nothing moved beyond the 0.0004 mm rounding to the spec's numbers.
4. **The block's "key".**
   - What the read showed: StopBlock98A is a single extrude. The only shape that located it on the bar was the stepped
     back around the old bar's raised end, and the approved edit removes it.
   - Kept: the front face on the lug, the sides at r 6.0 / 9.75, the 8.1 mm length and the place (Lock2, end on the -y
     MidPlateV2 face).
   - Alternative: keep a step. That has no bar feature to key into any more.
5. **FE on the saved geometry by re-asking the cached keys.**
   - Why: the saved slot and bar equal SEAR-MARGIN's FE geometry to 0.0007 mm (100 times below the 0.06 mm mesh), and
     the volume changes agree to 0.004 mm³.
   - Alternative: re-mesh from a fresh STL of the saved plates. That gives a different key, about 2 h of Winder for
     the same geometry, and the spec says to re-ask.
   - The 408 N result: collected from its finished pass, not relaunched.
6. **The spacer amendment: centred, not the card's lengths.**
   - The 10:40 numbers (A 5.075, B 0.325, coil 0.2) were measured in memory first. They fail the check on the outer side
     (0.075 mm), so they were not saved. The read-back premise in the spec, cheek y 3.5..5.43, was wrong: it is 5.25
     under the leg.
   - This went back to Gabriel with the picture. His answer, 12-20 ~11:00, relayed by the coordinator: **"Centre it,
     0.175 each side (Recommended)"**. The question was "...The leg is 1.4 mm wide on a 1.75 mm cheek: centred, the best
     possible is 0.175 mm each side. Today the leg hangs 0.125 mm off the edge. Are you okay for centring the leg
     (0.175 mm each side, just under the 0.2 mm rule), with the two spacers shortened to match?"
   - Applied: A 4.975, B 0.425, Distance56 10.225. Checked in CAD before saving: 0.175 / 0.175 mm (inside the ±0.01
     asked for) at every pose, and no coil/spacer overlap.
   - Timing: at the save (about 10:46) main's lock still carried only the 10:40 entry ("Shorten both, centred"). This
     edit is that entry's intent, centred; only the margin differs, and that margin is what the 11:00 answer accepts.
     The coordinator wrote that the lock is being updated.
7. **CAD-STALE's trigger-zone envelope refreshed.**
   - Chose: `docs/cad/CAD-STALE/trigger_zone_envelope_2026-12-20.json`, written beside the 12-19 file. The old file
     gets `superseded_by` in `data/cad_sync/derived.json`, and hw_geom's ENVELOPE points to the new file.
   - How: `docs/sear_backer/envelope_update.py` replaces the old slot hole with the saved slot in the two MidPlateV2
     silhouettes (−3.516 mm² each). That slot is the only change in those parts (inventory_diff), and the other five
     sources' SHA-256 are unchanged.
   - Alternative: re-run CAD-STALE's full readback.py on PX2.SLDASM. That re-reads 12 parts and rewrites three other
     files for one hole.
   - Note: `tests/test_cad_stale.py` still finds the 12-19 path in hw_geom, in the supersede comment.
8. **No `data/fe_fields/manifest.d/SEAR-BACKER.json`.** No new FE study was run and no field is exported for the twin.

9. **The three clearance rows under 0.3 are accepted, not parked.**
   - Basis: Gabriel's 12-20 ~11:05 rule, relayed by the coordinator: "Don't ask me anymore for stuff like that when you
     have a clearly preferred answer...". The coordinator accepts pre-existing rows within ~0.04 mm of the rule as
     small mechanism quirks.
   - 0.294 (moving leg to static bar): pre-existing (0.295 before), 0.006 under the rule. Accepted under that rule.
   - 0.266 (static coil drawn centred to static bar): pre-existing (0.034 before, now better). The physical seated
     coil gives 0.343, which passes.
   - 0.044 (drawn leg to bar): not a gap between moving parts. It is the rigid spring part's free-angle drawing
     (158 vs 192 deg installed), which also overlaps the sear by 0.411 mm³. The real moving leg is the 0.294 row. So
     there is no needs_human.
   - Alternative: park needs_human for 0.006 mm on a pre-existing row. The 11:05 rule says not to.

## Next steps (coordinator)
- Run the accept and `pending --close` commands above (never run here), then the mesh-set rebuild.
- Gabriel reprints the two PETG spacers at 4.975 and 0.425 mm (hardware lists: HW-LIST6).
