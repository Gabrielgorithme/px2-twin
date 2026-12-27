# DRYFIRE-PARTS: notes behind the handoff

**The shape to draw is section 8's `w13` (14.0 mm tall, DRYFIRE-PARTS-SLIM), once Gabriel says yes to it; `s9` is over his 15 mm stock.**

Per side, `simulated` on `assumed` loads unless said otherwise. Settled dry fire: cable 5050 N (band to 5350), axle 4750 N. 7075 yield 460 MPa, target u 0.85 = 391 MPa.

## 1. Knob joint: shoulder screw instead of the M6x20 countersunk
**Session 4 took the next size, Ø10 / M8 (section 2, "Session 4"); this section is the comparison that chose the kind of joint, with its first sizes.**

ISO 7379 screw, shoulder Ø8 x 16, thread M6 x 11, 12.9, head Ø13 x 5.5. The knob becomes a plain ring (Ø15 x 5, bore 8.1 with 0.5 x 45° at both ends, same cable groove): the thin lip is gone. Slot 8.1 wide, M6 washer and nut kept.

| Way | Verdict |
|---|---|
| Shoulder screw Ø8 / M6 | **chosen**: stock part, the shank takes the bending. Hand: 5350 N x 3.5 mm on Ø8 = 372 MPa, u 0.34 |
| M8 countersunk | its head, about 16 mm, does not fit in a 15 mm knob |
| Knob with its own spigot in the slot + M6 | an integral spigot to turn, and a wider slot too |
| Shoulder screw Ø6.5 / M5 | about 0.85 by hand, no margin |

