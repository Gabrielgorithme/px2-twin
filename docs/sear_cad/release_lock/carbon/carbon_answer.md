# Independent Review: PX2 Sear Release Friction-Lock (SEAR-CAD)

## 1. Is the twin's lock model right, and what is missing?
- **Feature touching at the dip (100% sure [opinion]):** The stock hardened ISO 8734 `Ø3×10` nose dowel on the D2 nut's
  flat catch face just inboard of its `R0.125` outer corner—not the 7075 sear. In
  `diag_release_f154_l2cad_v-0.52_c2.8_s-14.0.json`, only ring `searB~nut[1]` (the `Ø3` dowel in `trigger_v3.py` and
  `bush_twin.py`) touches `nut[0]` (`d = 0.0 mm`); 7075 rings `[0,2]` stay `> 0.05 mm` clear [computed]. From
  `diag_jam_f154_l2cad_v-0.52_c2.8_s-14.0.json` (`nut+0.3`), `ct = N(7.6935, -2.5983)`, `PS = N(9.4161, -7.3827)`,
  `N_piv = N(0.0532, -1.0528)`, `n = (-0.05833, +0.99830)`: arm `r = hypot(-1.7226, 4.7843) = 5.0850 mm`, dowel centre
  `|ct + 1.5n - PS| = hypot(-1.8101, 6.2818) = 6.537 mm` (`≈ 6.50 mm` nominal), and `|ct - N_piv| = 7.795 < 7.875 mm` [computed].
- **Core lock test in `sim.py`:** `free()` (`sim.py` line 982) unlocks iff `push_deg = asin(|lever|/r) > atan(mu)`. For a
  1-contact quasi-static sear with a **frictionless** pivot, zero spring, and fixed dowel, slip (`+23.53 mm/rad`) drags the
  sear closed, giving `5.0850*sin(16.457°) - 0.30*5.0850*cos(16.457°) = 1.4406 - 1.4630 = -0.0224 N·mm/N <= 0`: exact for
  that simplified body [computed], **incomplete** for the real sear [opinion].
- **Sear pivot friction (makes release WORSE):** The sear turns on a `Ø3` (`r_p = 1.50 mm`) dowel in a `7075-T6` bore.
  Resultant `R_ns = N_ns*sqrt(1 + mu^2)` passes `d_line = r*sin(push_deg - atan(mu))` from `PS` and locks inside the pivot
  friction circle `r_f = r_p*mu_p / sqrt(1 + mu_p^2)`, adding `Δθ_p = asin(r_f / r)` directly to `atan(mu)` [computed]:
  - Greased (`mu_p = 0.12–0.15` [estimated]): `r_f = 0.179–0.223 mm` → `asin(r_f/5.085) = +2.01° to +2.51°` worse [computed].
  - Dry (`mu_p = 0.30–0.45` [estimated]): `r_f = 0.431–0.615 mm` → `+4.86° to +6.95°` worse (`+10.6°` galled at `0.80`) [computed].
- **Nose dowel (rolling vs sliding):** Pressed in the 7075 cheeks (`trigger_v3.py`), giving pure sliding over
  `23.53*(6.4°*pi/180) = 2.63 mm` [computed]. Floated loose in bare `Ø3` 7075 holes, `r_bore = r_od` and dry
  `mu_bore >= mu_nut`, so it would still slide on the nut [computed].
- **Nut pivot:** `Ø3.02` D2 on `Ø3` dowel (`r_np = 1.50 mm`). String torque `517*9.08 = 4,694 N·mm` over nut arm
  `|7.640*(-0.9808) - (-1.546)*(0.3578)| = 6.94 mm` gives `N_ns ≈ 676 N` [computed]. Nut-pivot friction (`~190–450 N·mm`
  [estimated]) lowers `N_ns` by `~4–10%` without shifting the sear's geometric self-lock angle [computed].
