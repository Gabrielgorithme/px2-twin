# Audit KNOB-B-MESH #1 — PASS-WITH-NOTES
Run 2, 2027-01-01T04:08:14+01:00, branch `run2/KNOB-B-MESH`.

I've finished the audit checks: I re-read the cached solves and redid the governing numbers by hand. The verdict is a pass with notes.

- **Hole edge:** I read the cached fields at both places. The governing one, about 265° from the pull, gives 263.4 / 263.4 / 262.8 MPa at 0.3 / 0.15 / 0.075 mm. At the old 357 MPa node, about 63° from the pull, the finer cut-outs give 240 to 245 MPa. The u of 0.57 holds.
- **Knob thread:** I recomputed Goodman with ringing. The first thread gives 0.658 / 0.660 on the two finest meshes. By hand, 50.2 swing and 248.9 mean gives 0.673, and × 1.055 for the largest knob gives 0.71. The critical lengths also check: 0.82 mm static and 0.26 mm at 25 000 cycles.
- **Screw:** the VDI 2230 limit works out to ±256 MPa on nominal stress, so dropping the glued model's peak node is right. Bending of 134 to 722 N·mm on the D5.06 core gives a half swing of 23 to 34 MPa by hand, against 31 reported.
- **Flagged tests:** both edits are pins that follow the new numbers, shown old against new. The hole's fatigue pin goes up (0.52 to 0.58), and the screw's goes down (0.36 to 0.12) because of the stress definition. No limit or tolerance changed.
- **Scope:** no protected file is touched.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Carry 'M6 x 10 screw keeps its bevelled end, never sawn flat' into the buying list and the assembly steps for knob B. It is only in docs/dryfire/knob_b/README.md, and a flat end takes the knob's last thread to u 0.92 in fatigue, over the 0.85 target."},
    {"severity": "info", "text": "Hole's upper edge, fact 2 and the handoff: the governing place (about 265 deg from the pull) is settled on 0.3 / 0.15 / 0.075 mm (263.4 / 263.4 / 262.8 MPa). The 0.0375 mm mesh refined the old 357 MPa node's place (about 63 deg), which reads 240 MPa there; the 261 quoted for that run is the governing place on its coarser part. u 0.57 is unchanged."},
    {"severity": "info", "text": "Ringing factors, fact 3: 'worst case' means the worst mesh, damping, direction and frequency shift, but the 90th percentile of the 30 shots (ringfactor.py), not the worst shot."},
    {"severity": "info", "text": "The largest knob's factor 1.055 on the first thread's fatigue depends on the mesh: 1.12 / 1.01 / 1.055 at 0.15 / 0.075 / 0.0375 mm. Even 1.12 would give about u 0.75, under 0.85."},
    {"severity": "info", "text": "The bevelled screw end was adopted after a first result of 0.85 to 0.92. This is disclosed in METHOD.md, it matches the part as bought, and the flat-end result is kept beside it. The fatigue length is assumed: at half of it the first thread reads 0.94."}
  ],
  "summary": "Re-read the cached cut-out fields at the hole's edge (263 MPa, settled) and recomputed the thread's Goodman with ringing on three meshes (0.658 / 0.660 on the two finest, 0.71 for the largest knob); hand-checked the critical lengths, the VDI 2230 limit, the screw's bending and the seat's 0.58.\nBoth flagged test edits are pins that follow the new numbers, with no limit weakened, no CAD change and no protected file touched: pass with notes."
}
```
