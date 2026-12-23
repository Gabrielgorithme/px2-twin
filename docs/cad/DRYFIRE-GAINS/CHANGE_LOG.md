# DRYFIRE-GAINS: the dry-fire shape gains, in his CAD since 2026-12-23

**Applied 2026-12-23 11:25-11:50, 0 rebuild errors.** Backup: `C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-23_DRYFIRE-GAINS_run2.zip`.
Against it, 7 of 208 CAD files differ: the four parts below, `MirrorLimbClamp`, `LeftCam`, `MirrorLeftCam`. New hashes, volumes and dimensions
read from the saved files: `readback.json`. Assemblies `A. Handles`, `A. Cam`, `MirrorA. Cam`, `A. Riser` opened, rebuilt (0 errors, no broken mate) and
closed unsaved: they place the parts again when opened. `PX2.SLDASM` was not opened (it has crashed SolidWorks).

- `*_edit.replay.json`: the four rehearsed scripts replayed, each equal to its rehearsal.
- `MirrorLimbClamp`: rebuilt with `LimbClamp` open, 4474.171 -> 4502.793 mm3 (+28.62, as expected), saved.
- **Cams** (`cam_round.py`, tried on a copy first): new feature `Fillet_GrooveEnd_R02`, R0.2 on the cable groove's sharp end corner, the edge
  from (1.578, 10.876, -0.6) to (1.636, 11.275, -0.6). `LeftCam` 6311.711 -> 6311.718 mm3; `MirrorLeftCam` follows it (the round's face is there, same
  area 0.246 mm2). Old against new export: only metal added, 0.006 mm3, all of it in that corner. A separate feature because the edge exists only
  after the last bodies are combined. **CAM:** the round stands up to 0.2 mm below the z -0.6 plane, only right against the groove's end wall. A cutter
  whose rim is sharp would cut it off again: that rim needs a corner radius of 0.2 mm or more (0.1 at the very least).
- `knob_clearance.json`: screw head to cable 1.55 mm (1.26 before), to the Tensioner 2.05 (1.74), nothing else within 8 mm; tip 1.0 mm past
  the nut (1.4), full 5.0 mm of thread.

## The rehearsal on copies (Winder)

Each script stands alone: `cad_rehearse.py replay DRYFIRE-GAINS-DRAFT docs/cad/DRYFIRE-GAINS/<script>`.
All rehearsals: SolidWorks 33.5.0, zero rebuild errors, saved copy read back equal.

| Script | Part, source SHA-256 | Dimension, mm | Volume, mm3 | STEP before / after |
|---|---|---|---|---|
| `knob_edit.py` | CableKnob a726b21ec30795acde8eef479082d637b412912f87a2cd1a6e97018542c2f38c | `Near C'Sink Dia.@Sketch3` 12.6 -> 11.8 | 294.862 -> 328.770 | CableKnob_old / _k40 |
| `clamp_edit.py` | LimbClamp ae9f551fb6120de46c4c70da69873215f326db1af916741ccb41191e97f7f340 | `D1@Cut-Extrude1` 8.0 -> 8.5, `D1@Fillet1` R3 -> R8 | 4474.239 -> 4502.861 | LimbClamp_old / _g1 |
| `holder_edit.py` | RearLimbHolder 75bf09594fab2a283b16c04fe9ad801afaad44cbfe4335b46a06fff87a91c2b5 | `D1@Fillet3` R6 -> R5 | 10087.771 -> 10246.013 | RearLimbHolder_old / _o5 |
| `tensioner_edit.py` | Tensioner 02bd291f2461d8a727a26ab760f507c7a7e37af8a85daf1776105aa07bb451b7 | `D12@Sketch6` R3 -> R3.25 | 21310.371 -> 21312.323 | Tensioner_old / _c325 |

`MirrorLimbClamp` (b40f03b92ba9cad27a116dcf730595325f63823525666658d6c8eb5dce827182) is derived from `LimbClamp`: after the replay, open it,
rebuild and save it, and check it has the new volume (4474.171 mm3 before). Done, see above.
