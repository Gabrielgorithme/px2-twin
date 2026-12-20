# Audit TOY-FE #1 — PASS-WITH-NOTES
Run 2, 2026-12-20T01:47:45+01:00, branch `run2/TOY-FE`.

I found no blockers on TOY-FE: verdict PASS-WITH-NOTES. I checked only the work added since the last attempt (decision 17) and did not re-run the targeted tests, since the orchestrator already passed them on HEAD.

- **No protected files touched:** nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` changes in the branch's own diff. The changes to `run2/` and `ops/` in the latest delta all come from merging `main`.
- **The new check list really is the old one:** the 12-14 plate's list (`SliderBody_MidPlateV2/px2_2026-12-14/_check/moving_5samples.f32`) is byte-for-byte the same as the pre-merge list this branch's self-test passed with. I compared the files directly.
- **The recorded fact is correct:**
  - The 12-14 list has 58,838 vertices, the same count as its display mesh, and is marked as mesh set `px2_2026-12-14`.
  - Main's list is unchanged on `px2_2026-12-17`, with 61,450 vertices.
  - The peak u values I read from the file (0.0039, 0.0766, 0.4071, 0.5169, 0.4739) match the JSON and the handoff, which marks them as simulated.
- **No check was weakened:** the browser self-test now compares the drawn mesh with the list for that same mesh, instead of a list from a different plate that could never match. The server returns "not found" when no list exists for a mesh set, so it never falls back to another plate's list. A new test covers this.
- **Build caches:** the wrapper script sits in `tools/` and leaves the generator in `px2_twin/twin/` unchanged, so the twin's build caches stay warm.
- **Only the display and test harness are affected:** nothing changes a governing number, a margin or a part.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "fe_check.js sends ?mesh_set= with an empty string when fe.catalog.mesh_set is missing; the server then answers 403 and the page's .json() on that error body would throw instead of giving a clear 'no list for this set' result. p2_pick sets mesh_set, so this does not happen today; a guard (skip the moving check with a reason when mesh_set is null) would be cleaner.",
    "The branch's check-list mechanism now depends on the variant's L1_cocking_MID_BR_pick_7075.json staying on px2_2026-12-14. When TWIN-FE-PICK's variant is regenerated, tools/fe_move_check_variant.py has to be run again. test_fe_check_list_keyed_on_mesh_set catches a vertex-count mismatch, but not a same-size re-solve with new values.",
    "Previous-round notes still apply (25 % moving-peak bound, beam: prefix link, decision 5)."
  ],
  "summary": "Checked decision 17 (the new work since the last attempt): no protected files changed; the 12-14 check list is byte-identical to the old list (cmp); vertex counts, mesh sets and peak u (0.0039 to 0.5169) match the files and the recorded fact; the server's 404 rule and the new test hold. The earlier work's port checks stand. Only the display and test harness are affected, no governing number: PASS-WITH-NOTES."
}
```