- **Trigger contact:** At `trig = 19.50°`, the `4×7` needle-roller tail bush (`mu_st = 0.005`) meets the trigger at `push_deg = 64.6° >> 0.29°`
  and does not block release (`trigger_held` probes in `diag_jam_f154_l2cad_v-0.52_c2.8_s-14.0.json`) [computed]. Trigger
  return-spring torque is not in the files; letting go of a hung trigger adds closing push [opinion].
- **Sear spring:** Closes sear (`22.5–30.7 N·mm` at `2.8°` in `SEAR-CAD_handoff.md`; exact torque at `-13.5°` is not in the
  files, `~45 N·mm` [estimated] from `stop_ext.json`). Omitted in `free()`; adds `asin(45/(676*5.085)) = +0.75°` worse [computed].
- **String dynamics (helps):** Pre-dip string travel `4.007 - 2.980 = 1.027 mm` puts in `517*1.027 = 531 mJ` [computed] vs
  `~0.25*676*2.63 = 444 mJ` slip loss at `mu_k = 0.25` [estimated] (nut + coupled string/limb inertia is not in the files).
  Parts enter the `~3°` dip moving, so **kinetic** `mu_k < mu_s` applies and momentum can coast through brief negative
  torque; if velocity hits zero inside the static cone, `mu` jumps to `mu_s` and hangs dead [opinion].

## 2. Friction values (`mu_s` / `mu_k`) and dry-lock exposure
All `mu` ranges are **[estimated]** from tribology handbooks (ASM Vol. 18, Rabinowicz, Czichos) at our contact pressures
(`p_0 = sqrt((676/6.625)*115000/(pi*1.5)) = 1,575 MPa` release, `1,955 MPa` at `600 N`; pivot `1274/(3*10.5) = 40.4 MPa`
[computed]; exact face Ra and dowel HRC are not in the files):
1. **D2 58–61 HRC on hardened steel dowel (~58–62 HRC):** Workshop dry (native oxide/organic film): `mu_s = 0.28–0.45`,
   `mu_k = 0.22–0.36` (`±0.07`). Clean degreased dry: `mu_s = 0.45–0.70`, `mu_k = 0.35–0.55` (`±0.10`). Dry worn/scuffed
   (`1.6–2.0 GPa` oxide breakthrough): `mu_s = 0.55–0.85`, `mu_k = 0.42–0.65` (`±0.12`). Greased (Li/MoS2/PTFE):
   `mu_s = 0.08–0.14`, `mu_k = 0.06–0.11` (`±0.03`; `0.15–0.22` starved/gritty).
2. **D2 58–61 HRC on bare 7075-T6:** Fresh dry: `mu_s = 0.42–0.65`, `mu_k = 0.32–0.50` (`±0.10`). Worn/galled (rapid Al
   transfer onto D2 → rough Al-on-Al shear): `mu_s = 0.80–1.25`, `mu_k = 0.65–1.00` (`±0.15`). Greased: `mu_s = 0.08–0.15`,
   `mu_k = 0.06–0.12` (`±0.03` intact; `>0.30` once galled).
3. **Hardened steel dowel in bare 7075-T6 H7 bore:** Fresh dry: `mu_s = 0.38–0.58`, `mu_k = 0.30–0.46` (`±0.08`). After
   oscillating fretting/galling (`~35°` traps debris): `mu_s = 0.70–1.10`, `mu_k = 0.55–0.85` (`±0.15`). Greased:
   `mu_s = 0.08–0.15`, `mu_k = 0.06–0.12` (`±0.03`; `0.16–0.25` starved).
- **Is `mu = 0.30` a fair "dry upper bound"?** **No [opinion]:** it reflects mildly contaminated workshop `mu_k` with zero
  pivot friction, well below clean/scuffed dry steel (`0.35–0.65` kinetic, `0.45–0.85` static) and omits `+2°..+7°` pivot/spring loss.
