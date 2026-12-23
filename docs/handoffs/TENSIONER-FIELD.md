# TENSIONER-FIELD: the twin shows his current Tensioner (nose R10) at knob (b): shot u 0.49, dry fire u 0.82, latched u 0.32

## Result (session 2, 2026-12-23)
Status: ready.
Decided: fields from TENSIONER-SLOT-NOSE's contact model, not TENSIONER-CORNER's solve: his `Tensioner.SLDPRT` is 02bd291f (nose R10,
hash checked against the 12-22 inventory), and the updated spec names it. CORNER's solve is of the part before that nose.
- **Three fields on mesh set px2_2026-12-22**, all simulated, one density: 190 gr shot 166 MPa, u 0.492 on 338; dry fire 3245 N
  377 MPa, u 0.819 on 460; latched 578 N 107.5 MPa, u 0.318 on 338. Shown peak = solved peak within 0.01 %.
- **3481 N was never solved on this shape**, so the dry-fire field is at 3245 N (EA 272), the highest solved. MARGIN-SWEEP gives
  about 413 MPa, **u 0.90** there, scaled: over the 0.85 target, under yield. Whether that load counts is Gabriel's (G3).
- **New solves:** SLOT-NOSE's mesh put twin vertices up to 0.66 mm from their tet (limit 0.5). The limit and its measure are
  untouched; the same model was solved with a finer mesh away from the joint: 0.12 mm.
- **`latched` is a new load:** the cable leaves at 25 deg, not 41, and gives the rear corner 1.7 x the shot's stress per newton, so
  scaling the shot field would have read low while cocked.
- Old three fields are in `_archive/TENSIONER-FIELD_superseded/`; `manifest.json` is unchanged. No stale Tensioner row in MARGIN-SWEEP.
- Both temporary 2.65 mm test exemptions are deleted; 0.5 mm applies again.
- Auditor first: the `not_converged` regions, `supersedes` in `manifest_entries`, the `peak_body` line in `map_to_twin`.

## Numbers
All `simulated`, one density, contact model; clamp 4.17 kN, friction 0.2, supports `assumed`. `docs/tens_resolve/slot_nose/field.json`.

| Field | Load | Peak | Where (B) | Allowable | u | SLOT-NOSE's own mesh | Rear corner here / converged |
|---|---|---|---|---|---|---|---|
| `shot_190gr_1349N_b` | 1349 N | 166 MPa | slot edge (-187.8, 40.5, 17.0) | 338 fatigue | 0.492 | 169 | 149 / 154 |
| `dry_fire_3245N_b` | 3245 N, EA 272 | 377 MPa | same | 460 yield | 0.819 | 385; 373 finer | 357 / 372 |
| `latched_578N_b` | 577.8 N | 107.5 MPa | rear corner (-219.0, 11.8, 18.8) | 338 fatigue | 0.318 | - | 107.5 / not solved |

The rear corner reads 3 to 4 % low against its own converged solve (114.5 MPa/kN); it governs neither the shot nor the dry fire.

| Check | Value | Limit |
|---|---|---|
| Shown against solved peak, three fields | 0.006 / 0.008 / 0.000 % | 0.1 % |
| Twin vertex to FE, largest | 0.115 / 0.115 / 0.118 mm | 0.5 mm |

| Test edit | Old | New |
|---|---|---|
| `test_fe_bow.py`, case names | the three old-shape fields | the three above, no others |
| same, allowable | 460 on all | 338 shot and latched, 460 dry fire (ledger #24) |
| `test_fe_bow.py`, `test_fe_export.py` | 2.65 mm Tensioner exemption | deleted, 0.5 mm |
| `test_fe_bow.py` | - | added: key, load and peak equal `field.json`; shown peak within 0.1 % |
| `tools/fe/test_fe.py` | - | added: `supersedes` retires a study, refuses an unknown one |

**Marked "not judged" (shown on click):** shot and dry fire, the slot's upper rim under the clamped knob (224 / 331 MPa on the
top face): a contact edge, as TENSIONER-SLOT-CONTACT ruled. Latched, the whole knob joint: 131 MPa off the rims against 127 with no
cable, so it is the screw's steady clamp; its rims read 168 and 180 MPa (u 0.53 on 338 if they were judged).

**Limit of the display:** contact solves do not scale. Off its own load the twin scales each field by the live cable load and marks it
approximate (existing rule). The clamp's steady stress round the slot does not fade with the cable, so at low loads it reads low there.

## Decisions
- 2026-12-22 Decided: no wider 0.5 mm limit and no `allow_cad_mismatch`; why: that weakens a check at the governing spot.
- 2026-12-23 Decided: the contact model instead of CORNER's linear one; why: it is the current shape, and the slot edge governs.
- 2026-12-23 Decided: re-solve with a finer mesh; alternative: change how the exporter measures distance (the true surface gap was
  0.16 mm); why: a check is not redefined to pass.
- 2026-12-23 Decided: one extra solve for the latched direction; alternative: the shot field scaled; why: 1.7 x per newton at the corner.
- 2026-12-23 Decided: latched on 338, not 460; why: every shot repeats that load.
- 2026-12-23 Decided: `supersedes` in `manifest.d`; alternative: delete the entries from `manifest.json`; why: the spec says not to change it.
- 2026-12-23 Decided: MARGIN-SWEEP keeps SLOT-NOSE's 169 / 385 MPa; why: the higher values, already audited.
- 2026-12-23 Decided: the exporter reads the exported body's own peak when the solve's peak is on another body (here the steel screw);
  no other registered study has that, so no other field changes.

## Next steps
None for this task. A solve at 3481 N on this shape would replace the scaled 0.90, if Gabriel's G3 makes that load count.
