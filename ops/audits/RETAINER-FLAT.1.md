# Audit RETAINER-FLAT #1 — PASS-WITH-NOTES
Run 2, 2026-12-28T17:30:49+01:00, branch `run2/RETAINER-FLAT`.

I pass this with notes: the sharp-floor blocker is closed, and nothing I checked changes the shape, a margin or what gets built.

- **Previous blocker:** the hole floor now has an R0.5 corner in "What to draw". `hole()` reads the whole floor corner. At the final depth, two solves give 166 and 160 MPa von Mises there (u 0.60) and 200 and 199 MPa tension.
- **Independent read of the governing solve (`310b142c`):** over the whole post, the highest von Mises is 212.5 MPa and the highest tension 218.3 MPa, both at the hole mouth. No worse spot was missed.
- **Load check:** contact pressure on the two pins sums to 1529 and 132 N. A hand moment balance gives 1489 and 51 N, about 3 % apart on the loaded pin.
- **Geometry:** the outline angle, tangency and wall thicknesses in the table agree with my hand calculation.
- **Gabriel's yes:** his acceptance of the mark is in the lock on `main` (`run2/lock/2_build.md`, 12-28).
- **Tests and protected files:** no check was weakened, and nothing under `run2/` or `ops/` changed. The four submodel and interpolation tests in `tools/fe/test_fe.py` pass.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Pins, when they are cut (BOW-EDITS-CAD / shop list): aim for ends rounded R0.3 and a straight side of 12.9 to 13.1 mm, not the 12.6 lower bound with R0.5 ends. The pin floats up to 0.3 mm endways. The solves have the straight side ending at z 6.3, which covers an R0.3 pin that has dropped (13.0 straight, about 0.18 mm of travel). An R0.5 pin dropped onto the floor ends near z 6.0 in one post, about 0.3 mm less hold than solved. The hole's mouth hardly changes (first-depth solves, straight end at z 6.2: 210 to 213 MPa), but the mark Gabriel accepted could be larger than the one he was told about."},
    {"severity": "info", "text": "The recorded foot stress of 205 MPa (2e849622) comes from the 4.3 mm deep hole, not the final 4.6. The final-depth solve 310b142c reads 172 MPa there on a coarser foot mesh, so the recorded value is on the safe side."},
    {"severity": "info", "text": "run_post.pin_loads reads the loaded pin at about 1194 N in 310b142c. Integrating the contact pressure gives 1529 N on it and 132 N on the other, against 1489 and 51 N by hand. The 'pins' rows in post_results.json are low and should not be quoted; the handoff uses the hand value."},
    {"severity": "info", "text": "At the final depth the mouth has the same element size in both solves, so its convergence rests on the 4.3 mm pair (214 / 216 MPa). The handoff says so."}
  ],
  "summary": "Previous blocker closed: R0.5 floor in the drawing table, whole floor corner read, 166/160 MPa von Mises and 200/199 MPa tension on two solves. My own read of 310b142c finds no worse spot in the post (212.5 MPa von Mises, 218.3 MPa tension, both at the mouth), pin forces match a hand moment balance within about 3 %, and drawn outline and walls check by hand.\nGabriel's yes to the mark is in the lock on main, no check was weakened, 4 submodel and interpolation tests pass. Verdict: pass with notes."
}
```
