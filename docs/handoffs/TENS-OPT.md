# TENS-OPT handoff: where the cable anchors (CableKnob on the Tensioner), level A

Frame B, mm, N, J, deg, MPa. Every force, energy, strain and bolt speed is `simulated`: draw_force with cam D as
`cam_polylines` (STR-03's pick, 30 × 5 stadium limbs, primary kept at delta_Lp 65.7628), hand force from
carriage_statics on the hooks, after-shot and dry-fire loads from BAL-04's own model (BAL-03 lumped,
`after_shot_pick`). E is `assumed` 35 GPa; "E40" values are × 40/35. The dry-fire EA band, masses, the hand-check
methods and every allowable are `assumed` (AS-SIZE's). The new Tensioner wing outline and its mass are `assumed`
(a sketch-level layout; nothing is drawn). Nothing is measured.

Level A = cam D kept, only the anchor (CableKnob centre) and the Tensioner move; at every anchor the cable length is
re-set so the full-draw strain is 0.770 % again (STR-03's sizing rule).

**Sections 8 to 13 are the follow-up after Gabriel chose (b) (12-03 21:00): the slot that also reaches (c), the
dry-fire table at the cam's real R0.2 roots, the wing boss reshaped along the cable force, and the CAD change list
for CAD-A3. They supersede the (b) wing and the CAD list of sections 3, 4 and 6 (T1, T2, N1). Sections 0 to 7 are
the first pass, kept as the record.**

## Follow-up verdict (sections 8 to 13, after Gabriel chose (b))

- **Slot, settings, limits: done.** One dog-leg slot carries (b) and (c): the knob goes from F/(b) to C along a
  7.16 mm "dial", then a 5 mm take-up leg at constant hand force. Cable, knob centre → eye throat: **165.58 mm at (b),
  170.71 mm at (c)** (today 168.87); every hard limit holds at both ends at E40: hand 115.0 / 120.0 N, nut 436 / 463
  N, hooks 522 / 557 N (§8). Stored energy 16.02 / 16.38 J (`simulated`).
- **Dry fire with the cam's real R0.2 roots:** no yield up to EA **271 kN at (b), 266 at (c)** (E35), against 280
  today; the H1 boss root now governs. At a 154 gr shot with E40 limbs the H1 boss root is at margin 0.99 at (b),
  0.93 at (c): each setting has a stiffest-limbs rating (E 39.8 at (b), 37.2 at (c)) to read after the bench test (§9).
- **Wing boss along the force line: drawn as a layout, lighter and better than (b)'s widened wing** (8.25 vs 10.94 g
  per wing, root stress −24 %), **but not sized:** the 3D FE shows the wing's S-shaped root (a 17 mm long, ~4 mm
  thick step into the central block) fails at a 154 gr shot at every setting **and on today's part** (6061: margin
  0.50 at E40), which AS-SIZE's flat hand check missed. Fixing the root is a Tensioner redesign, proposed as its own
  task (§13). The coordinator chose the split (12-03 23:45, option (a), Gabriel may veto): the root goes to
  **TENS-ROOT**, CAD-A3 waits on it so the Tensioner is drawn once; this task closes with the slot, settings and
  outline as they stand (Decision 15).

## 0. Verdict

- **At equal loads, the anchor buys nothing.** Today's knob B(−188.19, ±27.68) is already the best anchor at today's
  hand force: over the whole map, the best point at 105.6 N (E40) stores 15.239 J against 15.236 J today (0.0 %).
  Stored energy is a single function of the hand force to within 0.045 J rms, wherever the knob sits (30 anchors,
  x −215…−160, |y| 20…57.5).
- **What the anchor does is convert hand-force margin into energy**, at about **+0.08 J stored per N of hand force**
  (E40). That is 3 × better than re-cutting the strings at today's anchor (+0.026 J per N, §2).
- **Gabriel's intuition is reversed.** A longer arm that brings the knob forward (cable more lateral) *loses* energy
  (−0.038 J per mm) and raises the dry-fire load on the cam's primary post (+3.6 N per mm at EA 300), the part that
  already limits dry fire. The gain comes from pulling **more lengthwise**: knob **outward** (+0.056 J per mm).
  Why: at the strain cap the root moment (−62.2 N·m) and the lateral tip load (Fy −314 N) are pinned; a more
  lengthwise cable adds axial compression, which bows the limbs fuller at the same root strain (+0.029 J per mm in the
  limbs at full draw) and lowers the brace preload (−0.028 J per mm wasted at brace).
- **Tensioner strength is not what limits it.** A wing grown with the knob is *stronger* than today's (82 vs 125 MPa
  at a 154 gr shot, 6061-T6), because its root section grows with it. What limits the gain is the **120 N hand
  force**, then the cam's dry-fire margins (primary post, H1 boss).
- **Best inside every hard limit, dry-fire capability kept (EA ≥ 318 kN as today):**

| Option | Knob (+Y) | Stored J | at η 0.65 | Bolt 154 / 250 / 400 gr (BAL-03), J | Speed 154 gr | Hand E40 | Hooks, rear stop E40 |
|---|---|---|---|---|---|---|---|
| (a) today | (−188.19, 27.68) | 15.24 | 9.90 | 12.58 / 13.73 / 14.34 | 50.22 m/s | 105.6 N | 443.4 N |
| (b) **115 N** | **(−190.5, 38.5)** | **16.02 (+5.1 %)** | **10.41 (+0.51)** | 12.95 / 14.26 / 14.97 (+2.9 / +3.8 / +4.4 %) | 50.94 (+1.4 %) | 115.0 N | 521.7 N |
| (c) 120 N | (−197.0, 40.0) | 16.38 (+7.5 %) | 10.65 (+0.75) | 12.99 / 14.42 / 15.22 (+3.3 / +5.0 / +6.1 %) | 51.03 (+1.6 %) | 120.0 N | 557.5 N |

  Worth it by the spec's rule (more than 2 % stored), **but it spends a margin and changes the Tensioner's look**, so
  it is Gabriel's call (needs_human). Recommendation: **(b)**, §3.

## 1. What the anchor position changes (sensitivity, per mm of anchor move)

Static: anchor ±5 mm one axis at a time, cable re-set to 0.770 %, central differences (`sensitivity.json`).
Dynamic: BAL-04's model on named moves (`dryfire_anchor.json`), change divided by the move.

