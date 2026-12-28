# Audit POST-WAY-ROUND #1 — PASS-WITH-NOTES
Run 2, 2026-12-28T18:54:03+01:00, branch `run2/POST-WAY-ROUND`.

I found no blockers; the verdict is PASS-WITH-NOTES, with info notes only.

- **Strength:** I read every new solve row in `post_results.json`, and all of them match the handoff.
- **Loads:** The hand loads agree. The moved pin takes 1036 × 7.5 / 14.5 = 536 N, and the loaded pin goes from 1489 to 1487 N.
- **Fit and play:** Both scripts reproduce their committed json exactly.
- **Geometry:** The prepared riser solid has the R12.5 pocket wall, 3.8 mm high with a 0.3 chamfer, that the blocking relies on. That solid comes from the 27 December export. I did not open the CAD.
- **Scope:** No file under `run2/`, `ops/` or `CLAUDE.md` changed, and no test was touched.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "The solver's own pin reading at the moved hole is 437 N (508 N in the riser-web model), not 535 N: it averages shear over a coarse cut at the web face and is known to read low (1191 N against 1487 N by hand on the loaded pin). The applied push (1040 N at s 0) is right. Even scaled up by 535/437, the hole would read about 133 MPa, u 0.48, so nothing changes."},
    {"severity": "info", "text": "The before/after comparison uses about 0.9 mm elements at the loaded hole's mouth. It shows the change (206 to 206 MPa), not the absolute peak; the governing values remain RETAINER-FLAT's 213 MPa and 219 MPa tension, as the handoff says."},
    {"severity": "info", "text": "The pocket wall that blocks a wrong post was checked on the prepared riser solid (R12.5, 3.8 high plus a 0.3 chamfer) from the 27 December export, not on the live CAD. POSTS-SCREWS-CAD already has to read its values back first."}
  ],
  "summary": "Checked all new solve rows against the handoff, pin loads by hand (536 N moved, 1487 N loaded against 1489 before), the 1036 N push from crown.json, fit.py and play.py re-run with identical output, the pocket wall on the riser solid, and the left/right/top/bottom mirror logic.\nThe moved hole costs no strength, the wrong ways to fit a post are listed and blocked or marked, and the final size table is consistent: pass, info notes only."
}
```
