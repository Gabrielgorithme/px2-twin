# Gemini 4 Carbon, second pass on the all-7075 sear (2026-12-17)

Source: `agy -p ... --model gemini-4-carbon-high`, run on an isolated packet (SEAR-7075C, SEAR-7075, SEAR-7075B,
SEAR-CHK, SEAR-BUSH, TRIG-HOLD, TRIG-CHK1, TRIG-STOPS/2, STOPS-CAD, TOY-STOP handoffs, the 12-17 design lock, the
first-pass ideas, SEAR-7075C's json and outline picture). Brief: an all-7075-T6 sear machined by Gabriel (multi-setup
allowed) plus bought stock steel parts, every SEAR-7075C row with real margin at his machining tolerance, nut frozen,
no limit changed. Tolerance basis given: TRIG-CHK1's Wide bands (outline ±0.05, holes ±0.04, seats ±0.03, faces
±0.08), D12 beside, ±0.1 mm on garage-cut hardened lengths. Reply below verbatim. **Every number in it is an ESTIMATE
by the model, not derived by the project: SEAR-7075D checks each one it uses.**

## Coordinator's notes (read before using)
No idea touches the nut or a limit, and none needs a hardened part machined beyond garage work. Points to treat with
care:
- **Its claim that today's R3 fails at Wide** (creep ~4.20-4.35°, sweep 0.205 → ~0.06 mm) is an estimate; SEAR-7075D
  computes it.
- **Its claim that SEAR-7075C's hook hand value is optimistic** (a uniform 3.0 mm back as a ~10 mm cantilever would
  exceed 600 MPa) must be checked first: it decides the hook's section (idea 3A).
- **Rejected in 4A: the "fail-safe -46.5° overtravel backstop" on the 0.7 mm TPU collar.** If the main stop were missed
  it would take the full stop energy (0.25-0.40 J) on 0.7 mm of TPU; SEAR-7075C's rubber trade (§ "What sets the
  answer", fact 3) gives kN-level forces for a sleeve that thin, into the centre band. The soft close stop part of 4A
  (about 0.03 J of spring return) is kept as a candidate.
- **Not a tolerance basis: "±0.015 mm within-sear hole spacing" (2A, quantities list item 2)** is the model's
  assumption, tighter than Wide; the stack is run at Wide (holes ±0.04), with any single-setup benefit shown beside
  it, labelled assumed.
- **2C (bench shim + eccentric-bush calibration) is an adjustment, not a tolerance margin.** It may be offered as fit
  on assembly (design lock, Gabriel's shop), but the creep and floor rows must pass the Wide stack without relying on
  it. 2C also changes the release block's face, which sets the hold (safety rule R6): re-check hold and self-hold.
- **1C (Ø4 pivot dowel)** re-bores the six frame plates and leaves ~1.05 mm under the nut-slot floor against the
  1.5 mm wall rule (R11): a fallback only if 1A/1B do not close S12.
- **3C (7075 striker shoe):** check the steel bush's Hertz contact on 7075 at ~0.9-1.0 kN (likely near the 7075
  shakedown value) before counting its drag and strain gains.
- "Turning bore" in 1A has no meaning here (the sear is milled; the hobby rules exclude turning): ignore it.

---

### 1. What Still Limits the All-7075 Sear & Tolerance Basis Used

After `handoff_SEAR-7075C.md`, R3 solves the post-shot impact on the sear because catching the steel DIN 179 bush puts the stop force directly onto 69 % of the sear's inertia, but **five gaps block a 100 % pass**: S12 pivot-bore stress sits on the 460 MPa minimum (`u = 0.99–1.01` upper bound), D12 creep sits at `3.97°` vs `4.0°` (`0.03°` margin), sweep clearance (`0.205 mm`) and liner strain (`0.388` vs `0.40`) sit on their lines, the un-drawn trigger hook has an underestimated cantilever moment and `19–51 N` finger kick, and the close stop is a bare steel dowel on 7075.

