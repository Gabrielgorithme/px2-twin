# Arm tip only: bodies for Fusion (one hand, +y)

Gabriel, 1 January 2027: optimise the tips again, "not taking the front cylinder for granted". Frame B (x forward, y left, z up), mm, N. Everything simulated on assumed loads. Made by `../tip.py`; all numbers in `setup.json`.
Knob's axis: x -190.487, y 38.5. The pull points 41.1 degrees from x towards y: (0.7533, 0.6577, 0).

| File in `step/` | Use | What |
|---|---|---|
| `keep_stub` | preserve | 4 mm slice of the "tie" arm, 25 to 21 behind the knob's axis, square to the pull. There: behind the top step's end and clear of the thin bridge |
| `keep_sleeve` | preserve | open sleeve, 1.8 of wall round the D13 bore, with the floor and the screw's 90 degree seat; z 9 to 19, outside D16.6. Nothing else under the knob's foot |
| `nogo_plug` | obstacle | the hole, filled, 0.05 smaller in radius |
| `nogo_cable` | obstacle | only above z 19: the cable over the cycle with 1 mm beside it, and 15 mm round the knob to slip the eye on |
| `nogo_back` | obstacle | behind the held face (side handle, riser), and y under 18 (body, lever) |
| `nogo_frame` | obstacle | shell round the room: x -224 to -150, y 5 to 75, z 9 to 23.7. Under z 9 are the hex key and the stock's end |

No two bodies overlap. They touch face to face on purpose.
Room: 20 to 25 mm further forward and 22 further out than any arm so far. The only neighbour out there is the limb, at y 80.9 or more over the cycle; the string runs at z 25 and y under 28.

## Hold
`keep_stub`'s flat face nearest the bow's middle (centre -207.5, 19.9, 17.8; the other flat face, at -204.7, 22.8, stays free), fixed in x, y, z.

## Loads (N, by component; force on the faces named)
| Case | bore wall, front half: two faces, centres (-188.3, 43.2, 15.9) and (-184.7, 35.9, 15.9) | sleeve's top, front half: centre (-186.8, 41.7, 19) | screw's seat: the three large cone faces at z 10.4 |
|---|---|---|---|
| ring_up | 3804.1, 3321.3, 0 | 0, 0, -4983.3 | 0, 0, +5143.3 |
| ring_down | 3804.1, 3321.3, 0 | 0, 0, -4983.3 | 0, 0, +4923.3 |
| dry_level | 3804.1, 3321.3, 0 | 0, 0, -4983.3 | 0, 0, +4983.3 |

Each row is one total force over all the faces of its column together. Gravity off.
Why this way: the pull acts at z 21, the wall's middle is z 16.15, so the knob tips with 5050 x 4.85 = 24.5 Nm. The foot presses down on the front, the screw pulls up. On the half ring (centre 4.91 in front of the axis) that pair is 4983 N.
In the saved contact solve of "tie" the foot presses 3900 N at 5.0 in front of the axis, the wall takes 3830 N at z 16.15 and friction carries the rest. So these loads are on the strong side.
The screw's clamp (about 3 kN at 4 Nm, by hand) squeezes the sleeve only between foot and seat and is not in the loads.

## Where not to judge the factor
- The held face's edge: 256 MPa on "tie", a mark of the hold.
- The bore's upper edge at the ends of the loaded half, z 18: 372 MPa on "tie", where the plain force stops. The contact solve judges that spot (297 there).

## Does it tell the truth?
"tie"'s own outer half with this hold and these loads, against the whole "tie" in contact, one density (`check.json`): highest slices 270 against 275, 258 against 258, 213 against 210 MPa. Low beside the sleeve, where little is pulled, it reads up to 27 MPa more.

## Not in it
Ringing beyond the plain 160 up and 60 down; the arm's root. Judge the result on the whole bar with `../judge.py`.
