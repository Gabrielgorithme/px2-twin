# Audit TWIN-FE-TIME #1 — PASS-WITH-NOTES
Run 2, 2026-12-15T16:52:40+01:00, branch `run2/TWIN-FE-TIME`.

I'm passing this branch with notes. The only new work since the last round is one test edit and a handoff update, and the test edit makes the check stricter rather than looser.

**What changed since the last round:** `tests/test_fe_riser.py` (decision 16) and `docs/handoffs/TWIN-FE-TIME.md`. Nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` changed anywhere on the branch.

**Is the test edit a weakening?** No. It now accepts a third field type, `superposition`, which the field format already defines (`VALID_SCALING_MODES` in `tools/fe/twin.py`). Fields of that type get new checks they didn't have before:
- exactly two basis solves, one on `limb_strain_pct` and one on `clamp_N`;
- each basis is a registered FE-RISER case with `ref_load_N` > 0;
- the field's own solve has reference weight 1 and the other has 0;
- `valid_u_max` > 0.

The old `linear` and `none` checks are all still there.

**Checked against the data.** The three superposition entries in `data/fe_fields/manifest.d/FE-RISER.json` (RearLimbHolder#1, RearLimbHolder#2, RiserLeft#1) each have their own shot solve on `clamp_N` (1608 N, weight 1.0) and their latched solve on `limb_strain_pct` (0.7328, weight 0.0). So the baked picture at reference weights is still the solve FE-RISER registered. I ran `tests/test_fe_riser.py -m "not slow"`: 13 passed, matching the handoff. The riser peak I rebuilt last round from the basis files (169.13 MPa) still holds, since the data and code haven't changed.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Decision 16 adds checks rather than removing them: superposition entries now face stricter basis checks, and linear/none keep every old one. The three entries in FE-RISER.json satisfy them, and test_fe_riser -m 'not slow' gave 13 passed when I ran it.",
    "On the limb_strain_pct basis, `ref_load_N` holds a strain in percent (0.7328), not a force in N. That is the existing format's convention, but the key name is misleading; a neutral name such as `ref_value` would read better.",
    "Carried over: the riser panel's 'Governing peak u' is the highest twin vertex, not the governing FE surface stress ('highest vertex u' would read better). Below the peak, the superposed riser field differs from the stored field by up to 4.6 MPa because the nodes are averaged in a different order; this affects display only.",
    "Carried over: the desktop fe_on_vs_off ratio and the fe_tex self-test's 600 s wait are flaky under PC load, on main as well. Making them steadier is for the coordinator."
  ],
  "summary": "Checked the delta since 68db6068 (decision 16 test edit and handoff): no protected path changed, the test edit adds checks, the manifest's superposition entries meet them, and I ran test_fe_riser (13 passed). The earlier hand rebuild of the riser shot field (169.13 MPa peak) still holds, so PASS-WITH-NOTES."
}
```