**Tolerance basis used:** **`Wide`** (`handoff_TRIG-CHK1.md`: outlines `±0.05 mm`, pivot/pin holes `±0.04 mm` in part and plate, dowel seats `±0.03 mm`, faces `±0.08 mm`, play `0.008 mm`) for all home-machined 7075 parts, plus **`±0.1 mm`** (`DESIGN_LOCK.md`) on garage-cut hardened lengths. At `Wide`, today's R3 fails outright: looser hole/seat stacks widen creep and drop the pull floor (pushing rest-adjusted creep to `~4.20–4.35°`, `ESTIMATE`), while `±0.05 / ±0.04 mm` outline/hole shifts eat the `0.005 mm` sweep margin (`0.205 -> ~0.06 mm`, `ESTIMATE`).

---

### 2. Out-of-the-Box Ideas by Area

#### Area 1 — Pivot Bore at the Line (S12)

- **1A. Monolithic 3D 7075-T6 Sear Hub (`10.8 mm` Continuous Bore + Thickened Lower-Front Web)**
  machine the sear from one 12 mm 7075-T6 block (3 setups, dowel-referenced) instead of three loose plates, keeping a continuous `10.80 mm` pivot hub (`+0.15 mm` raised cheek-boss pads leaving `0.10 mm`/side to the `±5.50 mm` inner plates from `handoff_STOPS-CAD.md`), `0.2 mm` bore-end chamfers, and `+1.0 mm` radial thickness in the open lower-front quadrant `B(-194.3, 8.6)` (`cheek_fe.json` 2D S12 spot).
  - *Moves:* **S12** drops from `456–463 MPa` to **`~230–280 MPa` (`u ≈ 0.50–0.61`, `ESTIMATE`, incl. `Wide`)** and **lock-pin rows disappear (`u = 0`)** because the `10.8 mm` solid bridge triples bore area, cuts pin overhang from `0.25` to `0.10 mm`, and puts `~5×` more metal at `B(-194.3, 8.6)`.
  - *Costs:* 3 CNC setups on one 7075 part instead of 3 flat parts; `+0.25 g` (`ESTIMATE`); zero new external loads.
  - *Rules:* Clean (nut slot kept `7.00 mm` wide above `z = 12.6 mm`; turning bore keeps no-fretting rule).
  - *Check:* 3D CalculiX contact solve of monolithic sear + bending `Ø3` pin at 600 N; `Wide` wall/clearance sweep.

- **1B. Stock Steel-Backed PTFE Bush (`SF-1 / PAP 0310 P10`, `ID 3 × OD 4.5 × 10 mm`) Pressed in Sear Pivot**
  Press one stock wrapped steel-backed bush (`handoff_SEAR-7075.md` §5) into a `Ø4.5 H7` bore in the monolithic sear (growing cheek-plane bosses from `R3.05` to `R3.80` outside the `6.625 mm` nut, plus `2 × DIN 988 3×6×0.2` steel shims closing the frame gap).
  - *Moves:* **S12** drops **`~35–45 %` to `~250–290 MPa` (`u ≈ 0.54–0.63`, `ESTIMATE`)**, **W1/W2** dry wear drops to zero, and PTFE cuts pivot friction (`+0.15 N` pull floor, `ESTIMATE`), because the steel shell spreads the `Ø3` pin's edge bending over `Ø4.5`.
  - *Costs:* 1 stock bush + 2 stock shims (`~0.5 g`), 1 reamed `Ø4.5` bore.
  - *Rules:* Clean — check that the `0.80 mm` 3D floor thickness directly under the unloaded `z = 12.64` nut-slot saddle passes R11 / 3D FE (cheeks keep `1.55 mm` wall).
  - *Check:* 3D FE of press-fit hoop + 600 N pin bending under the nut-slot saddle.

