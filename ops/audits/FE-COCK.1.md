# Audit FE-COCK #1 — PASS-WITH-NOTES
Run 2, 2026-12-09T04:16:03+01:00, branch `run2/FE-COCK`.

I re-checked FE-COCK's round-2 changes and they pass, with one note.

**What changed since the last round:** only the builder's two commits after the merge from main. Everything else in the latest diff came in with that merge.
- **OutPlateV2 and its mirror lose their display meshes.** The `dmesh_735e37d9621a` and `dmesh_40322c722653` files and their sidecar fields are deleted. The field JSONs now have `display_mesh: false` in both the manifest and the generator, `docs/fe/cocking/export_cock.py`. This matches how the PlateArm and PlateMidarmV2 fields already work.
- **The stress values are unchanged.** The per-vertex `.vm`/`.u` files are not in the diff. Both field JSONs still give a governing peak of 119.09 MPa (pivot bore, u 0.4315, mirror at ±y). The 14-vertex mask on the facet artefact of the rear slot flank is still there on the twin vertices. The note naming the converged 137.86 MPa / SF 2.00 STEP result as the governing peak is unchanged. Dropping the display mesh lowers no margin and changes no number.
- **The self-test edit is diagnostic only.** `fe_check.js` gains `res.phase_s` timing marks and nothing else; no limit, threshold or check changed. `tests/test_fe_cock.py` is not touched in this round.
- **Decision 12 in the handoff** is backed by its own measurement table. It says plainly that the ratio after the fix could not be re-measured because the PC was loaded, and it leaves the 300 s timeout and the 1.15 ratio limit alone. That holds up: with the display-mesh triangles removed, OutPlateV2 is drawn on the same twin vertices as main, so the claim rests on that.
- **Protected paths:** `git diff main...HEAD` changes nothing under `run2/` or `ops/`, and leaves `CLAUDE.md` and `.gitattributes` alone.
- **Re-export:** I ran `python -m tools.fe export-all`. It reported 0 exported, 21 skipped, and left the working tree clean.

The note: the sample-step ratio after the fix (limit 1.15) is still unmeasured. The next run of `test_fe_tex_browser_selftest` on an idle PC should record it.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": ["The 8c sample-step ratio after the fix is still unmeasured (both runs timed out under load, as decision 12 says); the next idle run of test_fe_tex_browser_selftest should record it to confirm the fix."],
  "summary": "Round 2: delta 7335058..HEAD removes only the OutPlateV2/mirror display meshes (display_mesh false in manifest and generator) and adds diagnostic timing marks in fe_check.js; field values, 119.09 MPa pivot-bore peak, masked flank and the 137.86 MPa governing note are unchanged; export-all gives 0 exported / 21 skipped with a clean tree; no protected path changed. PASS-WITH-NOTES."
}
```
