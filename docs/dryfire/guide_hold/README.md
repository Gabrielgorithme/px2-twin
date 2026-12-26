# GUIDE-HOLD: how the bolt guide is held down, and what it takes

`simulated` on `assumed` inputs: DRYFIRE-HITS' bow and its 30 sets of inputs, limb E 37 GPa, cord EA 313 kN, no bolt. No dry fire measured. Shapes from his CAD's export px2_2026-12-25; the CAD files still have the hashes recorded with it.

    python -m docs.dryfire.guide_hold.shapes | plate_fe | fit | study held | study today 60 | loads | verdict | room | picture      (in this order)

## 1. What changed in the model
DRYFIRE-HITS put the guide on solid ground. It really stands on the two MidPlateV2 strips (z 19.1 to 23), which give 1.0 mm per 100 N at the front lug, because at the front only the 1.3 mm web beside the carriage's notch carries them (`plate_fe.json`). Now guide and strips bend together (`hold.py`), and OutPlateV2 is hit on its own outline, without the notch.
`docs/dryfire/swing/model.py` got one option, `strips`, off by default; off, the likely run repeats to 0.0 N.
Checks: the beam strip follows the plate's solid FE within about 5 % where it moves most; replaying the runs' pushes gives the string model's own guide stress within 3 % at 9 in 10 (108 against 111 MPa) and 7 % at worst (131 against 140; the higher is used).
Runs: `held` 30 draws to 120 ms (one cut at 114); `today` 30 draws to 60 ms (three cut at 50 to 52).

## 2. Ways to hold it
| Way | What he machines | Guide comes off | What it weakens | |
|---|---|---|---|---|
| **M2 x 6 set screws from the sides**, two pairs, at x -150 and -27.5 | 2 tapped M2 holes per MidPlateV2, 2 key holes of 1.6 mm per OutPlateV2, 2 holes per liner, 4 blind holes of 2.1 mm in the guide | yes: 0.9 mm hex key from outside, back each screw out 2.1 mm, lift | next to nothing: the holes sit at mid height of the strips | **chosen** |
| Cross pin through plates and guide | 2 reamed holes through three parts | only with an OutPlateV2 off | the same | nothing stops the pin from walking 2.5 mm into the carriage's lane; glued, the guide is no longer removable |
| Lugs hooked under the plate, slid in, then locked | a closed-top pocket in each plate, thinner lugs | yes | pocket deeper in the strip | still needs a screw against sliding (up to 440 N along the bow), with no room for one |
| Screw from above through an ear | ears on the guide, a notch and an edge-on M2 in each strip | yes, easiest | strip 3.9 to 2.4 mm high with a hole in it: about a quarter of its bending strength left | no |
| Post down to the plates' middle | - | - | - | impossible: the carriage's front pin runs across there at z 17 |

## 3. The chosen shape
- Guide, 6061-T6 as today: bar 1.0 mm deeper underneath, x -171 to -13, lugs and everything above unchanged. 8.5 to 11.3 g. The extra millimetre makes room for the screw holes and takes the guide's bending down. One more set-up, upside down: a 1 mm step along both edges, up to the lugs' undersides.
- Screws: M2 x 6 flat or cup point, **plain steel class 45H, not stainless** (needs 727 MPa at the 9-in-10 load; stainless is far below), drop of threadlocker. Tail 0.1 mm inside the plate, 2.0 mm in the guide. Hole heights z 21.2 (rear) and 21.3 (front).
- The liner lies on the right plate and on the left OutPlateV2: 2.2 mm holes on the right, 1.6 mm key holes on the left. Screws go in before the OutPlateV2s; to undo them the carriage must not stand in front of them (stowed is fine).
- Holes in the plates change nothing at their weak spots: OutPlateV2's slot end 567 MPa per still 100 N with and without; MidPlateV2 111 MPa at the holes against 372 at the slot's end (FE, two densities within 5 %).

## 4. Loads and stresses, typical / 9 in 10 / worst of 30 (`loads.json`, `verdict.json`)
"Play" is 0.05 mm at the screws, as drilled.

