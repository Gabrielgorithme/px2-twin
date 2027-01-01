# TENS-TOPO: session log

## Tried on "open" in session 2 (simulated, one density, ringing, low edge u as solved / +-3 %)
| Change | g | u |
|---|---|---|
| none, drawn again | 59.9 | 0.96 / 0.97 |
| rear edge further back at the knob (t1 12.5) | 61.5 | 0.98 / 0.95 |
| tie 3.2 wide, not 2.5 | 60.2 | 0.93 / 0.91 |
| tie 3.8 wide | 60.4 | 0.90 / 0.96 |
| tie 3.2, rear round R12 | 60.0 | 0.97 / 0.92 |
| tie 3.2, arm a little wider (t2 7.0) | 60.4 | 0.92 / 0.92 |
| tie 3.2, window's root inwards (point 3 above) | 62.0 | 0.85 / 0.86 |
| the same, t2 7.7 | 62.2 | 0.86 / 0.87 |
| the same, t1 11.5 | 63.0 | 0.85 / 0.86 |

The spot is pulled along the arm's edge, mostly by the first ringing shape (604 Hz on "open", 644 in the last three rows). A rounded low edge (R1.0) could be drawn but the mesher failed on it: not judged. Most window positions between "open" and the last rows fail in the modeller ("0 pieces", "chamfer"): try geometry alone first, about 2 s each.
The ringing needs `scratch/settle` (shot_swing, shot_ring) in the worktree: copied from `C:/PX2work/wt2/w5/scratch/settle`.