| Quantity (E 35 unless stated) | Today | per mm **forward** (+x, cable more lateral) | per mm **outward** (+y, more lengthwise) | Moves it? |
|---|---|---|---|---|
| Strain at full draw, % | 0.770 | 0 (re-set) | 0 (re-set) | no (sized) |
| Strain at the rear stop, % | 0.8194 | −0.00017 | +0.00027 | negligible (+0.003 at (b)) |
| Limb root moment, full draw, N·mm | −62 226 | −3.6 | +6.5 | no (0.01 %/mm) |
| Lateral tip load Fy, full draw, N | −314.4 | +0.16 | −0.28 | no |
| **Limb axial (lengthwise) load, full draw, N** | 663.8 | −4.4 | **+7.8** | **yes** |
| Membrane strain, full draw, % | 0.0066 | −0.00004 | +0.00008 | small |
| Axle resultant, full draw, N | 680.0 | −4.1 | +7.2 | yes |
| Limb energy at full draw / at brace, J | 16.15 / 0.91 | −0.016 / +0.021 | +0.029 / −0.028 | yes |
| **Stored energy ΔU, J** | 15.236 | **−0.038** | **+0.056** | **yes (0.25 / 0.37 %/mm)** |
| Draw curve: fill (ΔU / peak·stroke) | 0.324 | – | – | falls outward: 0.294 at (b) |
| Peak on the nut kink, E40, N | 381.6 | −2.3 | +4.0 | yes |
| Latched on the nut, E35, N | 331.1 | −2.0 | +3.5 | yes |
| Hooks at the rear stop, E40, N | 443.4 | −2.8 | +5.3 | yes |
| **Hand force, E40, N** | 105.6 | −0.43 | **+0.64** | **yes** |
| Tp / Ts full draw, N | 179.8 / 501.5 | −1.06 / −2.97 | +1.87 / +5.26 | yes |
| Ts at the rear stop, E40 (CableKnob load), N | 640.1 | −4.1 | +7.7 | yes |
| Brace Tp, E30, N | 27.4 | +0.23 | −0.33 | yes, far from 10 |
| Cam rotation, deg | 104.1 | +0.32 | −0.42 | yes, far from 120 |
| Brace behind the catch, mm | 4.64 | +0.02 | −0.03 | negligible |
| Cable angle to x, full draw, deg | 29.6 | +0.22 | −0.39 | – |
| Bolt energy 154 / 250 / 400 gr, J (BAL-03) | 12.58 / 13.73 / 14.34 | −0.011 / −0.024 / −0.033 | +0.033 / +0.043 / +0.051 | yes, about half the stored gain |
| 154 gr shot Tp / Ts / axle / clamp, N | 679 / 1311 / 1702 / 1407 | −2.4 / −11.4 / −12.0 / −12.9 | +2.8 / +13.5 / +14.2 / +15.1 | yes |
| Dry fire EA 300 Tp / Ts, N | 858 / 1657 | **+3.6** / −2.6 | −0.2 / +9.4 | Tp: forward raises it |
| Dry fire EA 1200 Tp / Ts, N | 1929 / 3690 | +7.6 / −7.6 | −0.1 / +22.6 | same |

Notes. Rearward (−x) moves act like outward ones on the static numbers (+0.038 J per mm) but lower the dry-fire Tp
(−3.6 N per mm) and give almost no bolt energy (BAL-03: +0.004 J per mm rearward at 154 gr, 12 mm back). The bolt gets about
half of the stored gain because the lumped model's efficiency falls as the anchor moves (0.835 today, 0.818 at (b)).
The dry-fire Tp responds to the cable direction, not to the static Tp: it does not scale with it.

## 2. Trade-off curve

Each row is the best anchor at that hand force with the dry-fire capability kept (EA ≥ 318 kN), found on the
cubic-interpolated map of `tradeoff.json` (`frontier`; the 110 N row is taken between its ΔU and 250 gr picks) and then re-solved directly (`candidates.json`,
`dryfire_anchor.json`). "Wing" = AS-SIZE's ear-root model (§4) with the root section grown with the knob (outer edge
5.12 mm outboard of the knob, as today) / with today's section and only the knob moved.

| Hand E40, N | Knob (+Y) | Cable Ls, mm (Δ) | ΔU J | Bolt 154 / 250 / 400, J | Dry-fire EA cap, kN (governs) | Hooks RS E40, N | Ts RS E40, N | Wing 6061, 154 gr / EA 1200, MPa (grown) | same, today's section | Wing growth, mass |
|---|---|---|---|---|---|---|---|---|---|---|
| 105.6 (today) | (−188.19, 27.68) | 170.853 | 15.236 | 12.58 / 13.73 / 14.34 | 318 (post root) | 443.4 | 640.1 | 125 / 352 | 125 / 352 | – |
| 110.0 | (−189.0, 33.5) | 168.608 (−2.24) | 15.616 (+2.5 %) | 12.78 / 14.00 / 14.65 | 320 (post root) | 480.1 | 693.2 | 96 / 262 | 133 / 363 | +5.8 mm, +4.8 g |
| **115.0** | **(−190.5, 38.5)** | **167.562 (−3.29)** | **16.015 (+5.1 %)** | **12.95 / 14.26 / 14.97** | **322 (H1 boss root)** | **521.7** | **753.3** | **82 / 217** | 141 / 372 | **+10.8 mm, +8.9 g** |
| 120.0 | (−197.0, 40.0) | 172.726 (+1.87) | 16.378 (+7.5 %) | 12.99 / 14.42 / 15.22 | 319 (H1 boss root) | 557.5 | 805.2 | 83 / 206 | 159 / 397 | +12.3 mm, +10.2 g |
| 110.4: string re-cut only (cable −4, primary re-sized) | (−188.19, 27.68) | 166.853 (−4.00) | 15.362 (+0.8 %) | not run | – | – | – | – | – | none |

