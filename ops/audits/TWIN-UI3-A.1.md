# Audit TWIN-UI3-A #1 — PASS-WITH-NOTES
Run 2, 2026-12-05T08:37:09+01:00, branch `run2/TWIN-UI3-A`.

**Verdict: PASS-WITH-NOTES.** Nothing in this branch can produce a wrong part, a wrong number or an unsafe mechanism.

- **Files touched:** the branch adds 9 files. Code is only in `px2_twin/web/3d/ws_v/a/`, plus the handoff and the three screenshots. Nothing changed under `run2/`, `ops/`, `CLAUDE.md`, `.gitattributes` or any shared viewer file.
- **Numbers:** `a.js` only does layout maths: leader positions, the free area between the panels, and the self-check counters. Every engineering number on screen comes from the unchanged shared `viewer.js` and `ws/workstation.js`.
- **Camera patch:** it is page-local and adds a three.js view offset. Picking, labels and presets use the same projection matrix, so they stay consistent.
- **Screenshots:** I looked at all three; no videos.
  - Desktop: 5 sections and 7 curves sit next to the 3D view. The headline and read-out values match the shared code's.
  - Focused trigger section: the section is large, the camera is on the Trigger cut-away, and the curves rail stays.
  - Phone at 375 px: header, 3D view, a row of read-outs you swipe, tabs and a sticky timeline.
- **Acceptance lines:** the handoff has the function map, what left the main screen, the design rules and `## Decisions`. Each decision is the least disruptive option and touches no margin or limit. The test keeps every id of `ws.html` except the two old layout containers.
- **Tests:** the orchestrator already ran the targeted tests and they passed. I did not re-run them because nothing pointed to a test being weakened or skipped.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Figure text inside the canvases stays at the shared 10-11 px, below the 13 px floor. The handoff says so; one font-scale option in ws/plot.js / sec2d.js would lift every variation.",
    "test_one_canvas_phone runs in a headless window of about 480 px, not 375 px. Only va_shots.py and the phone.png screenshot cover the real 375 px width.",
    "Phone: the read-out row is cut off at the right edge ('lim...'). It is a swipe row by design, but a fade or scroll hint would make that visible.",
    "Desktop at 1920 px: in the Cam and Pins panels some shared-code labels overlap each other ('limb tip / string Tp 167 N', the plate dimensions). This is the shared drawing code, unchanged by this branch."
  ],
  "summary": "Checked the diff: only new files in ws_v/a plus docs, no shared or protected file touched, and a.js computes no engineering value (layout and camera view offset only). Read the handoff and test logic and looked at all three screenshots against the acceptance lines: PASS-WITH-NOTES."
}
```
