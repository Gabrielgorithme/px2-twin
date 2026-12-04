# Audit TWIN-11 #1 — PASS-WITH-NOTES
Run 2, 2026-12-04T17:11:13+01:00, branch `run2/TWIN-11`.

The audit is finished; here is the verdict.

**Verdict: PASS-WITH-NOTES.** Nothing in the branch produces a wrong part, a wrong number or an unsafe mechanism.

- **Protected files:** the branch changes nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`.
- **Tests not weakened:** in the four existing viewer test files, only the setup changed. Each test now uses the one shared server and `dump_dom` (which shuts the browser down properly) instead of starting its own server. The assertions, browser limits (240/400/500 s) and virtual-time budgets are the same as on `main`. The only new skips are for a missing `main` branch or a missing Edge/Chrome.
- **Render checks:** both result files say `pass: true`, with every step green (18 entries: steps 01–17 plus 04b), at 1600×1000 and at 390×844, on the d3d11 backend.
- **Frame time:** the numbers in `docs/handoffs/TWIN-11.md` match the render-check result files: 6.0 / 35.6 ms on desktop and 5.4 / 25.3 ms at 390 px. They are honestly labelled as measured, one run each.
- **Screenshots:** 16 files, all under 1 MB (largest 497 kB).
- **Hand check:** the ease in `polish.js:40` gives 0.0625, 0.5 and 0.9375 at t = 0.25, 0.5 and 0.75, as the handoff states.
- **Recorded facts:** "471 s, 52 passed" matches the handoff's table, and so does the "superseded" note (784 s, one server per test file).
- **Decisions 1–7:** none of them touches a margin or one of Gabriel's limits.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Handoff names run2/specs/TWIN-UI.md as the owner of layout/HUD/phone/lighting after the coordinator's 12-04 scope change, but that file is not on this branch; the phone layout is built and passes at 390x844 anyway, so acceptance is met.",
    "Handoff says 'render checks 17 / 17 PASS'; the result files list 18 entries (steps 01-17 plus 04b), and the shutdown section says 18/18. Make the count consistent.",
    "The frame-time numbers come from one run each with the CPU 49-65 % busy from other work; the moving-camera figures will be noisy. They are labelled as measured, which is correct.",
    "The app's default preset is hard-coded in view_switch.js (APP_DEFAULT_PRESET = frozen_2026_11_29). If app.js's default changes, the 3D button will quietly stop opening p2_pick."
  ],
  "summary": "Checked the full diff (no protected files touched, test assertions and limits unchanged, skips only for a missing environment), both render-check result files (all steps pass at 1600x1000 and 390x844), the handoff's frame times against those files, screenshot sizes, the recorded 471 s / 52 passed fact, and the ease curve by hand. Verdict: PASS-WITH-NOTES."
}
```
