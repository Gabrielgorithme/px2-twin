# Audit FE-EXPORT #1 — PASS-WITH-NOTES
Run 2, 2026-12-09T18:37:09+01:00, branch `run2/FE-EXPORT`.

**Verdict: PASS-WITH-NOTES.** Nothing here would give a wrong part, a wrong governing number or an unsafe mechanism. Two acceptance lines are not met word for word (the MidPlate study key and "dmesh for every part"), but in both cases the branch's own measurements back the change.

**What I checked myself:**
- **Protected files:** nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` changed.
- **No stale fields:** the default mesh set is `px2_2026-12-07_final`. All 90 field files carry its `glb_sha256` (0 stale), and each lists `max_vertex_to_fe_mm`.
- **The d1c49 claim (Decision 1):** I measured the cached FE surface against the final MidPlateV2. d1c49 sits up to 1.306 mm off, with 366 of 11,375 nodes over 0.1 mm, exactly as the handoff says. The re-solve `0be9d` sits at 0.000 mm. So refusing d1c49 and re-solving was the correct call.
- **The rigid shifts (Decisions 3 and 4):** comparing 12-04 to final vertices, LeftCam moved (-0.004612, -0.049785, +0.083074) mm, MirrorLeftCam the same with -0.050209 in y, and CableKnob (-2.30943, +10.82231, 0.000088) mm. Spread is under 8e-6 mm in every case, matching the recorded `translate_B`.
- **Tensioner and LimbClamp:** max vertex-to-FE is 0.442–0.446 mm (Tensioner) and 0.092–0.105 mm (LimbClamp), both under the 0.5 mm re-map limit. Each field's peak lands within one element and within 0.02 %.
- **MidPlate sanity check:** the peak is 115.3 MPa against 455 MPa, a utilisation of 0.253. The handoff says it is not converged, and that is recorded honestly. Even another ~10 % per halving leaves it far below 1.
- **Test edits:** these are re-pins to the new study, plus one stricter check (Tensioner now ≤ 0.5 mm instead of flagged as a mismatch). The one loosened check is covered in the notes.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Acceptance 'dmesh for every part' is not met literally: only MidPlateV2 x2 and NutV2 carry display meshes (Decision 12, FE-TEX sample-step ratio 1.51 vs 1.15 limit with the 13 extra). The choice is reasonable and recorded, but the handoff's Next steps line 'the acceptance lines are met' overstates it; it should say dmesh is on where the FE-TEX budget allows, with the other failing checks written in each display_mesh_note.",
    "Acceptance named d1c49d1a973acd20 for MidPlateV2; the branch uses 0be9d9e03202f3f8. Auditor re-measured that d1c49's FE surface is 1.306 mm off the final plate (366 nodes > 0.1 mm) and 0be9d's is 0.000 mm, so Decision 1 holds.",
    "Decision 11 loosens tests/test_fe_dmesh.py: the lite display level no longer has to show the governing peak within 0.1 % (it reads 102.3 of 115.26 MPa, -11.2 %, because the peak is on a C3D10 mid-side node). The legend and the full level still carry the exact value, so no margin changes. A later task could add the peak's mid-side node, or flag the lite level as under-reading.",
    "The MidPlateV2 governing peak of 115.3 MPa is not converged (81.3 / 104.5 / 115.3 MPa, +9.3 % on the last halving, at the CAD groove edge). This is recorded in the accuracy note and does not matter at u 0.253. d1c49's drawn groove converged at 76.8 MPa: the final CAD groove edge is the sharper feature.",
    "Decision 4 says the cam group has the 'same tessellation', but LimbClamp has 716 vertices on 12-04 and 820 on final (MirrorLimbClamp1_Lower 722 -> 826). The shift was verified on LeftCam and MirrorLeftCam only. The LimbClamp fields still map with max 0.092-0.105 mm and pass the peak check, so no number changes; only the wording is wrong.",
    "Decision 2 records peak memory of 3.6-4.1 GB, over the ~3 GB per-script guideline."
  ],
  "summary": "Checked: protected paths, 90 fields 0 stale on 7dd9b1d6, d1c49 vs final MidPlate offset (1.306 mm / 366 nodes, matches), cam and knob rigid shifts from the GLBs, Tensioner/LimbClamp vertex-to-FE <= 0.446 mm, MidPlate u 0.253, test diffs. PASS-WITH-NOTES: the only gaps are overstated 'acceptance met' wording on dmesh coverage and a loosened display-only lite-peak test, neither affecting a number or a part."
}
```
