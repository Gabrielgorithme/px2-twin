# HANDLE-LOOK: soft edges for the folding handle's block, same outline, same three set-ups

## Result (session 1, 2026-12-29)
Status: ready. No CAD file touched; the shapes and sizes are ready to draw.
- **Bow piece (block that bolts the handle to the bow):** bevels 1.0 x 45 all round as on his riser and tensioner, four corners 2.5 x 45, a R6 round where the arm leaves the plate by the middle screw, small bevels at every hole, slot and nose. List by feature name: `docs/handles/look/CAD.md`.
- **Holds:** worst case, knocked backwards while folded: 262 MPa, u 0.57 of yield (274, u 0.60 on the coarser mesh), on the corner that tips on the bow. Away from that line 224, u 0.49; the old piece 194 and 217. Limit 0.85. Simulated.
- **Screws:** full seat under all three heads; the outer two sit 0.85 deeper to keep it. Their tips then reach 10.85 into 11 of thread: check by hand, rub 0.5 off a tip if one stops short.
- **Fold:** 47 positions, no overlap, gaps the same or larger than with the old piece. Simulated, exact meshes.
- **Set-ups:** three as before, his 45 degree mill added. 14 mm2 of bevel inside the slot's low mouth can't be reached and is filed with the burr.
- **One edge of the bow piece stays square:** plate top against the bow, 36 long, in the seam under the bow's lip. The plate tips on it.
- **Other parts:** halves, lever and key get bevels too (STEPs); what stays sharp and why is in `CAD.md` 3.
- Picture for him: `docs/cards/HANDLE-LOOK_soft_edges.png`.

Check first: the square top edge above (seen from the seam only), and the stress on the held corner.

## Numbers
| Quantity | Value | Limit / target | u | Label | Source |
|---|---|---|---|---|---|
| Knocked backwards, folded: everywhere / away from the line it tips on | 262 / 224 MPa (coarser mesh 274 / 212) | 460 | 0.57 / 0.49 | simulated, two meshes, 5 % / 6 % apart | `docs/fe/handle_look/fe.json` |
| Knock at 35 degrees, folded | 232 / 198 MPa (242 / 188) | 460 | 0.50 / 0.43 | simulated, two meshes | same |
| Twisted, folded | 214 / 200 MPa | 460 | 0.47 / 0.43 | simulated, one density | same |
| Knocked, down | 180 / 118 MPa | 460 | 0.39 / 0.26 | simulated, one density | same |
| Knocked backwards, down | 163 MPa | 460 | 0.35 | simulated, one density | same |
| Short link hardest on its seat | 100 MPa | 460 | 0.22 | simulated, one density | same |
| Sideways 150 N, down / folded | 126 / 94 MPa | 460 | 0.27 / 0.20 | simulated, one density | same |
| Cocking, 25 000 times | about 105 MPa | 338 | 0.31 | hand calc.: 0.40 (pin force cocking 1481 N / knock 3670 N, `easy_mill/seat.json`) x 262 | here |
| Halves, lowest margin case with the bevels: knock, down | 0.67 to about 0.69 | 0.85 | 0.69 | hand calc.: bevel takes under 3 % of the arm's stiffness; not solved | here |
| Seat under an outer screw head | 45 mm2, full ring | full ring | - | simulated, geometry | `solve.py --mesh` |
| Fold, 47 positions: overlap; least gap long links / halves | none; 0.20 / 0.31 mm (old 0.20 / 0.30) | none | - | simulated, geometry | `docs/handles/look/fold.json` |
| Still parts beside it: overlap | 0.004 mm3 at most, old the same | none | - | simulated, geometry (contact faces) | same |
| Surface no set-up reaches | 14.2 mm2 (old 0) | 0, or filed | - | simulated, geometry | `reach.json` |
| Square edges in sight on the bow piece | 952 -> 131 mm: 36 in the seam, about 74 under or round the screw heads, the rest bits of 4 mm or less | none visible | - | simulated, geometry; bow not in this scene | `edges.json` |
| Rebuild of the saved part, against its STEP | 0.06 mm at most, 0.15 mm3 | 0.05 | - | simulated, meshes included | `bow_look.py old` |
| Metal | 16 159 -> 15 932 mm3 | - | - | simulated | same |

Loads 400 N at the toe and 150 N sideways are assumed (HANDLE-EASY-MILL's cases, unchanged). His five CAD files still have the hashes HANDLE-EASY-CAD saved, read 29 December.

## Decisions
- 12-29 Decided: bevels for the long edges, sizes 1.0 / 0.5 / 0.3; alternative rounds all over; his riser and tensioner around it carry 1.0 x 45 (`his_edges.json`, measured in his STEPs).
- 12-29 Decided: plate corners 2.5 x 45, not a round; they match the block above it and keep three set-ups.
- 12-29 Decided: outer screw heads 0.85 deeper; alternative smaller end bevels; this keeps both the full seat and the 1.0.
- 12-29 Decided: no bevel on the plate's top edge against the bow. With 0.5 there: 330 to 393 MPa, growing with a finer mesh; it is not in sight in the seam.
- 12-29 Decided: the solve holds the bow piece on its flat face only, not on the new bevels (the old selector took 45 degree faces too).
- 12-29 Decided: halves' arm 1.0 outside and 0.5 inside, lever 0.5, key 0.3 on its end faces only. The key's flanks and the slots stay sharp: they carry the lock. That lock's known 0.76 (0.89 with x 1.17) in the halves is HANDLE-EASY-CAD's number and is not improved here.
- 12-29 Decided: hook on the bow body, 0.3 given as a size, no STEP: this kernel refused it.

## Next steps
A CAD task draws `docs/handles/look/CAD.md` sections 1 and 2 in the saved parts and compares with the STEPs beside it. Halves with bevels: solve the knock once then, from the saved part.

New package in the venv: `python -m pip install --no-warn-script-location embreex` (faster rays for `edges.py`).