- **Energy against Tensioner strength:** with the wing grown with the knob, the wing gets *stronger* (125 → 82 MPa at
  154 gr), so there is no strength-for-energy trade. With today's section and only the knob moved, the stress rises
  from 125 to 159 MPa at the 120 N point (6061 margin 2.21 → 1.73 at 154 gr; its dry-fire limit EA 697 → 560 kN,
  still above the cam's 318): Gabriel's "longer arm, weaker arm" is real but small, and never the limit.
- **Energy against mass:** +4.8 / +8.9 / +10.2 g of 6061 for both wings (assumed outline), Tensioner 32.3 g today.
- **Energy against hand force:** +0.38 / +0.78 / +1.14 J stored for +4.4 / +9.4 / +14.4 N.
- Beyond 120 N the map continues (17.9 J stored at B(−215, 50), 147.6 N), outside the hard limit.
- The dry-fire capability stays 318–322 kN on the frontier: outward moves raise Ts (the H1 boss) but not Tp (the
  post). Forward moves lower it (EA 296 at B(−175, 35)); that is why the frontier stays at x −189…−197.

## 3. Recommended anchor and Tensioner (level A): option (b), 115 N

Knob at **B(−190.5, +38.5)** and its mirror **B(−190.5, −38.6)** (the Tensioner sits at y −0.05, CAD-10), at the
forward end of a re-aimed 5.07 mm slot; cable 3.29 mm shorter; Tensioner wings 10.8 mm wider each side. Why 115 N
and not 120 N: 120 N leaves no margin on a simulated hand force (carriage friction `assumed`); 115 N keeps 5.0 N
(4.2 %) and takes 70 % of the gain.

Checks, E40 unless stated (limit → today → (b)):

| Check | Limit | Today | (b) | Margin (b) |
|---|---|---|---|---|
| Strain at full draw | 0.77 % | 0.770 | 0.770 (sized) | 0 by construction, as today |
| Strain at the rear stop (information) | – | 0.819 % | 0.823 % | – |
| Hand force, hook-held, ArmSpacer | 120 N | 105.6 | 115.0 | 5.0 N (4.2 %) |
| Nut, latched, E35 / E40 | 517 / 600 N | 331.1 / 378.4 | 381.5 / 436.0 | 135.5 N / 164 N |
| Hooks, full draw / rear stop | 600 N | 423.7 / 443.4 | 495.6 / 521.7 | 78 N (13 %) |
| Brace Tp at E30 | ≥ 10 N | 27.4 | 22.6 | 12.6 N |
| Brace behind the catch | ≥ 1.0 mm | 4.64 | 4.36 | 3.36 mm |
| Cam rotation | ≤ 120° | 104.1 | 98.3 | 21.7° |
| Cable leaves the R11 track (65.28 long) | inside | 18.25–37.17 | 18.75–36.04 | 29 mm to the end |
| Post centre to cam axle (STR-02 keep-out) | ≥ 42.565 | 134.1 | 132.0 | 89 mm |
| Dry-fire capability (no yield) | ≥ today's | EA 318 (post root) | EA 322 (H1 boss 322, post 323) | kept |
| Cam post root, 154 gr / EA 300 (scaled from AS-SIZE FE) | 503 MPa | 378 / 478 | 400 / 472 | 1.26 / 1.07 |
| Cam H1 boss root, 154 gr / EA 300 | 503 | 352 / 445 | 401 / 473 | 1.25 / 1.06 |
| Cam post root, 10⁵ shots at 154 gr (Goodman) | 240 MPa | margin 2.37 | margin 2.21 | – |
| LimbClamp 7075 wall 3.0, 154 gr / EA 1200 | 503 | 99 / 278 | 114 / 300 | 4.4 / 1.68 |
| Tensioner wing root (grown), 6061, 154 gr / EA 300 / EA 1200 / rear stop | 276 | 125 / 158 / 352 / 57 | 82 / 97 / 217 / 40 | 3.36 / 2.85 / 1.27 / 6.99; 10⁵ shots 2.74 |
| CableKnob countersink / groove, EA 1200 (6061) | 276 | 189 / 164 | 202 / 175 | 1.37 / 1.57 |
| M6 10.9, clamped, EA 1200 | 542 | 275 | 294 | 1.84 (the no-preload bound is 0.89, 0.95 today: tighten it, AS-SIZE) |
| Tensioner slot-end bearing / ligament shear, EA 1200 | 276 / 159 | 181 / 102 | 193 / 109 | 1.43 / 1.46 |
| Rear pin Ø5 (CAD-C 243 MPa scaled with the hook load) | 500 | 243 | 286 | 1.75 |
| Hook-plate R1.5 notch / SliderSpacer (STR-03 §6 scaled) | – | 144 / 211 | 169 / 248 | 7075, both as STR-16 set them |
| Knob flange to nearest static part, z 18–24 (CAD 11-30 meshes) | ≥ 0.5 | 4.78 (M3×35 slider screw) | 15.75 (+Y), 18.60 (−Y) | – |
| Wing (z 12.9–18) to nearest part / M6 stack to nearest part | ≥ 0.5 | 4.83 / 7.11 | 15.72 / 17.21 | – |
| −Y M6 nut to the rear-pin dowel at the rear stop (CAD-10 §5) | – | 1.40 | about 12 (moved 10.8 mm outward from a dowel at \|y\| ≤ 21.5) | improved |
| Wing / knob to the limbs (limb inner edge y ≈ 81.5 at x −190) | – | ≈ 46 | ≈ 35 | – |

Cable stresses, axle pin and sleeve follow the same +7…+14 % and keep margins ≥ 1.58 at EA 1200 (AS-SIZE rows
scaled). Scaling of the AS-SIZE stresses is linear in the load (`assumed`, as AS-SIZE did for E40).

## 4. Tensioner and CableKnob functions, before and after (b)

| Function (why it is there) | Today | After (b) |
|---|---|---|
| Fixed point of the cable (CableKnob groove R6 floor, R7.5 flange, z 18–22, cable at z 20) | B(−188.19, ±27.68) | B(−190.5, +38.5 / −38.6); part unchanged |
| Cable take-up (tensioning range): slot 11.1 × 6.1, knob travel 5.07 mm, knob at the forward end at nominal length | 16.9° to x; 0.89 mm of cable per mm of slot at brace, 0.98 at full draw (STR-03 §8 quoted 0.996; recomputed here from its end points) → 4.5 mm of cable | **22.9° to x, along the rear-stop cable line**; 0.95 at brace (0.99 full) → 4.8 mm of cable. Kept and improved |
| What a mm of cable does (why the take-up matters) | 0.0209 % strain, 0.84 J, 4.8 N hand (E35) per mm | 0.0226 % strain, 1.02 J, 5.8 N hand per mm. Same cut-long rule: build 0 to +2 mm long, set at the Tensioner, never short |
| Cable path into the groove over the wing (CAD-10 §2: 0.75 mm over the ear) | 0.75 mm | same: the wing nose stays R7.45 about the knob axis, top flat z 18.00, chamfers kept |
| Knob flange overhang over the top flat (CAD-10 r4) | 1.04 mm | same relation kept |
| Clearances in every pose (static, full draw, rear stop) | §3 table | all larger (§3) |
| Strength (AS-SIZE) | ear root 125 MPa at 154 gr, EA 697 limit | 82 MPa, EA 1200 (6061) |
| Assembly order: knob from above on an M6×16 countersunk 10.9, washer and nut under the wing; cable eye over the knob; the Tensioner fixed to the body by its central block | – | unchanged; the nut is more reachable (17 mm from the nearest part, was 7) |
| Machining (DESIGN_LOCK §6: 6061 plate lying flat, internal corners ≥ R1.1) | one profile, slot through | unchanged method; new outline keeps corners ≥ R1.1 |
| Fixturing and central block (bores, M3 countersinks, handle interfaces) | – | not touched |

Nothing is removed. Two features move: the slot (purpose: cable take-up, identified above) and the wing's outer
edge (purpose: carry the knob, with the AS-SIZE root section).

## 5. Level B (co-optimised with the cam): estimate only, not done

Level A moves along one energy-against-force line because the cam is fixed: going outward lowers the draw curve's
fill from 0.324 to 0.294 (b) and 0.283 (c). A cam re-cut to restore today's fill at (c)'s anchor would lower the
peak, hence the hand force, by about 12 %, which level A's slope (0.08 J per N) turns into **about +0.5 to +1.1 J over
option (c), i.e. 16.9–17.5 J stored (11.0–11.4 J at η 0.65)** (`assumed` estimate, nothing solved). The ceiling is the
limbs' own full-draw energy at 0.77 %, about 15.7 J to above 18.9 J over the mapped anchors. Level B reopens STR-14's cam, CAD-A
(cam already cut), AS-SIZE's post and H1 boss sizing (their dry-fire loads would rise with the energy) and BAL-04.
That is Gabriel's call; not started.

## 6. CAD change list for CAD-A3 (frame B)

**If (a), keep today's anchor:** CAD-A3 goes on unchanged (STR-03 §10 A1–A3, S2; cable centre → fixed point
160.87, centre → throat 168.87).

