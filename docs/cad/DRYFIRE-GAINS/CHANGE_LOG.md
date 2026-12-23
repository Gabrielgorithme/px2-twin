# DRYFIRE-GAINS: edit scripts, rehearsed on copies on Winder (2026-12-23)

Nothing here is in his CAD yet. Each script stands alone: `cad_rehearse.py replay DRYFIRE-GAINS-DRAFT docs/cad/DRYFIRE-GAINS/<script>`.
All rehearsals: SolidWorks 33.5.0, zero rebuild errors, saved copy read back equal.

| Script | Part, source SHA-256 | Dimension, mm | Volume, mm3 | STEP before / after |
|---|---|---|---|---|
| `knob_edit.py` | CableKnob a726b21ec30795acde8eef479082d637b412912f87a2cd1a6e97018542c2f38c | `Near C'Sink Dia.@Sketch3` 12.6 -> 11.8 | 294.862 -> 328.770 | CableKnob_old / _k40 |
| `clamp_edit.py` | LimbClamp ae9f551fb6120de46c4c70da69873215f326db1af916741ccb41191e97f7f340 | `D1@Cut-Extrude1` 8.0 -> 8.5, `D1@Fillet1` R3 -> R8 | 4474.239 -> 4502.861 | LimbClamp_old / _g1 |
| `holder_edit.py` | RearLimbHolder 75bf09594fab2a283b16c04fe9ad801afaad44cbfe4335b46a06fff87a91c2b5 | `D1@Fillet3` R6 -> R5 | 10087.771 -> 10246.013 | RearLimbHolder_old / _o5 |
| `tensioner_edit.py` | Tensioner 02bd291f2461d8a727a26ab760f507c7a7e37af8a85daf1776105aa07bb451b7 | `D12@Sketch6` R3 -> R3.25 | 21310.371 -> 21312.323 | Tensioner_old / _c325 |

`MirrorLimbClamp` (b40f03b92ba9cad27a116dcf730595325f63823525666658d6c8eb5dce827182) is derived from `LimbClamp`: after the replay, open it,
rebuild and save it, and check it has the new volume (4474.171 mm3 today). This was not rehearsed.
