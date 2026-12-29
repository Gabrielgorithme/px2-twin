# Carriage side friction: his path is right for the old carriage; the link removes most of it, not all

**Look at first**
1. **As drawn, the carriage has no side play outward.** It is 20.00 mm wide (spacer 7.80 + two plates of 6.10) and the outer liners are 20.00 apart. The 0.10 mm of play is all on the inner liners. Any width error squeezes it.
2. **A glued tape would not fit.** The plate is 1.90 thick in a 2.00 slot. igus' tapes add 0.15 to 0.21 mm of adhesive each (A160 and V400 pages; no W300 tape found). Two leave about 1.6 to 1.7. The shopping list has no liner line.
3. **"Completely mitigated" is not shown.** Nothing here is measured, and the first prototype's sizes are not in the repo.

## His path, step by step
| Step | Verdict | Old, two loose plates | New, linked |
|---|---|---|---|
| Sideways force | **Right.** The string pulls the two sides toward each other: 0 N at the catch, 20 at mid-travel, 136 per side at the rear stop | 141 N per side (its string seat sat further out) | The pair cancels through the spacer. Left over: 4 N if one limb is 5 % weaker, 13 to 35 N if the hand pulls sideways |
| Displacement | **Right for the old one** | Each plate moves in 0.10 mm, top first | Plates don't close in; they bow **out** 0.007 to 0.017 mm at the rear stop, onto the outer liners |
| Pressure on the liners | **Right, as an edge** | About a tenth of the area, at the plates' top edge: about 15 MPa, 40 at the edge | Under 1 MPa on average, 12 at the liner's top edge. Limit 60 |
| Friction | **Right, but it follows the force, not the pressure:** a bigger liner would not lower it | 56 to 78 N at the rear stop, 14 to 20 % of the string's pull | 7 N (1.7 %) with no play, about 0 with 0.02 mm of play, 15 N (3.8 %) with everything against it |

Friction coefficient 0.2 (assumed). igus gives 0.08 to 0.23, dry, on steel; it gives no friction value for aluminium, so I ran 0.1 to 0.3.

## What it costs (liner friction varied, slot friction kept at the twin's 0.2)
| | Sum of side forces, rear stop | Friction at 0.1 / 0.2 / 0.3 | Peak hand force (87 N without) | Cocking work |
|---|---|---|---|---|
| Old, unlinked | 282 to 392 N | 28-41 / 56-78 / 85-113 N | +6-7 / **+12-15** / +18-22 % | +5-6 / +10-13 / +15-19 % |
| New, string pair only, no play, stiff body (upper bound) | 33 N | 3 / 7 / 10 N | +0.8 / **+1.7** / +2.5 % | +0.8 / +1.6 / +2.3 % |
| New, plus limbs 5 % unequal and hand 20 % off line | 74 N | 7 / 15 / 23 N | +1.9 / **+3.9** / +6.0 % | +1.9 / +3.9 / +6.0 % |

- **Removed by the link** (0.2, rear stop): 88 to 92 % of the prototype's side friction, 74 to 81 % with everything against it.
- **Bolt speed and shot energy: 0 % lost.** The nut sits in the body, not on the carriage; the carriage is folded forward before the shot. Nut, sear and bolt put no side force on it.
- **The twin leaves this friction out** (checked in `carriage_statics`): it has only the slots' up/down friction, about 4.0 J per cocking, more than the liners even on the old carriage.
- **Binding:** no. It would need a coefficient of about 1.0 (old) or 2.5 (new).
- **At the latch:** nothing changes. Going forward the lever comes back a little weaker. A constant 10 N squeeze would stop it by itself 2 to 5 mm before the catch.
- **igus' pressure x speed limit** (0.23 MPa m/s, continuous): new about 0.06, fine. Old about 1.5, over, but only for a second per shot. Hand speed 0.1 m/s assumed.

## Errors in the new one (hand calculation)
- **0.05 mm too wide:** 1 N per side at mid-travel, where the 2 mm outer plates give way; 5 to 9 N in the last 15 to 25 mm before the latch; 14 to 27 N if the body did not give.
- **Plates 0.05 mm out of parallel:** about the same, at one end only.
- **Spacer screw** (M2.5, oiled, 0.57 N·m): the link depends on it. The joint's margin at the rear stop is only 1.08 (TWIN-FIX3).

## Cheapest test, on his first prototype
1. **String off, lever unhooked:** pull the carriage with a kitchen scale. Its own weight gives under 5 g. 200 g means about 10 N of squeeze.
2. **String on, no bolt, a luggage scale at the grip, rear pin about 118 mm behind its brace place** (string about 250 N). Pull back slowly and read; let forward slowly and read; halve the difference. Then clamp the two plates together at the top with a spacer cut to their free distance, and repeat.

| Coefficient (slots and liners) | Unlinked | Linked |
|---|---|---|
| 0.1 | 12-13 N | 8 N |
| 0.2 | 25-27 N | 16-17 N |
| 0.3 | 40-43 N | 25-27 N |

**The half-difference should fall by 35 to 40 %, whatever the coefficient.** Under 15 % means the friction comes from somewhere else.

## One change worth making
**Spacer 7.80 to 7.70 mm:** 0.05 play on each face, more than the 0.017 bow, and it takes 0.1 mm of width error. Price: plate to bolt guide 0.50 to 0.45, tooth to nut 0.575 to 0.525. Better still, cut the spacer last, to the measured body, for 0.1 mm of total play. Don't thin the plate (stress already 0.85 of its limit). A larger liner or a lead-in gains nothing.

## Unsure
- **Old carriage:** taken as today's plates without the link, string seat at 10 mm. If his was different, the 14 to 20 % moves.
- **Bow-out:** one mesh, the 5 December plate shape, joint assumed closed, rear pin's own bending left out. The 0.05 mm squeeze was not solved in 3D (queue busy); one of my short solves may still run there.
- **Hand push:** from LEVER-RING; the 20 % off line is my assumption.
- **Geometry:** 27 December mesh. Later CAD edits list no thickness change to the carriage or body plates; not read again in SolidWorks.

Scripts: `side_model.py`, `effect.py`, `bench.py`, `toe_fe.py`, `lane_stiffness.py`, `body_stiff.py`, `contact_area.py`, `dump_loads.py` (results in the `.json` beside them). Loads: twin build p2_sized, limb E 35 GPa, simulated.
igus pages: [W300 material data](https://www.igus.eu/info/plain-bearings-w300-material-data), [A160 tape](https://www.igus.com/product/iglidur_T_A160), [V400 tape](https://www.igus.co.uk/product/682).
