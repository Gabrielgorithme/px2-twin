# CAD-D change log: trigger parts (2026-12-03)

Backup before the first edit: `OneDrive\PX2\_backups\PX2_backup_2026-12-03_CAD-D_run2.zip` (65.2 MB, made by the
orchestrator at 10:15, before this session touched any file). Snapshot: `data/cad_snapshots/2026-12-03_CAD-D_materials.json`.
Decisions: `docs/handoffs/CAD-D.md`. Frame B throughout (mm). Values read in SolidWorks are `from CAD`.

**Outcome:** the materials are assigned and saved. The TRIG-FIX geometry is **not** in the CAD. Section 6 of the
design lock gives the fallback for this case: this file hands Gabriel the geometry as a frame-B dimension table (below and
`docs/cad/CAD-D/trigfix_lines_arcs.md`). No sketch or feature was edited, so the CAD needs no restore.

## 1. What changed in SolidWorks

| Part | Material before | Material after | Saved | Rebuild errors |
|---|---|---|---|---|
| Components\NutV2.SLDPRT | 6061-T6 (SS) | **7075-T6 (SN)** | yes | none |
| Components\Sear.SLDPRT | 6061-T6 (SS) | **1.7225 (42CrMo4)** (DIN library; = AISI 4140, which the SolidWorks library lacks). Q&T to Sy ≥ 655 is a drawing note; the library card is not Q&T | yes | none |
| Components\TriggerLeft.SLDPRT | 6061-T6 (SS) | **7075-T6 (SN)** (TRIG-FIX §5.4) | yes | none |
| Components\TriggerRight.SLDPRT | 6061-T6 (SS) | **7075-T6 (SN)** | yes | none |

Assembly PX2.SLDASM rebuilt with no errors. Its only flag is the pre-existing warning on `MirrorA. Cam-3`, which is
Gabriel's own edit (lock §6). The assembly was not saved because nothing in it changed. Nut pivot (from CAD): the NutV2-1 bore
axis and the M3x35-23-1 axis both lie at B(−185.9867, 16.0000), offset 0.0.

## 2. Geometry sources and the two disagreements (spec order)

Sources: TRIG-CHK2 pass 3 first, then TRIG-CHK1 §6.1, then TRIG-FIX §5. Outlines come from `docs/trigger_fix/trigfix_spec.json`
(`profiles_rel_B`, rest pose), fitted to true lines and arcs by `docs/cad/CAD-D/fit_profiles.py`.

- **Zone A closing relief depth** (handoff 0.96 vs json `max_depth_mm` 0.05). `trigfix_parts.py:nut_checks` takes the
  maximum only over the removed piece's polygon *vertices*. Most of those vertices lie on the old outline, so the 0.05
  is a sampling artefact. Resampling the same piece at 4000 points along its boundary gives **0.711 mm** (area 1.0315 mm²,
  identical in both sources). The 0.96 is not reproduced by the generating script either. **Used: the geometry itself.**
  The profile vertices are (−190.1401, 9.1628) → (−189.9322, 9.0415) → (−188.0715, 9.4427) → (−187.9969, 9.5138) →
  (−187.8904, 9.8573), and the fitted table carries them. Depth 0.711 is for information only.
- **Block spine end** (handoff (−196.4698, 1.3964) vs json (−196.5661, 1.4230)). `trigger_v3.py` (lines 279–282):
  the json value is `spine0`, the end of the contact chain. The handoff value is `back_hi = spine0 + d·(t − …)`, the same
  spine line carried to the 2.0 mm back plane. The two points are collinear with the spine start (−196.9051, 1.5169)
  (ratio 0.779 on both axes). **Used: (−196.4698, 1.3964)**, the outline corner the generator's block polygon is built on.
- **Trigger front edge.** The generator outline runs 1.3–1.6 mm behind the CAD R26 front edge at the groove (TRIG-CHK1
  §6.1 line 209; the fit shows x −218.5 at z −23.5 against −217.0 on R26). **Use the CAD R26 edge** (centre (−190.9867, −23.4156),
  R26.0) with TRIG-CHK1's groove. Do not use the fitted trigger segments between z −28.2 and z −15.4.

## 3. Geometry for Gabriel (what CAD-D was to draw)

### 3.1 Outlines (true lines and arcs)
`docs/cad/CAD-D/trigfix_lines_arcs.md` (and `.json`): nut 22 lines + 37 arcs, sear 8 + 7, trigger 75 + 63. Each fitted
outline stays within **0.005 / 0.005 / 0.0072 mm** of the spec polygon (Hausdorff), with areas 122.011 / 142.916 / 758.09 mm²
against 122.024 / 142.944 / 758.168. Many fitted arcs on the trigger and nut are sampled curves rather than design radii
(e.g. R11.89, R48.10 in a chain). When sketching, snap each to the nearest design radius named below, or to the CAD's existing
edge where the part keeps the CAD outline.

