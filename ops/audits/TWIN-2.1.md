# Audit TWIN-2 #1 — PASS-WITH-NOTES
Run 2, 2026-12-04T02:05:33+01:00, branch `run2/TWIN-2`.

**Verdict: PASS-WITH-NOTES.** I found nothing that blocks.

**What I checked**
- **Scope:** the branch is one commit. It changes only files the plan assigns to TWIN-2 (nine files under `px2_twin/web/3d/` plus `docs/handoffs/TWIN-2.md`). Nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` changed.
- **Existing tests:** `test_viewer3d.py` only gained new tests at the end. The existing headless test still requires `res.pass`, and `res.pass` now also requires the new contract v1 self-test to pass, so that test got stricter, not weaker.
- **Numbers on screen:** each number is taken from the payload sample nearest the cursor (`viewer.js:619-667`). Only the drawing is blended between two samples, and only inside one segment (`playback.js`). The self-test fetches the payload a second time and compares the readouts to it at three samples (draw, trigger_pull and the unsimulated `stow.return_cocked`), including the text shown on the page.
- **Arrow scale:** each arrow is |F| × one scale. The legend arrow uses the same scale and the self-test compares the two. The Decisions arithmetic is right: 2000 N × 0.02 mm/N = 40 mm, and 2827, 6184 and 483 N come out at 57, 124 and 9.7 mm.
- **My own check:** I loaded the default payload (`cad_baseline`, n = 241, shapes on) myself.
  - At the end of draw the front slot normal is 2826.5 N and the string on the hooks is 483.3 N.
  - The front slot normal peaks at 6184.4 N in `latch.close` (sample 106). All three numbers match the handoff.
  - The unsimulated segments are exactly `stow.return_cocked`, `launch` and `after_shot`, as claimed.
  - `hand_on_lever` and `trigger_finger` are the two forces with no point or direction, matching the "value only" list.
- **Recorded facts:** the five facts the builder wants recorded match the code and the payload.

**Notes (none blocking)**
1. `checks/render_checks.py` still reads the old draft fields, so its trigger_pull and draw steps will fail on the v1 page. The handoff says so, but a follow-up task should be assigned before anything relies on it.
2. Inside `viewer.js`, the existing click-to-select self-test step now clicks a different pixel, one with no arrow on top. The Python test is unchanged and still checks the click selected the right part, but where the in-page step clicks was moved.
3. The default arrow scale of 0.02 mm/N is a display choice labelled as assumed. It only affects how the arrows look, not any physics or margin.
4. The decision to keep the draft adapter as the fallback is reasonable and the least disruptive option. Because of it, the page still calls `/api/run` before every `/api/cycle`.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "checks/render_checks.py still reads draft fields (S.run.sims, N_nut_sear_N) and will fail its trigger_pull/draw steps on the v1 page; disclosed in the handoff, needs an owner in a later task (TWIN-11 or a render-checks task).",
    "The in-page click-pick self-test step (viewer.js) now picks a pixel with no arrow on top; the Python assertion is unchanged, but the in-page step's click location was moved. Fine, recorded in Decisions.",
    "Default arrow scale 0.02 mm/N is a display choice correctly labelled assumed; no physics or margin depends on it.",
    "Draft adapter kept as fallback, so /api/run is still called before every /api/cycle; acceptable, documented (cache makes /api/cycle 2-3 s)."
  ],
  "summary": "Checked the diff (scope, no protected files, existing tests only appended to and the headless pass now also needs the v1 self-test), the nearest-sample readout and same-segment-only blend code, and the legend/arrow scale. Re-ran the default /api/cycle payload myself: 2826.5 N front slot normal and 483.3 N string at end of draw, 6184 N peak in latch.close, the unsimulated segments and the value-only forces all match the handoff. PASS-WITH-NOTES."
}
```
