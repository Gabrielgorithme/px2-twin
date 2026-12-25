# Audit HANDLE-CONCEPT #1 — PASS-WITH-NOTES
Run 2, 2026-12-24T06:02:54+01:00, branch `run2/HANDLE-CONCEPT`.

The builder made the change the last audit asked for: both the `CONCEPT.md` line and the `fe_check.py` docstring now match the kept commit word for word. No code logic, load, limit or result changed.

**The claim behind it**
- **Force split:** I worked out the sideways twist balance by hand. The left ear takes about 1530 N of the folding pin's force, against the 1847 N lock force. The right ear takes about 160 N.
- **Possible problem:** in the lowered position, that pin force adds bending about the peak corner, so "the left ear's u is on the high side" needed checking.
- **Re-solve:** I solved the left ear again with the pin force included, two meshes each, both converged. The wording holds in both positions.

| Left ear (simulated) | Builder, pin force left out | My solve, pin force included |
|---|---|---|
| Lowered | 334 MPa, u 0.73 | 330 MPa, u 0.72 |
| Folded | 388 MPa, u 0.84 | 344 MPa, u 0.75 |

The handoff's estimate of about 0.76 for the folded ear is therefore sound. The branch is unchanged by me, and `tests/test_handle_fold_interface.py` passes.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "Independent CalculiX re-solve of the button's left ear with its share of the folding pin's force included (about 1530 N, from a hand yaw balance), two meshes, converged: lowered 330 MPa, u 0.72 (key 16457482fa69ccd8); folded 344 MPa, u 0.75 (key 06febf73ec1c13b0). This confirms that the recorded 0.73 and 0.84 are on the high side. The right ear gets only about 160 N."},
    {"severity": "info", "text": "CONCEPT.md section 3 still calls the folded left ear 'the tightest spot of all' (u 0.84 as solved), while the handoff says the button's neck (u 0.82) is the tightest once the folding pin's force is counted. Both meet 0.85, and the advice to use R4 at that corner is still good, so nothing built changes."}
  ],
  "summary": "Round 2: the diff since the last attempt is wording only and matches the kept audit change exactly; no logic, load, limit or result changed. I checked its claim with a hand yaw balance and two converged re-solves of the left ear with the folding pin's force (u 0.72 lowered, 0.75 folded, against 0.73 and 0.84 recorded): conservative as stated, pass."
}
```
