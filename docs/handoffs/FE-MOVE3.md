# FE-MOVE3: moving loads on the two outer plates (SliderBody_OutPlateV2 and its mirror)

**Status (session 1, 12-13): solves and checks done on Winder and locally. Twin export waits for FE-1212** (the spec:
"don't export against the old GLB"; FE-1212 is not on `main` yet). Everything below is `simulated` unless marked.

## Result

**Highest outer-plate stress over the cycle: u 0.949 (262 MPa of 276, margin 1.05)**, at the round rear end of the
front slot, (-165.66, 12.09, 15.02) mm frame B, at timeline sample 94 (latch/close; rear pin x -155.77, front pin
x -135.77, N1 231.6 N, N2 +9.1 N, half the lever-pivot reaction 155.9 N per plate). This assumes the bound share
(each outer plate carries all of its side's slot-pin normal, 0.5 N1, FE-COCK's convention). Under u < 1, report only:
nothing resized (DESIGN_LOCK, 12-08).

What causes it: the strip of plate between the front and the rear slot (z 9.1 to 14.9, 2 mm thick, about 150 mm long
between the slot ends) bends under the front pin. Its influence line at the slot end peaks at 1.34 MPa per newton of N1
with the pin near mid-strip. Hand check: 116 N at mid-span of a 5.8 x 2 mm strip, M ~ FL/8 over 150 mm, gives about 190
MPa nominal before the slot-end concentration. At FE-COCK's rear stop the front pin is at the slot end (-163.5), so that
case loads the strip very little. That is why FE-COCK's rear-stop peak (137.9 MPa at the rear slot flank) does not
govern the cycle.

Over the cycle (`move3.json` `cycle`, 89 + 79 samples, `docs/fe/fe_move/move3_cycle.py`):

| phase | samples | worst sample | u max | where |
|---|---|---|---|---|
| draw | 63 | 91 (xR -143.2, N1 181.4) | 0.857 | front slot rear end (-165.66, 15.02) |
| latch/close | 16 | **94** (xR -155.8, N1 231.6) | **0.949** | same |
| latch/close, at the rear stop | | 107 (xR -180.7, N1 356.1) | 0.418 | front slot end (-166.5, 15.6) |
| latched hold (pull_away, stow, trigger, release) | 89 | 127 | 0.361 | between sear and body hole (-196.3, 10.5, 10.8) |

Sensitivity at sample 94 (`move3.json` `sensitivity_s94`, in-house on the station mesh, `move3_sens.py`):

| input | range | u at the slot end | change |
|---|---|---|---|
| slot friction mu (`assumed`) | 0 / **0.2** / 0.3 | 0.969 / **0.949** / 0.939 | +2.1 % / base / -1.0 % |
| pin patch shape | slider profile vs flat 3 mm | 0.9490 vs 0.9489 | -0.01 %: negligible, checked |
| share per outer plate | bound 0.5 N1 (all of a side) | 0.949 | linear in the share: see the stiffness share below |

With mu 0 (lubricated, the worst case) the peak is u 0.969, margin 1.03. Rule 2's 10 % band around the limit applies, so
the share and the convergence at this spot are checked (below).

## Rear stop: moving field vs FE-COCK (`move3.json` `rear_stop`)
FE-COCK's E40 rear-stop load put through the stations: front pin at x -163.52 (N1 478.3 N), rear pin on the upper wall
at -183.52 (N2 -191.1 N), share 0.5, mu 0.2, half the pivot reaction 313.9 N at 31.8 deg.

| field | peak MPa | at (B, mm) | u | moving vs this peak | far-field max abs du |
|---|---|---|---|---|---|
| moving field (stations, slider pressure profile) | 135.73 | (-184.85, 11.13, 9.04) | 0.492 | | |
| CalculiX on the station mesh, FE-COCK's flat patches (5df67c46, converged +0.6 %) | 138.09 | same | 0.500 | -1.71 % | 0.0102 |
| in-house, the same flat-patch load | 137.96 | same | 0.500 | | |
| FE-COCK's STEP solve 33468b24 (its own mesh, interpolated) | 137.63 | (-184.75, 11.10, 9.06) | 0.499 | -1.38 % | 0.0757 at (-197.5, 6.05): the small step at x -197.5, h 2.5 in FE-COCK's mesh |

Far field: more than 6.5 mm from both pin contacts, 4.5 mm from the pivot axis and 2.5 mm from the held holes. The
moving field reads 1.4 to 1.7 % under the flat-patch fields at the rear flank because the slider profile is smoother
than a flat 3 mm patch.

