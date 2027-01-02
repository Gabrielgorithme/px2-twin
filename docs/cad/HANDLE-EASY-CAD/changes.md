## What changed, old against new
- **Grip halves:** room of the bow's side plates open to the inside face; its floor 6.9 from the middle with an R1.0 corner; both key slots 0.9 / 0.5 longer; fields under the wood flat at 9.2; hollows 5.0 deep, two instead of three; heel R10 on both; pin holes 8.02; M5 holes 7.8 deep; stop edge R0.5. Left also: screw heads' seats at 10.2, screw holes 5.3, crank window longer, R0.5 at the stub behind the lever.
- **Woods:** side woods' undersides flat. Middle wood 8.2 thick, glued to the right half only, no windows, spacer holes 10.05, more air round the key's eye.
- **Key and bow piece:** fresh trees in the same files, one outline each. Bow face at 23.227 degrees (was 23.00). M6x20 instead of M6x16.
- **Bow body:** middle part's inner corner R2.1, neck 0.5 towards pin B, blind holes; halves' cheek pocket corner R2.1, nut pocket 7.2 wide; cheeks follow.
- **Links and lever:** M2.5 set screws in the long links, M3 in the short one, all through to the bore; notch corner and lever neck R2.2; 0.2 of stock on the short link's flat, written in the part.
- **Long pins** 30 with an M5 pull thread. Set screws: M2.5x3 x4, M2.5x4 x2, M3x3 x2, M3x4 x1.
- **A. Handles:** key home 0.5 locked and 5.9 between; three M5 heads and the rear spring sit on the new faces.
- **PX2:** the mate of the handle's second M6 screw (`Conc_MidPlateLeft_Low`) was switched off in Load, before this task. It is on now; without it the bow turned 0.22 degrees.

## Different from the list
- Set screws at the handle end of the long links: M2.5x4 with an M2.5x3 on top, not x5. The holes are opened to 3.0 (long) and 3.6 (short) beyond 10.5.
- First key slot's outer round: the low flank and two corners. SolidWorks refuses it with the rear wall too.
- Room of the plates: rounded R1.0 all round its floor.
- Middle wood: the key's eye room is 1.5 longer towards pin B, R4.45.
- Side woods read "agent standard NO" for the knurl's two surface features, there before this task. The body's stock reads NO for default names in `Fillet_TopRound`, and its left and right halves NO for `CrankRelief140_A` and one or two old sketches: all the same in the files before this edit.

## The list, line by line (second session, read on the STEPs of the saved files)
Every line of `docs/handles/fold/mill/plan/CHANGES.md` was looked up on the exported solids, or in the size the script set where the solid does not show it (heel R10). All are in, except the points under "Different from the list". Not written above before:
- **Halves:** run-out R2.0 centred at (-29.6, -9.1); rear corner of the room R2.1, room to 11.0 from the middle.
- **Bow body, middle:** hook 5.5 thick, four riser holes 12 deep, M6 13 deep. Left and right: M6 13 deep, nut pocket corner R1.1; cheeks' step edge R2.2.
- **Middle wood:** rear spring's room 6.9 deep.
- **Links:** both set-screw holes parallel, 36 degrees off the arm (long) and 30 degrees off the link's line (short).

