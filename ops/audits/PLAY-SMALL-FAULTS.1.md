# Audit PLAY-SMALL-FAULTS #1 — PASS-WITH-NOTES
Run 2, 2026-12-23T17:29:15+01:00, branch `run2/PLAY-SMALL-FAULTS`.

The work passes: both acceptance points hold, the frozen limits are untouched, and I found nothing that blocks the merge.

- **Test guard flags:** all three `skipif(BROWSER is None)` marks sit on new tests. They are the same gate the other browser tests use, so nothing existing was weakened.
- **Limb mesh:** I loaded both builds in a headless page.
  - Each `p2_pick` limb goes from 1117 to 1353 vertices, with 0 open edges.
  - Each `p2_pick` limb draws its stress field at the matching vertex count (1353).
  - `p2_sized` is not split.
- **Hand check on the 0.55 mm:** a 50.2 mm flat facet on a 5 mm limb at 0.77 % strain sags at most about 0.97 mm. Halving it twice divides that by 16, to about 0.06 mm. The reported 0.555 mm falling to 0.048 mm fits.
- **Stress programs:** three are held on both builds once the colours are on, which matches the recorded fact.
- **Cable row:** the self-test comparison did change. The contract check stays at 1e-9 mm on the cable post, and a new 1e-9 mm check covers the drawn start at the knob eye. The builder disclosed this, and it follows the 12-11 knob-eye decision cited in the code, so I don't count it as a weakened check.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Coordinator to confirm the cable row edit in px2_twin/web/3d/viewer.js selftestAnim (handoff Decision 3): the contract comparison now uses the kept cable post (tb.simPost) instead of the drawn start, because the cable has been drawn from the knob eye's throat since TWIN-FIX4 (12-11). The 1e-9 mm limit is unchanged and a throat check at 1e-9 mm is added. The audit finds it justified, but updating an obsolete check is the coordinator's decision under the lock."},
    {"severity": "info", "text": "test_fe_tex.py::test_fe_tex_browser_selftest was not completed by the builder or by this audit. By reading, its program limits (4 and 5) hold with the 3 programs counted here on p2_pick; the full suite must give the verdict."},
    {"severity": "info", "text": "test_anim_selftest_passes is marked slow, so quick merge runs skip it. The periodic full suite and the targeted runs execute it, as the spec asked."}
  ],
  "summary": "Read the whole diff and loaded both builds in a headless page: p2_pick limbs 1117 to 1353 vertices, 0 open edges, stress fields drawn at the matching count, p2_sized unsplit, 3 stress programs held on each; a sagitta estimate agrees with 0.555 to 0.048 mm.\nThe 0.5 mm, 10-part and 4-program limits are unchanged, the new skipifs are the usual browser gate, and the disclosed cable-row edit keeps its tolerance and adds a check: PASS-WITH-NOTES."
}
```