**If (b), Tensioner part (both wings; −Y is the mirror about y −0.05):**

| # | Change |
|---|---|
| T1 | Knob slot moved and re-aimed: 6.1 wide, end radii R3.05, axis from B(−190.50, +38.50) (forward end = knob at nominal cable) to B(−195.17, +36.53) (rear end), 5.07 mm, 22.9° to x. −Y: B(−190.50, −38.60) → B(−195.17, −36.63). Sketch edit of the existing slot, not a new feature |
| T2 | Wing outline grown outward: nose arc R7.45 about the slot's forward end centre (as today); outer edge 5.12 mm outboard of the knob axis at the root section x −199.2, i.e. y 43.62 there (today 32.8 at x −197); inner edge and the junction with the central block as drawn (y 17.6 at the root section). Internal corners ≥ R1.1. Same sketch (Gabriel's rule: edit, don't patch) |
| T3 | Thickness 5.1 (z 12.90–18.00), top flat z 18.00 and 1.0 × 45° chamfers unchanged; material 6061-T6 kept (7075 optional, not needed) |
| K1 | CableKnob ×2, M6×16 countersunk 10.9, washer, nut: unchanged parts, moved with the slot (groove z 20.00) |
| S2' | Cable ×2: CableKnob centre → R11 fixed point **157.58** (was 160.87; twin Ls 167.562, Δ −3.291); lead to H1 19.998 unchanged; centre → eye throat **165.58** (was 168.87). Cut 0 to +2 mm long and take up at the Tensioner, as STR-03 §8 |
| P1 | Preset `str03_pick_camD_30x5` is not edited (frozen by convention); a TENS-OPT preset is written only once Gabriel picks (b) or (c) |
| N1 | Not checked here, to check when drawn: the wing's junction with the central block (z 17–18 band behind x −200); AS-SIZE's section only covers the tab |

For (c), the same list with the knob at B(−197.0, +40.0) / (−197.0, −40.1), slot rear end B(−201.73, +38.18),
outer edge at the root 45.12, cable centre → fixed point 162.74 (Δ +1.873).

## 7. Not checked, limits of this study

- Hand force, efficiency and dry-fire loads are model results on `assumed` friction, masses and EA. The bolt-energy
  gains use BAL-03's lumped model; BAL-11's loss model was not rerun.
- The anchor's z (groove 20.0) is unchanged; the draw solve is planar.
- The −Y anchor is taken as the mirror of +Y about the Tensioner's centre y −0.05 (0.1 mm asymmetry, CAD-10); the
  solve is per +Y cam.
- The wing outline and mass are a layout estimate, not a CAD body.

Reproduce (about 15 min on 4 processes): `python docs/tens_opt/anchor_study.py sens`, `... map -215,-200,-188.187,-175,-160 20,27.677,35,42.5,50,57.5 map`,
`... strings`, `... candidates`; `python docs/tens_opt/dryfire_anchor.py`, `... dryfire_anchor.py map`;
`python docs/tens_opt/tradeoff.py`; `python docs/tens_opt/report_tables.py` (→ `tables.json`).

## 8. The slot: one path from (b) to (c), cable and Tensioner setting at both ends

`slot_study.py` (dial, grad, leg, dry) → `slot_dial.json`, `slot_grad.json`, `slot_leg.json`, `slot_dry.json`;
`slot_report.py` → `slot_tables.json`. Every row is a level-A design (cam D kept, cable re-set to 0.770 % at full
draw at that knob position), `simulated`, E 35 `assumed`, E40 = × 40/35, E30 = × 30/35.

The slot is a dog-leg in the wing (centre line, +Y; −Y is the mirror about y −0.05):
- **dial F → C**, 7.16 mm at 167.0° to x: from the forward end **F B(−189.98, 38.38)** (0.53 mm ahead of (b)) through
  **(b) B(−190.50, 38.50)** to **C B(−196.95, 39.99)** (the (c) setting, 0.05 mm short of the (c) point where the hand
  force reaches 120.0 N). Along the dial the knob moves outward-rearward and the energy rises with the hand force.
- **take-up leg from C**, 5.0 mm at −152.6° (rearward-inward), along the **hand-force iso-line at (c)**
  (`slot_grad.json`: gradient E35 (−0.48, +0.93) N per mm). A long cable at the (c) end is taken up there without
  the hand force rising: 119.98 → 119.99 N over 5 mm.
