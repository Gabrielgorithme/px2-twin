# Audit TOY-2D #1 — PASS-WITH-NOTES
Run 2, 2026-12-18T14:07:42+01:00, branch `run2/TOY-2D`.

**Verdict: PASS-WITH-NOTES.** Nothing on `run2/TOY-2D` would give a wrong part, a wrong number or an unsafe mechanism. Two small gaps go in the notes.

- **Protected files:** the branch changes nothing under `run2/`, `ops/`, `docs/established/`, `CLAUDE.md` or `.gitattributes`, and `test_ws2d.py` is untouched.
- **The diff:** I read all of it. Play draws through one new hook, and the Play code (`ws/play2d.js`) loads only when Play starts. The timeline's cursor and strip scrubbing are blocked while Play is on, and leaving Play puts the latch and shot plots back to their timeline settings. The values drawn come from Play's live state, its live effort block and the pack records. The only new numbers are drawing and display ones: the trail cap, the conversion of seconds to milliseconds, and curve sampling for the plot background.
- **Tests:** the 0.01 mm and 0.01 deg limits are real checks; a pose outside them fails the test. The counter test uses a DOM observer and a patched plot redraw, so it counts real redraws and added elements. No check was weakened.
- **Pose check, from `audit_out/toy_2d_report.json`:** 16 or 17 poses per state across all 11 states. The worst difference is 3.7e-14 mm and 0 deg, so the first recorded fact holds.
- **Frame counters:** 0 base redraws and 0 added elements over 40 frames, with 166 section redraws. These match the handoff, so the second recorded fact holds.
- **My own sanity check:**
  - Snap-back: the hand dot reads 0 N at 67.5 mm while the static pull curve there is 37.8 N, as expected for a released lever.
  - Shot: limb strain during the shot is 0.4–0.7 % below the slow-pull curve at the same nock draw (0.7287 vs 0.7315 % at 138.6 mm). That is a small, plausible dynamic lag.
  - The two strain points rise faster than the draw does, consistent with a stiffening limb.
- **Decisions:** none of the 13 lowers a margin or a limit. Withholding the shot's draw-force dot, instead of deriving a value the shot sim doesn't record, is the cautious choice.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "The pins section is never compared against the 3D view: it is off screen in layout a in all 11 states, and layout b only checks tiles. The acceptance line names 'pin'. It draws the same carriage/cushion poses from the same live sample that the carriage section matches to 3.7e-14 mm, so the risk is nil, but a future test could check it in a layout that shows it.",
    "The handoff says '16-17 part poses per state over 6 views'. The report shows 5 views compared (trigger, carriage, cam, top, linkage), with pins skipped. Wording only; the recorded fact itself (16-17 parts per state) is correct.",
    "Section2D.begin() records the poses read from the sample at the start of each draw, not the pixel placement. That is enough here because every section places its parts from exactly those poses, but it is a pose-source check, not a rendered-geometry check."
  ],
  "summary": "Read the full diff (hook, play2d.js, guards, plot trails, pose record), checked that the test enforces the 0.01 mm / 0.01 deg and zero-rebuild limits without weakening, and checked both recorded facts against audit_out/toy_2d_report.json (worst 3.7e-14 mm / 0 deg, 0 added, 0 base, 166 section draws); hand-checked the snap-back and shot strain numbers. PASS-WITH-NOTES: the pins view is not covered by the pose comparison, and one wording fix in the handoff."
}
```
