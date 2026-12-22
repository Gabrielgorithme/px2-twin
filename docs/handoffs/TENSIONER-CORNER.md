# TENSIONER-CORNER: rear corner R3 with its lower edge rounded R1.5; dry fire u 0.75 / 0.81 / 0.87 (was 0.88 / 0.95 / 1.02)

## Result (session 1, 2026-12-22)
Status: ready.
Decided: corner radius 2 -> 3 mm **and** its lower edge rounded 1.5 mm, saved in `Tensioner.SLDPRT`; both handles get a
1 mm x 45 deg break on the nose edge that the larger radius would overlap by 0.08 mm.
- **Corner now 114.3 MPa/kN, converged (-0.7 %)**, was 134.5. It is still the worst place: B(-218.75, 11.89, 18.54).
- **3005 N: 343 MPa, u 0.747. 3245 N: 371 MPa, u 0.806. 3481 N: 398 MPa, u 0.865**, which misses the 0.85 design target
  (ledger #23) by 2 % and keeps a margin of 1.16 to yield (#24). The shot: u 0.456 on 338 MPa.
- **Why not under 0.85 at 3481 N:** the radius has no room to grow. At R3.5 his root fillet `Fillet25`, which must not
  change, no longer builds. An edge round of 2.0 instead of 1.5 cuts into the rest of the part (about -90 mm3).
- **A larger radius alone does nothing** (R2.5 and R3 with a sharp edge: no gain). The stress sat on the sharp lower edge.
- Wing unchanged: 109-110 MPa/kN, u 0.84 at 3481 N.
- Nothing touches: PX2 interference in Load and Preload shows no new overlap with a real part. Three CAD files changed
  out of 307. Backup and hashes: `docs/cad/TENSIONER-CORNER/CHANGE_LOG.md`.
- Auditor, check first: `readback.json`, `docs/tens_resolve/corner/final.json`, the 0.865 row.

## Numbers
All stresses `simulated` (CalculiX, linear), knob at (b), supports and knob load model `assumed` as in
TENSIONER-FILLET-REJUDGE. Loads: `docs/handoffs/DRYFIRE-EA-LOAD.md` (E 37, true peak). Files in `docs/tens_resolve/corner/`.

| Load | Allowable MPa | Old corner u | New corner MPa | New corner u | Wing u |
|---|---|---|---|---|---|
| Shot 190 gr, 1349 N | 338 fatigue | 0.537 | 154 | 0.456 | 0.441 |
| Dry fire EA 222.5, 3005 N | 460 yield | 0.879 | 343 | 0.747 | 0.722 |
| Dry fire EA 272, 3245 N | 460 yield | 0.949 | 371 | 0.806 | 0.780 |
| Dry fire EA 313, 3481 N | 460 yield | 1.018 | 398 | **0.865** | 0.836 |

Shapes compared (`screen.json`; one density, h 0.25 at the corner, higher of the two sides). Use it to rank only: it reads
126.5 for the old corner (134.5 in the fillet study) and 109.4 for the pick (114.3 converged).

| Corner radius / lower edge | MPa/kN | Overlap with each handle | Milling added |
|---|---|---|---|
| R2 / sharp (old) | 126.5 | none | - |
| R2.5 / sharp | 127.2 | about 0.02 mm deep | none |
| R3 / sharp | 132.6 | 0.08 mm deep | none |
| R2 / R1.0 | 119.6 | none | ball-mill pass on the edge |
| R2 / R1.5 | 120.6 | none | same |
| R2.5 / R1.0 | 113.3 | 0.0035 mm3 | same |
| R3 / R1.0 | 112.2 | 0.040 mm3 | same, plus the nose break |
| **R3 / R1.5 (saved)** | **109.4** | 0.036 mm3, 0 after the break | same, plus the nose break |

| Quantity | Value | Limit / target | Label | Source file |
|---|---|---|---|---|
| Corner, three passes | 112.1 / 115.2 / 114.3 MPa/kN | 5 % | simulated, converged | FE key 9e4bed245bf73766 |
| -y corner, coarser mesh | 109.4 MPa/kN | - | simulated, one density | final.json |
| Cable load at u 0.85 / at yield | 3420 / 4020 N | 3481 N | simulated | from 114.3 |
| Added metal to BoltHoldBracket / MidPlate2 / M4 nut | 0.55 / 1.17 / 1.62 mm | 0.2 mm guideline (#19) | simulated (mesh distance) | clearance.json |
| Tensioner volume | 19 773.596 -> 19 766.036 mm3 | - | measured in CAD | readback.json |

**Milling:** the edge round faces down, like his root fillet: same set-up, a ball end mill. The nose break is a file
stroke or a small chamfer on each handle.
**Knob and handle ranges:** the added metal is at x -221.6..-218.7, about 38 mm from the knob at (b), and the knob slot is
unchanged. The handles are bolted and do not move; the check covers Load and Preload.

## Decisions
- 2026-12-22 Decided: R3 / R1.5; alternatives R2 / R1.0 (no handle edit, but at least 0.91 at 3481 N) and R2.5 / R1.0
  (still overlaps the handles slightly). Why: lowest of the shapes compared; the spec allows the handle corner.
- 2026-12-22 Decided: the break is cut in HandleLeft and HandleRight, not in `HandleStock`: two files instead of three.
- 2026-12-22 Decided: edge round without tangent propagation; with it, it ran round the block the handles clamp.
- 2026-12-22 Decided: no separate converged wing solve. The wing's shape is unchanged, and this solve reads
  109.7 / 110.5 there against 109.2 converged in the fillet study.

## Next steps
None for this task. The next CAD-RESYNC picks up the three parts (twin mesh, cad_sync reference). G3, Gabriel's dry-fire load
case, decides whether the 3481 N row matters.