- width 6.1 (R3.05 ends, the M6 shank's slot as today).

| Setting | knob +Y / −Y | along the slot from F, mm | knob centre → eye throat, mm (Δ vs today 168.87) | stored J | bolt 154/250/400 J | hand E40 | hooks RS E40 | nut latched E35/E40 | brace Tp E30 | catch mm | cam rot ° |
|---|---|---|---|---|---|---|---|---|---|---|---|
| (a) today | (−188.19, 27.68) / (−188.19, −27.78) | – | 168.87 (0) | 15.236 | 12.58/13.73/14.34 | 105.6 | 443.4 | 331.1/378.4 | 27.4 | 4.64 | 104.1 |
| **F, forward end** | (−189.98, 38.38) / (−189.98, −38.48) | 0 | 165.17 (−3.70) | 15.986 | 12.94/14.24/14.95 | 114.6 | 518.9 | 379.7/433.9 | 22.8 | 4.36 | 98.6 |
| **(b)** | (−190.50, 38.50) / (−190.50, −38.60) | 0.53 | **165.58 (−3.29)** | 16.015 | 12.95/14.25/14.97 | 115.0 | 521.7 | 381.5/436.0 | 22.6 | 4.36 | 98.3 |
| dial ½ | (−193.75, 39.25) / (−193.75, −39.35) | 3.87 | 168.15 (−0.72) | 16.197 | 12.98/14.34/15.10 | 117.5 | 539.3 | 393.2/449.4 | 21.3 | 4.32 | 96.8 |
| **C, (c) setting** | (−196.95, 39.99) / (−196.95, −40.09) | 7.16 | **170.71 (+1.84)** | 16.376 | 12.99/14.41/15.21 | 120.0 | 557.3 | 405.0/462.9 | 19.9 | 4.31 | 95.3 |
| leg 2.5 | (−199.17, 38.84) / (−199.17, −38.94) | 9.66 | 173.21 (+4.34) | 16.372 | 12.95/14.39/15.20 | 120.0 | 554.7 | 403.9/461.6 | 19.8 | 4.31 | 95.1 |
| **L, leg end** | (−201.39, 37.69) / (−201.39, −37.79) | 12.16 | 175.71 (+6.84) | 16.369 | 12.91/14.36/15.18 | 120.0 | 552.3 | 402.8/460.3 | 19.7 | 4.30 | 95.0 |
| limit | | | | | | ≤ 120 | 600 (hooks resized by STR-16 for 628) | ≤ 517 / 600 | ≥ 10 | ≥ 1.0 | ≤ 120 |

All rows keep the strain at 0.770 % at full draw (0.823–0.824 % at the rear stop, information), the cable on the R11
track (18.7–36.1 mm of 65.28) and the post 131–142 mm from the cam axle.

**Cable lengths and settings (knob centre → R11 fixed point = throat − 8.00, as STR-03 §8):**

| End | cable, centre → throat / → fixed point | Tensioner setting | take-up for a cable cut 0 to +2 mm long |
|---|---|---|---|
| (b) | **165.58 / 157.58** (twin Ls 167.562) | knob 0.53 mm behind F on the dial | knob slides rearward on the dial, 0.77 mm of cable per mm of slot: 0–2.6 mm, hand 115.0–117.2 N E40 |
| (c) | **170.71 / 162.71** (twin Ls 172.689) | knob at C, the dog-leg corner | knob slides down the leg, 1.00 mm of cable per mm: 0–2 mm (5 mm available), hand 120.0 N throughout |

The two ends need two cables 5.13 mm apart: the slot moves the anchor, the cable sets where on the slot the knob
sits (a cable for (b) moved to C would be 5.1 mm short; never run a cable short, STR-03's rule). Cut rule unchanged:
build 0 to +2 mm long and set at the Tensioner, never short.

**Which end, after the limb bench test.** Forces scale with E; the energy does not move the limits. Each setting
takes limbs up to a stiffness set by the first limit it meets (hand 120 N, or a cam root at margin 1.0 at a 154 gr
shot, §9):

| Setting | stiffest limbs it takes, E GPa | set by (hand / H1 boss root / post root) |
|---|---|---|
| (a) today | 43.0 | post root (45.5 / 45.4 / 43.0) |
| F | **40.1** | H1 boss root (41.9 / 40.1 / 40.7) |
| (b) | **39.8** | H1 boss root (41.7 / 39.8 / 40.6) |
| dial ½ | 38.4 | H1 boss root (40.9 / 38.4 / 39.9) |
| C | **37.2** | H1 boss root (40.0 / 37.2 / 39.3) |
| L | 36.9 | H1 boss root (40.0 / 36.9 / 39.2) |

So: limbs measured at E ≤ 37 → (c); 37–40 → between, on the dial; E 40 (the band's stiff end) → F. Before the
bench test, build (b) with the cable cut to (b)'s length: it holds every hard limit across E 30–40 and the cam
roots up to E 39.8. Beyond E 40.1 nothing on this slot holds the H1 boss margin; today's anchor (a) would (43 GPa).

## 9. Dry fire and shot margins with the cam's real R0.2 roots

`dryfire_r02.py` → `dryfire_r02.json`. Root first-yield loads from CAD-A's R0.2 FE (post root Tp 834 N, H1 boss root
Ts 1700 N, finest mesh); the other parts keep AS-SIZE's coefficients; largest EA by AS-SIZE's log-linear rule on
the band 75 / 300 / 1200 kN solved at each knob position (BAL-03 lumped model). This replaces §3's cam rows, which
used AS-SIZE's R0.25 values.

| Setting | Ts rear stop E40, N | Ts 154 gr, N | Ts dry fire EA 300 / 1200, N | **dry-fire no-yield limit, EA kN, E35 / E40 (governs)** | H1 boss root, 154 gr margin E35 / E40 | post root, 154 gr margin E35 / E40 | 10⁵ shots H1 / post |
|---|---|---|---|---|---|---|---|
| (a) today | 640 | 1311 | 1657 / 3690 | 280 / 210 (post) | 1.30 / 1.13 | 1.23 / 1.07 | 3.93 / 2.12 |
| F | 749 | 1485 | 1760 / 3940 | 272 / 193 (H1) | 1.14 / 1.00 | 1.16 / 1.02 | 3.42 / 1.99 |
| **(b)** | 753 | 1495 | 1762 / 3944 | **271 / 190 (H1)** | 1.14 / **0.99** | 1.16 / 1.02 | 3.40 / 1.98 |
| dial ½ | 779 | 1550 | 1769 / 3970 | 263 / 176 (H1) | 1.10 / 0.96 | 1.14 / 1.00 | 3.26 / 1.94 |
| **C** | 805 | 1601 | 1776 / 3994 | **266 / 190 (H1)** | 1.06 / 0.93 | 1.12 / 0.98 | 3.14 / 1.90 |
| L | 798 | 1614 | 1754 / 3952 | 279 / 209 (H1) | 1.05 / 0.92 | 1.12 / 0.98 | 3.12 / 1.90 |

- **Dry fire:** (b) keeps no yield up to EA **271 kN** at E 35 (the coordinator's estimate was about 275), (c) 266,
  against 280 today; the governing part moves from the post root to the H1 boss root. Both are below BAL-04's
  nominal 300 kN, as today already is (CAD-A accepted 280 with R0.2). The other parts (cam grooves, CableKnob, M6,
  Tensioner hand checks of AS-SIZE) stay above EA 1200 by their hand checks; the Tensioner wing itself is §10.
- **The 154 gr shot at E40 on the H1 boss root is the margin that goes down:** 1.13 today → 0.99 at (b), 0.93 at
  (c). That is the table above read the other way: each setting holds margin ≥ 1.0 only up to its "stiffest limbs"
  E. Gabriel was told about the drop at E35 (1.30 → 1.14, coordinator's note 12-03) when he chose (b).
- 250 / 400 gr shots keep margins ≥ 1.54 at E35 and ≥ 1.34 at E40 on both roots at every setting; 10⁵ shots ≥ 1.89 (`dryfire_r02.json`).

## 10. The Tensioner wing in 3D: the S-shaped root governs, today's part included

`wing_geom.py` (outlines, masses) → `wing_geom.json`; `wing_fe.py` → `wing_fe.json` (3D TET10 FE per kN of cable,
6061 E 68.9 GPa, `assumed` model: wing plate z 12.9–18.0 with the slot, fused to the CAD's S-joggle that carries it
into the central block over x −216.54…−199.5, fixed at the cut y 7.0; M6 shank bearing on the slot wall plus the
4.55 mm cable-height couple through the knob flange and the washer); `wing_report.py` → `wing_report.json`
(stresses = FE per kN × the cable tension at each knob position; E40 loads × 40/35; allowables `assumed`, AS-SIZE's:
yield 276 / 503 MPa, 10⁵ shots Goodman). Peaks are nodal-averaged von Mises; "wing" = the plate more than 4.5 mm
from the knob axis, "root" = the S-joggle and the plate y < 21 (the joggle's front corner, a cusp of the simplified
model, left out; the slot-end bearing is AS-SIZE's hand check, kept).

**What it shows.** The Tensioner's wings are not plain tabs. Each wing (z 12.9–18.0) hangs from the central block
(z 17.9–23.0) by a **5 mm S-shaped step, about 3.5–4 mm thick and only 17 mm long** (x −216.5…−199.5, CAD section at
x −205). The cable pulls the knob forward (+x) and outward at 21–41° to x, so its line passes **behind** that short
root, and the S carries the in-plane bending, the cable-height couple and the outward pull as bending across its
thin wall. AS-SIZE's hand check took a flat 15.2 × 5.1 ear root and no slot notch: 123 MPa at a 154 gr shot. The FE
gives about four times that.

| Wing outline, knob | root | FE MPa per kN, brace / rear stop: wing, root | Ts 154 gr E40, N | wing / root MPa, 154 gr E40 | lowest shot margin E40, 6061 / 7075 | 10⁵ shots 6061 / 7075 | rear stop E40, MPa | mass per wing 6061, g |
|---|---|---|---|---|---|---|---|---|
| today, (a) | as drawn | 285 / 253, 367 / 243 | 1498 | 428 / 550 | **0.50 / 0.91** | 0.05 / 0.44 | 162 | 5.59 |
| (b)'s widened wing (§3), (b) | as drawn | 150 / 151, 460 / 699 | 1708 | 256 / 786 | 0.35 / 0.64 | <0 / 0.09 | 526 | 10.94 |
| **new, force-line outline**, (b) | as drawn | 196 / 215, 349 / 545 | 1708 | 336 / 596 | 0.46 / 0.84 | 0.05 / 0.44 | 411 | **8.25** |
| new, C | as drawn | 298 / 290, 557 / 704 | 1830 | 545 / 1020 | 0.27 / 0.49 | <0 / 0.08 | 567 | 8.25 |
| new, (b) | **filled** under the S to y 14.5 | 196 / 185, 288 / 415 | 1708 | 335 / 492 | 0.56 / **1.02** | 0.19 / 0.71 | 312 | 8.74 |
| new, C | filled | 296 / 271, 483 / 572 | 1830 | 541 / 884 | 0.31 / 0.57 | <0 / 0.23 | 460 | 8.74 |
| new, nose R9.45 (6.4 ligament), (b) | filled | 156 / 152, 313 / 421 | 1708 | 266 / 535 | 0.52 / 0.94 | 0.20 / 0.72 | 317 | 10.50 |
| new, nose R9.45, C | filled | 213 / 201, 520 / 575 | 1830 | 389 / 951 | 0.29 / 0.53 | <0 / 0.22 | 462 | 10.50 |

(F and L rows, and today's wing filled, in `wing_report.json`; F ≈ (b), L between (b) and C. The (b)-widened
filled case did not solve (a floating piece in that mesh, residual 2.5 × 10³) and is not used.)

- **The new force-line outline beats (b)'s widened wing on everything** at (b): root −24 % at a shot (349 vs 460
  MPa per kN), −22 % at the rear stop (545 vs 699), 2.69 g lighter per wing (8.25 vs 10.94 g, 6061). The wing plate
  itself is not the problem with either outline (wing peak 336 MPa at 154 gr E40: passes in 7075, margin 1.50).
- **The root fails at every setting and with every outline in 6061, and today's part fails too** (0.50 at a 154 gr
  shot at E40; 0.57 at E35). In 7075 only the filled root at (b)/F reaches 1.0, and nothing
  reaches it at (c): at C the root sits at 0.57 even filled. A wider nose moves the stress around the slot, not the
  root.
- **Where:** as drawn, at the S's concave top fillet (z 18.0–18.6, y 16–18); with the knob at (b)/C the peak moves to
  the root's **rear end** x −215.5 (the force line passes behind the root, so the rear end carries the in-plane
  bending). Filled, the peak sits at the fill's square inner corner (y 14.4, z 17.5, unfilleted in the model, so
  pessimistic) and at the rear end.
- **Mesh and confidence (not converged, read as a flag, not a sizing):** element size 0.45 mm at the root and the
  slot (1.0 elsewhere), one mesh only; a 0.30 mm re-run of today's wing did not finish in 10 min on this PC and was
  stopped. Today's root peak (367 MPa per kN, at B(−202.19, 16.24, 18.55)) sits 2.7 mm behind the joggle-front cusp
  that the model leaves out (810 MPa per kN there), and the model is cut at x −216.54 and fixed at y 7.0, not at the
  body screws. So the 4× gap to AS-SIZE's hand check is real enough to stop on, but its size is not established:
  the root task (§13) must confirm it with a converged mesh and the real boundary before anything is re-sized.
- **What would fix it (not done here):** the physics points at the root, not the outline: (1) a **longer root
  carried rearward along the cable force line**, into the central block behind x −216.5 (the rear-stop force line
  from the knob crosses y 17 near x −240), which turns the in-plane bending into tension; (2) a **solid root** under
  the S with a real corner radius instead of the thin S; (3) **7075-T6** for the Tensioner (×1.82 on yield, Gabriel
  machines 7075 already). (2) + (3) alone pass at (b) only, and only just.

## 11. Tensioner and CableKnob functions, before and after (slot and force-line outline)

| Function (why it is there) | Today | After |
|---|---|---|
| Fixed point of the cable (CableKnob groove z 20.0) | B(−188.19, ±27.68) | (b) B(−190.50, 38.50 / −38.60); (c) B(−196.95, 39.99 / −40.09); part unchanged |
| Choice of anchor (new) | – | one slot carries (b), (c) and every point between (§8), chosen after the limb bench test |
| Cable take-up (tensioning range) | 5.07 mm straight slot, 16.9° to x, ≈ 4.5 mm of cable | (b) end: dial, 0.77 mm of cable per mm, 2 mm of cable in 2.6 mm; (c) end: leg, 1.00 mm per mm, 5 mm of cable at constant hand force. Kept, larger |
| Slot width for the M6 shank (play across) | 6.1 (R3.05 ends) | 6.1, R3.05 ends, same along both legs (one Ø6 cutter pass along the centre line, 40.4° bend) |
| Cable path over the wing into the groove (CAD-10: 0.75 mm over the ear) | nose R7.45 about the knob, top flat z 18.0 | nose R7.45 about every point of the slot centre line (§12); same flat, same chamfers, same relation at every setting |
| Knob flange overhang on the top flat (CAD-10 r4) | 1.04 mm | same, 7.45 − 1.0 chamfer vs R7.5 flange |
| Clearances, every pose (`clearance.json`, CAD export pack, static Load/Preload + mechanism stowed / full draw / rear stop) | wing 1.63 (+Y, M3×35 slider screw) / 4.62 (−Y) | wing 1.63 / 4.63 (the inner part of the outline is today's); knob flange swept along the slot 15.6 / 17.9; washer and nut swept 16.6 / 11.7 (−Y: 3×33 dowel at the rear stop); root fill 1.0 / 1.1 (slider out-plates). All ≥ 0.5 |
| Strength | AS-SIZE hand check passed (123 MPa at 154 gr) | **3D FE: the S root fails, today included (§10). Not closed here** |
| Assembly order: knob from above, M6×16 countersunk 10.9, washer and nut under the wing; cable eye over the knob; Tensioner on the body by its central block | – | unchanged; the nut is reached from below at every setting (≥ 11.7 mm to the nearest part) |
| Machining (DESIGN_LOCK §6): the wing profile lying flat, internal corners ≥ R1.1 | one profile | the new outline is lines and R7.45 arcs, no internal corner under R3.05 (the slot's dog-leg); the root junction corners keep today's radii |
| Central block, bores, M3 countersinks, handle interfaces, fixturing | – | not touched |

Nothing is removed. Moved: the slot (purpose: anchor and take-up, kept and extended) and the wing's outer edge
(purpose: carry the knob into the root). The material dropped from (b)'s widened wing is the lobe outboard of the
force path that Gabriel pointed at: 2.69 g per wing.

## 12. CAD change list for CAD-A3 (frame B, +Y wing; −Y is the mirror about y −0.05)

**Ready to draw (sketch edit of the Tensioner's wing profile, Gabriel's rule: edit, don't patch):**

| # | Change | Design-intent dimensions |
|---|---|---|
| T1' | **Knob slot = dog-leg**, width 6.1, R3.05 ends, replacing today's straight 11.1 × 6.1 slot | centre line F B(−189.98, 38.38) → C B(−196.954, 39.990) (dial, 7.158 long, 167.005° to x) → L B(−201.393, 37.687) (leg, 5.000 long, −152.580° to x). Datum: F from the cam-axle side as today's knob; dimension the two legs by length and angle, the slot by width |
| T2' | **Wing outline, force-line shape** (lines and arcs only, CCW from the rear root point) | root line y 17.03 from x −216.54 to −195.50 (today's junction with the central block, unchanged); inner edge, line at 55.761° to the tangent point B(−183.81, 34.20); **nose arc R7.45 about F**; outer line parallel to the dial (167.005°), 7.158; **arc R7.45 about C**; line parallel to the leg (−152.580°), 5.000; **arc R7.45 about L**; rear edge, line at −109.346° (70.65° to x) back to (−216.54, 17.03). Every edge tangent to the R7.45 offset of the slot centre line: the nose keeps 4.40 mm of ligament round the slot everywhere (AS-SIZE's bearing / shear-out checks) |
| T3' | Thickness, top flat, material | 5.1 (z 12.90–18.00), top flat z 18.00 unchanged. **Material: decided by the root task (§13); 7075-T6 recommended** |
| F1 | **Chamfers to restore** (CAD-TOOLS fillet/chamfer helper) | 1.0 × 45° on the top and bottom edges of the whole wing outline (today's), and on the slot's top edge as today; the root junction blends with the central block as drawn |
| F2 | **Fillets to restore** | internal corners of the wing profile ≥ R1.1 (DESIGN_LOCK §6); the slot is cut by a Ø6 cutter along its centre line: the dog-leg outside is the R3.05 cutter arc, its inside a 139.6° material edge, broken by the slot chamfer; the junction of the inner edge with the central block keeps today's radius |
| K1 | CableKnob ×2, M6×16 countersunk 10.9, washer, nut | unchanged parts, placed at (b) B(−190.50, 38.50) / B(−190.50, −38.60); groove z 20.00 |
| S2'' | Cable ×2 (CAD-A3 draws (b)) | knob centre → R11 fixed point **157.58**, → eye throat **165.58** (was 160.87 / 168.87); lead to H1 19.998 unchanged. (c) alternative: 162.71 / 170.71 with the knob at C. Cut 0 to +2 mm long, take up at the Tensioner |
| P1 | Presets | `str03_pick_camD_30x5` untouched; no TENS-OPT preset written (the anchor is not final until the root holds) |

**Not ready, waiting on TENS-ROOT (§13):** the wing root (S-joggle, x −216.5…−199.5), and with it the
material. Drawing T1'–T2' before the root is redesigned is safe (the root task keeps the outline's nose and slot
and changes the root and the inner block), but the part is not strong enough to build as it stands, today's part
included (§10).

## 13. Where this stops: the root goes to TENS-ROOT

Done and ready for CAD-A3: the slot that carries (b) and (c) (§8), the cable length and setting at both ends, every
hard limit checked at both (hand, nut, hooks, brace, catch, rotation, strain, cam roots at R0.2, dry fire; §8–9), the
force-line wing outline that is lighter than (b)'s widened wing and lower-stressed (§10), clearances in every pose
(§11).

Not done: **sizing the wing.** The 3D FE shows the Tensioner's S-shaped root fails at a 154 gr shot at every knob
position, today's included, in 6061 (§10), which contradicts AS-SIZE's audited hand check (123 MPa, margin 2.25).
Fixing it is a redesign of the Tensioner's root and centre block, a structural task of its own, not a wing outline
edit. Split decided by the coordinator (12-03 23:45, Decision 15):

1. **TENS-ROOT (Tier 3, no SolidWorks; owns the root from here):** check the root properly (converged mesh, real
   boundary at the body screws, and a hand check that includes the S-joggle and the slot notch); if it fails,
   redesign it so the wing carries the cable at (b) and (c): root extended rearward along the cable force line into the central block (behind x −216.5), solid under
   the S with real corner radii, 7075-T6; mesh-converged FE (this task's `wing_fe.py` as the start, with the
   fixed boundary moved to the body screws); every function of §11 kept; mass and look stated. It also re-states
   AS-SIZE's Tensioner rows (today's part) and the Tensioner's dry-fire capability.
2. **CAD-A3 waits on TENS-ROOT** and draws the Tensioner once: T1', T2', F1, F2, K1, S2'' from §12 and the root
   (and material, T3') from TENS-ROOT.

Also open, for Gabriel's bench test rather than for this task: the cam's H1 boss root at a 154 gr shot is at margin
0.99 at (b) and 0.93 at (c) if the limbs come out at E 40 (§9); the setting table of §8 keeps it ≥ 1.0 at the
measured stiffness.

## Decisions

1. **Cable re-set rule:** at each anchor the cable is re-sized to 0.770 % at full draw with the primary kept (the
   spec's level A; STR-03's string pair otherwise unchanged). Alternative: re-size both strings per anchor. Checked
   instead as a baseline at today's anchor (§2): a pure string trade gives 0.026 J per N, a third of the anchor's, so
   the anchor result does not hide a string effect.
2. **Optimisation criterion:** best stored energy at a given hand force (E40) with the dry-fire capability kept
   (EA ≥ 318 kN, AS-SIZE's method) and every hard limit kept; bolt energy at 154 / 250 / 400 gr reported beside it.
   Alternative: maximise the 250 gr bolt energy instead; on the interpolated map it picks points within 3.5 mm of the
   ΔU picks, with ΔU within 0.07 %, so the choice of criterion does not move the answer.
3. **Dry-fire scaling:** dynamic loads re-solved with BAL-04's own model at each anchor, not scaled from static ones.
   The static scaling would have been wrong: forward moves lower static Tp but raise dry-fire Tp.
4. **Tensioner strength model:** AS-SIZE's ear-root hand check, extended with the knob moved and the root section
   either kept (today's) or grown with the wing. The junction behind it is left to the CAD check (N1).
5. **Recommended (b) at 115 N rather than (c) at 120 N:** (c) leaves 0 N of hand-force margin on a simulated value;
   (b) keeps 5.0 N and gets 70 % of the gain. Alternatives: (a) keep today's anchor (no change, no gain).
6. **Stopped for Gabriel (needs_human):** (b) and (c) use up most of the hand-force margin (14.4 → 5.0 N) and the
   hook margin at the rear stop (157 → 78 N) and widen the Tensioner wings by 10.8 mm per side, which the spec and
   DESIGN_LOCK §0 ("look and feel", margins) reserve for him. Nothing in the CAD, presets or the lock was changed.

Follow-up (sections 8 to 13):

7. **Slot shape: a dog-leg (dial F → C, then a take-up leg along the hand-force iso-line at C).** Alternative: one
   straight slot from (b) past (c). Taking up a long cable on a straight slot beyond (c) raises the hand force above
   120 N; the leg holds 119.98–119.99 N over 5 mm (`slot_grad.json`, `slot_leg.json`).
8. **Forward end F 0.53 mm ahead of (b).** It is the setting for E 40 limbs (H1 boss root margin 1.00 at a 154 gr
   shot) and leaves 0.4 mm of cable margin forward of (b). Alternative: end the slot at (b) (0.99 at E40).
9. **One cable length per end (165.58 / 170.71 mm, centre → throat).** At 0.770 % full-draw strain the path from
   the knob to the cam changes by 5.1 mm between the ends; no single cable serves both. The knob's place on the slot
   is set by the cable, as STR-03's take-up already worked.
10. **Which end is chosen by the measured limb stiffness** (§8 table), not fixed now. Alternative: fix (b). The table
    keeps every cam root ≥ 1.0 at a 154 gr shot at the measured E; it is what Gabriel asked the slot for.
11. **Dry fire re-solved with CAD-A's R0.2 root coefficients** at every setting (BAL-03 loads solved per knob
    position), not scaled from §3: 271 kN at (b) instead of the coordinator's estimate of about 275.
12. **Wing checked in 3D, not by AS-SIZE's hand check.** The hand check has no S-joggle and no slot notch; the FE
    disagrees with it by about 4× on the root. Alternative: size the new outline by the hand check (it would have
    passed, 82 MPa), which the FE shows to be unsafe.
13. **Stopped for the split (needs_human), not redesigned here.** The root fix (rearward root along the force line,
    solid root, 7075) reshapes the central block, reopens AS-SIZE's audited Tensioner rows and needs a converged FE
    with a better fixed boundary: a task of its own (§13). The slot, settings and outline are kept for it.
14. **FE model of the filled root:** the fill is part of the joggle profile, its inner face snapped to a vertex of
    the S underside, without the 45° plan blend (two earlier builds left zero-volume slivers and a singular
    stiffness; their results were discarded). Its square inner corner makes the filled numbers pessimistic. The
    (b)-widened filled run did not solve and is not used.
15. **Split accepted, root handed to TENS-ROOT (coordinator decision 12-03 23:45, option (a); Gabriel may veto in
    the morning).** The Tensioner root becomes its own task, TENS-ROOT: check it with a converged model and a hand
    check, redesign it if it fails. CAD-A3 waits on TENS-ROOT so the Tensioner is drawn once. TENS-OPT closes as it
    stands: the dog-leg slot (T1'), the cable lengths and settings at (b) and (c) (§8, S2''), and the force-line wing
    outline (T2') are kept and handed on unchanged; the root, the material (T3') and the Tensioner's strength rows
    are not settled here. Alternatives: redesign the root inside TENS-OPT (a central-block redesign that reopens
    AS-SIZE's audited rows, outside this task); draw the outline in CAD-A3 now and the root later (draws the
    Tensioner twice).
