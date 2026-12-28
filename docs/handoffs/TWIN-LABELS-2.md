# TWIN-LABELS-2: the shot notes say the limb modulus is measured, and the energy row's note gives both energies

## Result (session 1, 2026-12-28)
Status: ready.
- The notes take the limb label from the build (`LimbsStringsSpec.limb_E_label` in `px2_twin/core/schema.py`): "limb E 35 GPa, measured on a 25 x 5 blank; the 30 x 5 limb has no test of its own". Builds whose preset says assumed keep "limb E assumed (preset)".
- Used in the notes of shot_dynamics (provenance, energy basis), shot_energy (provenance, floor check), bolt and the build's seat summary. The hand-over, dry-fire ring-down and Play shot-pack notes say "as the build labels it" / "as the shot's own note labels it".
- Energy row: same label, place and value. Its click note now says all the energy in the limbs is counted, 1.05 J of it already there at rest, and that the shot gets what is above rest, 15.24 J with the string's stretch. The shot-energy numbers and Play's "bow above brace" row keep the old note.
- No number changed: p2_sized rebuilt, 233 621 numbers compared with the cached build `fb743a0b...`, none differs outside run timings.
- **Not seen passing:** the page test `px2_twin/web/3d/test_ranges.py` with its new assertions. It was stopped twice by my time limit (540 s, then 320 s) with no result; the first run was warming p2_pick, the second I did not diagnose. The note itself was checked in a headless browser on the real `ranges.js`, real ranges file and a cached p2_sized answer.
- **After the audit passes:** `shot_energy/sim.py` changed, so the audit registry flags it and `tests/test_validation.py::test_real_shot_energy_mesh_edit_drops_the_flag` is expected to fail until `data/validation.json` credits this task (`python -m px2_twin.core.validation record --task TWIN-LABELS-2 --commit <audited sha>`), as was done for STRETCH-ON in 8e95a94d.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Energy in the limbs at rest | 1.05 J | none | - | simulated | p2_sized build, `draw_force.brace.U_J` |
| Energy in the limbs, latched (release sample) | 15.94 J | none | - | simulated | p2_sized timeline |
| Shot energy above rest, limbs and string | 15.24 J | none | - | simulated | p2_sized build, `shot_dynamics.E_shot_J` |
| Limb modulus | 35 GPa (35.5 Instron, 32.4 by hand) | none | - | measured on a 25 x 5 blank | `docs/tests/limb_bending_2026-12-09.md` |

## Decisions
- 2026-12-28 Decided: the row's note explains both numbers; alternative a note of its own; why: shortest, no new element.
- 2026-12-28 Decided: no sim version bump; why: no number changes, and the build cache keys on the code itself.
- 2026-12-28 Decided: "Nothing here is measured" becomes "No shot has been measured or validated" on a build with a measured modulus; why: the old sentence would contradict the new label.
- 2026-12-28 Decided: the drift tool's explanation of E gets the 12-09 test as history; why: it still said the test was to come. Dated study scripts and their docstrings are left as records.
