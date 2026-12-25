# PLAY-DECOCK: a cocked bow can be let down in Play without a shot

## Result (session 1, 2026-12-23)
Status: ready.
In Play, a cocked bow is let down by pulling the lever back to the rear stop, holding the trigger past its break and
easing the lever forward. It ends at rest, stowed, no shot. The energy left unexplained is 0.2 % of the 15.4 J stored
(simulated). The hand force shows in the existing gauge: at most 56.8 N while easing down (simulated).

The nut and the hooks do share the string (latch_contact, trigger held): the nut takes at most 103 N of about 380 N,
3.4 mm from the rear stop, at the assumed friction of 0.15.

**It can hang.** A slow release jams the nut on the sear at a friction of 0.23 or more (every contact and pin alike;
0.25 with the pins greased at 0.15, 0.20 with dry pins at 0.30). The string is then on the nut with only friction
holding it; the way out is back to the rear stop. Nominal geometry, tolerances not included: the older sear's worst of
300 builds sat 0.04 lower (`docs/sear_cad/release_lock`). Play runs at 0.15, never shows the jam, and says so on the
latch chip's marker, on click.

Shot path and existing simulators unchanged. No colour, material or camera change; the only new visible items are the
chip text "letting down" and the existing marker.

Auditor, first: `decock.py` `nut_force` (signs of friction) and `mode.js` `decock()` (the ledger).

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Energy unexplained, eased down | 0.20 % (0.031 J of 15.4 J) | 1 % | x5 | simulated | `px2_twin/web/3d/test_toy_decock.py` |
| Same, trigger pulled with nut and hooks sharing | 0.20 % | 1 % | x5 | simulated | same |
| Same, cocked by hand from rest, then lever let go | 0.003 % | 1 % | | simulated | same |
| Hand force easing down, largest | 56.8 N | 120 N | x2.1 | simulated | same, `run_checks` part 1 |
| String on the nut, peak | 103 N at 3.4 mm | 369 N (all of it: hangs) | x3.6 | simulated, friction assumed | `px2_twin/decock/decock.py`, `by_mu` |
| Friction where it hangs, all alike | 0.23 | 0.15 assumed | x1.5 | simulated | `decock.py`, `hang` |
| same, pins at 0.15 / at 0.30 | 0.25 / 0.20 | | | simulated | same |
| same, finger off the trigger | 0.22 | | | simulated | same |
| Work done on the nut | 0.107 J | | | simulated, friction assumed | same, `work_on_nut_J` |

Nut peak against friction (simulated): 0.05: 53 N; 0.10: 70 N; 0.15: 103 N; 0.20: about 195 N; 0.25 and 0.30: hangs.

Let down slowly, friction 0.15 (simulated, from the packs; hand = the returning force x the hooks' share):

| Carriage from the rear stop, mm | 3.0 | 3.4 | 4.0 | 5.0 | 8.0 | 10 | 20 | 40 | 80 | 120 |
|---|---|---|---|---|---|---|---|---|---|---|
| String on hooks, N | 358 | 281 | 348 | 360 | 342 | 329 | 274 | 179 | 61 | 13 |
| String on nut, N | 25 | 99 | 27 | 9 | 6 | 6 | 0 | 0 | 0 | 0 |
| Nut angle, deg | 2.7 | 5.1 | 9.2 | 16.9 | 31.1 | 33.0 | 33.0 | 33.0 | 33.0 | 33.0 |
| Hand at the grip, N | 35 | 28 | 36 | 40 | 44 | 47 | 55 | 54 | 23 | 4 |

The peak is about 0.1 mm wide, so a frame can step over it: the 103 N is the fine table's.

## What is simplified
- Forces are quasi-static balances on kinematic poses. A fast release would carry through where a slow one hangs.
- Trigger pulled while the nut still has part of the string: the string falls onto the hooks. That energy (0.64 J at
  6 mm) is counted as lost; the knock on the hooks is not modelled (assumed).
- While the hooks have any of the string, the trigger runs on its spring alone (as before), so its force is too low there.
- Moving back towards the stop, nut and sear stay put until the closer reaches the nut (display rule).
- Two models meet here: latch_contact has the string touch the nut at 2.2 mm, STR-HAND at 3.0 mm. Letting down follows
  latch_contact, the normal hand-over still STR-HAND.
- The 0.2 % is where draw_force's stored energy and the lever tables' integral differ, not a loss.

## Decisions
- 2026-12-23 Decided: new code in `px2_twin/decock/`; alternatives `px2_twin/sims/` (the spec), `px2_twin/toy/`; why a file there re-keys every build cache or toy pack (10 to 25 min of bakes).
- 2026-12-23 Decided: the pack bakes when first asked for (about 15 s); alternative the background list; why `test_play_first_use_from_empty_toy_cache` fixes that list at five packs.
- 2026-12-23 Decided: a build without the pack opens Play without letting down; alternative refuse Play; why disturbs least.
- 2026-12-23 Decided: Play does not act out the jam, the marker states the limit; alternative a friction slider; why friction here is assumed, nothing measured.
- 2026-12-23 Decided: letting down starts where the string has turned the sear back to the pose the trigger holds it at (about 2.3 mm); why before that, letting go of the trigger still holds the string.

## Next steps
None.