- **1C. Stock `Ø4` Hardened ISO 8734 Pivot Dowel (`4 × 24`) Replacing `Ø3`**
  Step the sear pivot pin and the six frame-plate pivot holes up to a stock `Ø4` hardened dowel, growing the sear's cheek-plane boss to `R3.55+`.
  - *Moves:* **S12** drops **`~40 %` to `~240–275 MPa` (`u ≈ 0.52–0.60`, `ESTIMATE`)** because pin bending stiffness (`∝ d^4`) jumps **`3.16×`** and bore area grows `+33 %`.
  - *Costs:* 1 stock `Ø4` dowel (`+0.9 g` stationary), `Ø4 H7` reamer in plates and sear.
  - *Rules:* Clean on hardware/nut, but leaves `1.05 mm` wall under the `z = 12.64` nut-slot floor (needs R11 check vs `1.5 mm` rule).
  - *Check:* 3D nut-to-saddle clearance sweep to see if `0.45 mm` more saddle height exists, plus 3D FE.

#### Area 2 — The Creep Window (`2–4°` with `≥ 15 N` Floor at `Wide`)

- **2A. 3D Dorsal Spine Arch Across theCheeks (Inside `TRIG-STOPS2`'s Proven Nut-Clear Envelope)**
  In the monolithic 3D sear, bridge the two `1.75 mm` cheeks with solid `10.5 mm`-wide 7075 behind the nut sweep (`x = -196..-200`, `z = 4.5..17.0`, inside `handoff_TRIG-STOPS2.md` / `handoff_STOPS-CAD.md`'s nut-clear polygon, smoothly blended with `r 0.75` end-mill fillets — no hollow or tooth tip).
  - *Moves:* **Creep** drops **`~0.11–0.13°`** (halving nose-to-axle flex AND recovering `+0.22 N` pull floor so the `+0.04°` rest tax vanishes, `ESTIMATE`) and **S9** drops from `374 MPa` (`u = 0.81`) to **`~230–260 MPa` (`u ≈ 0.50–0.57`, `ESTIMATE`)**, because the `3.5 mm` compressive cheek neck at `B(-197.0, 13.3)` becomes a `10.5 mm`-wide solid U-arch.
  - *Costs:* Zero parts; part of Setup 3 pocket milling; `+0.35 g` (`ESTIMATE`, `< 1.5 %` stop energy).
  - *Rules:* Clean (already swept clear of the frozen D2 nut in `handoff_STOPS-CAD.md`).
  - *Check:* 3D CalculiX stiffness/S9 solve + single-setup hole reaming (`Ø3` pivot, `Ø3` nose, `Ø2` axle in one fixture so within-sear hole error stays `±0.015 mm` inside `Wide`).

- **2B. Coupled Axle-Inward + Deeper-Rest Shift (`Δv = -0.18 mm`, `Δrest = -0.20°`), Newly Unlocked by R3**
  `handoff_SEAR-BUSH.md` §4 proved moving the roller axle along the block force line (`v`) plus `rest` cuts creep `-0.11°` per `0.10 mm` at constant pull floor, and only stopped at `v = -0.52` because the old upper sleeve's lobe step hit `0.12 mm` wall (`handoff_SEAR-CHK.md`). R3 deletes that sleeve and lobe step, unlocking another `-0.18 mm` of `v` (`B(-201.84, 0.65) -> B(-201.67, 0.60)`).
  - *Moves:* **Creep** drops **`~0.18–0.22°`** while **pull floor** rises **`+0.10 N`** and **R3 engagement** stays centered at `~0.88 mm` inside `0.80–1.00 mm` (`ESTIMATE` from `handoff_SEAR-BUSH.md` slopes).
  - *Costs:* Zero parts, zero setups, zero mass (`rest = -1.00°` stays inside `handoff_SEAR-BUSH.md`'s `45°` eccentric-bush notch).
  - *Rules:* Clean; verify low-end creep at `600 N, μ = 0.05` stays `≥ 2.20° > 2.0°` at `Wide`.
  - *Check:* 2D latch-twin `Wide` Monte Carlo across `517 / 600 N` and `μ = 0.05 / 0.30`.

- **2C. Flatter `R14` Face + Bench Shim Slot on the Separate 7075 `TriggerReleaseBlock`**
  Flatten `TriggerReleaseBlock`'s loaded arc from convex `R6.0` to `R14–∞` (keeping `R4 ≥ 0.45 mm` and `held < -0.35°`), and allow a stock `0.05 / 0.10 mm` feeler-shim behind its pocket rear wall (with a `1.1 × 1.25 mm` dowel hole) to trim `v` on assembly.
  - *Moves:* Flatter arc cuts dead-roll **creep** by **`~0.15°`** (`ESTIMATE`) and drops 7075 block **Hertz stress** **`~20 %`** (`1146 -> ~915 MPa` vs `1162` shakedown at `1.3 mrad`, `ESTIMATE`); pairing `v`-shim + `EccentricBush` (`rest`) gives 2-DOF bench calibration that cancels any `Wide` hole/face build stack back to `~3.35°` creep and `~17 N` floor (`ESTIMATE`).
  - *Costs:* Zero extra machined setups (`TriggerReleaseBlock` is already a separate home-milled 7075 block per `DESIGN_LOCK.md`); `0.05 mm` shim stock.
  - *Rules:* Clean (`TriggerReleaseBlock` is not frozen).
  - *Check:* Latch-twin sweep of `R14` profile for self-hold (`held ≤ 0` at 331 N) + bench spring-scale pull check.

#### Area 3 — Trigger Hook Packaging & Killing the Finger Drag Pulse

- **3A. Tapered Crane-Hook Belly Profile (`3.0 -> 5.2 mm` Backing) + Cheek-Band Step (`|y| > 3.35 mm`)**
  Add the hook directly to the 2D flat profile of `TriggerLeft` and `TriggerRight` (no extra outer setup), joining as a `7.5 mm`-deep lower belly beam (`z = -6..-14 mm`) completely below the `2.94 mm` latch neck at `B(-200.09, -3.10)`, tapering backing thickness from `3.0 mm` at top (`θ = -2°`) to `5.2 mm` at the `-27°` root (fixing the true `R_c sin 19° ≈ 10 mm` single-ended cantilever arm!), with `0.5 mm` side lips + dovetail pocket retaining the TPU liner.
  - *Moves:* **Trigger hook stress** stays **`~225 MPa` at 600 N (`u ≈ 0.49`) and `~168 MPa` at 408 N (`u ≈ 0.45` vs 25k, `ESTIMATE`)** instead of `> 600 MPa` on a uniform `3.0 mm` cantilever, **trigger neck** sees zero added latch stress, and stepping the hook back `1.2 mm` in `|y| > 3.35 mm` (outside the `6.0 mm` bush) boosts **sweep clearance** from `0.205 mm` to **`~1.2 mm` (`> 0.9 mm` at `Wide`, `ESTIMATE`)**.
  - *Costs:* `+1.1 g` on trigger halves (`ESTIMATE`), cut in existing flat + pocket setups; `988 N` radial pulse on `Ø3` trigger pivot pin (`u ≤ 0.46`).
  - *Rules:* Clean (`R1.1` internal corners, pure lines and arcs).
  - *Check:* 2D/3D CalculiX FE of `TriggerLeft/Right` under 988 N hit at `θ = -8°` (worst root moment) and `-22°`.

- **3B. Drag-Cancelling Offset-Centre Liner Arc (`e_perp = 1.15–1.35 mm`, `α = 2.6°–3.1°` Friction-Cone Tilt)**
  Shift the circular liner arc's sketch center `1.25 mm` off `P_trig(-215.89, 6.00)` so `r(θ)` grows at slope `tan α ≈ 0.048` in the direction the bush rolls. The normal force `F_n` then passes `1.25 mm` behind `P_trig`, generating a `+0.048 F_n R` counter-torque that cancels the `-μ_roll F_n R` (`μ_roll = 0.03–0.06`) forward drag torque.
  - *Moves:* **Finger drag pulse** drops **`~4×` from `19–51 N` down to `≤ 0–10 N` (`±0.25 N·m` for `1 ms`, `ESTIMATE`)**, while first-contact angle shifts `< 0.5°` across `3.2–8.0°` trigger travel (`deepest angle` keeps `> 5°` leg-reach margin).
  - *Costs:* Zero parts, zero setups, zero mass — still a single pure circular arc (no splines).
  - *Rules:* Clean (post-release contact only; zero effect on latch safety).
  - *Check:* Dynamic stop integration across `μ_roll = 0.02–0.07` and bench finger-feel check (`test 0c`).

- **3C. Captive Curved 7075 Striker Shoe (`1.0 mm` Thick, `6.2 × 8 mm`) Floating Over a `3.0 mm` TPU Pad**
  Interpose a thin curved 7075 shoe (captive on a `Ø1.5` pin in a radial slot in the hook) between the `Ø7` steel bush and the TPU liner.
  - *Moves:* **Finger drag pulse** drops **`~5–8×` (`< 4–8 N`, `ESTIMATE`)** because hardened steel rolls on smooth metal (`μ_roll < 0.008`) with zero rubber plowing wave, AND **TPU liner strain** drops from `0.388` to **`~0.26–0.29` (`u ≈ 0.68`, `ESTIMATE`)** by spreading line contact into uniform pad compression (`~50 mm²`).
  - *Costs:* 1 small 7075 shoe + `Ø1.5` retention pin (`+0.4 g`), 1 small setup.
  - *Rules:* Clean.
  - *Check:* Sweep clearance over shoe stroke + 25k-shot cyclic check against shoe tilt/chatter.

#### Area 4 — R3 Improvements (Close Stop, Strain Margin, Clearances, Hardware)

- **4A. Soft Close Stop + Fail-Safe `-46.5°` Overtravel Backstop via `OD 4.4` TPU Collar on Existing `B(-202.50, 14.18)` Hole**
  Keep `handoff_STOPS-CAD.md`'s existing `Ø3` dowel hole `B(-202.50, 14.18)` with a thin `OD 4.4 mm` (`0.7 mm` wall) printed TPU sleeve (`y = -5.5..+2.85`) and add a `+0.5 mm` local bump on the sear lobe at the `+4.5°` close-contact spot (plus `+0.7 mm` at the `-46.5°` open spot).
  - *Moves:* Replaces the **bare close-stop dowel** with a **cushioned TPU close stop** (`ε ≈ 0.20` on `~0.03 J` spring return, `ESTIMATE`, zero lobe step!), reuses all 6 existing plate holes, keeps `≥ 0.35 mm` opening running clearance, and provides a **fail-safe `-46.5°` backstop** (`2.0°` inside `-48.5°` leg run-off) if the trigger is ever held at `19.9°` overtravel on the bench.
  - *Costs:* 1 tiny printed TPU collar (`0.1 g`); zero new plate holes.
  - *Rules:* Clean.
  - *Check:* 2D/3D sear swing sweep `+5°..-48.5°` at `Wide` tolerances (`±0.1 mm` printed OD).

- **4B. Thicken R3 TPU Liner to `4.0 mm` + Grow Cheek Axle Lugs to `R2.55` (`1.55 mm` Ring)**
  Grow liner thickness from `3.2` to `4.0 mm` (using `0.8 mm` of the `2.12 mm` nut-sweep clearance in `routes.json`) and grow the sear's `Ø2`-axle cheek lugs from `R2.0` (`0.999 mm` wall) to `R2.55` (`1.55 mm` wall, still `0.95 mm` inside the `R3.50` bush OD; cleared by 3A's cheek-band hook step).
  - *Moves:* **TPU liner strain** (`∝ t^-0.60`) drops from `0.388 / 0.471` to **`~0.339 / 0.412` (`15 % / 31 %` margin vs `0.40 / 0.60`, `ESTIMATE`)**, **stop force** drops **`-8.5 %` (`988 -> ~904 N`, `ESTIMATE`)**, and **7075 cheek lug** meets `R11 ≥ 1.5 mm` while dropping fatigue to **`u ≈ 0.28` (`ESTIMATE`, passing `Wide` `±0.04` holes easily)**.
  - *Costs:* `+0.2 g`; zero extra parts or setups.
  - *Rules:* Clean across the full `54.3–143.5 MPa` TPU reel band.
  - *Check:* Winkler concave-liner recalculation + deepest-angle check (`~-43.3°`, `5.2°` leg-reach margin).

- **4C. Zero-Garage-Cut Option: Uncut Stock `DIN 179 A 4×7×8` Bush + `8.6 mm`-Wide 7075 `TriggerReleaseBlock`**
  Use the `8.0 mm` drill bush and `9 × Ø1 × 7.8` needles **as bought** (`handoff_SEAR-BUSH.md` L1, zero `±0.1 mm` abrasive cutting!), widening the home-milled 7075 `TriggerReleaseBlock` from `7.0` to `8.6 mm` (recessed `0.8 mm` into each trigger half) and pocketing the monolithic sear's inner cheek faces `0.70 mm` around `R2.8` axle lugs.
  - *Moves:* **TPU liner strain** drops another **`-12 %` (`0.339 -> ~0.298`, `25 %` margin, `ESTIMATE`)**, **needle `s0`** jumps **`+37 %` (`2.6 -> 3.6`)**, **block Hertz stress** drops **`~12 %`**, and hardened-part garage cutting drops to just rough-cutting `Ø2` / `Ø3` pins.
  - *Costs:* `0.8 mm` wider pocket in `TriggerLeft/Right` + `0.7 mm` inner cheek relief on sear.
  - *Rules:* Clean (`TriggerReleaseBlock` and trigger halves are home-milled 7075, not frozen).
  - *Check:* 3D interference check of `8.0 mm` bush and `8.6 mm` block in `TriggerLeft/Right`.

---

### 3. Ranked Combined Design & Follow-Up Verification List

1. **Rank #1 (Recommended 100 %-Pass Package): R3 + `1A` (Monolithic 3D 7075 Sear Hub) + `2A + 2B` (3D Dorsal Spine + `Δv = -0.18 mm / Δrest = -0.20°` + Single-Setup Sear Bores) + `3A + 3B` (Tapered `5.2 mm` Belly Hook, Cheek-Band Step, `1.25 mm` Offset-Centre Drag-Cancelling Arc) + `4A + 4B` (`OD 4.4` TPU Close/Fail-Safe Collar on Existing `B(-202.50, 14.18)` Dowel, `4.0 mm` Liner, `R2.55` Axle Lugs)**
   *(Keep `6.0 mm` cut bush first for minimal disturbance to `TriggerReleaseBlock` width.)*
2. **Rank #2 (Add `1B` `SF-1 3×4.5` Pivot Bush + `2C` `R14` Shimmed Release Block):** Add if 3D FE shows S12 above `320 MPa` or if Gabriel wants zero-wear dry pivot + 2-DOF bench calibration of `Wide` stacks.
3. **Rank #3 (Add `4C` Uncut `8.0 mm` DIN 179 Bush + `3C` Captive 7075 Striker Shoe):** Add if Gabriel wants zero hardened-bush cutting and `< 5 N` drag / `0.26` liner strain.

#### Expected Margins of Rank #1 at **`Wide`** Tolerance (`ESTIMATE` except baseline)

| Open / Governing Row | SEAR-7075C R3 Baseline | Rank #1 at `Wide` (`ESTIMATE`) | Limit | Expected Margin |
|---|---|---|---|---|
| **S12** pivot bore, 600 N static | 456–463 MPa (`u 0.99–1.01`) | **230–285 MPa (`u 0.50–0.62`)** | 460 MPa | **38–50 %** |
| **S9** upper cheek / spine, 600 N | 374 MPa (`u 0.81`) | **235–265 MPa (`u 0.51–0.58`)** | 460 MPa | **42–49 %** |
| **F3** nose-dowel hole edge, 25k | 313 MPa (`u 0.85`) | **305–325 MPa (`u 0.82–0.88`)** | 369.8 MPa | **12–18 %** |
| **Creep R7** (517/600 N, `Wide` MC) | 3.97° at D12 (`fails Wide`) | **2.25° min – 3.72° max** | 2.0–4.0° | **≥ 0.25–0.28° both ends** |
| **Pull floor / cap R8** (`Wide` MC) | 15.0 N at D12 | **15.5–16.0 N min / ≤ 35.5 N max** | 15–45 N | **≥ 0.5 N floor / 9.5 N cap** |
| **Trigger hook** 600 N / 408 N 25k | 251 MPa hand (un-packaged) | **225 MPa (`u 0.49`) / 168 MPa (`u 0.45`)** | 460 / 369.8 | **51 % / 55 %** |
| **Finger drag pulse** (408–600 N) | 19–51 N forward kick | **0 to ≤ 10 N (`±0.25 N·m`, 1 ms)** | comfort / 0 kick | **~80 % reduction** |
| **TPU liner strain** (`54.3` floor reel) | 0.388 (`3 %`) / 0.471 | **0.339 (`u 0.85`) / 0.412 (`u 0.69`)** | 0.40 / 0.60 | **15 % / 31 %** |
| **Sweep clearance** (`Wide` stack) | 0.205 mm (`fails Wide`) | **≥ 0.85–1.05 mm at `Wide`** | ≥ 0.20 mm | **> 4× rule** |
| **Close stop & leg reach** (600 N) | bare `Ø3` / 6.0° margin | **soft `OD 4.4` TPU / 5.2° (+ `-46.5°` guard)** | soft / ≥ 1.0° | **zero bare hit / 5.2×** |
| **Cheek lug 50k / Ø2 axle 25k** | `u 0.44` (`0.999` wall) / `u 0.88` | **`u 0.29` (`1.55` wall) / `u 0.82`** | 334 / 700 MPa | **71 % / 18 %** |

#### Exact Quantities Follow-Up FE / Paper Study Must Compute
1. **3D CalculiX FE of Monolithic 7075 Sear (600 N & 517 N):** Converged 3D contact solve with elastic `Ø3` pivot pin supported at `|y| ≥ 5.50 mm`, `Ø3` nose dowel, and `Ø2` axle; report converged **S12**, **S9**, **F3** (`Kt 3 × 1.5`), and nose-to-axle elastic compliance vector `(Δx, Δz)`.
2. **Full `Wide`-Band Latch-Twin Monte Carlo:** Run `Wide` tolerances (`±0.05` outlines, `±0.04` plate/part pivots, `±0.015` single-setup sear hole spacing, `±0.08` faces) with 3D FE compliance at `Δv = -0.18 mm, rest = -1.00°`; verify 100 % pass on `R7 (2–4°)`, `R8 (15–45 N)`, `R3 (0.8–1.0 mm)`, `R1 ≥ 1.0 mm`, and `held < 0` at 331 N.
3. **Trigger-Hook CalculiX FE & 3D `Wide` Sweep:** Mesh `TriggerLeft/Right` with the tapered `3.0 -> 5.2 mm` belly hook and cheek-band step; check peak root and `B(-200.09, -3.10)` neck stresses under `904 N` stop loads at `θ = -8°` and `-22°`, plus `Ø3` trigger-pivot bending. Sweep 3D clearances across sear `+5°..-48.5°` × trigger `-1.1°..+19.9°` (`≥ 0.20 mm` at `Wide` extremes).
4. **Offset-Arc Stop Dynamics & Close-Stop Collar Check:** Re-integrate the `4.0 mm` Winkler liner on the `1.25 mm` offset-centre arc across `E_c = 54.3–143.5 MPa` and `μ_roll = 0.02–0.07` (verifying `ε ≤ 0.40 / 0.60`, deepest angle `≤ -47.5°`, net forward trigger torque `≤ 0.25 N·m`, and `OD 4.4` TPU collar clearance/strain on `B(-202.50, 14.18)`).