| | held, no play | held, with play | today, loose |
|---|---|---|---|
| Guide leaves its pockets | 0 of 30 | 0 of 30 | 30 of 30, at 22 to 36 ms |
| Most it lifts at the front end, mm | 0.10 / 0.14 / 0.21 | 0.22 / 0.29 / 0.36 | up to 190 in 60 ms |
| Load on one screw, N | 117 / 184 / 217 | 123 / 214 / 319 | - |
| Screw, bending and shear, u of 1100 MPa (assumed) | 0.36 / 0.57 / 0.67 | 0.38 / **0.66** / 0.98 | - |
| Guide bending, u of 276 | 0.26 / 0.40 / 0.51 | 0.30 / 0.45 / 0.53 | 0.92 / 1.83 / 2.07 |
| Guide at a screw hole, u | 0.38 / 0.66 / 0.74 | 0.42 / **0.69** / 0.94 | - |
| MidPlateV2 strip at its slot's rear end, u of 460 | 0.38 / 0.60 / 0.94 | 0.33 / 0.59 / 0.86 | 0.23 / 0.38 / 0.48 |
| OutPlateV2 strip at its slot's rear end, u of 460 | 0.37 / 0.63 / 0.92 | same pushes | 0.24 / 0.44 / 0.51 |
| MidPlateV2 web, on its sharp edge, u of 460 | 0.78 / 1.24 / 1.69 | 0.77 / **1.37** / 1.87 | 0.55 / 0.90 / 1.30 until it jumps |
| Same, 0.8 mm from the edge | 0.47 / 0.74 / 1.01 | 0.46 / 0.82 / 1.12 | 0.33 / 0.54 / 0.78 |

- The guide bends far less than when it was on solid ground because the strips give and the OutPlateV2s then catch the string.
- Lug undersides: 585 N on the front pair at 9 in 10 is about 320 MPa on 0.9 mm2 each (hand), under 6061's bearing yield of about 390 (assumed, handbook order); 822 N at worst may leave a small dent, which harms nothing.
- String peak at the cam post 2840 / 3110 / 3740 N held: the 9-in-10 value is rule 28's 3100 N; one run of 30 goes above its band (3460).

## 5. The web beside the carriage's notch: settled
**It can yield in a dry fire, today already, and more often with the guide held.** Over 460 MPa on the sharp edge at x 2.2 to 2.7, z 10.7, |y| 6.2 to 6.4: 2 runs of 30 today before the guide jumps out, 5 held, 7 with play. Until the moment it jumps today, holding it changes nothing (9 in 10: 417 against 414 MPa); afterwards a held guide keeps passing the later hits on.
- The peak grows 14 to 16 % at each halving of the mesh: a sharp inside corner, so the number is "about", not converged. At 0.8 mm from it the stress is 0.6 of the peak, under yield in at least 9 of 10. Expect a small local set, not a break; no elastic-plastic run was made.
- If a web did break, the guide would still hang on both strips by its screws.
- Rule 28 (no yield in one dry fire, a real limit) is not met there. MID-BR found no room to reshape the web; a rounded floor edge in the notch was not tried. Not part of this change.
- DRYFIRE-HITS' OutPlateV2 u 0.75 came from the beam alone; its FE used the twin's faceted mesh (349 MPa per 100 N). On the CAD solid the slot's end reads 567, 1.39 times the beam. The table has that factor.

## 6. Room (`room.json`), old against new
| | today | new |
|---|---|---|
| Bolt with vanes to guide; string to guide in a normal shot; carriage swinging over the guide | 1.72 / 0.47 / 0.69 mm (established) | the same: nothing above today's underside moves, and the screws end inside the plates |
| Carriage's pin under the guide | 1.90 mm | 0.90 mm |
| Top edge of the plates' slot, where the sliders run, to the underside | 1.29 mm rear | 0.29 mm rear, 0.77 front |
| Nut when it turns | 1.09 mm | 1.09 (the new corner: 1.93) |
