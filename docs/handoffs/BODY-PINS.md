# BODY-PINS: half done; the stop block needs no CAD change, keepers chosen for the pins but not yet checked

## Result (session 1, 2026-12-27)
Status: continue. Stopped after about 20 min because the coordinator needed the slot, not because of a blocker. No CAD file opened, no solve started, nothing left running. `bench_sheet.md` is untouched.
- **Sear stop block: it can already be changed; no slot in the plates.** With the steel flat left in place, the printed block slides 7.3 mm back along the flat and lifts out (simulated, rigid). Out first: strings, Tensioner, bolt hold, pin D with the sear spring and its two spacers. The sear can stay in. The work ahead's claim that every bonded pin must be broken is wrong.
- **Push-on rings do not work on the hardened dowels** the work ahead proposed them for: they bite, and need a shaft softer than the ring (EFC, McMaster).
- **Carriage pins, chosen, not checked:** stock ejector pin with a head (DIN 1530 A) cut to length, one ground groove and an E-clip on the other end; both loose 4 mm spacers go.
- **Lever pivot, chosen, not checked:** holes in the two arms closed on the outside, pin 31.4 long, like LEVER-RING's crank pin.
- **Crank pin:** LEVER-RING closes its holes (branch `run2/LEVER-RING`, not on main when read).

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Block's way out, x / z shifts | 0/0, -7.1/1.8, -7.3/2.6, then up to -26.7/22 | comes out | 0.03 mm touch allowed on the flat | simulated, rigid, 27 Dec mesh set | `docs/cad/BODY-PINS/block_out.json` (sear out), `block_out_sear_in.json` (sear in) |
| Rear pin bending, 600 N string, worst case | 397 MPa | 1300 (core of the ejector pin, Scholz) | 0.31 | simulated (TRIG-22) / supplier | `docs/handoffs/TRIG-22.md` |
| Same, rear stop with 120 N at the grip | 428 MPa as-built lever, 603 frozen lever | 1300 | 0.33 / 0.46 | same | same |
| Front pin, up-down bending | 126 MPa at most | 1300 | 0.10 | same; bending along x never modelled | same |
| Ejector pin 3 / 5, 100 long: head | 6 x 3 / 10 x 3, R0.3 under the head, g6 | - | - | catalogue (Hale) | halestooling.com |
| E-clip for shaft 3 / 5: groove, clip outside | 2.3 x 0.64 / 4.0 x 0.74; 6.3 / 9.3 | edge margin 1.0 / 1.2 | - | supplier table (Westfield); **no load rating found** | westfieldfasteners.co.uk |
| Lever pivot at the plate face, snap back 2708 N, today / closed | 1047 / 843 MPa | 1300 | 0.81 / 0.65 | hand, load at mid length | formula in `scratch/ahead/LEVER-RING/hinge_close.py` |
| Left arm sliding 6 mm off sideways, lever home, handle folded | 1.91 mm least room | > 0 | - | simulated; the one case that finished | `arm_off.py` (no result file yet) |

## Decisions
- 2026-12-27 Decided: no slot for the stop block; alternative the proposed 4.05 x 2.05 slot through two plates; why: the block comes out without it and the plates are at u 0.84 to 0.85.
- 2026-12-27 Decided (to check): headed ejector pins; alternatives: dowels with two ground grooves (twice the grinding), collars (stick out to about 20 mm, set screw on hard steel), shoulder screws (only soft stainless found in 5 mm), M5 x 55 12.9 (shank up to 0.18 thin), pads shut in behind the outer plate (carriage could never come out). HW-BUY says hobby tools can't groove a hardened dowel; one groove in the 45 HRC core with the cut-off wheel is my judgment, not tried.
- 2026-12-27 Decided (to check): closed pivot holes instead of the hub scallop; why: two hand bar screws free an arm, which uncovers the stop bolt and bushes, and LEVER-RING found the scallop would uncover the bolt with the bow drawn. No punch hole: the pin stays in the body.
- 2026-12-27 Decided (to check): safety bolt gets a screwdriver slot about 0.8 deep in the outer ends of S0 and S3, rod sunk 1.0 instead of 0.5; S0, S1, S2 bonded to the rod, S3 is the joint that opens.

## Next steps
1. Geometry is `docs/cad/BODY-PINS/geo.py`: the 27 December mesh set, read from worktree w4 until CAD-RESYNC-MOUNT is on main, plus the new handle from `C:/PX2work/scratch/handle_6_solids`. If w4 is gone, use `data/meshes/px2_2026-12-27` on main.
2. `cover.py` has never finished (over 10 min with the old sampling, now lighter, not rerun). It gives what covers each pin end over the travel and the room round the new heads and clips, both ways round. Run it in the background. `arm_off.py` finished one of 12 cases in 100 s: same.
3. Carriage pins: pick the head's side from `cover.json`; stack is 29 between the pads' faces (|y| 14.5), clip groove from about 14.6. Sideways force: bound it by friction of the mid arm's eye (0.3 x 644 N = 193 N, hand) and give the clip a hand margin. Chamfer the pad's bore 0.3 for the head's round.
4. Lever pivot: contact solve of the hub, today against closed (hole 3.05 to |y| 15.9, floor 1.0), 1354 N per arm, two densities if u is 0.6 or more; start from `docs/cad/LEVER-RING/pin_cases.py`. The script must run after LEVER-RING's `arms_edit.py`.
5. The other body pins (nut, sear, trigger, C, D, nut stop) are held by Loctite 641 and a paint mark only. The acceptance says every cross pin: check what covers them with the new Tensioner. Pin D perhaps needs no bond if the wings cover it.
6. `BUILD_ORDER.md` checked and merged into the bench sheet: the flat goes in before the middle plates, the block can go in later; add the late-showing mistakes and their guards.
7. Edit scripts and one picture old against new for: carriage pins, lever pivot, safety bolt. A picture for the block's way out. Shopping lines to propose: ejector pins 3 x 100 and 5 x 100 (Scholz, the shop of P17; range starts at 8.12 EUR, the price of these sizes not read), E-clips 2.3 and 4.
8. A Fable 5.2 agent reads the result before the end (spec).
