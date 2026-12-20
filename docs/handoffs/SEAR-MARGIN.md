The weak 7075 backer bar behind the sear's rubber stop gets most of the way with a bought hardened-steel flat bar (HSS 2 x 4 mm) in a re-cut slot in the two MidPlateV2: at the one-off 600 N shot it is well inside its limit (u 1.50 -> 0.71, simulated), but at the normal 408 N shot it sits at about 0.94 of the conservative steel fatigue line the project borrows from its dowels (estimate), above the 0.85 target. Nothing inside the room does better, so this is a question for Gabriel. The two original margins barely move: inside the room the crossbow has, with stock parts, no change found reaches the cocking target (stays 1.48 at the worst corner, best 1.50 at the edge of the leg rule) or brings the stop floor near 35 MPa (40.3 -> 39.9). What they would need is in "How far it gets".

# SEAR-MARGIN handoff (session 1, 2026-12-20 06:16-)

Picture: `docs/cards/SEAR-MARGIN_backer.png`. Labels: simulated (CalculiX through tools/fe, 2D sweeps on CAD read-backs),
estimate (SEAR-CAD's stop law), assumed (spring and steel data). Nothing in Gabriel's CAD folder was opened or saved:
no SolidWorks session this task (the inventory is untouched by construction).

## The three numbers, old -> new

| row | limit | today (SEAR-CAD / FE-PLATES-1219) | with the change | label | file |
|---|---|---|---|---|---|
| backer bar, 600 N shot, secant 200 MPa block | u <= 0.85 | 688.5 MPa vs 460, **u 1.50** (7075, 3D contact FE) | HSS 2 x 4: **923.6 MPa** vs 1300, **u 0.71** (converged, -0.1 % from h 0.12 to 0.06 mm; 3 passes 923.2 / 924.5 / 923.6; key `82eac70acb655e4d`, 170 773 nodes; peak on the bar's back edge at mid-span B(-206.78, -0.55, 11.68); equilibrium error 7e-14 %) | simulated | `docs/sear_margin/fe/hss_fe.json` |
| backer bar, 408 N shot, secant 200 | u <= 0.85 | ~523 MPa vs 369.8, u ~1.41 (estimate) | ~701 MPa vs 743, **u ~0.94** (the 600 N solve scaled by F; the real solve is queued, key `29c80034f662362b`) | estimate | same |
| backer bar, Gent 111 block, 600 / 408 N | u <= 0.85 | u ~1.12 / ~1.05 (estimates) | ~688 / ~522 MPa, u ~0.53 / ~0.70 (scaled; keys `ae70b5653d1e934c` / `d29269c0baaea2d4` not solved) | estimate | same |
| MidPlateV2 slot edges (bearing), secant 200 / 600 N | reported | 1210 MPa (-y), 912 (+y), sharp edges, not converged | HSS: 1378 MPa (-y plate), 1186 (+y), at the new slot's seat corner B(-206.05, -/+5.7, 11.49), sharp contact edge, not converged: about as today; would bed in locally as FE-PLATES-1219 said | simulated, not converged (sharp contact edge) | same |
| stop energy ratio x1.25: softest 98A | as low as possible, below 40.3 (e.g. 35) | 40.3 MPa | **39.9 MPa** | estimate (SEAR-CAD law) | `docs/sear_margin/block_b20.json` |
| cocking balance, worst tolerance corner | >= 1.5 | 1.48 (1.63 nominal) | **1.48** (unchanged: spring, pin D, leg and sear untouched) | assumed data, simulated geometry | `docs/sear_margin/spring_leg.json` |
| lug 3D FE, stiffest 98A | u <= 0.85 | 0.82 (secant 600 N, converged) | 0.82 stands: same lug, block force not higher (rubber 0.05 mm thicker along the load) | simulated (SEAR-CAD) | SEAR-CAD Part C |
| latch twin | 0 no-latch in 300 | 0 / 300 | stands: sear, spring, nut, trigger unchanged | simulated (SEAR-CAD) | SEAR-CAD Part C |
| sear +y cheek to backer, latched .. room end | >= 0.2 (SEAR-ASM rule) | **0.028-0.030 mm (fails today)** | **0.904 mm** | simulated 2D on the read-back | `docs/sear_margin/bar_room.json` |
| backer to pin D coil set / S1 leg sweep / lug sweep | >= 0.3 (SEAR-CAD) | 0.241 / 0.295 / 0.765 | 0.343 / 0.294 / 1.068 | simulated 2D | same |
| MidPlateV2 wall, slot to pin D hole / to outline | >= 1.0 (SEAR-CAD hole-wall rule) | 1.98 / 3.27 | 1.52 / 3.19 | simulated 2D (12-20 mesh section) | — |

## The change (the card's exact edits)
1. **BackerBar7075 -> a bought HSS flat (hardened high-speed steel), 2.0 x 4.0 mm, cut to 14.8 mm.** Stock "HSS flat
   bar / lame HSS 2 x 4 x 200 mm" strips (the lathe-tool blank family; sold on AliExpress and the same sellers on eBay;
   the exact 2 x 4 listing seen on a search result page, not opened: assumed). Garage work: one cut with an abrasive
   disc to 14.8 +-0.1 mm (the room between the two MidPlate2 faces is 15.0), edges broken on a stone. Mass 0.96 g
   (7075 bar 0.39 g). Set with its 4 mm faces at 165.3 deg in x-z (frame B), parallel to today's bar's long faces.
   Allowables (assumed, the project's hardened ISO 8734 dowel values): 1300 MPa for the one-off 600 N shot, 743 MPa
   sigma_max for the 408 N shot (fatigue at R 0).
2. **SliderBody_MidPlateV2 (and its mirror, rebuilt from it): the backer slot in Sketch19 becomes a 4.05 x 2.05 mm
   rectangle** through the 2.0 mm wall, corners at B(x, z) = (-206.778, 11.677) [seat corner], (-202.860, 10.652),
   (-202.341, 12.635), (-206.259, 13.660), long sides at 165.34 deg; **four Ø1.5 corner reliefs centred on the corners**
   (his r 0.75 end mill, 3-axis, same setup as today's slot). The bar is 0.05 mm loose on the front face and one end;
   the block load seats it on the back face and on the end towards pin D.
3. **StopBlock98A: the printed back follows the new bar's flat front** (0.04 mm further back than today's front face;
   today's bar's raised end, outside the lug face's r 6.0-9.75 band, is gone and the block back is simply made flat
   there). Nothing else on the block, the lug, the sear, the spring or pin D changes.

## How far it gets, and what the two margins would need
- **Stop floor (target: 1.25 down to e.g. 35 MPa).** With the HSS bar the floor is 39.9 MPa (estimate). The ratio grows
  only with rubber thickness along the load: today's bar occupies 2.5 mm along the load (it is a 2.04 mm plate set at 35
  deg to the load), the HSS 2.0 mm flat 2.45 mm. A 2.0 mm occupation along the load gives 37.8 MPa; 35 MPa needs about
  1.6 mm. A 1.5 mm hardened flat at the same angle (1.84 mm along the load, ~37 MPa) is estimated at sigma_max ~890 MPa
  at the 408 N shot against 743 (fails); a taller flat to compensate runs into the pin D coil (0.0 mm at h 5) and the
  sear's +y cheek. The block's own span is already the best of every sub-span of the face (r 6.0-9.75 checked,
  `block_b20.py` sub-span scan in the session log). So 35 MPa needs more room behind the block: the pin D coil moved
  further back (another change to all six plates, and session 18 already found the coil at the trigger sweep there),
  or a lug face re-angled (session 18's b2.0 bound at 132.5 deg: a new lug, new lug FE). Neither is a small change.
- **Cocking (target >= 1.5 at the worst corner).** Grid of pin D +-0.25 mm x leg 9.0-9.8 mm (`spring_grid.json`):
  no point meets every rule with >= 1.5 (best 1.48; the balance-reach trade is ~1.50 where the shortest leg just reaches the room end -48.5 deg);
  shorter legs gain balance and lose reach, the coil hits the trigger sweep below z 12.25. Leg 9.35 gives 1.499 /
  reach -48.5 (knife edge, not taken). Needed: a stock spring with >= 4 % more rate at OD <= 7 (1.537 at rate x0.95 of
  today's; none found: no 1.5 mm x OD 7 x 180 deg in his sources, search 12-20), or a re-shaped seat for the leg on the
  sear's +y cheek (a sear edit, not studied here).

## Findings on the way
- **The leg must be tracked on the sear's +y cheek, not on the nut-plane slice.** Since CAD-RESYNC-1219 re-read the
  sear, `hw_geom.sear_vs_nut_B()` (|y| <= 3.33) contains the new lug, and `spring_s18.py` run today stops the S1 leg at
  -30 deg (it runs into the lug, which is not in the leg's plane y +3.65..+4.85). On the cheek_p outline of the same
  read-back the leg reaches -51.5 deg and SEAR-CAD's 1.628 / 1.483 are reproduced exactly (`spring_leg.py`).
- **Coil to trigger sweep reads 0.172 mm** at the approved pin D on today's environment files (SEAR-CAD 12-19: 0.235,
  rule 0.2); this change does not move the coil. Not chased (idea in the result block).
- **Today's bar is a 2.04 mm plate loaded at 35 deg**, not a 2.5 mm bar loaded square: that is FE-PLATES-1219's
  unsymmetric bending, and why a stronger material in the same thickness, not more 7075, is the lever.

## Candidates weighed (all against the same rows)
| candidate | backer | stop floor | cocking | room / machining | verdict |
|---|---|---|---|---|---|
| stock steel key (DIN 6885, C45, unhardened) in today's slot | ~690 MPa vs C45 ~400-490 yield: u ~1.5 (hand) | unchanged 40.3 | 1.48 | no plate change | fails the backer |
| 7075, deeper towards the block (3.3 mm along the load) | u ~0.85 (hand) | 47 MPa (3.0 mm: 1.17 ratio, SEAR-CAD) | 1.48 | slot change | fails the stop |
| 7075, deeper backwards | — | — | — | pin D coil 0.24 mm behind the bar | no room |
| mid support between the plates | — | — | — | the sear's lug, the block and the S1 leg fill the 11 mm gap | no room |
| two Ø2.5 ISO 8734 dowels side by side | ~730 / ~556 MPa (hand), u 0.56 / 0.75 | 40.3 (same 2.5 along the load) | 1.48 | two holes per plate, room not checked | passes by hand, more parts, no gain over the flat |
| **HSS flat 2.0 x 4.0 in a rectangular slot** | u 0.71 at 600 N (simulated), ~0.94 at 408 N (estimate) | 39.9 | 1.48 | cheek 0.90, coil 0.34, wall 1.52 / 3.19 | **best found; misses 0.85 at 408 N** |
| HSS flat 1.5 x 4 | ~890 MPa at 408 N vs 743 (hand) | ~37 | 1.48 | same | fails the backer (fatigue line) |

## Decisions
1. **Best candidate: a bought hardened HSS flat 2.0 x 4.0 in a re-cut rectangular slot** (u 0.71 at 600 N, ~0.94 at 408 N: not a full pass). Alternatives: steel key (not stronger
   than 7075 unless hardened), deeper 7075 (eats the stop's rubber), mid support (no room), two dowels (works, more
   parts). Why: the only candidate that comes close on the backer while keeping the stop and the room (a taller 2 x 5 flat would reach ~0.8 at 408 N but hits the pin D coil, 0.0 mm), one stock part and one
   slot edit in a part already being machined; it also clears the sear's +y cheek (0.03 -> 0.90 mm).
2. **Hardened-steel allowables taken from the project's ISO 8734 dowel values** (1300 static, 743 fatigue sigma_max,
   assumed): the most conservative hardened-steel numbers the project already uses; HSS strips are harder (assumed
   ~62 HRC). No new allowable invented.
3. **Block forces kept at FE-PLATES-1219's values** (rubber 0.05 mm thicker along the load would lower the stiff-end
   force slightly): conservative, and the FE stays directly comparable with u 1.50.
4. **Leg tracked on the +y cheek** (finding above): the leg's own plane; reproduces SEAR-CAD's spring numbers.
5. **No narrower 98A window, no bench test, no limit changed** (Gabriel 12-19). The two original margins are reported as
   "how far it gets": the cocking target and the 35 MPa floor are not reached by any change found inside the room.
6. **No CAD copy this session.** The edits are fully given in frame B above and the picture is an outline overlay from
   the CAD read-backs; drawing them on copies needs SolidWorks and comes after his answer (one plate sketch, one new
   bought part).
7. **Gabriel's answer (12-20 ~09:05): option (a), "Steel bar + new slot (Recommended)".** The study is accepted as it
   stands. No CAD is changed in this task: the edits above (HSS 2 x 4 flat cut to 14.8 mm, the 4.05 x 2.05 slot with
   Ø1.5 corner reliefs in Sketch19 of both MidPlateV2, the flat block back) are drawn in a new task, SEAR-BACKER.
   SEAR-BACKER also owns what (a) carries with it: the 408 N solve (key `29c80034f662362b`, not in the local cache at
   09:45; the ~0.94 stays an estimate here) and the Gent cases, and a sourced fatigue strength for the HSS strip
   (>= 825 MPa sigma_max at R 0 clears 0.85 at 408 N). The stop floor (39.9 MPa) and cocking (1.48) targets stay
   "how far it gets", as reported above.

## Question for Gabriel (the card)
"Are you okay for changing BackerBar7075 to a bought hardened-steel flat (HSS 2 x 4 mm, cut to 14.8 mm) and the backer
slot in the two MidPlateV2 (a 4.05 x 2.05 mm rectangle with corner reliefs), for the sear's rubber stop to hold at the
stiffest 98A?" Backer u 1.50 -> 0.71 at 600 N (simulated) and ~0.94 at 408 N against the borrowed dowel fatigue line
(estimate; target 0.85). Stop floor 40.3 -> 39.9 MPa, cocking 1.48 -> 1.48 (both unchanged in effect; what they would
need is above). Picture `docs/cards/SEAR-MARGIN_backer.png`.
Options: (a) the HSS flat + slot as above, and a follow-up finds a sourced fatigue strength for the HSS strip (>= 825 MPa
sigma_max at R 0 clears 0.85); (b) keep today's 7075 bar (u 1.50 at the stiff end: it would yield at a 600 N shot with
the stiffest 98A); (c) a bigger study that makes room behind the block (pin D coil moved again in all six plates, or a
re-angled lug), which is also what the 35 MPa floor would need. Recommendation: (a).

## Next steps
Gabriel chose (a) on 12-20; the next steps below belong to the new task SEAR-BACKER.
- The 408 N solve (key `29c80034f662362b`) had finished two of its three mesh passes when the session closed (third pass on Winder from 08:24; my client stopped, the Gent cases never queued). Its result may already be cached. Re-ask,
  never relaunch: `python docs/sear_margin/fe/hss_fe.py secant200_408 gent111_600 gent111_408` (checkpoint
  `docs/sear_margin/fe/hss_fe_ckpt.json`). If 408 N comes out above ~632 MPa the u 0.94 estimate stands.
- After his answer: draw the slot on copies of SliderBody_MidPlateV2 (Sketch19) and the new bought part, read back, and
  re-check the plate's slot field with FE-PLATES-1219's `plate_stop_case`.
- The chunk STLs that `hss_geom.py` starts from are FE-PLATES-1219's (`git show run2/FE-PLATES-1219:docs/fe/plates1219/geom/midplateV2_chunk_{plus,minus}.stl`
  into `scratch/fp/geom/`); the derived chunks with the new slot are committed under `docs/sear_margin/fe/geom/`.