## Station study and stations
- **Station model** `5df67c466280d984` (`move3.py station`, Winder): FE-COCK's OutPlateV2 rear-stop model unchanged in
  supports and loads (STEP `docs/fe/inputs/SliderBody_OutPlateV2_frameB.step`, identical in the 12-12 CAD: CAD-SYNC2
  accepted the OutPlateV2 pair as unchanged), mesh h 1.25 (FE-COCK h 2.5 left one element through the 2 mm plate), h 0.5
  balls at both slots' ends, the rear-stop flanks and the three pin bores, h 0.45 at the pivot bore. 129,553 nodes.
  Peak 138.1 MPa at the rear slot flank, **converged +0.6 % from h 0.5 to h 0.25 at the peak** (two densities; FE-COCK
  137.9 MPa). 3 solves, 49.5 s CalculiX.
- **Stations** `moving_outplate_v1` (`stations_outplate.py`, local PARDISO, one factorisation 143 s, peak RSS 3.2 GB
  (`measured`), 64,080 surface vertices, 15,999 lite). Paths: FE-MOVE's three slot paths on the outer plate's walls
  (front lower 161, rear lower 65, rear upper 161 stations, same axis and positions as the mid plate), the lever pivot as
  a path in the bearing direction (0 to 360 deg in 7.5 deg steps, 49 stations), and the trigger, sear and nut bores as
  fixed loads (9 copies each). Reference: the station study's own load in-house vs CalculiX on the same mesh **-0.10 %**
  at the peak (guard 2 %), p95 node difference 1.0 % (10,534 nodes, whole plate off the held holes).

PLACEHOLDER_CHECKS

## Decisions
1. **Share 0.5 of N1 / N2 per outer plate, i.e. all of one side's pin normal, as FE-COCK's `SLOT_SHARE`.** The spec
   says "the outer plates 0.5, both bounds". I read that as FE-COCK's convention, the number it already uses for the
   outer plate's 137.9 MPa: 0.5 of the total N1, all of one side, the same bound as the mid plate's "share 1.0 of its
   side". Alternative: 0.5 of one side (0.25 N1), which halves every pin stress (cycle peak about 0.47) but is not a
   bound and would not compare with FE-COCK. Why: conservative and like for like at the rear stop.
2. **Station model = FE-COCK's outer-plate model, not the mid plate's two-plate model.** The plate alone, held at its
   four rear body holes and two front screws. Alternative: FE-MOVE2's mid-plate model, where OutPlateV2 is body 1 held
   only at its rear holes and tied at the front screws (not its real support). Why: the acceptance compares with
   FE-COCK's field, and this keeps its supports and reference load exactly.
3. **The lever pivot is a path in the load's direction, not two fixed x and z loads.** A bearing traction is not
   linear in its direction (the loaded half of the bore turns with it), so x and z unit loads would not add up at the
   bore. 49 stations over 360 deg, interpolated like a pin position. The backend will need the pivot reaction's
   magnitude and angle per sample (see Next steps).
4. **Pivot reaction per sample from the sample's own solved forces**: midarm force (value, direction), lever angle
   and hand force (carriage_statics through the cycle), joint J rebuilt on the midarm line at the lever angle (midarm
   length comes out constant, 125.39 to 125.40 mm over all 79 samples, which checks it), hand normal to the grip radius
   with FE-COCK's grip-angle offset, force on the plates = C u + H, half per outer plate (FE-COCK's split).
   Direction checked against FE-COCK's rear-stop vector (both point +x +z).
5. **Trigger, sear and nut pins: TRIG-HW's latched statics** (`trig_hw.py pin_forces`, scaled by the sample's
   string-on-nut force), 0.5 of each pin force per outer plate (a bound like the slot share), directions from the same
   statics with its 2-D frame taken as frame B x-z (`assumed`). They act only while the nut holds the string: during
   cocking no sim gives them a load, so they are zero there.
6. **Peak reported on the whole plate**, with the held-hole rings shown apart (2.5 mm, as FE-MOVE2). The cycle peak is
   30 mm from any held hole, so both read the same.
7. **Orphaned Winder solves are read back, not relaunched.** The session's background limit (10 min) stopped two
   clients while Winder still had their requests. Frame 107 (a contact solve) is read back with FE-MOVE2's
   `move2.finish_from_frd` (mesh from the solved `.inp`, nothing sent again: `move3.py finish truth_107`). The linear
   peak case's pass A was queued again (about 30 s on Winder) because its convergence passes need a live client.
