# Audit TWIN-CLEAN-UI #1 — PASS-WITH-NOTES
Run 2, 2026-12-14T02:53:42+01:00, branch `run2/TWIN-CLEAN-UI`.

**Verdict: PASS-WITH-NOTES.** Nothing here gives a wrong part, a wrong number or an unsafe mechanism, and no check was weakened.

- **Read-only paths:** nothing changed under `run2/`, `ops/`, `CLAUDE.md`, `.gitattributes` or `docs/established/`.
- **Tests:** each test edit only removes or adapts a check on a control that no longer exists, and quotes Gabriel's words. The new `test_va_boot.py` adds checks. The `test_perf` limits are unchanged, and so are the FE limits: 5e keeps its 3/255 limit, `programs_ok` keeps ≤ 5, and legend-true keeps `on_diff_255` ≤ 2.
- **Engineering look:** removed everywhere. Each realistic branch is the same code as before. Tone mapping (ACES, exposure 0.75), the default background `0x15181c`, the shadow opacity 0.3 and the selection glow 0.55 are unchanged.
- **Light background:** the page now draws the light background itself, with the same colour stops as the workstation's gradient (`#fbfcfd` to `#dde1e6`, `workstation.js:460-461`).
- **My own check on the view cube:** I worked out by hand, in frame B (+X is the shooting direction, Z up), which way is screen-right and screen-up for each of the six faces. All six match the cube's table (for example Front gives +Y to the right, Top gives −Y to the right with +X up). A click's direction is built the same way the cell is drawn, so each face label sends the camera to the view it names. This agrees with the builder's 12-click table.
- **Startup settings:** the startup probe reads values from the scene itself (the background texture's pixel and the mesh line colour actually drawn), not from the buttons.
- **Build picker:** the front page still redirects to `?build=DEFAULT_BUILD`, so `p2_sized` is what shows.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "fe_check.js 5e now disposes MidPlateV2's material after the legend-true probe so programs_ok stays <= 5. This is a legitimate cleanup of a program only the test compiles (the limit is unchanged), but it is an FE-check change beyond 'tests of removed controls'. It is recorded in Decisions 5 and Next steps, and future program-count failures should be read with it in mind.",
    "The colour-fingerprint table covers Light and Dark only. Black was not fingerprinted; its only change is dropping the engineering key, so the risk is low.",
    "The unlinked prototypes ws_v/b and ws_v/c keep an Engineering button that now does nothing (Decision 3). Remove it or archive those prototypes in a later cleanup.",
    "After a Top or Bottom cube click, a sliver of Back or Front also shows, because of the 0.002 tilt (2 mrad). This is cosmetic.",
    "render_checks.py: the step-16 shot names still say '16a_full_draw_engineering.png' although the look is realistic. This is a naming leftover."
  ],
  "summary": "Reviewed the full diff against the frozen acceptance: test edits only touch removed controls and keep every limit (perf, FE 5e 3/255, programs<=5); the realistic and FE material paths are unchanged; the cube's face orientation in frame B checks out by hand; the startup probe reads scene values; build picker removed with p2_sized as the default; no read-only paths touched. PASS-WITH-NOTES."
}
```
