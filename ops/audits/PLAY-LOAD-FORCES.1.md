# Audit PLAY-LOAD-FORCES #1 — PASS-WITH-NOTES
Run 2, 2026-12-23T11:10:34+01:00, branch `run2/PLAY-LOAD-FORCES`.

The branch passes with notes. One frozen acceptance line is not met as written: while the hooks hold the string, Play's arrows run up to 5.0 % above the timeline's. The handoff says so openly, and it follows the recorded decision D4 in `TOY_DECISIONS.md`.

**What I checked myself**
- **Force balance, cocked:** 2 × 199.76 N × 0.92323 = 368.85 N, equal to the string force on the nut.
- **Arrows against the timeline**, recomputed from the builder's raw dumps:
  - Rest, cocked and trigger pull are within 0.05 %.
  - The shot's first 20 ms is within 0.67 %.
  - Ring-down has 6 of 116 samples over 1 %, at most 6.5 N.
- **Hooks gap:** I re-derived it from the cocking pack at each compared sample. It runs from +1.34 % to +4.98 % once the hooks carry about 6 N.
- **Bolt slide:** I re-ran the overlap check on the dumped meshes for 190, 250 and 400 gr at 15 heights. Only the guide is touched, by 0.006 mm, the same as when nocked.
- **Lever frame time:** the raw files match the handoff, with medians of 23.9 to 24.1 ms before and 23.6 to 24.0 ms after.
- **Skip flag:** the new `skipif(BROWSER is None)` is the same guard four existing tests in that file already use on `main`. No existing check changed, and no protected file was touched.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Timeline draw/latch phase (cycle_adapters.py): switch the cocking stroke from the nut-seat curve to the hooks curve, the separate fix TOY_DECISIONS D4 already names. While the hooks hold the string, the timeline shows up to 5.0 % less hook force than the hooks solve (371 against 390 N at carriage x -181.6) and up to 3.9 % less cable and string tension. That gap is the only reason this task's 1 % acceptance is not met on the hooks; the timeline is the side that reads low."},
    {"severity": "info", "text": "Frozen acceptance 'each arrow within 1 % of the timeline' is not met while the hooks hold the string (1.3 to 5.0 % on hook force). Accepted: D4 chose the hooks curve for Play, each arrow equals Play's own stated force to 1e-9, the test prints the gap instead of judging it, and the handoff reports it as not met."},
    {"severity": "info", "text": "During the hooks-to-nut hand-over (e.g. carriage x -181.1 and -179.2 moving away), the timeline draws nut-sear (about 610 to 618 N) and sear-trigger (about 205 to 208 N) and Play draws neither, even where Play shows 218 N of string on the nut. The handoff mentions only the split of the string force. Display gap over about 3 mm of carriage; the recorded facts do not claim this range."},
    {"severity": "info", "text": "The committed test checks the slide's overlap only against the hold arm and the guide, on the mid-plane and with an outline without vanes. The wider claim (all nearby parts, 15 heights, 3 bolt weights) rests on a scratch run, which I re-ran on its dumped meshes with the same result."},
    {"severity": "info", "text": "Test guard flag: the added skipif(BROWSER is None) is the same guard already on four tests of this file on main. No existing assert, tolerance or threshold changed."}
  ],
  "summary": "Checked the cocked force balance by hand (2 x 199.76 x 0.92323 = 368.85 N on the nut), recomputed arrow gaps from the raw dumps (0.05 % static, 0.67 % over the shot's first 20 ms, 1.3 to 5.0 % on the hooks), re-ran the slide overlap (guide only, 0.006 mm) and matched the frame times to their files (24 ms median before and after).\nThe three facts hold and no check was weakened; the hooks gap is disclosed and follows decision D4: PASS-WITH-NOTES."
}
```
