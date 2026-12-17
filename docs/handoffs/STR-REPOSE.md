# STR-REPOSE: brace and full-draw poses re-solved with the crown + TPU root (E37), Tensioner take-up table

## Plain summary

- **The new poses are in `data/limb_path/str_repose_poses.json` for LIMB-PATH** (simulated). They are at today's
  Tensioner setting (0.71 mm take-up) with the limb root on the f_R300e crown and the pre-squeezed TPU pad, at E37.
  Each pose gives the cam axle, the cam angle, the angle-mate value, the limb centreline (butt to end, 148 points), the
  pad and crown contacts, and the string and cable paths.
- **Preload (brace) is the pose that was stale.** The cam axle moves **2.65 mm** from where CAD-A2 drew it, almost
  all of it outward (+2.57 mm in y). The cam turns **−5.14°** (simulated). In the CAD, the angle mate
  `AnglePreloadCam` goes from 130.588° to **124.788°**.
  - Most of this was there already with the rigid clamp: 2.67 mm and −5.17°.
  - Adding the crown and the TPU pad moves the brace pose by only 0.02 mm.
  - Brace limb strain is 0.165 % (CAD-A2's build 0.196 %, the rigid twin 0.156 %).
- **Load (full draw) moves 0.90 mm from CAD-A2** (+0.87 mm in y), and the cam turns +0.32° (simulated). `Angle1` goes
  from 41.979° to **42.751°**. That is over LIMB-PATH's 0.1 mm threshold, so its Load configuration needs re-posing
  too. Where the 0.90 mm comes from:
  - 0.22 mm and +0.53° is a definition change: CAD-A2 drew the string bent at the CAD Load kink, and the twin bends it
    on the nut seat (STR-SEAT);
  - about 0.2 mm comes from the sized cords and the cable post at (b);
  - 0.51 mm comes from the crown + TPU root, which lets the limb root rotate (−3.3° at the crown).
- **Strain at full draw.**
  - Rigid clamp, which is what the 0.77 % rule is judged on: **0.749 %** (simulated).
  - Crown + TPU root: **0.729 %**. The pad adds +0.008 points over the crown alone (0.721 %).
  - Stored energy at E37: 16.52 J with the crown + TPU, against 16.22 J for the rigid twin.
- **Take-up table (report only; the setting is Gabriel's, and he kept 0.71 mm on 12-16).**
  - At **1.64 mm** of take-up, the rigid-clamp strain reaches **0.7700 %**, exactly the limit (margin 1.000).
  - At **1.2 mm** it is 0.760 %.
  - Shot loads rise 2.9 % at 1.2 mm and 5.6 % at 1.64 mm. The cam H1 root fatigue margin at 154 gr goes 0.90 → 0.87 →
    0.85: it already fails today and gets worse.
  - The Tensioner at (b) goes 1.12 → 1.09 → 1.06 in fatigue.
  - The 154 gr best-estimate bolt energy goes 10.62 → 10.88 → 11.12 J, against the 11 J floor (estimate).
  - Nut force at the rear stop: 462 → 472 → 481 N, against the 600 N limit.
  - Worst hand force: 93.5 → 96.2 → 98.7 N, against the 120 N limit.
- **Cam cable wrap after Gabriel's 12-13 edit: unchanged.** The cable wraps 18.0 mm of the cam at brace and 33.4 mm at
  full draw.
  - Under that whole arc, the 12-14 CAD's groove floor sits at R 9.474–9.501 mm. That matches 12-12 within 0.015 mm
    wherever 12-12 had the groove.
  - The edit extended the groove over the first 3.8 mm of the wrap (120–141°), where 12-12 still had the plain rim
    (R 10.98). That is where the twin's track always assumed the groove was.
  - The twin's cable length changes by 0.000 mm. A cord riding the old rim there would have been at most 0.13 mm
    longer: about 0.003 strain points, which is negligible.
  - The "0.4 mm rim change" in TWIN-MESH is a different cut height (z_B 23.18 → 23.38, the largest section of the
    layer). It is not the cord's bed.
- **Model limit, stated.** The beam model has one contact point on the crown, and the f_R300e face (R 300) nearly
  matches the full-draw limb (R ≈ 340). So the solve only exists with the limb's root segment ending at s 22–24.
  - At s 22 (used here), the contact sits at s 22.0–22.15. That is inside the contact patch of LIMB-CROWN2's 2D FE
    with the TPU (s 18.70–23.10).
  - Bracket: s 20 moves the Load axle by 0.03 mm; s 24 by 0.20 mm and −0.50°, with strain +0.006 points.
  - The Preload pose does not move.

## Decisions

1. **Root segment ends at s 22 (draw_force's default), with s 20 and s 24 as the bracket.**
   - Alternatives:
     - s 28, past the crown's end (s 27.49): the full-draw solve fails at s 25, 26 and 28. The single contact point runs
       out onto the crown's R 15 end, because the R 300 face nearly conforms with the full-draw limb;
     - change the model to distributed contact: a draw_force change, outside this task.
   - Why: at s 22 the contact lands inside the FE's measured patch (LIMB-CROWN2: 18.70–23.10 mm with the TPU), and the
     bracket costs at most 0.20 mm at the Load axle.
   - Recorded in `docs/str_repose/solve.py` (`S_JUNCTION`) and `junction_probe.json`.
2. **"Full draw" (Load) has the string on the nut seat**, as the twin defines it (STR-SEAT), not at CAD-A2's Load
   kink.
   - Alternative: keep CAD-A2's kink for a like-for-like CAD comparison.
   - Why: the latched and full-draw string sits on the nut. The 0.22 mm / 0.53° that the definition change accounts
     for is shown separately (the p2_pick row on the same seat).
3. **Shot rows use the rigid twin build with the as-built tip, 73.08 g per side**, as E37-SWITCH does. E37-SWITCH is
   on branch `run2/E37-SWITCH`, not merged yet. The E37 results reproduce its 154 gr row exactly: 12.250 J, Ts
   1590.8 N, axle 2038.7 N.
   - Energies are quoted at E35, because the floor is judged at nominal. Loads are quoted at E37.
   - Margins are E37-SWITCH's (F1, H6, F2, F5, F10) and TENS-ROOT2's (b) static. Each is scaled by its own shot-load
     ratio, because every source is linear elastic.
   - Loss model: the twin's 154 gr KE × (11.297 / 11.700), E37-SWITCH's ratio at today's setting.
   - Best estimate: the loss model minus 0.045 × E_shot (SHOT-FLEX).
   - Both are labelled **estimate**.
4. **The TPU pad is LIMB-CROWN section 4's model.** Flat at n +2.000, E 30 MPa (assumed), 7.5 mm thick, 5.0 mm wide.
   - The solved squeeze (brace 0.85–0.87 mm, full 0.89–1.11 mm) reproduces LIMB-CROWN's CAD read (0.86–1.10 mm).
   - The Winkler pad here carries 186 / 222 N per limb at brace / full draw. LIMB-CROWN's 2D FE had 141 N at full
     draw. Either way the pose effect is ≤ 0.03 mm (sensitivity below).
5. **The root model's old M3x6 head (n +3.0, CAD-09) is not used.** STR-08 replaced it with the M3x8 from the
   FrontLimbHolder, tip at n +4.5. The pose file gives that gap as an estimate: 1.63 mm at brace, 1.41 mm at full
   draw.
6. **The result block's `established` / `superseded` lists are left empty (merge-train fix, 12-16).**
   - Cause: this Tier 1 task gets no audit, so its audit round is 0. At merge, the orchestrator still writes
     `docs/established/STR-REPOSE.md` as "audit round 0 passed" when those lists are non-empty
     (`run2/run2.py`, `write_facts_file` with `ts["audits"]`). `tests/test_twin_ui.py::test_audits_parse_the_established_first_lines`
     needs round ≥ 1, so it fails.
   - Alternatives: editing `run2/` or the test, which this task may not do.
   - The facts stay in this handoff and in `docs/str_repose/summary.json`. The orchestrator gap is filed under ideas.

## 1. Old (CAD-A2) vs new pose table (simulated, E37, take-up 0.71 mm)

Frame B, mm. Left/upper cam; the right is the mirror in y.

- The cam angle mate is `(φ − limb tip direction) − 137.921°`. The constant is read from CAD-A2's two poses
  (137.9212 / 137.9212).
- The tip direction for CAD-A2 is 15° minus the drawn tip turn.

**Preload (brace)**

| | CAD-A2 (in CAD now) | p2_pick rigid (CAD-A2 build) | p2_sized rigid (twin today) | crown f_R300e, no TPU (audit 12-16) | **crown f_R300e + TPU (new)** |
|---|---|---|---|---|---|
| cam axle B, mm | (-70.505, 125.428) | (-70.501, 125.435) | (-71.163, 128.011) | (-71.150, 128.002) | **(-71.148, 128.000)** |
| cam φ, ° | 278.741 | 278.741 | 273.576 | 273.596 | **273.599** |
| axle vs CAD-A2, mm | – | 0.008 | 2.666 | 2.654 | **2.651** |
| φ vs CAD-A2, ° | – | +0.000 | -5.165 | -5.146 | **-5.143** |
| limb tip direction, ° | 10.232 | 10.232 | 11.232 | 10.912 | 10.890 |
| cam angle mate `AnglePreloadCam`, ° | 130.588 | 130.589 | 124.423 | 124.763 | **124.788** |
| limb strain, % | – | 0.1958 | 0.1555 | 0.1617 | 0.1653 |
| limb energy, J | – | 0.963 | 0.603 | 0.781 | 1.082 |
| string Tp / cable Ts, N | – | 33.8 / 85.7 | 27.7 / 74.7 | 30.9 / 83.2 | 31.4 / 84.7 |
| crown force, N/limb (at s, mm) | – | – | – | 153.2 (15.41) | 330.8 (15.40) |
| TPU pad force, N/limb | – | – | – | 0 | 186.4 |
| rear holder, N/limb | – | – | – | 120.0 | 110.7 |

**Load (full draw, string on the nut seat at x_B -183.643)**

| | CAD-A2 (in CAD now) | p2_pick rigid (CAD-A2 build, nut seat) | p2_sized rigid (twin today) | crown f_R300e, no TPU (audit 12-16) | **crown f_R300e + TPU (new)** |
|---|---|---|---|---|---|
| cam axle B, mm | (-65.087, 84.963) | (-65.086, 85.179) | (-65.096, 85.373) | (-65.296, 85.812) | **(-65.305, 85.833)** |
| cam φ, ° | 174.609 | 175.137 | 174.896 | 174.929 | **174.931** |
| axle vs CAD-A2, mm | – | 0.216 | 0.411 | 0.875 | **0.897** |
| φ vs CAD-A2, ° | – | +0.528 | +0.287 | +0.321 | **+0.322** |
| limb tip direction, ° | -5.292 | -5.209 | -5.151 | -5.669 | -5.741 |
| cam angle mate `Angle1`, ° | 41.979 | 42.425 | 42.126 | 42.677 | **42.751** |
| limb strain, % | – | 0.7609 | 0.7492 | 0.7207 | 0.7291 |
| limb energy, J | – | 16.935 | 16.820 | 17.173 | 17.603 |
| string Tp / cable Ts, N | – | 188.8 / 526.9 | 209.4 / 601.7 | 210.2 / 603.9 | 212.7 / 610.9 |
| crown force, N/limb (at s, mm) | – | – | – | 552.3 (22.00) | 742.4 (22.00) |
| TPU pad force, N/limb | – | – | – | 0 | 221.5 |
| rear holder, N/limb | – | – | – | 485.0 | 452.7 |

**Whole draw (E37)**

| | p2_pick rigid | p2_sized rigid (twin) | crown, no TPU | **crown + TPU** |
|---|---|---|---|---|
| stored energy, J | 15.972 | 16.217 | 16.392 | **16.521** |
| peak / latched nut force, N | 350.0 / 347.1 | 387.8 / 384.1 | 388.8 / 385.2 | 393.3 / 389.7 |
| rear stop (string on the hook seat), N | 409.6 | 422.0 | 421.9 | 426.6 |
| rear-stop strain, % | 0.8116 | 0.7766 | 0.7493 | 0.7578 |
| string Lp (half) / cable Ls, mm | 230.573 / 170.853 | 230.070 / 166.847 | same | same |

TPU pad squeeze (limb tension face into the pad face; CAD overlap at rest 0.85 mm):
- brace 0.850–0.874 mm on the flat;
- full draw 0.89–1.105 mm (max 1.111);
- rear stop 0.904–1.127 mm.

The cam string track is unchanged by the 12-13 edit (TWIN-MESH: 0.002 mm), so the poses do not depend on it.

### Sensitivity (rule 2), crown + TPU at 0.71 mm, against the new pose

| input, over its range | Preload axle / φ | Load axle / φ | full-draw strain |
|---|---|---|---|
| E 35 instead of 37 (the TPU force does not scale with E) | 0.001 mm / +0.000° | 0.001 mm / +0.000° | +0.0005 pt |
| TPU overlap 1.10 mm instead of 0.85 (CAD read range) | 0.001 mm / +0.001° | 0.006 mm / +0.000° | +0.0024 pt |
| TPU E 0 / 20 / 45 MPa instead of 30 (no seat move, `junction_probe.json`) | ≤ 0.003 mm | 0.023 / 0.008 / 0.011 mm | -0.008 / -0.003 / +0.004 pt |
| TPU E 60 MPa | not solved: the draw sweep does not converge (reported as is) | | |
| root mesh × 2 | 0.000 mm | 0.000 mm | 0.0000 pt (converged) |
| root segment end s 20 instead of 22 | 0.000 mm | 0.029 mm / -0.002° | -0.003 pt |
| root segment end s 24 (no seat move) | 0.000 mm | **0.204 mm / -0.498°** | +0.006 pt |

The only input over 0.1 mm is where the crown contact sits at full draw (Decision 1). It is bracketed by s 20–24; the FE
patch ends at s 23.10.

## 2. Tensioner take-up table (report only; no setting changed)

How the table was made:
- Take-up is mm of cable taken up from the CAD cable (157.58 / 165.58 mm). Today's twin cable change, −3.30 mm, is
  0.715 mm of take-up (TWIN-FIX4).
- Simulated: draw_force, shot_energy, shot_dynamics and carriage_statics on p2_sized, with the as-built tip 73.08 g.
- Energies at E35 (the floor is nominal); loads at E37 (the design case).
- Margins are limit / value. Scaled margins and bolt energies are **estimates** (linear in the shot load; η from
  E37-SWITCH / SHOT-FLEX).

| take-up, mm | **0.71 (today)** | 1.2 | 1.64 |
|---|---|---|---|
| twin cable change, mm | -3.300 | -3.785 | -4.225 |
| strain at full draw, rigid clamp (the 0.77 % rule's basis), % | **0.7492** | 0.7601 | **0.7700** |
| margin to 0.77 % (rigid) | 1.028 | 1.013 | 1.000 |
| strain, crown + TPU root, % | 0.7291 | 0.7403 | 0.7504 |
| rear-stop strain, rigid / crown + TPU, % (0.81 accepted) | 0.7766 / 0.7578 | 0.7875 / 0.7690 | 0.7972 / 0.7791 |
| stored energy E35 / E37, J | 15.340 / 16.217 | 15.827 / 16.732 | 16.276 / 17.206 |
| stored energy E37, crown + TPU, J | 16.521 | 17.035 | 17.509 |
| 154 gr bolt, twin shot model (E35), J (m/s) | 11.700 (48.42) | 11.997 (49.04) | 12.266 (49.58) |
| 154 gr bolt, loss model (E35), J, estimate | 11.297 | 11.584 | 11.844 |
| 154 gr bolt, best estimate (E35), J, estimate | **10.615** | 10.880 | 11.120 |
| best estimate vs the 11 J floor, J | -0.385 | -0.120 | +0.120 |
| latched nut force E37, N | 384.1 | 392.7 | 400.7 |
| rear stop E37 on STR-03's holders, N (600 N limit); margin | 461.9; 1.299 | 471.8; 1.272 | 481.0; 1.247 |
| worst hand force E37, N (120 N limit); margin | 93.5; 1.284 | 96.2; 1.248 | 98.7; 1.216 |
| 154 gr shot E37: Ts / Tp / axle peak, N | 1590.8 / 724.0 / 2038.7 | 1637.4 / 749.3 / 2101.1 | 1680.3 / 772.8 / 2158.6 |
| shot cable load vs today | 1.000 | 1.029 | 1.056 |
| **cam H1 root fatigue, 154 gr (F1, 25 000 cycles)** | **0.900 FAIL** | 0.874 FAIL | 0.852 FAIL |
| cam H1 root static vs Sy, 154 gr (H6) | 1.260 | 1.224 | 1.193 |
| cam H1 root fatigue, 250 gr (F2) | 1.240 | 1.196 | 1.159 |
| cam primary post fatigue (F10) | 1.840 | 1.788 | 1.742 |
| Tensioner wing at (b), fatigue (F5) | 1.120 | 1.088 | 1.060 |
| Tensioner at (b), static, 154 gr (TENS-ROOT2 1.56 at E40 ÷ 1.013) | 1.540 | 1.496 | 1.458 |
| Preload axle (crown + TPU), B | (-71.148, 128.000) | (-70.996, 127.416) | (-70.860, 126.887) |
| Load axle (crown + TPU), B | (-65.305, 85.833) | (-65.292, 84.931) | (-65.285, 84.112) |

Reading:
- The strain is linear: 0.0226 points per mm of take-up, as TWIN-FIX4 found.
- 1.64 mm uses the last of the 0.77 % rule on the rigid clamp. Its +0.94 J at the floor comes with −5 % on every
  Tensioner and cam margin, and the cam H1 root already fails at 154 gr.
- Judged on the crown + TPU root, 0.77 % would sit beyond 1.64 mm. That would be a rule change (judging the limit on
  another model), and it is Gabriel's call. Gabriel kept 0.71 mm on 12-16 (DESIGN_LOCK, "Cable Tensioner kept").

## 3. Cam cable wrap arc after the 12-13 edit

From CAD outlines `cam_outline_px2_2026-12-12.json` / `…12-14.json` (mesh sections, cam frame), compared along the twin's
cable track (R 10.621) over the wrapped arc. Script `docs/str_repose/cable_wrap.py`, results in `cable_wrap.json`.

| | 12-12 (before) | 12-14 (after) |
|---|---|---|
| wrapped arc, brace / full draw (from the track start at 120°) | 18.03 / 33.42 mm | same (the twin's track is unchanged) |
| groove floor under s 3.86–34.4 mm (groove cut z_B 21.28) | R 9.474–9.501 | R 9.474–9.501 (max change 0.015 mm) |
| s 0–3.83 mm (120°–141°) | plain rim R 10.98 (no groove at z 21.28) | groove floor R 9.48 |
| twin cable length change | – | 0.000 mm |
| bound if a cord had ridden the old rim | – | 0.13 mm of cable ≈ 0.003 strain points |

The "rim 0.013 → 0.405 mm" in TWIN-MESH compares the layer's largest section. That section is cut at z_B 23.18 on 12-12
and at z_B 23.38 on 12-14, above the groove's mid-plane. At 23.38 the post-root fillets reach R 12.5 over 100–130°.
That is a different height, not the cord's bed, so the cable's wrap arc is untouched.

## 4. Poses for LIMB-PATH: `data/limb_path/str_repose_poses.json`

For each of `Preload` and `Load`:

- **Cam:**
  - `cam_axle_B`, `cam_phi_deg`, `limb_tip_deg`;
  - `cam_angle_mate_deg`: the value for `AnglePreloadCam` / `Angle1`, its change from CAD-A2, and the rule used;
  - `change_vs_CAD_A2`.
- **`limb_centreline`:** frame B, from the butt (s −58) to the limb end (s 232), 148 points, 290.00 mm long.
  - The root segment's beam nodes (0.4 mm apart in the contact zones);
  - the free elastica samples (about 6.3 mm apart);
  - the 20 mm held in the LimbClamp, straight along the tip direction.
  - The root and free parts join within 0.004 mm (Preload) and 0.025 mm (Load).
- **`root_contacts`:**
  - crown force and contact s;
  - TPU pad force and press;
  - rear holder force and contact s;
  - estimated gap to the M3x8 tip.
- **`string_primary` and `cable`:**
  - the wrapped-on-cam polyline, thinned to 0.2 mm;
  - the free span;
  - the tangent point;
  - the lengths (they check against draw_force's Lp 230.0698 / Ls 166.8469 mm exactly).

Limb centre planes: z_B 45.0 / 1.8 (CAD-A2). The right side is the mirror in y.

## Files

- `docs/str_repose/solve.py`: every case (pose, take-up, shot, sensitivity), one JSON per case in
  `scratch/str_repose/`.
- `docs/str_repose/summarise.py`: writes `docs/str_repose/summary.json` (all tables) and the LIMB-PATH pose file.
- `docs/str_repose/cable_wrap.py` → `cable_wrap.json`; `docs/str_repose/junction_probe.py` → `junction_probe.json`.
- Re-run:

  ```
  python docs/str_repose/solve.py <case>   # cases: --list; at most 4 at once; crown cases ~3 min, shots ~1.5-3 min
  python docs/str_repose/summarise.py
  ```

## Tests

`C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe -m pytest tests/test_line_endings.py`: see the result block.
No package code was changed (scripts and data only).
