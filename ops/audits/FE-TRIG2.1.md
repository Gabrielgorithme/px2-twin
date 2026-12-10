# Audit FE-TRIG2 #1 — PASS-WITH-NOTES
Run 2, 2026-12-10T02:57:47+01:00, branch `run2/FE-TRIG2`.

The branch passes with notes. The release block's field check fails, and the branch says so plainly: at most 14 of the required 20 check points, at the unchanged limit. It stops with `needs_human`, as the acceptance requires. The tag stays because the check failed and the coordinator decided to leave it, so "remove it on a pass" never applied. Nothing else in the repository changed.

- **Diff scope:** only two files changed, `docs/fe/trig/block_tess_study.py` and `docs/handoffs/FE-TRIG2.md`. Nothing changed under `run2/`, `ops/`, `CLAUDE.md`, `.gitattributes`, `data/`, `tests/` or `tools/`. Both files use LF line endings. The manifest still carries `accuracy: approximate` with its note of 10 of 20 points. The other trigger fields are untouched, so they are byte-identical.
- **Reproduction:** I re-ran the builder's study script into my scratchpad. It got every value in the handoff table exactly:

  | Tessellation | Vertices (unique) | On an FE node | On a node and above 32.9 MPa | Highest vertex | Nearest to FE peak |
  |---|---|---|---|---|---|
  | twin today | 242 (110) | 58 | 10 | 117.6 MPa | 1.979 mm |
  | finer | 502 (240) | 60 | 10 | 119.3 MPa | 1.978 mm |
  | finest | 1810 (894) | 88 | 14 | 119.9 MPa | 1.978 mm |

  The first row matches the field registered today, which confirms the script measures the same thing.
- **The counting matches the real check:** I compared the script line by line with check 2 in `tools/fe/twin.py` (the 1 micron coincidence test and the 20 % of peak threshold). The script leaves out the check's masks, so it can only count too many points, never too few. The fail therefore holds.
- **Physical sanity check:** the FE peak sits inside the Ø1.05 mm dowel bore, about 2 mm from its ends. A tessellated cylinder only has vertices on its end circles. That explains why a finer drawing adds points along edges and arcs, never near the peak. 117.6 MPa against 164.6 MPa is about 28 % low, as the handoff says.
- **Recorded facts:** both are correctly labelled as simulated and match the files they name.
- **Decisions:** D1 to D4 lower no margin and change no check. The coordinator's decision to keep the tag is recorded.

Two notes, neither blocking: the script leaves out check 2's masks (harmless here), and the handoff lists D4 before D3.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "block_tess_study.py counts coinciding vertices without check 2's non-contact FE-node mask and valid_v mask (tools/fe/twin.py:1167-1171); this can only over-count, so the stated fail (10/10/14 < 20) is conservative, but say so in the docstring if the script is reused.",
    "Handoff lists D4 before D3; cosmetic."
  ],
  "summary": "Re-ran docs/fe/trig/block_tess_study.py on the same STEP and cached solve 42b850cdc6ae98d2: 10/10/14 coinciding hot vertices, 117.6/119.3/119.9 MPa max, 1.98 mm to the peak, all reproduced exactly; checked the counting against twin.py check 2, the bore-cylinder explanation, the 28 % under-show, and that only the handoff and study script changed (manifest tag, tests and other fields untouched, LF endings).\nThe fail is stated plainly with needs_human and the coordinator's decision to keep the tag is recorded, so the acceptance is met; PASS-WITH-NOTES."
}
```
