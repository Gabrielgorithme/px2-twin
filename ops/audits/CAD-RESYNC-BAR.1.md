# Audit CAD-RESYNC-BAR #1 — PASS-WITH-NOTES
Run 2, 2027-01-02T10:29:02+01:00, branch `run2/CAD-RESYNC-BAR`.

The work holds up: no blockers, three notes. I changed nothing on the branch.

- **CAD match:** all 244 CAD hashes in the new read match his files in OneDrive now. `cad_stale` exits clean, and nothing changed under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`.
- **Mass:** 18 344.4 mm3 x 2.81 g/cm3 gives 51.55 g. The bar's change accounts for the whole drop in bow mass, 2045.9 to 2018.8 g.
- **Flagged tests:** none is weakened.
  - The changed Effort values follow the new bar's solves, and new lower-bound checks tie them to those solves.
  - The mesh-set names are the normal resync update.
  - Removing the Tensioner exemption in `test_view_mesh.py` makes that test stricter.
- **Cable clearance:** `gaps.py` only tests the cable where the CAD draws it, so I swept the twin's cable through the whole cycle. It clears the new bar by 0.79 mm at least, so the recorded 0.53 mm still stands as the smallest gap.
- **Plates touching the bar:** I measured the older `SliderBody_MidPlateV2` overlap at 3.37 mm3 a side, about 0.53 mm deep. The handoff reports it, it is smaller than before, and PLATE-BAR-FIT is already queued for it.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "BAR-TOP-LOAD: add the knob screw's yield at the corner under its head to the task. On the new bar it reads 741-788 MPa (u 0.84 of 940) at 5050 N, at one sharp node on one screw mesh, and about 0.89 by scaling at 5350 N. The spec only asks for the screw's shot fatigue and nominal dry fire. Solve it at 5350 N with the real under-head radius or two screw meshes, because it sits at the 0.85 target and rose from 0.57 with this bar."},
    {"severity": "info", "text": "The recorded fact 'Least gaps to the new bar' lists only some parts. Smaller ones are in the handoff: middle plates 0.18-0.31 mm, outer plates 0.31-0.36 mm, handle faces about 0. gaps.py leaves out points near the mount, so its +0.18 mm for SliderBody_MidPlateV2 hides the older overlap: 3.43 mm3 a side in CAD, about 0.53 mm deep on the twin meshes. The handoff states the overlap and PLATE-BAR-FIT is queued for it."},
    {"severity": "info", "text": "gaps.py treats the cables as fixed (moves: false), so 'over the cycle' was not shown for them by that file. Checked in this audit: the twin's drawn cable, swept over the whole cycle on p2_sized and p2_pick, clears the new bar by 0.79 mm or more, so the 0.53 mm at the CAD pose stays the smallest."}
  ],
  "summary": "Checked all 244 CAD hashes against his current files, bar and bow mass by hand, cad_stale clean, Effort rows against TENS-TOPO's and this task's solve results, every flagged test change (none weakened), and an independent sweep of the cable against the new bar (0.79 mm clear).\nThe acceptance lines hold except for the older, disclosed MidPlateV2 overlap, which is smaller than before and already queued; PASS with notes."
}
```
