# Audit ARMSPACER-FIELD #1 — PASS-WITH-NOTES
Run 2, 2026-12-23T14:55:36+01:00, branch `run2/ARMSPACER-FIELD`.

The acceptance is met: the field is solved on today's bar, the old one is archived, and `OLDER` in `tests/test_field_shape.py` is empty. I found no blockers.

- **Geometry:** the `ArmSpacer.SLDPRT` in OneDrive hashes 603f79a9, the same as the synced CAD record. The twin bar has a volume of 1099.8 mm3 and a top face of 50.1 mm2, which match the registered shape and the handoff.
- **Main result:** 105.4 N over about 50 mm2 is roughly 2.1 MPa of direct pressure. Local peaks of 2.25 to 2.66 MPa are therefore plausible, and u is about 0.01 on 276 MPa.
- **Cached solves:** I read these back and they reproduce the 2.66, 2.25, 2.57, 2.31 and 4.24 MPa values. The applied force and the reaction balance.
- **Tests:** `tests/test_fe_handle.py` passed 13 of 13 and `test_view_mesh.py` passed 5 of 5 with the bar's exemption removed.

I made one text fix in the handoff, described in the first note.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "The first recorded fact (2.66 MPa 'whole bar outside the pocket's sharp floor corner') also leaves out the 1 mm beside the clamped ends (clamp_skip 1.0). The raw nodal maximum on the clamped top edge is 7.1 MPa in 2192cd5bfa3fc648, a support artefact, u about 0.03. The handoff table row now says so (audit fix); the fact should carry the same words when recorded."},
    {"severity": "info", "text": "The 4.8 MPa pocket floor corner value comes from a discarded trial solve (cache c253e6521463425f, 4.77 MPa), not from the registered study, where that corner reaches 3.09 MPa. The handoff does not name the key. Immaterial at u 0.02."}
  ],
  "summary": "Checked the CAD hash and twin shape, read back the cached solves (2.66 / 2.25 MPa, forces balance), hand estimate 105 N / 50 mm2 = 2.1 MPa agrees; field replaced, old one archived, test exception gone, and test_fe_handle.py and test_view_mesh.py pass.\nPASS-WITH-NOTES, with one 'audit fix:' commit (860b3f56) changing one handoff line to say the clamped end edges are also left out of the whole-bar value."
}
```
