# Audit FE-TEST-1219 #1 — PASS-WITH-NOTES
Run 2, 2026-12-19T22:27:17+01:00, branch `run2/FE-TEST-1219`.

The branch passes with notes. Nothing found would give a wrong part, a wrong governing number or an unsafe mechanism.

- **Mid-plate masking test:** the only changes are `mesh_set="px2_2026-12-07_final"` on the one `part_mesh`, the two `map_to_twin` and the four `export_all` calls, plus a comment with Gabriel's 12-12 quote. No assertion or limit changed.
- **Branch's own changes:** nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`. `ops/audits/MAINRED-1219.1.md` only shows up in the two-dot diff because main gained it after the branch point. The Sear and TriggerReleaseBlock fields were not touched. The `test_fe_move.py` change came in with the MAINRED merge, which is already on main.
- **Field check:** I ran `test_fe_field_demo_export` once. It stops at `Sear/L2_latched_600N_mu030_4140` (`assert 0 >= 1`). My own loop over every field, using the test's checks except the vertex-count one, fails only on Sear. Both MidPlate2 fields show 196 matching points, max diff 0.02 % and both peak checks true. TriggerReleaseBlock is on px2_2026-12-17 with 6 matching points and passes under its approximate tag.
- **MidPlate2 numbers:** every builder fact matches the file it names: 108.99 MPa, −0.07 %, u 0.3949, the key, the masking ball and the twin peak of 92.76 MPa. The plate's quoted governing value (nut bore, 130.88 MPa) is untouched.
- **My sanity checks:**
  - The arithmetic holds: 108.99/276 = 0.395, (108.99 − 109.07)/109.07 = −0.07 %, and 92.76/276 = 0.336.
  - At 0.4 mm the round-edged solve (109.30 MPa) agrees with the faceted solves (109.7 / 110.57 MPa) and is within 3.3 % of the 12-07 solve (112.75 MPa). That fits the claim that the faceted arc's kinks are a weak singularity and the round-edged number is the real one.
  - The masked fillet sits at u 0.395, below the governing 0.474, so no safety margin moves. No file still points at the old FE-mesh overlay files.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Acceptance line 2 (TriggerReleaseBlock re-export to >= 20 points) was not done: the coordinator dropped it on 12-19 at 19:05. The field is on px2_2026-12-17 and passes test_fe_field_demo_export unchanged under Gabriel's own approximate tag. That tag was committed 12-08 (c104ee1b, 'Gabriel 12-08 option a'), not 12-13 as the handoff says; fix the date.",
    "Established fact 2 mixes two solves: 117.95/129.31 MPa are eb5c68178bcfcd24 at h 0.16/0.08, and 139.40 is c9d8dfe195bfe6b2 at h 0.04 (that run's h 0.08 value is 130.42). Not material, but name both keys or give one series.",
    "The fillet masking ball is centred on the arc with r 2.3 mm, so it covers about 4.6 mm of the 5.5 mm quarter arc, not the 'whole arc' the manifest 'where' text says. Not material: the rest of the arc is below the converged 108.99 MPa.",
    "The round-edged STEP leaves out the stop boss (33 mm away on a free edge). Its effect on the fillet was argued (Saint-Venant) but not computed. Acceptable at u 0.395, but it is recorded as an assumption.",
    "docs/cards/FE-TEST-1219_midplate2.png and _status.png are superseded and left in the repo. Consider moving them to _archive/ later."
  ],
  "summary": "Checked the test diff (only the mesh_set args and the quote comment), the branch-only file list, every recorded MidPlate2 number against fe_handle_results.json, manifest.d and the field json, and the arithmetic. I ran test_fe_field_demo_export once (it fails on Sear) and a per-field loop that fails on Sear only, and compared the faceted and round-edged solves at 0.4 mm with the 12-07 solve. PASS-WITH-NOTES: TriggerReleaseBlock was left as dropped by the coordinator and passes under Gabriel's 12-08 approximate tag; the remaining notes are labelling."
}
```