- **Which builds lock dry?** Twin dips span `16.3°–20.9°` (`tan 16.28° = 0.292` to `tan 20.93° = 0.382` frictionless pivot
  [computed]). Even with a *greased* pivot + spring (`+2.2° + 0.75° = +2.95°`), `mu_k = 0.30` needs `dip > 19.65°` [computed]
  (locking the worst `~10–25%` of builds [estimated]), and clean-dry `mu_k >= 0.33` (`18.26° + 2.95° = 21.21° > 20.9°`
  [computed]) puts **300/300 builds** in quasi-static lock (relying solely on momentum). With *both* contacts dry/worn
  (`mu_ns >= 0.38, mu_p >= 0.40` → lock `>= 27.8°` [computed]), **300/300 lock statically** and worn builds stall dynamically [opinion].

## 3. Ranked ideas for robust DRY release (nut frozen, sear all 7075)
Roll-over is where `Q = E_nut + r_d*n` hits `|Q - N| = R_Q` (`7.60 mm` for `Ø3`, `7.53 mm` for `Ø4` [computed]) intersected
with `|Q - PS| = |P_n0 - PS|`. Re-checks: `H`=hook, `ST`=stop, `CP`=close-stop pad, `S12`=pivot FE, `F3`=hole edge, `LB`=300-draw batch.
1. **Rank 1 (Best overall — own synthesis): Move sear pivot `PS` backward/up + press two stock `ISO 3547` (`3×4.5×5`
   SF-1/DU) dry PTFE-lined steel bushes into the 2-half sear pivot** (unmachined frame plates are not frozen in `DESIGN_LOCK.md`).
   - *Gain / latch / re-checks:* Worst dip gains **`+17.5°` (`16.3° → 33.8°`, nominal `~38.4°`)** [computed]; SF-1 keeps dry
     `mu_p <= 0.08` (`Δθ_p = 1.2°`, `p = 1350/30 = 45 << 140 MPa` [computed/estimated]), surviving dry `mu_ns <= tan(32.0°) = 0.62`
     (`0.54` even without SF-1 at `mu_p = 0.35`) [computed]. `C_ns` & `R1` unchanged; `+33%` nose arm raises `N_st`, so
     `st_hold_deg` shifts `-3.5° → -2.6°` keeping hold, creep `<= 3.8°`, floor `>= 16 N`, `R3 = 0.85–0.95 mm` [estimated].
     Triggers `H, ST, CP, S12, F3, LB` + plate hole edit (`2–3 sessions` [estimated]); low risk [opinion].
2. **Rank 2 (Best sear-only fix — own idea): Stock `Ø4×10` nose dowel shifted `0.50 mm` outboard + SF-1 pivot bushes.**
   - *Gain / latch / re-checks:* `P_n0 = B(-192.39, 15.57)` (`4.41 > 3.30 mm` notch floor; `0.59 mm` front wall; `-25%` F3
     bearing [computed]). Roll-over `3.0°` earlier (`nut ≈ 2.9°`) gains **`+6.5°` (`16.3° → 22.9°` worst, `~27.4°` nom.)** →
     dry `mu_ns <= 0.39` worst / `0.48` nom. with SF-1 pivot [computed]. `R1 ≈ 1.15 >= 1.0 mm`, rest bush holds creep/floor/R3
     [estimated]. Triggers `S12, F3, LB` (`1.5 sessions` [estimated]); low-medium risk (`mu > 0.45` scuffs extreme builds) [opinion].
3. **Rank 3: Free-rolling hardened sleeve (`OD 4.5 × ID 2.5 × 6.8` bush, cut `±0.1 mm`) on `Ø2.5×10` pin + SF-1 pivot.**
   - *Needle trap & gain:* Needles **cannot fit**: `1,041 N` over `~7.8 mm` (`M ≈ 750–1,170 N·mm`) needs `d_pin >= 2.4–2.5 mm`
     (`Ø1.5` `>3,500 MPa`; `Ø2.0` `955–1,490 MPa` [computed]), and `Ø1` needles + race (`OD >= 6.1 mm`) hit the nut's `r = 3.30 mm`
     notch floor (`5.94 - 3.05 = 2.89 < 3.30 mm` [computed]). Plain `OD 4.5/ID 2.5` clears (`0.38 mm`), gains **`+1.9°` (`18.2°`)**
     and scales friction by `2.5/4.5 = 0.56` (`mu_nut <= 0.55` rolling) [computed/estimated]. Latch unchanged; triggers `F3, LB`
     (`1.5 sessions` [estimated]); medium-high risk of dry grit seizing the unsealed `Ø2.5` steel pin [opinion].
