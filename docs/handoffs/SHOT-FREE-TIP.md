# SHOT-FREE-TIP: the cable sees 1290 N in a normal shot (1240 to 1430), so today's 1416 N stands as the sizing load

## Result (session 1, 2026-12-22)
Status: ready.
- With the limb tip and cam free, the 190 gr, E 37 shot loads the cable to **1290 N** per side (8 / 16 / 24 pieces: 1334 / 1291 / 1285,
  spread 3.8 %), string 556 N, axle 1580 N. All simulated. Today's lumped model says 1416 / 646 / 1814 N.
- Range 1240 to 1430 N over cord EA 170 to 250, limb E 35 to 37 and string damping 0.025 to 0.1 (assumed). The top is the softest cord
  with half the damping, 1 % above today's 1416 N. With no damping at all: 1478 N, a bound, one run.
- The 32 % is settled: the old chain model ended its string on the bow's slow path instead of on the cam. With only that end changed,
  tip and cam still held, 4 to 32 pieces give 1384 to 1374 N; on BAL-04's own build 1709 N falls to 1282 N.
- Both limits hold: one piece, held, gives the lumped loads within 1 %; the chain, held, gives BAL-11's cable load within 0.3 %.
- Parts: today's cam stays short, u 0.93 (margin 1.07 against his 1.3). The stronger cam s13 is at 0.69 (margin 1.44), and at 1.30 at the top of
  the range. Every other part passes 0.85 at 1290 N; at the top the knob screw's fatigue (0.92, hand upper bound) and the
  Koyo bearing's rating (0.852, a guideline) do not.
- Nothing in the present shot model or in any part's load was changed.
- Auditor, check first: the `end` switch in `Locked` (free_tip.py), and that 24 pieces is the finest count that runs (32 and 48 blow up:
  a slack node falls on the nock arc, where the model has no contact).

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Cable peak, 190 gr, E 37, EA 222.5 | 1290 N | today 1416 N | ratio 0.91 | simulated, converged 3.8 % | docs/ballistics/free_tip/runs.json |
| String / axle / limb-tip peak, same shot | 556 / 1580 / 1320 N | today 646 / 1814 / 1530 N | 0.86 / 0.87 / 0.86 | simulated, converged | same |
| Cable peak, 250 gr / 400 gr | 1050 / 648 N | today 1166 / 759 N | 0.90 / 0.85 | simulated, converged | same |
| Cable range at 190 gr | 1240 to 1430 N | today 1416 N | - | simulated, damping assumed | docs/ballistics/free_tip/README.md 4 |
| Top corner (EA 170, zeta 0.025), 8 / 16 / 24 pieces | 1372 / 1431 / 1420 N | 5 % | 4.3 % | simulated | same |
| Cam, today's CAD | u 0.93 | margin 1.3 (u 0.77) | sized at Ts 1065 N | simulated | docs/ballistics/free_tip/parts.md |
| Cam, s13 | u 0.69 | margin 1.3 | sized at Ts 1431 N | simulated | same |
| Knob lip / knob screw yield / screw fatigue | u 0.77 / 0.70 / 0.83 | 0.85 | sized at Ts 1621 / 1757 / 1327 N | simulated / hand / hand | same |
| Tensioner slot edge / rear corner | u 0.48 / 0.44 | 0.85 | sized at Ts 2289 / 2509 N | simulated | same |
| Limb clamp bore end | u 0.45 | 0.85 | sized at axle 3011 N | simulated | same |
| Axle pin | u 0.19 | 0.85 | sized at axle 7209 N | assumed (hand) | same |
| Koyo HK0608 static rating | u 0.81 | 0.85 (guideline) | sized at axle 1657 N | simulated load | same |
| Tensioner M4x12 with twist, 4 / 2 M4x18 per half | u 0.44 / 0.56 | 0.85 | sized at Ts 4306 / 3407 N | assumed (hand, upper bound) | same |

## Decisions
- 2026-12-22 Decided: today's 1416 N stays the sizing load; alternative 1290 N; why: it covers the range to 1 %, and string damping is assumed.
- 2026-12-22 Decided: the rows use each part's latest solved stress, scaled with its driving load; alternative new FE; why: the spec asks u x ratio.
  Cam geometry is the one in CAM-STRONGER; the others are the reads named in `docs/dryfire/rejudge/table.md` (12-22). No new CAD read-back.
- 2026-12-22 Decided: the twist on the M4x12 is held at today's 87 N m per half, without friction or ribs; alternative scale it down; why: safe side.
- 2026-12-22 Decided: stop at 24 pieces; alternative add nock contact for finer ones; why: three counts already agree within 5 %.
- 2026-12-22 Decided: the arc-sign slip in the present model's stretch table is reported, not fixed (it reads the shot 3 % high: 1416 against
  1374 N); why: that model must not change here. Its effect on the dry-fire loads was not checked.
