# CAD-TOUCH: CAD touch-ups (Gabriel 12-13), sessions 1-3

## Plain summary
**Session 3 (colours, stray retainer, CAD re-read): done.**
- **Colourful display state:** every part of PX2 now has its own colour in "Colorful", chosen so that no two parts that
  touch (or nearly touch) share a colour. 241 parts (both configurations), 9 colours, 1373 touching pairs, **0 pairs
  with the same colour**. The old colours (159 overrides) were replaced. The "Materials" state still has no colour
  overrides (checked before and after) and is the state PX2 opens in, as before.
- **Stray retainer:** TopCylLimbRetainer-2 was a duplicate sitting inside BottomCylLimbRetainer-1 (same box to 0.02 mm,
  no mates). It is now suppressed in both A. Riser configurations. Rebuild errors: none.
- **The two limbs reopen clean** (78.944 g and 78.802 g, sketches fully defined, no feature errors).
- **CAD re-read into the twin** (`tools/cad_sync.py`, record `data/cad_sync/records/2026-12-14_cadtouch.json`): the
  CAD-TOUCH parts are accepted into the twin's CAD reference. The tip assembly is 69.44 → 69.79 g per side (inside the
  shot model's 55–70 g band). The shot sims that read the changed masses were re-run, old vs new: see
  "Masses into the sims (session 3)". The twin's 3D mesh was **not** refreshed: the guard still refuses it because of a
  change this task did not make (FE-1212's cam edit of 12-13, +1.13 % cam mass), which is its owner's to accept.

**Session 2 (limb on the TPU, not the retainer): done in the CAD and in the twin.**
- **CAD:** the limbs no longer cut into the retainer crown. The overlap is **zero** for all four limbs at rest (Preload) and
  at full draw (Load). Before, it was 135 mm³ at rest and 342–344 mm³ at full draw. The limbs now press 1.32 mm into
  their TPU pads (before: 0.40 mm at full draw and 0.49 mm at rest). The fix is in the limb's own drawn shape. Just past
  the rear holder, the path now bends slightly outward, away from the crown, then rejoins the old path with the same
  tangent. The tip, its pin hole, the cams and the strings did not move, and neither did any other part (0 components
  moved). The retainer crown and the riser holes are untouched, so LIMB-CROWN2's FE still applies. Each limb is 0.07–0.25 %
  heavier.
- **Twin:** the sims clamp the limb at the clamp exit and never see the crown, so the drawn limb went **0.43–0.93 mm** into
  the crown at every sample. The twin now draws the free length near the root pushed away from the crown, a drawing-only
  offset of at most 0.96 mm. Result: **0 mm** into the crown at all 226 drawn samples (both builds, all four limbs), and
  0.76–1.10 mm into the TPU. No simulated number changes.
- SolidWorks crashed at 04:52 (coordinator), after both limb files were saved and checked. **Still to do (session 3):**
  the CAD re-read into the twin and the re-run sims, the Colourful display state, and the stray TopCylLimbRetainer-2.

**Session 1** did the material fixes and the IgliCoating clash in Gabriel's SolidWorks files. It also measured how the
limbs clip the retainers.
- **7075:** five parts that the design lock and the FE studies treat as 7075-T6 were still 6061-T6 in the CAD:
  RiserLeft, RiserRight, ExtLimbClamp, MirrorExtLimbClamp and CableKnob. They are now 7075-T6 (SN), each about 4.1 % heavier.
  The cams were already 7075-T6 in the CAD, and so were the other 7075 parts.
- **Strings:** all six string and cable parts (Load and Preload) now use the project's Dyneema (UHMWPE fibre) material.
  That card is 975 kg/m³ and E 110 GPa (Dyneema SK fibre typical), and its woven-fibre appearance comes with it.
  Their CAD mass drops 2.5 %, because before they had no material and SolidWorks used 1.0 g/cm³.
- **Spacers:** LimbClampSpacer and MirrorLimbClampSpacer were already "PLA black (3D printed)", and the Materials display
  state shows them black (no override). Nothing to change, so they were not saved.
- **IgliCoating vs the mid plate:** the four active IgliCoating liners each went 56.96 mm³ into the 3 mm spacer plate
  SliderBody_MidPlate2. The overlap was 0.5 mm × 9.35 mm × 23 mm, at the liner's rear end (x −191.84…−182.49).
  The liner's rear end now stops at the spacer's front face (x −182.487). Interference afterwards: **zero**, against the
  mid plates and against every A. Slider part. The liner and plate only touch. The plate and the slot master are unchanged.
- **Limb vs retainer (measured, not yet fixed):** at full draw every limb overlaps its retainer crown by 342–344 mm³.
  The overlap is about 0.81 mm deep on the limb face. It overlaps its TPU pad by 17.7 mm³ (0.40 mm deep). At rest
  (Preload) the overlaps are 135 mm³ (crown) and 30.8 mm³ (TPU). The crown and the TPU pad press on opposite faces of the limb.
  Clearing the crown in the CAD therefore means moving the limb toward the pad by about 0.8 mm at the crown. With rigid
  limbs, that is about 0.55° about the root and moves each tip and cam axle by about 2.7 mm (estimate, see Next steps).
  (Session 2 found this estimate wrong: the TPU pad and the holder flat are on the same side of the limb, see below.)

## Saved files (session 2)
In `C:\Users\gabri\OneDrive\PX2\Components\`, each saved once (Save3 OK, 0 errors, mtime changed, save flag cleared):
`25mm Limb.SLDPRT` (04:36:56) and `25mm Limb Preload.SLDPRT` (04:40:09). No assembly was saved. Backup before the
session's first edit: `C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2026-12-14_CAD-TOUCH_run2_round2.zip`
(orchestrator, 04:06; checked here: testzip OK, 220 files, both limb parts inside, sha256
`d77924382c90b186bcdc682a3f574e1ec326dab907b5a1999fb21f4abeba9152`). The session-1 backup (03:19) also holds them.

## Limb against the TPU, not the retainer (session 2)
Every number: `data/cad_snapshots/2026-12-14_CAD-TOUCH_session2.json` (cad_read) and `docs/cad_touch/twin_limb_overlap_*.json`
(twin, simulated shapes).

**What the geometry is.** Each limb's root lies on the RearLimbHolder flat (Coincident28 / Coincident16, face mate) along
its first 58 mm. The TPU pad presses on that same face, at ys 64–76 along the limb. The retainer crown presses on the
other face at ys 65.7–81.0. A *straight* limb seated on the holder flat still goes **0.344 mm** into the crown, at ys 73.3
(82.6 mm³). That is DESIGN_LOCK's intended 0.35 mm crown preload. The old CAD limbs then curve toward the crown from
ys 58 (Load R340.1, Preload R1350.4), which adds to it (0.81 mm at full draw).

**Fix: Sketch1 (the sweep path) of each limb part.** The root line (0–58) is kept. Next comes an arc bending toward the
pad, then a return arc and a straight that rejoins the old path at an unchanged point with the same tangent. Everything
after that point is unchanged: the tip, the pin hole and the clamp faces. Both sketches are fully defined, with
intent dimensions.

| | 25mm Limb (Load) | 25mm Limb Preload |
|---|---|---|
| removed | arcs R340.1, R429.1 | arcs R1350.4, R1795.9, R2815.4 |
| added | arc R220 (len 24.048) toward the pad, arc R65.247 (len 23.583), line 50.167 | arc R220 (len 22.037), arc R124.148 (len 22.005), line 101.707 |
| rejoins | start of R656 at (−12.876, 153.976), 14.447° | start of R5938.93 at (−6.476, 203.380), 4.416° |
| crown clearance | ≥ 0.04 mm over ys 65.7–81 (design), 0 mm³ measured | same |
| largest change of drawn path | 3.39 mm at ys 100 | 2.21 mm |
| tip pin hole centre | (−273.678, 0) unchanged | (−279.654, 0) unchanged |
| mass g (before → after) | 78.749 → 78.944 (+0.25 %) | 78.751 → 78.802 (+0.07 %) |
| COM y mm (part frame) | −16.621 → −16.104 | −4.031 → −3.614 |

**Overlaps (SolidWorks interference detection, coincidence not counted, mm³), each limb against every touching part:**

| pair | Preload before | Preload after | Load before | Load after |
|---|---|---|---|---|
| limb ∩ its retainer (4 limbs) | 135.05–135.07 | **0** | 342.32–344.17 | **0** |
| limb-2 ∩ stray TopCylLimbRetainer-2 | 135 | **0** | 342 | **0** |
| limb ∩ its TPU pad | 30.85 (0.49 mm deep) | 77.95 (1.32 mm) | 17.72 (0.40 mm) | 77.95 (1.32 mm) |
| limb ∩ RearLimbHolder | 1.42–1.43 | 1.42–1.43 | 1.42–1.43 | 1.42–1.43 |
| limb tip ∩ LimbClamp | limbs 3, 4: 2.72 / 2.82 | same | 0.85 | 0.85 |

The holder and tip-clamp contacts are at the root line and the tip, whose geometry is unchanged, so they are as they
were before. No other part touches the limbs. PX2 was rebuilt in each configuration with 0 components moved.

**Twin (`docs/cad_touch/twin_limb_overlap.py`, 2D at each limb's mid-width plane, all 241 timeline samples, 226 with a
limb shape; the other 15 hold the last shape).** Before is the drawing without CAD-TOUCH; after is with
`LIMB_CROWN_OFFSET` in `px2_twin/web/3d/animate.js`.

| build | limb into crown, before | after | limb into TPU, before | after |
|---|---|---|---|---|
| p2_sized | left 0.43–0.82 mm, right 0.52–0.92 mm | **0** at every sample | 0–0.19 mm | 0.76–1.10 mm |
| p2_pick | left 0.44–0.83 mm, right 0.54–0.93 mm | **0** at every sample | 0–0.18 mm | 0.76–1.09 mm |

The deepest crown point was at s ≈ 26.5 mm from the clamp exit, at the latch. The offset is a raised cosine of the drawn
arc length from the clamp exit: 0 at 2.5 mm, rising to 0.96 mm by 15 mm, held to 28 mm, and back to 0 at 60 mm. Its
direction is set against the shape's bend, and it is applied in `poseLimbPoints`, so the LIMB-ROOT-TWIN root/tip overlays
follow it. Its sign was checked against the crown side on all four limbs. The draw-force sims (and so the limb pivot and
support point they use) do not change: the CAD change is to the drawn limb shape only, and no sim reads it. The twin
reads the limb mesh only to map stations, and its root up to the clamp exit (ys < 58) is unchanged.

The twin mesh (`px2_2026-12-12`) still holds the old CAD limb shape. That does not change the drawing, which is set by the
sim shape. The next cad_sync re-export brings in the new shape.

## Saved files (session 1)
All in `C:\Users\gabri\OneDrive\PX2\Components\`, each saved once with `save_verified` (0 errors, mtime changed):
RiserLeft, RiserRight, ExtLimbClamp, MirrorExtLimbClamp, CableKnob, IgliCoating, and
Strings\LoadPrimaryString_ext, LoadCableP_ext, LoadCableM_ext, PreloadPrimaryString_ext, PreloadCableP_ext,
PreloadCableM_ext. No assembly was saved. The assemblies are dirty in memory only because configurations were switched.

Backup made before the first edit (by the orchestrator, checked here):
`C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2026-12-14_CAD-TOUCH_run2.zip`, written 03:19:04. testzip OK,
220 files, every file the same size as the live file before the edits. sha256
`43fd106a0917ee060c1c92bba8386eb7931d4627b973f13a02c47fcd1d6617eb`. A byte-identical copy is at the spec's path
`C:\PX2work\_archive\cad_backup_2026-12-13_touch.zip` (same sha).

## Edits and masses (SolidWorks CreateMassProperty2, per part)
| Part (instances) | Material before → after | Mass before g | Mass after g | Change |
|---|---|---|---|---|
| RiserLeft (1) | 6061-T6 (SS) → 7075-T6 (SN) | 93.2602 | 97.0597 | +4.07 % |
| RiserRight (1) | 6061-T6 (SS) → 7075-T6 (SN) | 93.2611 | 97.0606 | +4.07 % |
| ExtLimbClamp (2) | 6061-T6 (SS) → 7075-T6 (SN) | 1.8939 | 1.9711 | +4.07 % |
| MirrorExtLimbClamp (2) | 6061-T6 (SS) → 7075-T6 (SN) | 1.8939 | 1.9711 | +4.07 % |
| CableKnob (2) | 6061-T6 (SS) → 7075-T6 (SN) | 0.7961 | 0.8286 | +4.07 % |
| LoadPrimaryString_ext | none (1.0 g/cm³) → Dyneema (UHMWPE fibre) | 2.8008 | 2.7308 | −2.5 % |
| LoadCableP_ext / LoadCableM_ext | none → Dyneema | 1.2124 / 1.2122 | 1.1820 / 1.1819 | −2.5 % |
| PreloadPrimaryString_ext | none → Dyneema | 2.8029 | 2.7329 | −2.5 % |
| PreloadCableP_ext / PreloadCableM_ext | none → Dyneema | 1.2044 / 1.2041 | 1.1742 / 1.1740 | −2.5 % |
| IgliCoating (4 active) | iglidur W300, geometry: rear end −9.353 mm | 1.5947 (1286.06 mm³) | 1.4831 (1196.05 mm³) | −7.0 % |
| LimbClampSpacer, MirrorLimbClampSpacer (2+2) | PLA black already | 0.7790 | 0.7790 | 0, not saved |

The centres of mass do not move with a material change. IgliCoating's does, because its length changed (see
`data/cad_snapshots/2026-12-14_CAD-TOUCH_session1.json`). Raw records: that snapshot, which holds the full before-material
list of every part, the interference lists and the limb measurements.

### IgliCoating: what changed in the part
- `LinerRear` sketch: D1 44.047 → 53.400 mm (the rear edge, part y). D3 190.84 → 181.487 mm, so the front edge stays at
  234.887. 53.400 is the spacer's front face read in the part frame (x −182.4867 − T −235.8867).
- `Cut-NutPinHole` suppressed: after the trim it cut nothing (error 71). The nut-pin notch was entirely in the removed
  strip, inside the spacer plate, which has its own hole for that pin.
- `Fillet2` (R1.1) had 3 edges: the front liner corner plus 2 on the notch. It was rebuilt as a new R1.1 fillet on the
  front corner and named Fillet2 again, because ModifyDefinition kept throwing.
  inventory_diff lines, all explained: convex R1.1 faces 2 → 0 (notch fillets); concave R1.0, R1.5 and one R3.1 gone
  (notch geometry); cylinder faces 33 → 28. Fillet1 and Fillet3 unchanged. The second body (a 5.2 mm³ island at the front)
  was already there in the backup.
- part_check: clean, 0 rebuild errors, sketches fully defined. PX2 What's Wrong: empty.
- What reads this geometry: the carriage runs in the 2 mm gap between the two liners, ahead of x −182.49. Behind that
  the spacer fills the gap, so no carriage pin or slot clearance used the trimmed strip. The slot master and the plates
  are untouched.

## Limb overlaps measured (before; nothing changed yet)
SolidWorks interference detection, coincidence not counted, volumes in mm³:
| Pair | Preload (rest) | Load (full draw) |
|---|---|---|
| each limb ∩ its Top/BottomCylLimbRetainer | 135.05–135.07 | 342.32–344.17 |
| each limb ∩ its LimbCushion (TPU) | 30.85 | 17.72 |
| each limb ∩ its RearLimbHolder | 1.42–1.43 | 1.42–1.43 |
| BottomCylLimbRetainer-1 ∩ TopCylLimbRetainer-2 | 4260.06 | 4260.06 |

Depth at full draw, measured in the limb part frame from its inner face (R337.6 arc starting at x −58):
**0.81 mm** on the face at x ≈ −84. Corner points on the R2.5 edge rounds read up to 2.68 mm and are not face depth.
The TPU goes 0.396 mm into the outer face (R342.6) at x −66…−73.
**TopCylLimbRetainer-2 sits exactly on BottomCylLimbRetainer-1** (the same box, 4260 mm³ overlap), so limb-2 is clipped by
two retainers. It looks like a stray duplicate instance. The limb-retainer fix has to deal with it: suppress it in both
configurations, after checking that no mate depends on it.

## Saved files (session 3)
In `C:\Users\gabri\OneDrive\PX2\Assemblies\`: `A. Riser.SLDASM` (stray retainer suppressed in Preload and Load; Save3 OK,
0 errors, mtime changed) and `PX2.SLDASM`, saved twice. The first save was with PX2 opened in Preload (the Colorful
overrides of the Preload parts). The second was with PX2 opened in Load (the Load-only parts: the four Load limbs, the
three Load strings, the bolt and the fletch). Each time the Materials state was re-applied before saving. PX2 was saved
without a rebuild and without a configuration switch, so its saved positions are the ones on disk (checked: 0 components
moved between open and save). No part file was saved. The subassemblies other than A. Riser were left unsaved: opening
PX2 flagged them, but nothing in them changed. Backup before the session's first save:
`C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2026-12-14_CAD-TOUCH_run2_round3.zip` (orchestrator).

**Every file CAD-TOUCH saved (sessions 1-3):**
- Session 1: Components\RiserLeft, RiserRight, ExtLimbClamp, MirrorExtLimbClamp, CableKnob, IgliCoating, and
  Strings\LoadPrimaryString_ext, LoadCableP_ext, LoadCableM_ext, PreloadPrimaryString_ext, PreloadCableP_ext,
  PreloadCableM_ext.
- Session 2: Components\25mm Limb, 25mm Limb Preload.
- Session 3: Assemblies\A. Riser, PX2.

## Colourful display state (session 3)
Script and full list: `docs/cad_touch/colorful_graph.py`, `docs/cad_touch/colorful_pairs.json` (every touching pair with
both colours, and every component's colour).
- **Touching pairs:** pairs of resolved leaf parts whose world bounding boxes (`IComponent2.GetBox`, read in Load and in
  Preload) overlap or come within 0.1 mm. Every real contact has overlapping boxes, so this list holds every touching
  pair, plus some pairs that are only near each other. A colouring with no clash on this list therefore has no clash on
  the real contacts. 241 parts, 1373 pairs; RiserLeft/RiserRight have the most neighbours (89 at most).
- **Colouring:** DSATUR over a fixed 18-colour palette (red, blue, yellow, green, orange, purple, cyan, magenta, lime,
  brown, navy, pink, ...). It used 9. **Same-colour touching pairs: 0.**
- **Applied** as a colour override on each leaf part, set from the top assembly while "Colorful" was active. PX2's
  display states are not linked to configurations, so one state serves Preload and Load. The 159 old overrides were
  removed first. No subassembly carries an override, so each part shows its own colour. Read back: 232 parts in Preload
  and 234 in Load. Each is within 0.005 of its palette colour (SolidWorks stores 8-bit colour); none is wrong.
- **Other display states:** "Materials" had 0 component overrides before and has 0 after (read in Load and in Preload).
  PX2 was saved with Materials active, as before.

## Stray TopCylLimbRetainer-2 (session 3)
A ReferencePattern instance in A. Riser. Its box is (−284.93, 54.82, −13.25)…(−254.68, 85.08, 22.15) mm.
BottomCylLimbRetainer-1's is (−284.93, 54.82, −13.23)…(−254.68, 85.08, 22.15): the same part in the same place. No mate in
A. Riser references it. It was suppressed (`SetSuppression2(0)`) in Preload and in Load, and A. Riser was rebuilt in both:
0 feature errors, What's Wrong empty. The CAD read now finds TopCylLimbRetainer ×2 instead of ×3 (−11.50 g of CAD total).
The twin's crossbow mass already left it out (shot_dynamics `crossbow_mass_source`), so no sim number moves.

## Masses into the sims (session 3)
CAD read: `data/cad_sync/records/2026-12-14_cadtouch.json` (SolidWorks, read-only, PX2 opened from disk in Load and
rebuilt; 168 CAD files identical before and after; STEP copy `OneDrive\PX2\STEP\PX2_2026-12-14.STEP`). Masses are
CAD volume × library density (assumed).

**Every CAD-TOUCH change over 0.5 %, and what reads it:**

| part (instances) | change | read by | re-run |
|---|---|---|---|
| RiserLeft, RiserRight (1+1) | +4.07 % (93.26 → 97.06 g) | registry: no sim use (the riser FE uses its own 7075 card) | none needed; adds +7.60 g to the CAD total |
| ExtLimbClamp, MirrorExtLimbClamp (2+2) | +4.07 % (1.894 → 1.971 g), CoM unchanged | shot_energy / shot_dynamics tip mass (`tip_rest`, `tip_assembly_total`) | yes, below |
| CableKnob (2) | +4.07 % (0.796 → 0.829 g) | AS-SIZE-FE knob lip FE (solved at 7075-T6 already, geometry unchanged); not a moving mass | none needed |
| Load / Preload strings (6) | −2.5 % | a CAD cross-check only (the sims use STR-MODEL's cord mass per length) | none needed |
| IgliCoating (4) | −7.9 % vs the reference (1.611 → 1.483 g), CoM 6.0 mm (trimmed rear end) | drift carriage_gap (y range: unchanged), part map | none needed (recipe "none") |
| TopCylLimbRetainer (3 → 2 instances) | −11.50 g of the CAD total | nothing (crossbow mass already excludes it) | none |
| 25mm Limb, Preload (4+4) | +0.25 % / +0.07 % (below 0.5 %), CoM 0.52 / 0.42 mm | CAD cross-check only (the sims use their elastica) | listed only |

**Tip assembly (cad_sync `tip_mass` recipe, CAD now):** 69.44 → 69.79 g per side (A. Cam-1 and MirrorA. Cam-3, 26
parts). +0.154 g of that is the clamps (CAD-TOUCH) and +0.196 g is the cam (FE-1212's edit). The shot model's band is
55–70 g (assumed). PASS.

**Total crossbow mass:** this task's changes add +8.11 g (+0.43 % of shot_dynamics' 1880.79 g, below 0.5 %), so the
free-recoil numbers that use it move by −0.43 % at most. They were not re-run.

**Shot sims re-run, old vs new** (`docs/cad_touch/mass_rerun.py`, results `docs/cad_touch/mass_rerun_p2_sized.json`;
simulated). Old = the CAD-01 export as the twin reads it. New = the same export with the four outer tip clamps at 7075-T6.

Tip assembly in the model: 63.061 → 63.215 g per side (+0.24 %); aluminium part of it 24.147 → 24.302 g.
Build p2_sized (the twin's default); E_shot unchanged (15.056 J shot_energy, 15.154 J shot_dynamics).

| sim | bolt | v old m/s | v new m/s | change | efficiency old → new |
|---|---|---|---|---|---|
| shot_energy | 154 gr | 50.259 | 50.252 | −0.014 % | 0.8371 → 0.8369 |
| shot_energy | 250 gr | 41.019 | 41.014 | −0.010 % | 0.9052 → 0.9050 |
| shot_energy | 400 gr | 33.305 | 33.303 | −0.004 % | 0.9548 → 0.9547 |
| shot_dynamics | 154 gr | 49.102 | 49.094 | −0.017 % | 0.7938 → 0.7935 |
| shot_dynamics | 250 gr | 40.661 | 40.657 | −0.010 % | 0.8837 → 0.8835 |
| shot_dynamics | 400 gr | 33.092 | 33.091 | −0.005 % | 0.9365 → 0.9364 |

Negligible: the clamps add 0.154 g to a ~63 g tip. The defaults were not changed, because the twin's shot model reads the
2026-11-30 export, not this record (decision 14). p2_pick was not re-run in this session: each uncached build takes
about 13 min, and an earlier two-build run hit the 30-min cap. It has the same tip mass change, so the effect should be
of the same size. Command: `PYTHONPATH=. python docs/cad_touch/mass_rerun.py p2_pick`.

## Decisions
1. **Which parts are "7075 by design":** RiserLeft/Right (DESIGN_LOCK §2, Gabriel 12-09). ExtLimbClamp ×4 (AS-SIZE: tip
   clamp to 7075-T6; FE-KNOB solved it at 7075-T6). CableKnob (AS-SIZE-FE KNOB-7075; the DRY-PAST tables already quote
   the knob lip at 7075's 503 MPa). **Left at 6061:** PlateArm / PlateArm_ M. The FE-COCK spec line says 7075, but the
   FE-COCK solve and FE-HANDLE used 6061-T6, and no Gabriel decision makes them 7075, so changing them would change a
   verified margin basis without a decision. Also left at 6061 (the lock says so): retainers, limb holders, RiserClamp,
   plates, handles, BoltGuide, FrontLock, FrontSpacer, ArmSpacer. Alternatives: every aluminium part to 7075 (rejected:
   against the lock's explicit 6061 list).
2. **String material:** the project's existing card "Dyneema (UHMWPE fibre)" in `PX2 Materials.sldmat`, 975 kg/m³,
   E 110 GPa, source note "Dyneema SK fibre typical". That is the fibre, not the braid: the bow's sims use
   EA 222.5 kN from the string datasheet, not this card. Its built-in woven-fibre appearance is used as the string look.
   Alternative: a new braid card (rejected: no sourced braid density at hand, and it would change no sim).
3. **IgliCoating fix: trim the liner, not the plate.** The spec asks for the coating to change. The liner stops flush
   at the spacer's front face (touching, zero overlap). Alternative: a 0.5 mm recess in the spacer plate (rejected: it
   changes a machined load-path part to keep liner area that nothing slides on).
4. **Spacers:** no edit and no save. The material was already PLA black and the Materials display state shows the black
   material appearance.
5. **Limb fix not applied in session 1.** With rigid limbs, removing the 0.81 mm crown overlap moves each limb tip about
   2.7 mm and changes the CAD string geometry the twin reads. That needs its own careful session (Next steps).

6. **Limb fix (session 2): reshape the limb's drawn path near the root. Do not move the limb, and do not move or recut
   the retainer.** Alternatives measured or estimated:
   (a) shift the limb toward the pad (session 1's option a). Rejected: the holder flat is on the pad side, so the root
   would go 0.8 mm into the RearLimbHolder.
   (b) turn the limb about its root. Rejected: clearing the 0.344 mm crown preload needs 0.29° about the rear root end. That
   moves each tip, cam axle and cam about 1.4 mm (2.8 mm on the old shape), so the strings, which are fixed parts drawn
   for today's cam poses (STR-MODEL-CAD), would no longer fit them.
   (c) lower the retainer or the riser holes by 0.36 mm. Rejected: it removes the crown preload that DESIGN_LOCK calls
   intended and that LIMB-CROWN2's FE (f_R300e, −0.694 %) was solved with.
   (d) the local path change. Chosen: only the two limb parts change, nothing any sim reads moves, and the TPU takes the
   limb as Gabriel asked. Cost: the drawn limb departs from the old drawn path by up to 3.4 mm (Load) and 2.2 mm (Preload)
   between ys 60 and 154/203. It also has a short R65 / R124 return arc, which is a drawing radius, not a bending claim.
   The CAD limb is a drawing of the deflected limb. The sims use their own elastica.
   Within (d), rejoining nearer the root was tried and does not exist: with two or three arcs ending at ys 100 the only
   solution is the old path. The TPU squeeze is now 1.32 mm in the CAD, against the lock's 0.85 mm (0.35 + 0.50). That is
   because the R220 out-arc continues to ys 80–82, past the TPU, to clear the end of the crown. It is a drawing value, not
   a new preload. LIMB-CROWN keeps its 0.85–1.10 mm reading of the real pad.
7. **Twin: a drawing offset, not a sim change.** The sims clamp the limb rigidly at the clamp exit and never see the crown
   (`docs/fe/limb_crown/twin_compare.py`, LIMB-CROWN), so no sim result moves. The offset amplitude is the worst crown
   penetration over both builds (0.932 mm) plus 0.03 mm, as one fixed profile for every sample. Alternative: an
   amplitude per sample computed in the viewer from the retainer geometry. Rejected: the viewer computes no geometry
   (TWIN-7), and a fixed profile was checked at every sample.
8. **(Session 2) The stray TopCylLimbRetainer-2 is not suppressed yet.** Done in session 3, see 9. After the fix it no longer touches the limb (0 mm³), but it
   still overlaps BottomCylLimbRetainer-1 (4260 mm³). Suppressing it means saving A. Riser, and SolidWorks crashed before
   that could be checked. shot_dynamics already leaves its 8.535 g out. It is left for session 3.
9. **Stray retainer: suppress it rather than skip the pattern instance or delete it.** Suppression is set per
   configuration and can be undone. It leaves the pattern features and the other instances as they are. Deleting the
   instance or editing the pattern gives the same result and disturbs more, so both were rejected.
10. **"Touching" means bounding boxes within 0.1 mm, not SolidWorks interference detection over the whole assembly.**
   Interference detection with coincidence on 241 parts takes minutes per configuration on this PC. The pairs it finds
   are a subset of the box pairs, so the box list is the safe choice, and 9 colours were enough even on it.
   Alternative: interference pairs only. It gives fewer pairs and the same outcome, but is much slower.
11. **The Colorful colours were replaced, not kept.** The old 159 overrides left about 75 parts without a colour of
   their own and gave no guarantee that touching parts differ. Keeping them and patching would leave a mixed scheme.
   The old values are in this session's scratch read
   (`C:\Users\gabri\AppData\Local\Temp\px2_scratch\cadtouch_colorful_before.json`), and the round-3 backup holds them.
12. **PX2 was saved without rebuilding or switching configuration.** A rebuild re-solves A. Slider's flexible parts. In
   this session the nine SearNeedles moved 2.86 mm on a rebuild and 0.04 mm on one Load-Preload-Load round trip.
   Instead, PX2 was reopened from disk in each configuration (OpenDoc7 with the configuration name), so the saved
   positions stayed as they were. When re-solved, the needles turn as a ring about the roller axle. The ring centre
   B (−201.8643, 0, 0.6511) and radius 1.500 mm are identical in the reference and in this read, as CAD-SYNC2 found,
   so the needle positions were accepted as cosmetic.
13. **cad_sync reference: accept only what this task changed, and leave LeftCam.**
   - Accepted (`--by CAD-TOUCH`): RiserLeft, RiserRight, CableKnob, ExtLimbClamp, MirrorExtLimbClamp, the three Load
     strings, IgliCoating and 25mm Limb. Why each passes:
     - The risers and the strings are in the registry's no-sim-use list.
     - CableKnob and the tip clamps changed material only, to the 7075-T6 their FE (AS-SIZE-FE, FE-KNOB) was solved
       with. Their geometry is unchanged, so those FE results stand. The tip-mass recipe passes (69.79 g, band 55–70).
     - IgliCoating's recipe is "none needed".
     - The limbs moved 0.25 %, below 1 %.
   - Accepted as placement noise (`--by CAD-TOUCH-placement`): SearNeedle (the ring, see 12), M4x14 (spin about its own
     axis, 0.0000 mm), and ArmSpacer / PlateArm / PlateArm_ M / PlateMidarmV2 / PlateMidarmV2_M (≤ 0.0002 mm, ≤ 2.1e-6 rad).
   - **Not accepted:** LeftCam / MirrorLeftCam, 17.340 → 17.535 g (+1.13 %, CoM 0.587 mm). That is FE-1212's 12-13 cam
     edit (`data/cad_snapshots/2026-12-13_FE-1212_LeftCam.json`), not CAD-TOUCH's. Accepting it means switching the
     builds' cam record (TWIN-1C) and re-running the shot sims, which belongs to that edit's own follow-up.
   - So the guard still refuses the mesh refresh, and the twin's 3D mesh stays `px2_2026-12-12` for now. Alternative:
     accept the cam here to unblock the mesh. Rejected: it would accept another task's sim input without its
     re-validation.
14. **Shot re-run: change only the export rows of the parts this task changed.** The shot sims read the CAD-01 export
   (2026-11-30_v1). The four outer tip clamps are its only rows that CAD-TOUCH changed and that a sim reads as moving
   mass. Their mass and inertia were scaled by 2.81/2.70; the CoM is unchanged by a material change. Both twin builds
   were run on the old and on the changed export (`docs/cad_touch/mass_rerun.py`). Several other export rows are older
   than the current CAD, for other reasons (the 6061 cam row, which the builds already override with TWIN-1C's 7075
   cam). Bringing the whole export up to date would move sim numbers for reasons outside this task, so it was not done
   (see ideas).
15. **Session 4: the two CAD-TOUCH snapshot records classified as "not read yet"** in
   `data/cad_snapshots/classification.json` (merge failed with drift exit 3, STALE). They are change records; the twin
   takes the new masses through the cad_sync record `2026-12-14_cadtouch`, so drift needs no reader for them. Alternative:
   run drift with `--allow-stale`. Rejected: it hides the next unclassified CAD pass too.

## Next steps (after CAD-TOUCH)
- **Twin mesh refresh:** blocked only by LeftCam / MirrorLeftCam (+1.13 %, FE-1212's 12-13 cam edit). Once the cam is
  accepted by its owner (`python -m tools.cad_sync accept LeftCam MirrorLeftCam --by <task>` after switching the builds'
  `cam_mass_properties` to the new cam), run `python -m tools.cad_sync cosmetic --record
  data/cad_sync/records/2026-12-14_cadtouch.json` for the mesh set, part map and viewer check. The STEP is already
  exported (`PX2_2026-12-14.STEP`). After that, `python docs/cad_touch/twin_limb_overlap.py --offset` on the new mesh and
  `px2_twin/web/3d/test_limb_root_twin.py`. The overlays use the same `poseLimbPoints`, and the root (ys < 58) is
  unchanged, so no change is expected.
