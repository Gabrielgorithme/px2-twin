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
