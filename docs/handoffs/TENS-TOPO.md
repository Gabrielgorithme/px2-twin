# TENS-TOPO: whole bar optimised again in Fusion with free arm tips; the way from Fusion's mesh to a clean solid is ready

## Result (session 7, 2027-01-01)
Status: needs_human (coordinator), waiting for Fusion's files. No shape drawn or solved this session. His CAD and the twin are unchanged.
- **The blend's underside was not redrawn, on purpose.** The note that asked for it was written at 15:18:18; Gabriel's "I don't like the blending it takes away too much from the topological optimization, do a whole optimisation again" went into the spec at 15:19 (main, 5a7bf9c77). The later word, his, wins.
- **Fusion's files are not there (16:56):** no `result/` in `C:/PX2work/scratch/whole_bar/`, no new STL under `C:/PX2work`. Fusion lists a saved `PX2_tensioner_whole_free` in `AGENT-PRACTICE`; whether its study ran was not seen. It was not opened: the studies need his screen.
- **Bodies checked:** the 16 files in `C:/PX2work/scratch/whole_bar/step_free/` have the volumes and boxes of `docs/tens_topo/whole/step/` (computed). The folder `step/` beside it is the older set.
- **New study, run by the coordinator:** `docs/tens_topo/whole/README.md`. Open sleeves only, nothing forced at the tips (his words), a hollow instead of an upright wall behind the cable's room, factor 2.5, most stiffness at 65 g and 75 g.
- **Why factor 2.5:** shapes Fusion sized to 367 MPa read 690 to 900 in our linear solve, over yield 460; the one sized to 201 read 350 (simulated, `fusion/judge.json`).
- **Mesh to clean solid works** (`smooth.py`), tried on a whole Fusion bar (outcome 02): one closed solid, 52 faces, mount and holes exact, tightest hollow R2.15 (3 mm ball fits).
- **Closeness target not met:** asked for about 0.3 mm nearly everywhere; 20 % of the surface is further off, nearly all of it metal added on steep flanks and the thin bridge. Half is within 0.09, 90 % within 0.49 (computed).
- Sharp ledges become soft. Broad lumps stay, so stripes still have closed loops. The STEP was not opened in SolidWorks.
- Nothing tested; all loads assumed.

## Numbers
| Quantity | Value | Limit | Label | Source |
|---|---|---|---|---|
| Smoothed outcome 02 against Fusion's mesh: median / 90 % / 95 % | 0.09 / 0.49 / 0.68 mm | 0.3 aimed | computed | `smooth.py first`, `stripes.py` |
| The same, metal added / lost by more than 0.3 | 19.2 % / 0.9 % of the surface | none | computed | same |
| Volume, two ways | 14652 and 14654 mm3 | equal | computed | same |
| Tightest hollow, top / underside | R2.66 / R2.15 | 1.5 | computed | same |
| Wall beside the hole, 21.1 / 24.4 mm wide | 488 / 367 MPa | 391 (u 0.85) | simulated, one density, on the blend | `judge.json` contact |