4. **Rank 4: Move existing `Ø3×10` dowel `0.50 mm` outboard alone:** Gains **`+3.3°` (`19.6°` worst)** (`mu <= 0.36` ideal,
   `<= 0.26` dry pivot) [computed]; `R1 ≈ 1.15 mm`, creep/floor/R3 via rest bush; triggers `F3, LB` (`1 session`); too weak dry [opinion].
5. **Rank 5: Over-centre / assist spring:** `100 N·mm` buys only `atan(100/(676*5.085)) = +1.67°` [computed]; `+15°` needs
   `~920 N·mm`, killing cocking self-latch (hold/capture fails) and overloading the `Ø2` stop axle (`700 MPa`) [computed/opinion].
   Triggers `ST, CP, LB` (`1–2 sessions`); high risk.
6. **Rank 6: Pressed hardened stock insert:** As-bought stock key/pin (`±0.1 mm` cut) is legal hardware; custom-ground cam is
   a disguised steel sear [opinion]. Tilting a flat/ramp loads `E_nut` (`R0.125`) at `p_0 = sqrt(91.5*115000/(pi*0.125)) = 5,177 MPa`
   release / `6,785 MPa` latch (`> 3,000 MPa` R9a), failing `R1`/hold and chipping the frozen nut [computed/opinion] (`LB, F3`, `2 sessions`).
7. **Rank 7 (Reject): Bare 7075 sear contact profile:** Since `d(-sear)/d(nut) = 5.23`, inboard lobes lift off; ramping on
   `E_nut` hits `p_0 = 3,445 MPa` (`~7×` 7075 yield) [computed], destroying latch hold/creep via galling (`LB`, `2 sessions`) [opinion].

- **Sketchable geometry for Rank 1** (Frame B `(x_B, z_B)` mm; sim frame `x_N = -185.99 - x_B, y_N = z_B - 17.0` in `sim.py`):
  - Frozen nut `N = B(-185.987, 16.000)` (`N(0.003, -1.000)`); trigger `PT = B(-215.890, 6.000)` (`N(29.900, -11.000)`).
  - **Sear pivot:** `PS_new = B(-198.000, 11.500)` (`N(12.010, -5.500)`), shifted `(-2.567, +1.910) mm`. Safety-pin `B(-201.14, 8.25)`
    distance `hypot(3.14, 3.25) = 4.52 mm` → wall `1.52 >= 1.50 mm` (R11 pass) [computed]; `Ø4.5 H7 × 5.0` bores in `Ø7` boss sear halves hold `3×4.5×5` SF-1 bushes on `Ø3 m6` pin.
  - **Nose dowel (unchanged at latch):** `Ø3×10` at `P_n0 = B(-191.86, 15.10)` (`N(5.87, -1.90)`) on `C_ns = B(-191.78, 13.60)`
    (`R_S = hypot(6.14, 3.60) = 7.12 mm`). Roll-over: `Q = B(-193.52, 17.04)` (`|Q-N|=7.60, |Q-PS_new|=7.12`), `ct = B(-193.83, 15.57)`,
    `rs = (+4.17, +4.07)` (`45.7°`) minus `11.9°` normal = `33.8°` push [computed].
  - **Tail bush (`4×7` on `Ø2` + needles):** Keep `C_st ≈ B(-198.82, 0.21)`, `st_hold_deg ≈ -2.6°` → `AXLE_new ≈ B(-202.21, 1.01)` (`N(16.22, -15.99)`), `|AXLE_new - PS_new| = 11.30 mm` [computed/estimated].