The part exists as a stock size ([Fabory 8x12, M6, 12.9](https://www.fabory.com/en/hexagon-socket-head-shoulder-screw-h8-nf-e27-191-steel-12-9-%28m6%298x12/p/07121060012), [McMaster ISO 7379](https://www.mcmaster.com/products/shoulder-screws/specifications-met~iso-7379/)); no Amazon.fr listing or price found. The standard's undercuts under the head and at the thread are not in the model. Those links are for shoulder 12; the 8 x 16, M6, 12.9 is listed by [eHorst](https://www.ehorst.de/en/Fitting-shoulder-screw-ISO-7379-12-9-8-M6x16-mm-h8-1150415.html) (h8 shoulder; seen in a search result, price not read). Stack: knob 5.0 + wing 11.6 = 16.6 > 16, so the nut clamps the wing and the shoulder never bottoms (it ends 0.6 mm above the wing's underside).

**The normal shot, 1520 N (SHOT-CORD's set), does not govern.** By hand, all the pull on the screw: shoulder 1520 x 3.5 / 50.3 = 106 MPa, so ±53 MPa. On the rolled-thread limit used so far (±256 MPa, `assumed`) u 0.21, or 0.41 with a notch factor of 2 `assumed` at the undercut; today's M6x20 reads 0.97 the same way. Thread below the shoulder, if the whole bending moment of the contact solve there (2.96 N m at 5050 N, clamp included) swung with the pull: ±42 MPa, u 0.16. Aluminium, dry-fire peaks scaled to 1520 N and taken as the full maximum against 338 MPa: slot edge 0.36, rear corner 0.46, knob 0.64 (sharp bore edge, before its chamfer). The scaling leaves out the clamp's own standing stress. Clamp cap mouth 0.70 at 2020 N, unchanged part (SHOT-CORD).

## 2. Tensioner, one contact solve per shape at 5050 N (elastic, one density each; `tens.json`)
| Shape | Slot edge | Rear corner | Knob, worst / over the groove | Screw shoulder / thread core |
|---|---|---|---|---|
| CAD, DRYFIRE-SETTLE | 1.28 | 1.15 | lip 1.07-1.33 | 1.10 |
| nose 12, same thickness (`n12_k5`) | 558 MPa, 1.21 | 500, 1.09 | 732 / 422 | 490 / 590 |
| nose 13, 2 mm thicker (`n13_d2`) | 437, 0.95 | 491, 1.07 | 716 / 474 | 507 / 572 |
| nose 14, 3 mm thicker (`n14_d3`) | **408, 0.89** | 517, 1.12 | 717 / 480 | 502 / 528 |
| `pick_a`: nose 14, 4 mm thicker, fits; knob 4 high, shoulder 12 | 399, 0.87 | 543, 1.18 | 566 / 522 | 539 / 534 |
| **`pick`: same wing, corner metal reshaped; knob 5 high, shoulder 16** | **411, 0.89** | **674, 1.47**, next spot 395 | **474 / 474, 1.03** | 529 / 577 |

**The shape now fits, but it is not strong enough yet.** `pick` against its neighbours (`overlap.py`, mesh set 12-22): SafetyBolt 0.5 mm, OutPlateV2 0.27, MidPlate2 0.3, handle 0.08.

- **Slot edge**: the peak (-186.3, 40.0, 17.5) sits on the lower rim of the slot's 0.5 x 45 deg edge, where the shoulder's contact ends. The longer shoulder did not help (399 to 411). Not tried: a round R1 there instead of the chamfer.
- **Rear corner** (session 3 settles it below: the weak spot is real): 674 MPa is one spot, (-219.7, 10.5, 17.5), where the model's R1 on the lower edge stops dead at the block's side, y 10.5. The kernel would not carry that round on into the block. So it may come mostly from the model, but **that is not shown**: a corner with the round running on has not been solved. The next spot, 395 MPa, is already over 391.
- **Knob**: still over yield at the bore's upper back edge and in the groove's bottom (wall 1.95 mm). The load is the cosine law; the wrapped-rope case `pick_wrap` is not solved. 5 mm high took 566 to 474.
- **New weak spot, cured**: the inside round where the wing meets the plate's top (R1.5 today). The linear model with a fine mesh there reads **477 MPa in his CAD, u 1.04** at (-215.5, 20.7, 18.0) and 467 in the last draft; the earlier contact meshes were too coarse to see it. With R4 that round no longer shows among the highest spots; the root's highest is 364-376 MPa, elsewhere.
- Rear corner alone (`root.py`, linear): the shape of `pick` (`z2`) reads 380 MPa on the finer mesh. The contact solve reads much higher there (674), so **this linear model does not rank the corner's shapes reliably**. Use it for the root, not to accept a corner. Rows q1 and s3 to s7 in `root.json` are shapes `geom.py` no longer builds, and s5 to s7 did not clear MidPlate2 as built.
- Mass 86.3 g against 59.9 g (both cable sides are on this one part); knob 1.3 g against 0.9.

### Session 3: real rope load, shape `fit` (5050 N, one density, `tens.json`)
`fit` = `pick` with three changes: R1 at the slot's top, a sharp lower edge at the rear corner, knob Ø18 x 6 with a Ø8.05 bore. Its joins are clean:
no sharp inside corner by `tools/inside_corners.py`, clearances to the neighbours as `pick`. **It does not pass either.**

| Spot | `pick`, cosine load | `fit`, rope load | u |
|---|---|---|---|
| Slot edge, (-186.6, 40.7, 16.9) | 411 MPa | 455 | 0.99 |
| Rear corner, lower edge, (-219.6, 12.0, 16.6) | 674 | 521 | 1.13 |
| Knob, lower side of the groove | 474 | 586 | 1.27 |
| Wing root | 295 | 267 | 0.58 |
| Screw, shoulder / thread core | 529 / 577 | 618 / 566 | 0.57 / 0.52 |

- **Rope load.** The eye presses evenly round the back half of the groove, about 120 MPa. `new_wrap` and the first `fit_wrap` of this session pressed on the
  bore as well and carried 2083 N, not 5050: thrown away. The load of `fit` reads 5161 N in the reactions, 2 % high.
- **Slot edge: the R1 did not help.** Likely because the shoulder's contact ends 0.5 lower, but the knob and the load law changed in the same solve, so its own share is not known. Go back to 0.5 x 45 deg.
- **Rear corner: real, not a fault of the model.** The nodes round it agree and so does a second, separate model (502). The spot is the lower edge of the round.
- **The old linear model was wrong for the corner.** Its couple of forces tilts the wing too far and hides the lower edge (344 against 521). The rows
  named `w..` and `m..` in `root.json` take the cable's pull on a post at the cable's own height: section forces are exact, 502 against 521, 25 s a case on this PC.
  Older rows must not be used for the corner. The wing root's 477 MPa in his CAD (section 2) comes from the old model too: **not confirmed**.

**What cures the corner is a larger round in plan, and the handle's nose is in the way** (`post` model; times 1.04 for the contact solve):

| Round / cut into the block's side | Corner | Runs into the handle's nose |
|---|---|---|
| R6 / 0.5 (`w6`) | 502 MPa | no |
| R8 / 1.0 (`w8d1`), best that fits | 435, u 0.98 | no, about 0.02 left |
| R10 / 1.0 | 370 | 0.49 |
| **R12 / 1.5 (`w12d15`)** | **325, u 0.73** | 0.65 |
| R12 / 1.0 | 301 | 1.00 |
| R14 / 2.5 | 331 | 0.52 |
| R14 / 3.2 | 422 | 0.09 |

Metal lower under the corner (`w8a` to `w8f`, `m1` to `m4`) leaves a crease at the block's side and reads 458 to 748 MPa: a dead end.

**Knob alone** (`ring.json`, 80 to 460 s a case here; rope load unless said):

| Knob | Groove |
|---|---|
| Ø15 x 5 rope / cosine | 571 / 513 MPa |
| Ø16 x 5, bore 8.1 / 8.05 | 511 / 503 |
| Ø17 x 5 / Ø18 x 5 | 456 / 404 |
| Ø18 x 6, foot held flat | 371 |
| **Ø18 x 6, foot free to lift (`f20`)** | **564**, as the full model's 586 |
| **Ø18 x 7, groove 1 mm higher (z 21), foot free (`f21`)** | **398**, u 0.85 at 5050 N; bore's lower edge 462, u 0.98 |

The rows "foot held flat" are too kind: the thin 0.5 mm lip under the groove opens downwards once the foot lifts. Compare further knobs with the foot free.
More metal under the groove cures the groove. The bore's lower edge, where the shoulder's contact ends, is then the worst spot: one node group on one
mesh, to be checked finer. The loads of the ring rows are 1 to 2 % high; `f21`'s 1328 MPa is at the single held node, not a stress of the part.
A Ø18 knob's groove is 7.5 mm from the axis, not 6: **each cable must then be made about 2.4 mm longer** pin to pin (half of pi x 1.5), its throat tied at about 17 mm
instead of 14 so the eye still passes over the rim (hand geometry). None is made yet as far as the build sheet says.

### Session 4: cable 1 mm higher at the knob, R8 corner, 10 mm shoulder screw (shape `s5`)
**The cable's height at the knob rules the rear corner.** The plate behind the wing has its middle at z 18.25. A cable at z 20 pulls 1.75 mm above it, at z 21 2.75 mm.
That turns the wing the other way at the corner: its lower edge is relieved and the top edge becomes the worst spot. Section forces were checked in each row
(at y 27.5 the forces agree with the cable's pull within 7 %, the two moments that change with its height within 4 %). `root.json`, 5050 N, post model, linear:

| Corner round / cut into the block | Cable z 20 | Cable z 21 | Into the handle |
|---|---|---|---|
| R6 / 0.5 | 502 MPa | 348 | no |
| **R8 / 1.0** | 435 | **312, finer mesh 312** | **no (0.02 left)** |
| R10 / 1.5 | 396 | 291 | yes |
| R12 / 1.5 | 325 | 270 | yes |

So neither the handle's nose nor a knob that gives is needed for the corner. The contact solve `s4` below reads 311.
The larger corner rounds cut away part of the face the handle clamps on (held face from x -226 back to x -235 at R12 / 1.5), another reason for R8.

**The raised cable runs straighter.** In his CAD it climbs from z 20.0 at the knob to z 21.2 at the cam; from 21.0 it is nearly level. Over the twin's whole cycle
(`cablepath.json`, 79 of 471 samples, dry fire included) the closest other part stays the limb clamp, 1.0 mm, unchanged; no gap shrinks by more than 0.03 mm.

**Whole part with contact, M6 screw still (`s4`, 5050 N, rope load; the reactions read 5140 N, 1.8 % high; stresses as solved):**

| Spot | `fit` | `s4` | u |
|---|---|---|---|
| Rear corner | 521 MPa | **311** | 0.67 |
| Knob (Ø18 x 7, groove at z 21, R1 at the bore's foot), groove / bore | 586 / - | **386 / 251** | 0.84 / 0.55 |
| Wing root and front edge | 267 | 317 | 0.69 |
| Screw, shoulder / thread core | 618 / 566 | 494 / 576 | 0.46 / 0.53 |
| **Slot edge** | 455 | **490** | **1.07** |

Corner and knob pass on this mesh; the linear model's 312 for the corner agrees. The slot edge does not: back to 0.5 x 45 deg is no cure, and the higher cable loads it more.
The wing's end alone (`t_a`, held at y 24) gave the same: slot 469, groove 397, bore 307. Good enough to rank knobs and slot edges, not much quicker.

**So the next stock screw, shoulder Ø10 x 16, thread M8, head Ø16 x 7** (`s5`): it presses on a wider strip and bends about 2.4 times less. Slot 10.1 wide, nose R15 (R12 about the
slot's bend, R5 where the nose meets today's front edge), knob Ø20 x 7. Listed by [TME](https://www.tme.eu/en/katalog/shoulder-screws_113391/params/b532_thread/p1450288_m8/) (ISO 7379-10-M8-16, about 1.7 USD net,
grade not stated) and [Ahlsell](https://www.ahlsell.se/en/products/mounting/machine-threaded-screw/allen-screw-untreated/249951) (12.9); seen in search results, nothing bought.
The eye's centre line is then 2.5 mm further from the axis than today: each cable about 3.9 mm longer pin to pin (hand geometry).

**`s5`, whole part with contact, 5050 N, rope load, one density (111 000 nodes; the reactions read 5167 N, 2.3 % high; stresses as solved, `tens.json`):**

| Spot | Stress | u | `s4` |
|---|---|---|---|
| Slot edge, now true tension beside the shoulder (-186.7, 34.6, 17.5) | 362 MPa | 0.79 | 490, the shoulder pressing on the rim |
| Rear corner, top edge | 327 | 0.71 | 311 |
| Wing's front edge at the root (-190.2, 23.0, 17.6) | 354 | 0.77 | 317 |
| Knob, groove / bore | 347 / 215 | 0.75 / 0.47 | 386 / 251 |
| Screw, shoulder / thread core | 331 / 387 | 0.31 / 0.36 of 1080 | 494 / 576 |
| **Slot's lower rim under the washer (-192.8, 44.2, 6.4)** | **402** | **0.87** (0.85 without the extra 2.3 % load) | 402 |

- `s4`'s slot peak was squeezing: 680 to 780 MPa of pressure where the M6 shoulder's contact ends. Beside it the metal really pulls, 401 MPa. The 10 mm shoulder takes the first away and lowers the second.
- **What is left is the washer pressing on the slot's sharp lower rim**, at one node (546 MPa of pressure, next nodes 378 and 343). `s6` has a 0.5 x 45 deg edge there (`chamb`): it meshes (111 000 nodes) but is **not solved**, and may move the peak rather than cure it.
- Not done: second mesh with contact, 5350 N. Scaling `s5` by 5350 / 5050 gives u 0.93 at the lower rim and 0.83 at the slot's upper edge (scaled, not solved).
- Only today's place in the take-up slot is solved.

### Session 5: four weak spots taken out (shapes `s8`, `s9`)
`s6` (45 deg edge at the slot's lower rim) works: rim under the washer 402 to **336 MPa**, everything else as `s5`; worst spot 372 (u 0.81) at the wing's front edge, (-190.2, 23.0, 17.6).
Second meshes then showed that two spots were **not** what they read. Linear post model, `root.json`, 5050 N:

| Spot | Coarse / 0.4 / 0.25 mm, before | After | Change in the shape |
|---|---|---|---|
| Wing's front edge at the root: the end of the 1 x 45 deg edge round the wing's top makes a small step against the new R4 round | 252 / 302 / 422, still climbing (`y5`) | **264 / 269 / 270** (`y5n`) | no 45 deg edge round the wing's top (break it by hand, 0.2 to 0.3); the R4 round follows the new outline |
| Plate's middle, floor corner of the 1 mm deep pocket under it, sharp in his CAD, (-202.6, 3.8, 18.9) | 338 / 381 / 418, still climbing (`y5n`) | **- / 346 / 347** (`y5m`) | R0.75 in that corner |
| Edge of the 1.6 mm hole through the plate's middle, (-204.7, 0, 19.4) | - / 374 / 375 | gone; the plate's middle then reads - / 335 / 332 (`y5h`) | hole left out in `s9` |
| Wing's rear edge at the root | 288 with the 45 deg edge | - / 271 / 272 | same as the front edge |

The pocket corner is a notch of today's part, not of this change; no earlier session listed it. Its round touches no screw or seat of the mount.

**Safety bolt.** Pushed to Safe its far end stands at y 17.5, and over-pushed (2.55 more, SAFE-NEW) at 20.05. The pocket over it ended at 18.5 with the wing's underside 0.1 below the
bolt's top beyond that, so an over-push would have jammed. It now ends at y 21.0: 0.5 mm of air at Safe, Fire and over-push (mesh distance).

**`s8`, whole part with contact, 5050 N, rope load (126 500 nodes, 10.0 GB, 21 min; the reactions read 5159 N, 2.2 % high; stresses as solved, `tens.json`), beside the other mesh:**

| Spot | `s8` | Other mesh, same place | u of the higher one |
|---|---|---|---|
| Edge of the 1.6 mm hole in the plate's middle | 396 MPa | 418 (`s8_5350` brought back to this load); linear 374 / 375 | **0.91 as solved, 0.89 at exactly 5050 N: over the target** |
| Slot edge | 359 | `s7_fine` 364, `s6` 364 | 0.79 |
| Slot's lower rim, under the washer | 341 | 346, 336 | 0.75 |
| Wing's front edge at the root | 363 | linear 264 / 269 / 270 | 0.79 |
| Rear corner | 315 | 337 (`s7_fine`), 327 (`s6`); linear 320 / 321 | 0.73 |
| Middle pocket's corner, R0.75 | 337 | linear 346 / 347 | 0.75 |
| Knob, groove / bore | 357 / 205 | 342 / 213, `s6` 348 / 215 | 0.78 / 0.47 |
| Screw, shoulder / thread core | 343 / 379 | 313 / 399 | 0.32 / 0.37 of 1080 |

- `s6`, `s7_fine` and `s8` differ in shape only at the root's edge, the pocket over the safety bolt and the middle pocket, 9 mm or more from the slot; they compare for the slot, its rim and the knob. The three spots that changed shape have
  their mesh pair in the linear model, which reads the wing's front edge about a quarter low against contact; that spot has one contact density at 0.45 mm.
- **The hole in the plate's middle does not hold 0.85.** It is in today's part too. Between `s8` and `s8_5350` every other spot follows the load (+6 %), this one rises 12 %: the mesh, not the load. Nothing sits in it in the CAD and the bracket of the
  bolt hold-down covers its top; its purpose is not written anywhere found. **`s9` leaves it out**: less work, and the spot is gone.
- `inside_corners`: no sharp corner along y. Along x one 0.1 mm high step under the rear corner (R3.25 today), 195 MPa at most; today's sharp corner in the middle pocket is gone.

**`s8_5350`, 5350 N (107 000 nodes; the reactions read 5474 N, 2.3 % high):** slot edge 384, root edge 384, rim 371, knob 368, rear corner 347 MPa, screw 416 of 1080: **worst u 0.84**. The hole, 444 (u 0.97), is gone in `s9`.

**`s9`, the shape to draw, 5050 N, whole part with contact (108 300 nodes; the reactions read 5168 N, 2.3 % high; stresses as solved):**

| Spot | `s9` | Other contact meshes | Highest u |
|---|---|---|---|
| Slot edge | 361 MPa | 359, 364, 364 | 0.79 |
| Slot's lower rim, under the washer | 363 | 341, 346, 336 | 0.79 |
| Wing's front edge at the root | 363 | 363 (`s8`) | 0.79 |
| Middle pocket's corner, R0.75 | 348 | 337 (`s8`) | 0.76 |
| Rear corner | 326 | 315, 337, 327 | 0.73 |
| Knob, groove / bore | 348 / 216 | 357 / 205, 342 / 213 | 0.78 / 0.47 |
| Screw, shoulder / thread core | 315 / 397 | 343 / 379, 313 / 399 | 0.32 / 0.37 of 1080 |

Every spot holds 0.85 on every mesh. All agree within 5 % except the rim, a contact edge that scatters by 8 %; its highest reading is the one used. Not solved: `s9` at 5350 N. `s8_5350` covers every spot but the plate's middle, which scales to 369 MPa (u 0.80).
## 3. Dimensions of `s9`, for DRYFIRE-PARTS-CAD
| Where | Today | New |
|---|---|---|
| Slot half width (Sketch7 D1) | 3.05 | 5.05 |
| 45 deg edge at the slot's top | none | 0.5 |
| Nose radius about the slot's front centre (Sketch10 D2) | 10 | 15 |
| Outline round about the slot's bend | 10 | 12 |
| Round where the nose meets today's front edge | none | R5 |
| Wing underside, down by | 0 | 4.0 (thickness 7.6 to 11.6) |
| Pocket in that underside over the SafetyBolt | none | 0.6 deep, 7 wide, round end at y 21.0 |
| 1 x 45 deg edge round the wing's top | yes | none, broken by hand 0.2 to 0.3 (sharp in the model) |
| 45 deg edge at the slot's lower rim | none | 0.5 |
| Floor corner of the 1 mm deep pocket under the plate's middle | sharp | R0.75 (R0.75 corner-radius mill) |
| 1.6 mm hole through the plate's middle | yes, empty | none (first check what it was for) |
| Inside round, wing to plate top | R1.5 | R4 |
| Rear inside corner (Sketch6 D12) | R3.25 | R8, cut 1.0 into the block's side |
| Metal under that corner | R1.5 round | from the block's underside at y 10.6 down at slope 0.5 into R4 on the wing's face, climbing 0.35 per mm forward until it runs out |
| That corner's lower edge | R1.5 | sharp in the model, broken by hand |
| Knob | countersunk, Ø15 x 4, groove 2 above the foot | plain, Ø20 x 7, groove 3 above the foot, bore 10.05, R1 at the bore's foot, 0.5 x 45 deg at its top |
| Screw, washer, nut | M6x20 countersunk, M6 | ISO 7379 Ø10 x 16, M8, 12.9; M8 washer Ø16, M8 nut |

`Tensioner_dp.step` (whole part) and `CableKnob_dp.step` are these shapes, in his parts' frames; `export.json` has volumes and masses: 87.4 g against 59.9, knob 4.0 g against 0.9.
Tools: slot Ø8 or Ø10 end mill, R4 ball end mill for the round and the metal under the corner (a 3D pass from below, a bit more work than today's fillet), small ball end mill for the bore's R1.

## 4. Clamp cap, mouth of the axle bore, 4750 N (elastic-plastic, one density unless noted; `clamp.json`)
| Cap | Worst strain in tension at the mouth | Metal over 1 % | Slot face, element / node | Crushed at the bore's blind end |
|---|---|---|---|---|
| now | 0.289 % (0.278 finer) | 2.57 mm³ | 0.059 / 0.144 % | about 2.5 mm³ |
| mouth rounded R1 | 0.203 % | 1.38 | 0.136 / 0.269 % | 2.9 |
| mouth rounded R2 | 0.149 % | 2.15 | 0.519 / 0.816 % | 6.7 |

A round halves the mark at best and never reaches 0.1 %. It shortens the bearing, so the load moves to the bore's blind end and to the slot face, which passes the 0.20 % he was told. A longer cap has no room: the cam is 0.32-0.40 mm away. A tighter bore (6.02) crushed a third less metal to the same depth. The slot 0.10 mm further out was tried too: its solve did not converge, so it has no number. The slot is on the other side of the axle from this mark, so little was expected from it here.
**Leave the cap as it is.** For him: "after a dry fire the axle leaves a mark at the mouth of its hole in the clamp cap: 0.3 % permanent stretch at worst, in metal down to 2.4 mm deep. By calculation nothing breaks; look at it before shooting again."

## 5. Option: more strands in the cable (`strands.json`)
His cable has **14** strands (the spec said 16). Strength is per strand, `assumed`.

| Strands | Dry-fire pull | Eye strength | u | Axle | Bolt, 190 gr |
|---|---|---|---|---|---|
| 14 | 5050 N | 4780 N | 1.06 | 4750 N | 14.4 J |
| 16 | 5330 | 5460 | 0.98 | 4860 | 14.3 |
| 18 | 5590 | 6140 | 0.91 | 4960 | 14.2 |
| 20 | 5800 | 6820 | 0.85 | 5210 | 14.2 |

Speed cost at most 0.25 m/s of 48.3. A stiffer cable also pulls harder on the metal: 18 and 20 strands go past the 5350 N these parts are checked to. 18 and 20 fit the 3.0 mm grooves (body 2.54 / 2.68 mm); at the knob use the .017 serving, not .030 (18 strands would be 3.17 mm). Not recommended before the break test.

### Break test on one finished cable
1. Hook one eye on a spare knob bolted to a steel plate, the other on a 6 mm hardened pin, with a 1-tonne crane scale in line.
2. Pull with a lever hoist, slowly, with the cable under a heavy blanket and nobody in line with it.
3. Stop for 10 s at 300 kg, then go on to 605 kg and hold 10 s.
4. **605 kg (5940 N) without a broken strand or a slipping eye: it holds**, with the 0.85 margin. 545 kg (5350 N) is the least that covers the worst dry fire.
5. Broken below 545 kg: note the reading and where it broke, and go to 18 strands. Never shoot the tested cable.

## 6. One cheap way to lower the load itself: a knob that gives (`slip.json`)
If the knob could move along the cable once the pull passes a set force, by crushing a small soft-metal piece, the peak would be cut at that force.

| Gives at | Cable peak | It moves | Axle |
|---|---|---|---|
| never (now) | 5050 N | 0 | 4750 N |
| 4000 N | 4030 | 0.63 mm | 4470 |
| 3500 N | 3530 | 1.0 mm | 4170 |
| 3000 N | 3040 | 1.5 mm | |
| 2500 N | 2530 | 2.1 mm | |

Bolt energy and speed cost: none, a normal shot (1520 N) never reaches it. Price: one small part to replace after a dry fire. At 4000 N the 14-strand eye drops from u 1.06 to 0.84. Not designed. Limb and string stops are not proposed: Gabriel refused them on 12-13.

## 7. Room (`clear.json`, `clear_nose.json`, `cablepath.json`, shape `s9`)
Screw head to cable 3.5 mm (cable drawn at today's height; today 1.55), nut 13.7, washer 12.1 at today's place; everything else 13 mm or more along the slot. The added metal keeps 1.8 mm to the moving cables,
2.3 mm to the closest carriage part (5x33 dowel) over the cycle, 0.08 mm to the handles (their seat, as today). `overlap.py`: SafetyBolt 0.5, OutPlateV2 0.27, MidPlate2 0.3, handle 0.02, no overlap. No sharp inside corner (`inside_corners`).
**Safety button:** the bolt's end (top z 6.5) had **3.9 mm** of air under the wing, now **0.5 mm** in the pocket. For the finger: from the middle of the button up to the wing **5.9 mm before, 1.9 mm after** (beyond the pocket's end); below the button it stays open.
The bolt moves freely, but the fingertip must press from a little lower: to try on a printed part.
Bolt energy 14.4 J, unchanged, because the cable's stiffness and the limbs are not touched (`strands.json`).
The screw head stands 7 mm above the knob, whose top is 3 mm higher than today: **this, the bigger nose and the deeper wing show at arm's length, so Gabriel sees them before they go in his CAD** (`docs/cards/DRYFIRE-PARTS_new.png`).

## 8. The slim shape, inside 15 mm stock (DRYFIRE-PARTS-SLIM, shape `w13`, replaces `s9`)
Gabriel, 12-25, on the picture of `s9` (16.6 mm tall): "Slimmer shape and make sure it fits within 15mm stock". Heights are z of frame B; the plate's top is z 23.

**What made it possible: the arm is raised as well as lowered.** The bending comes from the cable pulling above the arm's middle, so metal added on top counts twice: thicker arm and shorter lever.

| Way (hand estimate, slot edge against `s9`, bending share = lever / thickness²) | Height | Slot | Finger room | Verdict |
|---|---|---|---|---|
| `s9` cut to 14.5: arm z 8.5 to 18, cable z 21 | 14.5 | x 1.31, about u 1.0 | 2.0 mm | too weak |
| **Arm z 8.5 to 19, cable kept at z 21** | 14.5 | x 1.0 | 2.0 | **chosen**; the knob's groove is then 2 mm above its foot, not 3 |
| Arm to z 20, cable at z 22 or 23 | 14.5 | x 0.9 to 1.0 | 2.0 | rear corner 431 to 539 MPa (`q2c22`, `q2c23`): out |
| Knob sunk in the arm | 14.5 | loses the thickness at the slot | 2.0 | the pocket takes nearly the whole nose: out |

Linear post model at 5050 N (`root.json`, one density unless `:m`): only the nose feels the new height.

| Case | Rear corner | Middle pocket | Wing's front edge at the root |
|---|---|---|---|
| `s9`'s shape (`y5h:m`) | 318 MPa | 335 | 270 |
| arm z 8.5 to 18, cable z 21 (`q0c21`) | 318 | 381 (coarse) | 336 |
| arm z 8.5 to 19, cable z 21 (`q1c21:m`) | 320 | 333 | 250 |
| same, cable z 22 (`q1c22`) | 414 | 461 (coarse) | 266 |
| **arm z 9.0 to 19, nose R14 (`q3:m`)** | 317 | 334 | 244 |

Then, with contact:
- **Knob.** With the groove 2 mm above the foot the 0.5 mm lip under it opens: 520 MPa (`u1`, over yield). The lip does nothing, since the arm lies 0.5 mm under the cable, so it is cut back 1 mm all round.
- **Load on that knob.** The rope now presses on an equal height above and below its middle. Two earlier solves are not used: the first `w10` pressed on the uneven groove and lifted the knob with 3250 N
  (deleted), and `w11` leaned 81 N downwards, which alone put about 45 MPa on the rear corner (kept in `tens.json`, do not quote). From `w12` on the groove's face ends where the load ends; what is left is 30 N or less.
- **Large washer Ø24 x 2 under the nut** in place of Ø16: the slot's lower rim, 395 MPa in `w11`, drops out of the highest spots (`w12`: 260 at most on the clamped faces; the load was also levelled between the two).
- `w12` (14.5 mm tall, nose R15, knob Ø20) then read 354 MPa at worst, so there was room to go slimmer: **`w13`, 14.0 mm tall, nose R14, knob Ø18.**

**`w13`, whole part with contact, rope load** (`simulated` on `assumed` loads; the reactions read 5063, 5057 and 5364 N along the cable; stresses as solved, MPa, `tens.json`):

| Spot | `w13`, 5050 N (92 000 nodes) | `w13_fine`, 5050 N (121 000) | u, higher one | `w13_5350`, 5350 N | u |
|---|---|---|---|---|---|
| Slot edge | 362 | 361 | **0.79** | 386 | **0.84** |
| Middle pocket's corner, R0.75 | 359 | 335 | 0.78 | 381 | 0.83 |
| Rear corner, top edge | 347 | 312 | 0.75 | 368 | 0.80 |
| Wing's front edge at the root | 323 | 316 | 0.70 | 343 | 0.75 |
| Faces under the knob and the washer, slot's lower rim | 289 | 288 | 0.63 | 309 | 0.67 |
| Knob, foot's outer edge (squeezed) | 327 | 363 | 0.79 | 325 | 0.71 |
| Knob, groove / bore | 275 / 208 | 246 / 283 | 0.60 / 0.62 | 291 / 222 | 0.63 |
| Screw, shoulder / thread core, of 1080 | 352 / 396 | 362 / 387 | 0.33 / 0.37 | 364 / 419 | 0.39 |

- Slot edge and front edge agree within 3 %. **The pocket and the rear corner differ by 7 and 11 % between the two solves**, though both have the same local mesh there (only the slot, front edge and knob were refined). The likely cause is the load: the coarse solve leans 30 N down, the fine one 16 N up,
  and the linear model, two local sizes, agrees within 1 % (`root.json`: rear corner `q1c21` and `q1c21:m`, pocket `y5h:m` and `y5h:n`, near-same shapes). The higher reading is used.
- The knob's foot edge is a contact edge in pure compression (principal stresses -447, -212, -29 MPa), sharp in the model, at one node, and still climbs with the mesh: break it 0.3 on the part. The bore's 283 is the same kind of spot.
- Not solved: the fine mesh at 5350 N, and the other places in the take-up slot. Shot by shot (1520 N) the slot edge scales to 109 MPa of 338, u 0.32 (scaled, not solved).

### Dimensions of `w13`, for DRYFIRE-PARTS-CAD
What is not listed is as in section 3 (slot 5.05 half width, 0.5 x 45 deg at both ends of the slot, rear corner R8 / 1.0 and the metal under it, R4 root round, R0.75 in the middle pocket, no 1.6 mm hole, no 45 deg edge round the top).

| Where | Today | `s9` | Slim |
|---|---|---|---|
| **Whole height** | 12.6 | 16.6 | **14.0** |
| Arm's top, below the plate's top | 5.0 | 5.0 | **4.0** |
| Arm's thickness | 7.6 | 11.6 | **10.0** |
| Arm's underside, down by | 0 | 4.0 | **1.4** |
| Pocket over the SafetyBolt | none | 0.6 deep | **none** |
| Nose radius about the slot's front centre (Sketch10 D2) | 10 | 15 | **14** |
| Outline round about the slot's bend | 10 | 12 | **11** |
| Round where the nose meets today's front edge | none | R5 | **R8** |
| Knob, diameter x height | 15 x 4 | 20 x 7 | **18 x 5** |
| Knob below the groove | 15 | 20 | **Ø16** |
| Groove's middle above the knob's foot | 2 | 3 | **2** |
| Knob's bore, its foot round, its top edge | - | 10.05, R1, 0.5 x 45 deg | same |
| Screw | M6x20 countersunk | ISO 7379 Ø10 x 16, M8 | **ISO 7379 Ø10 x 12, M8, 12.9** |
| Washer / nut | M6 | M8 Ø16 | **M8 Ø24 x 2 (ISO 7093-1), 200 HV is enough (HOLDER-PINHOLE 12-27)** / M8 |
| Screw head's top above the arm | 4.5 | 14 | **12** |
| Mass, mount / knob | 59.9 / 0.9 g | 87.4 / 4.0 | **74.7 / 1.8** |
| Each cable longer than today by (hand, pi/2 x radius) | 0 | 3.9 mm | **2.4 mm** |

`Tensioner_slim.step`, `CableKnob_slim.step`, `export_slim.json`. Tools as in section 3; the arm's top and underside are flat faces, nothing new to cut. 15 mm stock leaves 1.0 mm for facing both sides.
Stack: knob 5 + arm 10 = 15 > 12, so the nut clamps before the shoulder bottoms. The thread's end stands 1.5 mm below the nut.
Parts: the Ø10 x 12, M8, 12.9 screw is a catalogue size ([RS](https://int.rsdelivers.com/product/rs-pro/rs-pro-m8x-12-mm-shoulder-bolt/1247267), 32 mm overall = 12 + 13 + head 7; stock not shown); some ranges start at 16. The 300 HV washer: [Würth](https://eshop.wuerth.de/Flat-washer-with-large-external-diameter-ISO-7093-1-steel-300-HV-zinc-flake-silver-ZFSH-WSH-ISO7093-1-300HV-ZFSH-8/515006048.sku/en/US/EUR/). Seen in search results, nothing bought, price not read.
The washer reads 453 MPa where the nut's edge starts (`w13`; the model's nut is a Ø11.7 cylinder, narrower than a real one), hence 300 HV and not a soft one. **Replaced 12-27 (HOLDER-PINHOLE, `washer.py`, `washer.json`):** that 453 MPa sat at the sharp corner where the model's nut and washer are one piece. With nut, washer and arm as separate parts in contact, an ordinary 200 HV washer holds.

### Room (`clear_slim.json`, `clear_nose_slim.json`, `overlap.py`)
- **Safety button to the arm 2.5 mm** (today 3.9, `s9` 0.5); from the button's middle up to the arm 4.5 mm (5.9, 1.9). The underside is one flat face, so it is the same at Safe, Fire and over-push.
- Over the cycle: sear 1.27 mm (`s9` 1.21), 5x33 dowel 3.9 (2.33), moving cables 0.79 with the cable drawn at today's height; it is 1 mm higher at the knob, so the real gap is larger. Under the cable at the knob 0.5 mm, as today.
- At rest: OutPlateV2 0.27, MidPlate2 0.3, handle 0.02 (its seat). Screw head to cable 2.5 (today 1.55), washer to SafetyBolt 9.4 at the slot's far end. The washer overhangs the nose by up to 2.5 mm if the slot is ever used to its far end.
- `inside_corners`: along the cutter's axis the same list as `s9`, nothing sharp, nothing small. Bolt energy unchanged, 14.4 J.

## 9. One straight slot along the cable's pull (MOUNT-TAKEUP, 12-25)
Question: the old slot let the knob go 12 mm back, and from about 2.4 mm the pocket yielded in a dry fire. Tools: `takeup.py` (`takeup.json`), geometry `docs/cad/MOUNT-TAKEUP/Tensioner_drawn.step`.

**Why it works.** The cable pulls at 41 to 42 deg at the dry-fire peak (40.5 to 42 in a shot, 25 cocked; simulated). A slot along 42 deg keeps the knob on one pull line, so its lever on the arm's root is the same at every place. No slot wall stands across the load either:
the old one was 38 deg off, took about 3100 N on a line, and kept a mark. If friction gives way the knob runs into the slot's round front end, which fits the shoulder.

**How much slot (one number, 2.7 mm of cable).** Cable window 2.0 (string sheet) + bedding left 0.1 (string sheet's own stop rule) + growth in use 0.4 (creep 0.02 % a day at 300 MPa, 165 mm, about 10 days cocked, `assumed`) + limbs and parts 0.2 (`assumed`). 1.0 of slot is 1.0 of cable uncocked, 0.96 cocked, so 2.8 mm of slot: **3.0 back and 0.5 forward** for a short cable.

**Results at 5050 N, simulated (target 391 MPa, yield 460).**

| Spot | Front end | CAD place, 0.5 back | Middle, 1.75 | Rear end, 3.5 |
|---|---|---|---|---|
| Pocket corner, arm alone, real pull (9 N up) | 346 | 343 | 349 | 337 |
| Same, 30 N down | 366 | 364 | 368 | 355 |
| Rear corner, arm alone, real pull | 328 | 330 | 333 | 325 (finer cut-out 325) |

Whole contact at the front end (30 N down): pocket 359, finer cut-outs 382 then 391; rear corner 358, 358, 358; arm's front edge 272; slot edge under the shoulder **225 (old slot 362)**; faces under the knob 226; screw core 387 of 1080.
The finer cut-outs read the pocket 1.07 times the arm-alone value for the same pull. With that factor the real pull gives 370 at the front, 367 at the CAD place, 373 in the middle, 360 at the rear: **u 0.78 to 0.81** (scaled).
**Knob held at the rear end (`rear_holds`, 9.2 kN of clamp, friction 0.35, one density): it fails.** Pocket 344, rear corner 340, slot edge 234, but the arm's top face under the knob's foot reads **1031 MPa** (elastic), 1.5 mm3 over yield: the knob tips forward and the open slot leaves its foot without metal in front, so its rim digs in at two spots 45 deg either side of the pull.

**Friction does not hold a normal shot either.** Both faces grip 2 x friction x clamp: 1040 N at 5.2 kN and 0.10, against 1350 N in a shot (2025 with a margin of 1.5). So the straight slot alone is dropped.

**A loose piece ahead of the screw (tried, dropped):** 3.5 long, 0.05 lower than the arm, 5.2 kN, friction 0.10: it stops the sliding, the slot walls read 207, but the face under the foot still 620 MPa (`tip_spacer_lo_c`, arm's end alone, coarse). A piece exactly as high as the arm (`tip_flush_lo`, 73 000 nodes, 6.3 kN, friction 0.10) also carries the foot, and still reads 436 MPa there, u 0.95: over the target even with a perfect fit.

## 10. A plain hole, and a knob sized to the cable (in his CAD since 12-26, Gabriel's yes)
Hole D10.1 at today's knob place (`Tensioner_hole.step`, the part saved in his CAD equals it, 0.000 mm; 0 rebuild errors, 81.6 g, same outline and height). The screw always bears in a full round and the foot has metal all round, which the slot does not give: at its front end the faces read 226 MPa at 5.8 kN of clamp, but 649 at 10.9 kN (`tip_front_hi`, friction 0.35, arm's end alone), where the foot's rim crosses the open slot behind it. Nothing can slide.
- **Take-up:** a groove floor of D15.0 to D17.4 takes up 0 to 2.8 mm of cable, 2.7 needed (`docs/strings/knob_size.py`, computed, cord radii assumed).
- **Eye:** closed at 22 from the pin in place of 17. Left at 17, the legs of the eye open so far on the largest knob that each carries 0.76 of the pull (0.59 on the old D12 knob, which the assumed 4777 N was made for), and the eye would not slip over the rim. At 22: 0.55 to 0.59, 2.5 mm of slack over the largest rim, and every bend is wider than on today's knob or equal.
- **Cam timing and limb strain:** the way from the knob's axis to the cam is the same for every size, so only the misfit of the size counts: at most 0.5 mm long, -8 N at the nut, -0.5 J, strain 0.01 % lower. Never short.
- **Pull line:** the eye wraps the knob evenly, so the cable pulls through the knob's axis at the same height for every size: lever arm on the arm and bending of the screw should not change (by reasoning; `hole_big` is to confirm it).
- **Room:** the largest knob and its eye keep 13.1 mm to the nearest part over the cycle (5x33 dowel; today 13.9; cams, cords and the arm left out) (`docs/cad/MOUNT-TAKEUP/room_knob.json`).
- **Arm's end alone, knob floor D17.4, 5050 N (coarse, one density):** at 6.8 kN of clamp and friction 0.10 the arm reads 240 MPa, the knob's bore 358 (coarse mesh; 241 on a finer one, `edge_big`), the screw's core 504; at 13.8 kN and 0.35: 261, 319 and 720 (of 1080). The solve's clamp is higher than the 5.2 to 9.2 kN aimed at probably because the short model is stiffer (not checked).
- **Same with today's knob, floor D15.0:** 6.5 kN and 0.10: arm 276, screw core 504, knob's bore 488 at one node of a coarse mesh. At 13.1 kN and 0.35: 250, 700, 349.
- **Both edges on one mesh (`edge_small`, arm's end alone, 6.6 kN, friction 0.10, today's knob):** knob's bore 225, whole knob 242. The 488 was the coarse mesh.
  Hole's top edge: 230 to 235 all along the loaded side on every mesh. The higher readings (276, 361, 414 on three meshes) are each one mid-side node that lies just off the round; the node 0.15 mm beside the 361 reads 235. Element means there: 225, 224, 217 MPa. A fourth, finest mesh (`edge_small_fine`, 92 000 nodes) gives 225, single nodes 281, 261, 238. So about **235, u 0.51**, simulated, element means on four meshes within 4 %.
  Largest knob, same case (`edge_big`, 6.9 kN): bore 241, u 0.52, one density.
- **Whole arm with the hole, 5050 N, friction 0.2, 12.7 to 13.7 kN of clamp (the top of what the nut can give; `hole_big`, `hole_small`), then finer cut-outs (`sub`):**

  | Spot | Largest knob, D17.4 floor | Today's knob, D15.0 floor |
  |---|---|---|
  | Pocket corner, whole / cut-out 0.25 / 0.12 | 341 / 362 / **371**, u 0.81 | 357 / 380 / **390**, u 0.85 |
  | Rear corner, same | 336 / 336 / **336**, u 0.73 | 356 / 357 / **357**, u 0.78 |
  | Hole's wall and edges | 216 | 212 |
  | Knob, anywhere / its bore | 175 / 175 | 280 / 217 |
  | Screw core (of 1080) | 772, u 0.71 | 767, u 0.71 |

  The larger knob does not load the arm more, as reasoned. The two differ by how the meshed groove load leans: 4 N down on the largest knob, 30 N down on today's (the real cable climbs, 9 N up; the arm alone reads 6 % less with that, section 9), so today's knob is on the safe side: about 368 MPa, u 0.80, at the real pull (`scaled`).