## Where drawn and planned solid differ, explained
- **0.92 mm, right half, top front (20.7, -11, 12.5), and 0.35 on both:** the planned solid has a shallow dip there; the drawn top edge runs straight over it. More metal, nothing passes there in the fold (halves in the plan's places, lever and outer walnut as planned).
- **0.58 mm, key, wedge's foot (15.2, 5.1, -3.0):** the R1.0 at the foot of the bar ends differently in the rod's R2.2 hollow, less than 1 mm wide. It never gets near a slot's end. Harmless.
- **588 mm3 more in the bow body's middle:** riser holes blind instead of through, M6 shorter; the rest is a 0.05 sideways offset between the two frames.
- **Sharp corners `flat_mill_check` flags:** the solids' own hollow edges are in `sharp.json`. All but one are floor edges at one depth, steps of 0.3 or less, or places where the cutter's round may stay (bow piece, ears to plate: R1 with 0.9 free). The one is on the bench list.

## Proofs added on 12-28, 22:22 to 22:28 (copies in scratch, nothing saved, originals' hashes unchanged)
- `edit_test` on three different dimensions each: bow body left and right, both cheeks, both side woods, lever. All rows pass: 0 errors, every shape came back.
- The body's left and right halves are cut from `HandleStock`: rebuilt alone on a copy, without that file open, they lose it and show errors (6 right, 2 left). With it open: 0 errors and the saved volumes. So open `HandleStock` first when editing them outside the assembly.
- On the body's left half `Front_L`, `Relief_W` and `Relief_L` can be changed without moving any metal at the sizes tried: older dimensions, not touched here.
- The lever's `PadCorner_R` cannot grow from 3.2 to 3.3: the lip's sketch then crosses itself. It can stay; not touched here.
- `patch_audit` on the side woods: no feature only corrects an earlier one. SolidWorks failed 1 body comparison on the left and 2 on the right, so that is a minimum.
- `flat_mill_check` on the body's halves, along x, two FAIL lines each: the R2.0 nose round of the blank, there before this task, cut with a ball; and a "sharp internal corner" (5.01 mm right, 0.03 left) that is an outside corner on the solid, 97 and about 104 degrees of metal, so no cutter has to reach it. Cheeks: no FAIL line.

## Bench
- **Middle wood:** cut the upright corner of the front spring's room square with a chisel, 8 mm deep: a cutter's round there touches the end of the spring.
- **Short link:** the CAD shows its flat to size, leave 0.2 on it. It stops the fold against the piece behind the bow, so they touch there on purpose. File the flat at assembly until the key has 1 mm of travel left; 0.05 mm off the flat moves the key 0.4 mm.
- After the first days of use, look at the front corner of the face that stops the handle under the bow: a mark there says the edge is working too hard.
- **Folded lock:** the key has to slide in until it is tight, about 0.7 mm farther than drawn. Do this before filing the short link's flat to size: 0.05 mm off a slot's flank costs 0.7 mm of key travel.
  1. Marking blue on the low flank of both slots. Fold the handle, let the lever go, press the lever to open. Good: the key leaves a mark on both sides. Then shake it folded: no rattle.
  2. Only one side marked: slide a 0.05 feeler under the key on the bare side. It goes in: file the marked flank, a few strokes, blue again, until it no longer does. Better: go on until both sides mark; with 0.05 left, the bare side takes only about a tenth of a hard knock, with 0.10 nothing (simulated). About ten minutes. Do not skip it: at 0.05 the key and links read u 0.56 to 0.60 (simulated, his saved key, one density); more than that was not solved with his key.
  3. Rattle or a lever that comes back by hand: something stops the key (dirt, a burr, a spring). Find it before using the handle. A key that hangs loose reads u 0.89 at least (simulated, still climbing with a finer mesh): that is a fault to repair, not a value to accept.
- **Handle down:** blue on the lip of the bow body's hook, where the key grips it. The lip is slightly round both ways (R20 along, R200 across, highest 1.2 behind its front end; `docs/handoffs/HANDLE-KEY-SEAT.md`). Good: one mark, clear of the front end and of both side edges. A mark that reaches the front end or a side edge: ease that edge with a fine file until it no longer does. Flat as first drawn, the lip is over yield in a hard knock (u 1.09 with no milling error, simulated).
- **Assemble the key, its slots and the hook dry.** Under a hard knock the key needs friction of at most 0.064 to stay in, without counting its two springs; greased aluminium gives about 0.1 (handbook, assumed), only 1.6 times that (planar model, `docs/handoffs/HANDLE-KEY-STATE.md`). If it drags dry: a trace of grease, then lean hard on the grip's end, handle down, and watch that the key does not creep back. Not tried yet.
