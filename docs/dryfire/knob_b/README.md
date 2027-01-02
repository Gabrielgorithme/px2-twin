# KNOB-B-CHECK: knob B, final dimensions

Gabriel's pick of 31 December (`docs/cards/KNOB-LOOK_shapes.png`, B): a separate `CableKnob`, its spigot in a round hole of the bar, one flush M6 screw from below.
Built on KNOB-LOOK (`../knob_look/`): same bar (his CAD of 12-30), loads, hold and dry fires. Frame B, mm: arm z 9 to 19, knob's top z 23.5, cable z 21.

| File | What |
|---|---|
| `model.py`, `results.json` | contact solves of bar, knob and screw |
| `ring.py`, `ring.json` | dry fires with ringing on B's own bar, today's bar beside it |
| `shotcount.py`, `shot.json` | fatigue in ordinary shots |
| `thread.py`, `thread.json` | screw and thread stack-up, stripping by hand |
| `room.py`, `room.json` | room round the knob over the firing cycle |
| `export.py`, `export.json`, `*.step` | STEP files, read back |

`CableKnob_*.step`: on the knob's axis, foot at z 0, spigot down. `Tensioner_B.step`: in the frame of his Tensioner part, both hands. The tap hole is drawn D5.0; the solves carry the thread at its stress diameter, 5.06.

## Dimensions to draw
Heights on the knob are from its foot (the face that sits on the arm), up positive.

| Knob, 7075-T6 | Size | Tolerance | Why |
|---|---|---|---|
| Groove floor, **the size he cuts to the cable** | D16.6 to D19.0 | +-0.05 | 0 to 2.8 mm of cable |
| Rim | floor + 3.0 (D19.6 to D22.0) | +-0.1 | groove 1.5 deep |
| Foot | floor + 1.0 (D17.6 to D20.0) | +-0.1 | |
| Groove | R1.5, middle at +2.0 | +-0.05 | his T-cutter D6 R1.5, one pass |
| Top | +4.5, edge 0.3 x 45 deg | +-0.1 | as on the picture |
| Spigot | D13.0, 5.4 long, end broken 0.7 x 45 deg | **cut to its hole: 0.02 play on the diameter at most** (coordinator, 2027-01-01; was 0.03); length 0 / **-0.05** | more play makes the screw carry the cable: knob in a dry fire u 0.80 at 0.02, 0.91 at 0.03 (largest knob), over yield at 0.06; it must not touch the hole's floor |
| Spigot's root | **R0.6, with the bar's longer flare only** (R0.4 in his CAD until BAR-FLARE-CAD) | 0 / **-0.05** | R0.4 yields in the strongest dry fire, 5350 N: u 1.08, R0.5 0.97, R0.55 0.93, R0.6 0.90 (KNOB-ON-FLARE, 2027-01-02). It ends at D14.2, the longer flare's mouth is D14.29. Larger, or on a bar with the old mouth (D14.22), the knob can stand on its round and not on its foot |
| Free bore for the screw | D6.4, from the spigot's end, 1.4 deep; **1.9 at most**, only if no bought screw passes the hand check below | +-0.1; the 1.9 is 0 / -0.1 | room for the part under the screw's head that has no thread |
| Tap hole | D5.0, **flat floor**, 8.6 deep from the spigot's end | **+-0.05** | 1.3 mm of metal left under the top, 1.1 with top, spigot and hole all at their worst |
| Thread | M6, full to at least 6.35 from the spigot's end | | longest screw reaches 6.22, in the thinnest arm |

| Bar (`Tensioner`), each side | Size | Tolerance | Why |
|---|---|---|---|
| Arm's thickness at the knob | 10.0 | +-0.05 | a thinner arm lets the screw reach further into the knob, one for one |
| Hole, from above | D13.0, 5.6 deep, floor corner R0.5 | D +0.05 / 0; depth +-0.05 | cut first; the spigot is fitted to it |
| Its upper edge | 0.6 x 45 deg | +-0.1 | under the knob's foot, hidden |
| Through hole | D6.4 | +-0.1 | |
| Seat, from below | 90 deg, **D13.6** at the underside | +-0.1 | a real M6 head sits 0.03 to 0.48 inside |
| Seat's upper edge | from D7.2, 0.4 wide by 1.0 high | +-0.1 | takes the sharp edge off |
| Screw | M6 x 10, ISO 10642, class 10.9 (12.9 is as good), with its bevelled end as bought: never sawn flat (KNOB-B-MESH: the last thread in the knob then reads up to u 0.92 in fatigue, 0.58 with the bevel) | stock | **4 N·m** and a drop of threadlocker |

## How the thread is made
From below, in the set-up that makes the spigot: his 4 mm flat end mill (T40, 12 mm flutes) opens D6.4 x 1.4, then D5.0 x 8.6 with a flat floor. No drill point: a 118 degree point that leaves 1.0 mm under the top would end the full thread at z 18.8, short of the longest screw's end.
Tap with a bottoming tap (lead of 2 threads at most), stopped 0.2 off the floor.
**Fit:** mill the bar's hole first. Then take the spigot down 0.01 at a time until it slides in by hand without a shake: 0.02 of play at most. How that feels: `docs/strings/BUILD_STRINGS.md`, section 4. It goes the same way for a bigger knob later.
A 45 degree bevel at the start of the thread was tried and is worse in the model: leave the step square, or break it by 0.1 only.

## Check each bought screw by hand, before fitting
ISO 10642 lets a short screw stay without full thread for up to 3 mm under its head. The knob as drawn takes 2.0 mm at the worst mix of tolerances, so a screw within the standard can jam there before it clamps. With an ISO 10642 head the blind end is safe by its dimensions and the head end needs this check. With the lower DIN 7991 head of the screw on the list (P59) the screw sits deeper: 0.06 mm is left at the blind end with a 3.3 head, and it can be 0.14 short at 3.1 (computed, `thread.py`; `docs/handoffs/KNOB-SCREW-SHOP.md`). The same check finds both: if every screw stops at the same depth, tap closer to the flat floor.
1. Lay the screw in the bar's seat, without the knob. Measure how deep its flat face sits below the arm's underside: `r`, 0 to 0.5 (DIN 7991 head: 0.45 to 0.55 at 3.3 high, 0.65 to 0.75 at 3.1).
2. Turn the screw into the knob alone, by hand, until it stops. Measure from the spigot's end to the head's flat face: `gap`.
3. **`gap` must be 4.5 - r or less.** Then the screw clamps with at least 0.05 to spare.

If `gap` is too big, see which end stopped it:
- The plain part under the head has reached the thread: **use another screw**, one threaded closer to its head. Only if none passes, deepen the D6.4 bore by what is missing, **to 1.9 at most**, and fit that spigot with 0.02 of play at most: the knob then reads u 0.86 in a dry fire (0.92 at 0.03 of play), against 0.80 (0.91) for the worst knob as drawn. Never go deeper: a bore that takes every screw of the standard (2.4) could leave only 0.5 mm of thread, and that strips (u 1.46).
- The point has reached the end of the thread: tap again, closer to the floor.