### 3.2 Nut, NutV2 (7075-T6, plate 6.60 ± 0.05)
| Feature | Frame B |
|---|---|
| Pivot bore | Ø3.000 H7 at (−185.9867, 16.0000), pin Ø3 h5 bonded in (TRIG-FIX §4); stays coaxial with every plate |
| Horn-tip trim | line (−182.1857, 27.0508) → (−180.9513, 28.0383), both new corners R0.5 |
| Closing relief A | chord as in §2 above, corners R0.3 |
| Closing relief B | arc centre (−186.8229, 18.3242) R7.712, (−186.1706, 10.5894) → (−183.7534, 11.2454) |
| Land relief / hook riser | land 0.15 below the catch face ends at the riser line (−189.1710, 13.8187) → (−189.1535, 13.4190) |
| Hook end face (P3-3) | on the insert riser line, offset **0.00–0.02 inboard**; lower corner **chamfer 0.10 × 45°** |
| Hook face | line (−189.1535, 13.4190) → (−188.1545, 13.4627), at insert step + 0.00…+0.02 |
| Slot under the hook (P3-3) | 0.85 high, cut with a **Ø0.8 side mill (corners R0.4)**, long reach ≥ 3.4 mm, from both faces |
| Pocket inboard end (P3-3) | **0.04–0.06 inboard of the longest insert's inboard end** (never touches). The riser is the stop, with a 0.25 bearing flat |
| Catch pocket, step, notch | TRIG-03 §4.2 unchanged |

### 3.3 Nut catch insert (new part; pre-hardened ground tool steel, HRC 56–58, no heat treatment)
Width **6.55–6.60**, tip **0.80–0.81**, shoulder band b 0.02–0.05 (flat ≥ 0.24). Catch face (−188.2718, 13.8579) → (−193.4123, 13.6335),
edge R0.1 centre (−193.4079, 13.5336), outer end (−193.5078, 13.5292) → (−193.4882, 13.0796). Heel step 0.40 × 1.00:
riser (−189.1710, 13.8187) → (−189.1535, 13.4190), step face → (−188.1545, 13.4627), root R0.12. Inboard end
(−188.1174, 12.6135) → (−188.1545, 13.4627), corners 0.3 × 45°. **Glue is filler only (lock §3).**

### 3.4 Sear (4140 Q&T)
Pivot (−195.4327, 9.5901) Ø3.000 H7, boss R3.05. Nose dowel Ø3 × 10 at (−192.1337, 15.1907). Lock pin Ø1.5 at
(−199.4733, 11.0608). Front keep-out arc centre (−189.02, −1.10) R9.4. **Roller axle Ø2 H7 at (−201.8642, 0.6512)**, lug R2.0
about it hulled to the boss, fork slot 5.2 wide (y ±2.6), walls 0.9. Roller (new part): OD Ø6.000 −0.005, bore Ø4.000 +0.005,
width 5.00 −0.05, 9 needles Ø1 × 4.8, axle Ø2 × 7 m6.

### 3.5 Trigger halves (7075-T6), pivot (−215.8900, 6.0000)
- Outline: CAD outline, plus TRIG-03 pad, web and keep-out cuts, plus the roller clearance (fitted trigger table outside z −28.2…−15.4).
- Block pocket 1.85 deep (7075 face plane 0.15 behind the block face). 0.8 mm lips over the block steps at |y| 2.75–3.5.
- **Finger groove (TRIG-CHK1 §6.1, replaces TRIG-FIX's R5):** lower lip R0.5 centre (−217.3386, −26.2133), from
  (−216.8414, −26.1605) to (−216.9678, −25.8779); scallop R4.0 centre (−214.0016, −23.1943), through (−218.0014, −23.1558) to
  (−216.9156, −20.4542); upper lip R0.5 centre (−217.2799, −20.1117) to (−216.7838, −20.1740). Depth 1.016 (+0.03/−0), outline ±0.02.
- Overtravel stop, if any, must allow ≥ 18°.

### 3.6 Release block (new part; O1, 58–62 HRC), trigger at rest
Face arc R6.0 centre (−193.1905, −1.7504), (−199.1905, −1.7297) → (−198.6769, 0.6785); release arc R1.5 centre
(−197.3053, 0.0713) → (−196.9051, 1.5169); spine → back corner **(−196.4698, 1.3964)**; back line → (−197.4674, −2.2067);
lower end back to the face start; other corners 0.1. Width 7.0, ground steps 0.95 deep at |y| 2.75–3.5.

### 3.7 Plates and assembly (board lines CAD-05, not yet done)
- Nut, sear and trigger pivot bores Ø3.000–3.006 (H6), line-reamed through each plate stack. The M3x35-23 pivot screws become
  Ø3 h5 ground pins bonded into the moving part (TRIG-FIX §4). Each pin is captured axially between the plates.
  (This supersedes the board's screw-retention line; the pin length is to be set from the stack, |y| ≤ 12.5.)
- Nut stop: first try a Ø3 dowel in the empty hole at B(−184.79, 19.82) (Gabriel 12-01).
- SliderBody_MidPlate2 front-end arc R2.5 around the nut bore (1.00 mm wall). Grow it to R3.5 (2.0 mm) if the CAD-C relief allows.
- Pose: latched in Load, with nut, sear and trigger angles from the TRIG-FIX spec rest pose, never from a CAD pose.
- Plate internal corners: CAD-R's job. Latch parts are not plate-milled outlines in the lock §6 sense, so their corners are left as drawn.
