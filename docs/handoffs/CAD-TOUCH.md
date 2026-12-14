# CAD-TOUCH: CAD touch-ups (Gabriel 12-13), sessions 1-2 of 3

## Plain summary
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
8. **The stray TopCylLimbRetainer-2 is not suppressed yet.** After the fix it no longer touches the limb (0 mm³), but it
   still overlaps BottomCylLimbRetainer-1 (4260 mm³). Suppressing it means saving A. Riser, and SolidWorks crashed before
   that could be checked. shot_dynamics already leaves its 8.535 g out. It is left for session 3.

## Next steps (session 3)
SolidWorks crashed at 04:52 (coordinator). Restart it and open `Assemblies\PX2.SLDASM`, which takes about 2 min.
The ~$ lock files under PX2/ are left over from the crash. Before every rebuild or save, run
`python -I C:/PX2work/main/run2/coord/mem_guard.py --once` and save only with >= 1.5 GB of free commit.
1. **Check the two saved limbs reopen clean:** `25mm Limb`, `25mm Limb Preload` (Sketch1 fully defined; tip hole
   (−273.678, 0) / (−279.654, 0)). Re-run the interference table above in both configurations to confirm.
2. **Stray TopCylLimbRetainer-2** (ReferencePattern instance in A. Riser): skip that pattern instance or suppress it in
   both configurations, after checking that no mate uses it. Then save A. Riser.
3. **Re-read the CAD into the twin** (`tools/cad_sync.py`, the `sw_export_and_read` path). Changes over 0.5 %: risers,
   tip clamps and knobs +4.07 %, strings −2.5 %, IgliCoating −7.0 % (session 1). Limbs are +0.25 % / +0.07 %, below 0.5 %,
   but list their COM shift (0.52 / 0.42 mm). Find the sims that use those masses with `git grep` on the cad_sync
   recipes `recipe_tip_mass` and `recipe_cam_mass`, total mass and balance, and shot_dynamics' moving mass (the tip clamps
   are in the A. Cam tip mass). Re-run them and show old vs new.
4. **Colourful display state:** colour every component by graph colouring over the touching pairs (interference with
   coincidence counted, plus GetBox overlap), using a fixed palette. Write only the "Colorful" state; the "Materials"
   state has no overrides. Switching display states takes about 3 min each way.
5. Then re-run `docs/cad_touch/twin_limb_overlap.py --offset` on the new mesh after the re-export, and the browser test
   `px2_twin/web/3d/test_limb_root_twin.py`. It was not run in session 2; the overlays use the same `poseLimbPoints`,
   so the patch-to-mesh distances should not change.
