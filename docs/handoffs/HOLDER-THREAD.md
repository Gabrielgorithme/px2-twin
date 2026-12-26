# HOLDER-THREAD: the riser's first thread at the rear limb holder holds a dry fire and 25 000 shots as drawn; the pin hole turns out tighter than reported

## Result (session 2, 2026-12-26)
Status: ready. **No change to the thread, the hole or the M4 x 8 screw.** Torque 2.4 N·m, tightened twice, is in the order list. No CAD change. Nothing is measured.
Worst corner solved: thread friction 0.10, preload 4.10 kN (top of the torque range); the light mesh reads higher.
- **Dry fire, first thread: u 0.58** (average over its root, 460 MPa), **0.70** with its bending (690 MPa), **0.79** at the riser's face. Finer mesh 0.51 / 0.65 / 0.76.
- **25 000 shots: u 0.84** at the first groove's bottom on the light mesh, **0.74** on the finer one.
- **Not under the target: the skin of the first flank**, where the screw presses and rubs, reads 0.93-0.97 and does not settle with the mesh. It is 0.56 only 0.01 mm deeper and
  0.35-0.39 at 0.05 mm: wear of the skin, not a crack that grows (my judgment).
- **Where the first groove starts 0.2 mm under the face,** the thin edge above it is crushed (u 1.26, 0.28 % strain). It carries 5 % of the pull and the
  next thread stays at 0.46. Every tapped hole has such a run-out; I judge it harmless.
- **Session 1's failure (0.87 / 1.19) is withdrawn:** it pushed the screw sideways with a fixed 401 N. A real thread gives, and 101-195 N is left.
- **New: the pin takes what the screws let go, so the pin hole is above the 0.85 target in a dry fire.** At the low end of the torque (2.69 kN): holder
  250 MPa, **u 0.91** (HOLDER-CAD: 0.85), about 0.94 on a fine mesh; riser's pin hole 416 MPa, **u 0.90**. Under 1, with 0.02 % local strain in the contact.
  More torque does not cure it: a geometry task ("Next steps").

## Numbers
Limits: 460 MPa yield and 338 MPa at 0 -> max for 25 000 cycles (7075-T6, rule 24), 276 MPa (6061-T6); target u 0.85. Assumed everywhere: friction, thread-root
radius, yield curves, preload. FE = CalculiX, riser within 3 mm of the screw, real M4 x 0.7 rings in contact, driven by HOLDER-CAD's model. Files in `docs/dryfire/holder_thread/`.

| First thread, M4 x 8, friction 0.10 (`thread.json`) | Root mean u | With bending u | Face u | Side load left | Label |
|---|---|---|---|---|---|
| Dry fire, 4.09 kN | **0.58** / 0.51 | **0.70** / 0.65 | **0.79** / 0.76 | 101 / 122 N | simulated, light / finer |
| Same, holder slips 3 µm more | 0.58 | 0.69 | 0.79 | 195 N | simulated, one density |
| Same, first groove 0.2 mm under the face: first / second thread | 0.53 / 0.46 | 1.00 / 0.41 | 1.26 (thin edge) | 97 N | simulated, one density |
| Dry fire, 2.69 kN | 0.41 | 0.50 | 0.55 | 83 N | simulated, one density |
| Shot, 4.10 kN | 0.58 / 0.50 | 0.69 / 0.64 | 0.79 / 0.75 | 37 / 46 N | simulated, light / finer |

| 25 000 shots, 4.10 kN, friction 0.10 | u | Label |
|---|---|---|
| Groove bottom, first thread | **0.84** / 0.74 / 0.72 | simulated, light / finer / finer with a fine flank edge |
| Same without the cap at the flow stress | 0.89 / 0.75 / 0.74 | same |
| Groove bottom, root radius 0.035 instead of 0.05 mm | 0.75 | simulated, one density |
| Second thread | 0.62 / 0.44 | simulated, light / finer |
| First flank's skin; 0.01 mm deep; 0.05 mm deep (`flank_edge.json`) | 0.97, 0.93; 0.55, 0.56; 0.37, 0.35 | simulated, finer / fine flank edge; skin not converged |

| Joint, dry fire (`holder_ends.json`, one density) | Pin carries | Holder's pin hole | Riser's pin hole |
|---|---|---|---|
| 2.69 kN, glued thread (HOLDER-CAD's way) | 2870 N | 234 MPa, u 0.85 | 386 MPa, u 0.84 |
| **2.69 kN, screws carry what a real thread lets them (147 N)** | 3140 N | **250 MPa, u 0.91** | **416 MPa, u 0.90** |
| 2.69 kN, screws carry no side load (limit case) | 3420 N | 261 MPa, u 0.95 | 443 MPa, u 0.96 |
| 4.08 kN, screws carry no side load (limit case) | 3150 N | 255 MPa, u 0.92 | 415 MPa, u 0.90 |
| Shot, 3.42 kN, no side load: holder's worst spot | 1060 N | 218 MPa, u 0.79 | 192 MPa, u 0.42 |

`holder_ends.json` still lists 330-505 MPa in the riser at n 3.65 around the screws: the glued edge itself, replaced by the thread model above.
M4 12.9 screw in a dry fire: u 0.32-0.56. By hand (`hand.json`): 3375 N pull, 326 N glued side load; a first thread with a third of the pull: u 0.55 in shear; its real share is 14 %.
Torque: K 0.16-0.20 and a wrench within 10 % (assumed) give 2.70-4.13 kN; 8 µm of settling (assumed) would lose 1.95 kN, hence tightening twice.
Side load left at 2.69 kN: 83 N at the glued model's head travel, 173 N with 3 µm more; the holder really moves about 2 µm more, so about 150 N.

## Decisions
- 2026-12-26 Decided: 2.4 N·m on both screws, tightened twice; alternatives 2.2-2.8; why: more loads the thread's fatigue, less gives the pin more to carry.
- 2026-12-26 Decided: keep M4 x 8 and a plain, deburred mouth; alternatives M4 x 10, a countersink; why: the thread passes, and neither helps the fatigue number.
- 2026-12-26 Decided: drive the screw by its head's travel, not by the glued model's side force; why: that force exists only if the thread does not give. Bounded with 3 µm more.
- 2026-12-26 Decided: judge friction 0.10, not only 0.15; why: K 0.16 with threadlocker means about 0.11 on the flanks.
- 2026-12-26 Decided: the flank's skin is reported, not judged as failing; why: the peak is gone 0.01 mm down and depends on the mesh.
- 2026-12-26 Decided: rings instead of a helix, with the first groove at 0.2 and 0.45 mm under the face; why: a helix passes through every depth, and the next thread
  holds with the thin edge crushed all round. The front screw is not solved with real threads: about 10 % less pull in the glued model, an argument and not a result.

## Next steps
None for the thread. For the coordinator:
1. A follow-up on the pin hole: bring holder 0.91 and riser 0.90 under 0.85 by geometry, judged with `holder_ends.py dry:2600:100LR30:mu50`.
2. Text for the holder's `AssemblyNote` at the next CAD task: "Both screws 2.4 N·m, tightened twice: first dry, before the pin hole is milled and reamed; at
   final assembly with wet medium threadlocker, then loosened and tightened again one at a time before it sets. Never without threadlocker."
