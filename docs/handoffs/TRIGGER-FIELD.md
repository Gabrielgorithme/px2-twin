# TRIGGER-FIELD: the trigger's stress colours are solves of today's parts (halves u 0.49, block u 0.40, its roller contact u 0.84); a test catches the next stale field

## Result (session 1, 2026-12-23)
Status: ready.
Decided: one new solve of the three saved parts together; the right carriage plate takes PLATE-ROUNDS-CAD's solve; a shape check for every field.
- **Fields replaced:** TriggerLeft, TriggerRight, TriggerReleaseBlock, PlateSliderV3_M. All simulated. None is over 0.85 at its design load.
- **Most of the trigger's rise is load, not shape:** the R4 block raised the roller's push at the 600 N string from 380.3 to 420.4 N (+10.5 %).
  Per newton the halves went up 2.5 %, the block down 7 %.
- **TriggerRight now has its own solve.** Before, it was the left half mirrored, though the two differ by 3 % in volume.
- **Block contact:** 888 MPa, u 0.836 on 1063 MPa (0.014 under 0.85) at 600 N, two densities 0.5 % apart (893, 888 MPa); Hertz by hand 890 MPa. Simulated, plane strain.
- **New test** `tests/test_field_shape.py`: volume, area and inertia of each part shown, against the shape its field was solved on. Tried on
  the mesh set before the 12-22 edits, it names exactly the five parts edited that day, the 0.13 mm trigger trim among them.
- **One older field left: ArmSpacer** (bar shortened 1.4 mm since; u 0.01). The page's quiet marker says "older shape" on it. No queued task
  ends it; ARMSPACER-FIELD is proposed.
- Auditor first: `field_shapes.json` sources marked `mesh_set` with a note (knobs, risers, limbs), then the seats and load in `solve.py`.

## Numbers
Allowables: 460 MPa yield, 338 MPa fatigue (ledger #24); target u <= 0.85 (ledger #23). Files: `docs/fe/trig_field/results.json`, `contact.json`.

| Quantity | Old field | New field | Margin to 0.85 | Label |
|---|---|---|---|---|
| TriggerLeft, bend under the pocket, 600 N string | 200 MPa, u 0.43 | 227 MPa, u 0.49 | 0.36 | simulated, +2.7 % between two densities |
| TriggerRight, same place | 200 MPa, u 0.43 (mirrored left) | 227 MPa, u 0.49 | 0.36 | simulated, +0.3 % |
| Release block, dowel hole | 179 MPa, u 0.39 | 184 MPa, u 0.40 | 0.45 | simulated, +4.4 % |
| Halves / block at the 331 N string, on 338 MPa | - | 127 MPa, u 0.38 / 103 MPa, u 0.30 | 0.47 / 0.55 | scaled from the 600 N solve (linear), N_st 235.5 N |
| Roller on the block, 600 N, on 1063 MPa | 812 MPa, u 0.76 (hand, R6) | 888 MPa, u 0.836 | 0.014 to 0.85, 0.16 to 1 | simulated, contact, -0.5 % coarse to fine |
| PlateSliderV3_M, cocking, limb E 40 as in the field | 282 MPa | 305 MPa, u 0.90 on 338 | - | simulated, two densities (PLATE-ROUNDS-CAD) |
| same at the design limb, E 37 | - | 286 MPa, u 0.846 | 0.004 | same, `fe_rounds.json` |

- **The two block numbers are different checks.** 184 MPa is the metal round the dowel hole, 0.6 mm or more from the bonded seats and the load
  patch. The contact pressure under the roller is not in the colours; the block's marker says so when clicked.
- Inside that 0.6 mm the hole wall reads 221 MPa (u 0.48), +7.5 % between the densities: next to a bonded seat, a corner of the model.
- The bond makes the pocket share the load; TRIG-CHEEK-REJUDGE's contact model (cheek 188 MPa, u 0.41) stays the check of the dowel cheek.
- The plate's old 282 MPa left out a sharp corner reading 517 MPa; the 12-22 round removed it. At E 40, stiffer than the design limb, the
  field's reference reads 0.90; the twin scales it with the live hook force.
- Twin vertices sit within 0.06 mm of the block's FE mesh; on the halves up to 0.63 mm, on the finger-grip rounds where the stress is under 1 MPa.

### Where each field's shape came from (91 fields)
| Source | Fields of | Check |
|---|---|---|
| STEP of the part | trigger, plates, cams, sear, nut, Tensioner, clamps, retainers, limb holders | volume within 0.01 % of the CAD record |
| Twin mesh of an earlier set, unchanged since | OutPlate, both mid-plates, bush | same fingerprint |
| As above, with a caveat in the row | CableKnob (simplified model, 1 % more metal); risers (joined to retainers of an earlier shape) | same fingerprint |
| Beam model, no solid | 25mm Limb | only guards later changes |

### Test edits (old -> new)
| Test | Old | New |
|---|---|---|
| `test_fe_trig.py` | the three old case names, read from `FE-TRIG.json` | the new names, read from the registry |
| same, block peak | 179.4 MPa | 183.6 MPa, same 5 % |
| `test_fe_cock.py` | 7 studies | 6, PlateSliderV3_M replaced here |
| `test_view_mesh.py` | TriggerRight exempt from the position limits | exemption deleted, passes |

## Decisions
- 2026-12-23 Decided: solve in FE-TRIG's trigger pose and turn the field 0.80 deg onto the CAD's; why: its supports and seats stay as audited.
- 2026-12-23 Decided: N_st 420.4 N, not FE-TRIG's 380.3; why: it is the 600 N value for the block now in the CAD (TRIG-SELFHOLD).
- 2026-12-23 Decided: 331 N by scaling, no second solve; why: the model is linear.
- 2026-12-23 Decided: the shape check compares volume, area and inertia at 0.003 %; alternatives: distances (coarse meshes read up to 0.4 mm
  on correct shapes), volume alone (blind to a moved hole). Unchanged parts vary by 0.0006 % at most between mesh sets.
- 2026-12-23 Decided: the plate's field on 338 MPa, not 460; why: PLATE-ROUNDS-CAD judged it in fatigue, every cocking repeats the load.
- 2026-12-23 Decided: ArmSpacer marked, not re-solved; why: the spec keeps other parts' fields as they are, and it is at u 0.01.

## Next steps
None here. After a CAD resync: `python -m tools.fe.field_shape check` (how-to in `docs/fe/CALCULIX.md`).
Old fields: `data/fe_fields/_archive/TRIGGER-FIELD_superseded/`.
