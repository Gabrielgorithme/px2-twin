# TRIG-03 rework after audit TRIG-03.1: the tip step is dropped; B3 needs a design decision

2026-12-01, TRIG lane, Winder. Loads are `simulated` (2D latch twin, TRIG-01 solver, reproduced by the audit). Every
stress here is an `assumed` hand calc. Nothing is validated. Numbers: `python docs/trigger_v3/trig03_options.py`.

## Audit findings

| # | Answer |
|---|---|
| F1 | **Accepted.** With 0.05 deburrs on both mating corners, the 0.25 step leaves a 0.15 flat: 290 MPa if it takes all the drag (600 N, μ 0.30, 286.8 N). The flat needs h ≥ 0.274 for ≤ 250 MPa. |
| F2 | **Accepted.** At the end of the release slide (contact 0.1 from the blade end, 45° spread truncated there), the 7075 under the tip carries 264 MPa with h 0.25. ≤ 250 needs h ≤ 0.22. With F1, **no step height passes both** (h ≥ 0.274 and h ≤ 0.22). This kills the tip step with a 0.65 blade. |
| F3 | **Accepted.** The 8.65 MPa pass depended on the wall stiffness model. A pass that does not depend on it needs bond alone ≤ 10, which needs a blade ≥ 4.345 long (s_in ≥ 2.900 inboard of the contact; today 1.600). |
| F4 | **Accepted.** Moot once the step is dropped; it applies to any two-floor design (option C below must specify the seating floor). |
| F5 | **Fixed.** `trigger_v3.py` is LF again (commit f6ee5fa). `git diff --stat origin/main` shows 39 / 3 lines. |

The opt-in parameter `ns_blade_end_step` stays in the generator (default None, every released spec regenerates
bit-identically). It is not recommended for the build. `trigger_v31_nut_step_spec.json` and `nut_blade_retention.md`
are superseded by this note and kept as history.

## What the current nut allows

1. **Tip step, 0.65 knife blade:** no h passes (F1 + F2 above).
2. **Longer blade, bond alone.** The blade can run inboard until the land above it reaches the nut bore. With the land
   side-milled by the Ø2 end mill (cutter edge ≥ 1.5 from the Ø3.05 bore, R11) and 0.05 clearance over the blade's
   proud corner, the inboard end can reach **s_in 2.881**, i.e. a blade 4.326 long. Bond alone, μ 0.30: **8.66 MPa at
   517 N, 10.04 MPa at 600 N.** That is 0.4 % over the limit at the overload corner, and it sits on the R11 limit by
   construction. There is no outboard wall, so acceptance line 2 fails.
3. **Keyed blade** (a groove ground across the blade back, a 7075 rib in it, inboard of the contact zone). The tip
   stays 0.65 on one seating floor. The rib bears both ways: rib 0.40 / groove 0.48 gives a worst flat of 0.22
   (198 MPa with all the drag) and a 0.17 steel ligament. It needs s_in ≥ 3.55: the contact zone, then the rib,
   then a slot ≥ 2.0 wide for the cutter. The room is 2.881. **Does not fit.** It fits only if the slot inboard of
   the rib is filed instead of milled (1.3 wide, 0.7 deep, 6.6 long, with a square bearing face). Bond alone would
   still be 10.0.
4. **Stacked blades:** no help. The face blade has no shoulder of its own, so its drag still passes through a bond in
   shear over the same area.
5. **Any 7075 beyond the catch edge:** in the dowel's roll-off path (audit agrees).

So with 0.65 knife-blade inserts and the current nut layout, B3 cannot be closed with margin. Every route that passes
both acceptance lines changes something outside this task's frame: the insert stock, the nut layout or the nose
dowel.

## Options that close it (decision needed)

| | change | R9c bond, 600 N μ 0.30 | outboard wall | tip under release | cost |
|---|---|---|---|---|---|
| A | **Thicker hardened insert, ≥ 1.0 mm** (ground flat stock, hardened, not a snap-off blade) with the tip step h 0.35, tip 0.65 as released, **plus** blade to s_in 2.88 | bond alone 10.04 (bound); any wall share brings it below 10, which needs the wall to take > 0.4 % of the drag | flat 0.25 → 174 MPa | 181 MPa, as released | departs from §2.1 (knife blades); the pocket is 0.35 deeper inboard; the seating floor must be specified (F4): seat on the deep floor, tip on the step through the bond line |
| B | **Nut layout:** move the contact inboard / larger periphery so that the keyed blade fits (s_in ≥ 3.55) | bond alone 8.7 | rib, 198 MPa | as released | redesign of the nut, sear and pivots; every TRIG-01 number changes |
| C | **Nose roller:** the Ø3 nose dowel turns on an axle, so the drag on the blade ≤ μ_j (r_axle/R) N | ≤ 7.1 with a Ø1.5 axle, current blade | not needed for bond | as released | a Ø1.5 axle over a 7 mm span sees about 2500 MPa in bending at 956 N, so it needs a bigger roller (dowel Ø4+): a layout change. Also changes the nut–sear friction in the latch sim (pull force and hold) |
| D | **Measure it:** coupon test of the bonded blade with a wall, pulled along its face under a normal load | measured | step or key | — | a physical test; makes R9c `measured`, not a rule change |

**Recommendation: A.** It is the only option that keeps the layout, the converged TRIG-01 results and the dowel path.
It uses a part Gabriel can make (hardened ground flat stock, or a hardened 1.0 strip, cut and stoned). It gives a
real flat both ways and leaves the tip as released. The remaining dependency is weak: the wall must take any
measurable share of the drag. The insert change touches his §2.1 decision, so it is his call.