## 4. Card options (a / b / c) and hang-fire safety
- **Option (a) — Grease (`mu <= 0.15`) + bench gate (`card_SEAR-CAD.md`):** **Violates `DESIGN_LOCK.md` [computed/opinion]**
  (*"Oil: allowed on the sear-trigger contact. Rejected on the nut-sear contact."*). Clean twin passes `mu = 0.05` at `v = -0.52`
  (`latch_rows.json`: floor `>= 16.21 N`, creep `<= 3.80°`, `0/300` no-latch [computed]), but grease lowers routine pull/jar-off
  (`~100 g` safety-off in `hand_a7.json`), extrudes under `1.96 GPa` hold, wipes off, and traps grit that abrades the catch and
  spikes `mu > 0.30`; 5 dry pulls on 1 new build cannot bound 5,000-shot dry wear across builds [opinion].
- **Option (b) — Axle moved `0.08 mm` (`v = -0.60`):** **Reject—numerical step-straddling mirage (`0.0°` real gain) [computed].**
  In `bush_twin.py`, `v` moves *only* the tail axle, close stop, and spring; `N`, `PS`, `P_n`, and the nut are identical at
  `-0.52`, `-0.60`, `-0.65` (true dip `16.28°` on all three) [computed]. In `diag_jam_f154_l2cad_v-0.60_c3.25_s-16.9.json`,
  `relax()` stepped `-12.172°` (`18.33°`) → `-14.580°` (`20.92°`), skipping `-13.53°`—explaining why `-0.65` jammed again [computed].
- **Option (c) — New contact geometry:** **Recommended [opinion]**, via Rank 1 (`PS_new` + SF-1) or Rank 2 (sear-only `Ø4` + SF-1).
- **Hung-bow safety:** **Extreme hang-fire hazard [opinion]:** at `sear = -13.5°, trig = 19.5°`, the trigger has broken, the
  safety is out, and `517–600 N` sits `< 0.5°` inside static friction—any jar setting the bow down (`mu_s → mu_k`), trigger/bolt
  touch, or creep can fire it [opinion]. **Safe de-cocking:** keep aimed into a backstop, hands clear of trigger and string;
  hook the cocking winch/sled onto the string from behind, draw back `~2–3 mm` to unload the nut, then reset trigger + safety or winch down to brace [opinion].

## Bottom line
The twin's `atan(mu)` lock check omits sear-pivot friction (`+2.0°` greased, `+4.9°..+7.0°` dry on the `Ø3` pin at `r = 5.09 mm`) and tests `mu = 0.30`, whereas true clean/worn dry D2-on-steel reaches `0.35–0.85`—putting up to 300/300 builds inside dry static lock [computed/estimated].
Option (a) contradicts `DESIGN_LOCK.md`'s ban on nut-sear lube and invites wipe-off/grit hang-fires, while option (b) (`v = -0.60`) gives `0.0°` real geometric gain and only passed `sim.py` by stepping across the `-13.5°` trough [computed/opinion].
A friction-hung bow after trigger break is an unguarded hang-fire that any jar can discharge and must only be unloaded downrange by taking string tension back onto a cocking winch [opinion].
For true bone-dry reliability with the frozen D2 nut and an all-7075 sear, move unmachined sear pivot `PS` to `B(-198.00, 11.50)` and press stock `3×4.5×5` SF-1 dry PTFE bushes into the sear halves (`+17.5°` dip to `33.8°`, `mu_ns <= 0.62` dry) [computed/opinion].
If frame-plate holes must stay fixed, press `3×4.5×5` SF-1 bushes into the sear pivot and shift a stock `Ø4×10` nose dowel `0.50 mm` outboard to `B(-192.39, 15.57)` (`+6.5°` dip to `22.9°`, `mu_ns <= 0.39` worst / `0.48` nominal dry) [computed/opinion].
