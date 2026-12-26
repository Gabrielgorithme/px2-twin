# HOLDER-SHARE: one 8 mm steel dowel instead of the middle screw carries the pull, so the screws no longer have to share

## Result (session 1, 2026-12-26)
Status: continue (design picked on light meshes; the fine mesh of the dry fire is still solving on Winder).
**Pick `m8`: holder `t1r2e`, middle M4 replaced by one stock Ø8 m6 hardened dowel, drilled and reamed through holder and riser together. The two M4x8 12.9 left only clamp, in their Ø4.1 holes.**
- Dry fire 3920 N, friction 0.1 (simulated, one density): dowel carries 2650 N; its hole in the holder 212 MPa, **u 0.77**; front wall 143, u 0.52; no strain anywhere in the holder.
- **Smallest miss: u 0.88 (242 MPa, no strain) on the rim of the rear screw's hole, under its head.** The coarse mesh cannot settle 0.88 against 0.85: `t1r2e` with three screws had 231 MPa, 0.84, there on a finer one. It is a mark at worst, not a part that lets go.
- Shot 1608 N: worst 206 MPa, u 0.75 (same rim); dowel hole 128 MPa.
- Riser: mouth of the dowel hole 377 MPa, u 0.82 on 460 (one density).
- Three screws drilled together are not enough: one touching 0.02 mm early gives front wall u 0.94 and 0.21 % strain in its hole. Drilled apart, 0.07 mm is typical (assumed), so HOLDER-SLIP's 0.1 mm case is realistic, not extreme.
Not modelled: a screw hole so far off that its shank touches first; by hand that screw takes 660-890 N, about what it took when three shared (697-1056 N).
Auditor first: `docs/dryfire/holder_share/results.json` (`holder_scan`, `riser_scan`), then `model.py` (`KINDS`).

## Numbers
Simulated on assumed friction, preload and yield curves; dry fire; holder on 276 MPa, riser on 460. L = light mesh (19-23 k nodes).
| Holes and pins (key in results.json) | Worst in the holder | Strain | Front wall | Riser at the pin | Movement |
|---|---|---|---|---|---|
| HOLDER-SLIP, one screw alone, 0.1 mm play | yields | 1.1-1.8 % | up to 0.26 % strain | - | 0.05-0.07 mm |
| Three screws drilled together, front 0.02 mm early (`screws:0-2-2`, L) | 326 MPa, 1.18 | 0.21 % | 259, 0.94 | - | 0.052 |
| Two Ø4 between the screws (`dowels`, L / 55 k nodes) | 306 / 309, 1.11 / 1.12 | 0.10 / 0.06 % | 143 / 159 | 300 / 308 | 0.043 / 0.039 |
| Two Ø4, 0.5 mm further back (`d4s`; `d4t` with Ø4.1 screw holes, L) | 258 / 278, 0.94 / 1.01 | 0 | 142 / 138 | 387 / 408 | 0.042 / 0.040 |
| Two Ø3 (`d3`, L) | 315, 1.14 | 0.30 % | 139 | 470 | 0.046 |
| One Ø5 / Ø6 instead of the middle screw (`m5`, `m6`, L) | 298 / 309, 1.08 / 1.12 | 0.35 / 0.13 % | 134 / 137 | 567 / 455 | 0.049 / 0.045 |
| **One Ø8 instead of the middle screw (`m8`, L)** | **242, 0.88** (rear screw's rim); dowel hole 212, 0.77 | **0** | 143, 0.52 | 377, 0.82 | 0.042 |
| `m8`, shot 1608 N (L) | 206, 0.75; dowel hole 128 (0.49 on 264, 25 000 cycles, assumed) | 0 | 90 | 149 | 0.016 |

`m8`, M4 12.9 in the dry fire: 0.44 front, 0.46 rear (8.8: 0.79). Dowel itself 293 MPa.
The light mesh reads low at the slot corner: 155 against 178 MPa on the 55 k one of `dowels`.
The rim of the first bonded thread in the riser reads 515 MPa (0.02 % strain): the sharp model edge HOLDER-SLIP already left unjudged.

| Play between holes, along the limb (`hand.py`; all shop figures assumed) | Typical | Worst |
|---|---|---|
| Holder and riser drilled in separate set-ups | 0.07 mm | 0.24 mm |
| Drilled together, then tapped | 0.025 mm | 0.05 mm |
| One dowel | nothing to share | - |

Tighter holes do not help: only the difference between holes matters. A Ø4.3 front hole leaves two screws with 984-1474 N or worse (hand).

## For HOLDER-CAD
- Holder: `t1r2e`, without the middle Ø4.1 hole and its Ø7.5 counterbore; a Ø8 H7 through hole there (s -43.0, on the centre line), 0.1 mm deburr at the joint. Front and rear holes unchanged.
- Riser: the middle M4 hole becomes Ø8 H7, through into the pocket (7.5 mm). Outside shape unchanged.
- Dowel: Ø8 m6, 11 mm long, 0.5 mm under the holder's outer face (n +8.0 to -3.0). One 8 x 24 cut in two serves both holders.
- **How he drills it:** screw the holder on with the front and rear M4, open the middle to Ø7.8 through both parts in one set-up, ream Ø8 H7 through both, take apart, deburr 0.1 mm, fix the dowel in the riser with retaining compound.
- 8 m6 x 24 hardened is a stock size (web listings, 12-26); no French or European price read. The reamer set on his list covers 2-10 mm; the drill set stops at 6 mm, so Ø7.8 is milled.

## Decisions
- 2026-12-26 Decided: one Ø8 dowel instead of the middle screw; alternatives: screws drilled together, two Ø3 or Ø4, one Ø5 or Ø6; why: the only one with no strain and the dowel hole under 0.85, and one pin has nothing to share.
- 2026-12-26 Decided: screw holes stay Ø4.1; why: his CAD, and the holder moves 0.042 mm against 0.05 mm of play.
- 2026-12-26 Decided: light meshes first, because Winder's long queue was full; they agree with the 55 k mesh within 8 % on the pin holes of `dowels`.
- 2026-12-26 Withdrawn: a two-dowel case with 0.1 mm play in a 0.01 mm fit (the pins overlapped the holder); its row was removed, three waiting copies pulled from the queue.

## Next steps
1. Read the fine dry fire, already on Winder: `python -m docs.dryfire.holder_share.run dry:m8:0:50@HS_40d31af1cf87b69f` (51 k nodes).
2. Rear screw's rim still over 0.85: solve a 0.2 mm chamfer on that hole under the head. Dowel hole or riser mouth over 0.85: a longer chamfer or a larger dowel.
3. Then set the status to ready.

## Open for Gabriel
"Are you okay for changing the middle screw of each rear limb holder to an 8 mm steel pin, so the pull no longer lands on one small screw?" Picture: `docs/cards/HOLDER-SHARE_pin.png`. It costs one dowel and a hole reamed through both parts.