## Decisions
- 2027-01-01 Decided (Gabriel, through the coordinator): outcome 02 with the thin tie and a smooth root; looks before weight. The 65 g bar without tie (`slim`) is dropped on looks and kept as fallback.
- 2027-01-01 Decided: two versions handed in; he asked for slim arms, and the one that holds 0.85 has visibly fuller ones. Coordinator shows both.
- 2027-01-01 Decided: Fusion was driven by the coordinator by screen; its cost window said 11 cloud credits, "Required: -. Available: unlimited". Settings in `fusion/settings.json`.
- 2027-01-01 Decided: the tie 4.5 to 4.95 mm tall, 2.5 mm wide: thin from above; 3.5 tall gave 0.94 to 0.96 on the fuller arms.
- 2027-01-01 Decided: his mount, side screw, top face, knob seats and the two nose holes unchanged. Visible edges that changed: arms, tie, window and nose get 1.0 mm breaks outside and 0.6 in the window; lower edge 1.05 x 0.73 as his.
- 2027-01-01 Noted: `slim` was begun from a shape search of our own while Fusion was still computing; the two versions of B were not.
- 2027-01-01 Decided (Gabriel, relayed by the coordinator): "Both tensioner option look pretty much the same to me, but I don't like the perfect roundness of the know attach point. Since the required strength isn't radially symmetrical have it done not round". Work on "open" stopped.
- 2027-01-01 Decided (Gabriel's pick through the coordinator): B, cut corners, over drop and swept; replaced within minutes by his wish for a new optimisation of the tips.
- 2027-01-01 Decided: tip study held 25 mm behind the knob, not 28: further back the slice runs into the thin bridge.
- 2027-01-01 Decided: the knob's tipping goes in as a force pair (foot, screw), not a moment: that is what the contact solve shows, and it loads the metal in front.
- 2027-01-01 Decided: one version of B, cleaned up; arm top flat at z 23 (no 0.7 mm rise), because the sweep and its bevel stay one clean line.
- 2027-01-01 Decided: bridge's front at x -201.4 and 3.0 mm wide, so that the window is 5.1 mm wide for a 4 mm cutter.
- 2027-01-01 Decided (Gabriel): B as Fusion left it is kept, its sharp edges softened, blended into the arm; `swell` is dropped. A new study of the whole bar stays a live second route.
- 2027-01-01 Decided: the blend is drawn from functions, not repaired on B's mesh: one outline, one turned sweep, one spline underside. Patches on the mesh would keep its dents.
- 2027-01-01 Decided: arm top 0.7 mm higher outside the bolt holder (as on `tie` and B's own arm) and bridge 3.2 wide: the root came down from 0.91 to about 0.86 with them. This replaces "arm top flat at z 23".
- 2027-01-01 Decided: wings under the tip 4 to 5 mm thick instead of about 3: weight is no issue, calmer hollows.
- 2027-01-01 Decided: whole-bar study recommended as "most stiffness at 65 g", not least mass: least mass gave arms that sank 0.72 mm.
- 2027-01-01 Decided: the ring beside the knob's hole is 1.4 mm wider than B's each side (24.4 against 21.7 in all; nose 0.9 longer). Drawn 21.1 wide, the contact solve reads 488 MPa there, over the 460 yield. A lug's flanks carry the pull, the nose little, so the nose stays slim.
- 2027-01-01 Decided: stopped at root u 0.84 to 0.88. The steps left are smaller than the meshes' scatter; the rest waits for his yes on the shape.
- 2027-01-01 Decided (Gabriel): the blend is dropped; a whole new optimisation, and nothing forced at the arm tips. A wall for the hole that had been drawn into the sleeves was taken out again (`GIVEN` in `whole/build.py`).
- 2027-01-01 Decided: Fusion's factor 2.5 instead of 1.37, and a hollow at the back of the cable's room.
- 2027-01-01 Decided: a Fusion shape is redrawn as two smooth height surfaces in one faired outline, not as patches: a 3-axis shape is seen whole from above and below. Flanks steeper than 68 degrees are eased by adding metal; rims are about 2 mm high at least.
- 2027-01-01 Decided (session 7): no more work on the blend; the coordinator's note of 15:18 is older than Gabriel's no.

## Next steps
0. Coordinator: export the outcomes of `PX2_tensioner_whole_free`, then unblock with a note that the blend note of 15:18 is void (it is still in `rework_notes`).
1. Fusion's STLs, frame B, into `docs/tens_topo/whole/fusion/<name>.stl` (the coordinator puts them in `C:/PX2work/scratch/whole_bar/result/`). Judge the raw ones first as `fusion.py` does.
2. `python -m docs.tens_topo.smooth <name> keep=1` -> `result/Tensioner_<name>.step`; then `python -m docs.tens_topo.stripes <png> scratch/tens_topo/smooth/<name>.step <stl> arm`. Closer to the mesh: `lam` down, `steep` up; calmer: `lam` up. It uses `nanocct` from `scratch/ocp` of this worktree.
3. `judge contact` first: the wall beside the hole is the likely weak spot. Too weak: add metal there only, as little as needed, in the shape's own lines. Then `ring`, `ringpost`, `shot`, two densities where u is 0.6 or more; `fit`, `mill`.
4. One picture to the coordinator: raw Fusion beside the clean one, his two views and the bow. After his yes: today, optimised, machinable with mass and % of limit, and the honest comparison.
5. Open the STEP once in SolidWorks (not done; no SolidWorks lane in this task).
