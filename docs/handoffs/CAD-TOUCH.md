# CAD-TOUCH: CAD touch-ups (Gabriel 12-13), session 1 of 2+

## Plain summary
Session 1 did the material fixes and the IgliCoating clash in Gabriel's SolidWorks files. It also measured how the
limbs clip the retainers, but did not change the limbs yet.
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
- **Not done yet:** the limb fix, the re-read of the CAD into the twin and the re-run sims, and the Colourful display state.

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

## Next steps (session 2)
Commands: SolidWorks through the MCP (`sw_run_script`). The PX2 assembly may still be open in the Load configuration.
The snapshot JSON above holds every "before" number.
1. **Limb against the TPU, not the retainer.** Each limb is held by two coincident mates on its RearLimbHolder
   (limb-1: Coincident27/28 in Load, Coincident15/16 in Preload) plus a tangent to the riser
   (`LimbInnerEdge_Load` / `_Preload`). Its angle therefore comes from the root face, and the crown at part x −64…−85
   cuts its inner face. Options, smallest first:
   a. Shift each limb along its own +y (toward the pad) by the crown depth + 0.02 mm, by moving the root coincident to
      a distance mate. The root stays square, but the tip moves about 0.8 mm. TPU squeeze becomes about 1.2 mm.
   b. Turn it about the root by about 0.55° (tip about 2.7 mm).
   c. Change only the twin's drawing of the limb near the crown (no CAD tip movement). This does not meet "in the CAD".
   Before choosing, read how STR-MODEL-CAD / `tools/cad_sync.py` take the limb tip and cam axle from the CAD. If the tip
   moves, the draw-force sims move with it: report old vs new. Suppress the stray TopCylLimbRetainer-2.
   Measure with the interference code in this session (it is in the transcript; it measures depth in the limb part
   frame with inner face y = −340.1 + √(337.6² − (x+58)²) for −100 < x < −58). Note: setting `Transform2` on the nested
   limb does NOT move it for interference detection, so test poses on a copy, or by mates.
2. **Twin:** in the twin, measure the limb against the retainer and the TPU at every sample, then make the twin match.
3. **Re-read CAD into the twin** (`tools/cad_sync.py`). Every change in session 1 is over 0.5 % (risers +4.07 %, tip
   clamps +4.07 %, knobs +4.07 %, strings −2.5 %, IgliCoating −7.0 %). Find which sims use the riser / knob / clamp /
   string masses (total mass and balance; the shot dynamics uses the cams' inertia, which did not change), re-run them,
   and show old vs new.
4. **Colourful display state:** switching display states on PX2 takes about 3 min each way (255 components). Colour every
   component by a graph colouring over the interference/proximity pairs, with a fixed palette. Write only the Colourful
   state; the Materials state has no overrides today. Spacers in Colourful today: LimbClampSpacer-1/-2 grey
   (0.298); the mirror spacers and the strings have no colour.
