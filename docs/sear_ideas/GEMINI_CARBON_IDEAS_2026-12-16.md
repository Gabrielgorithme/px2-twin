### 1. Root Cause

The sear does **not** need 4140 Q&T steel to hold the 600 N string load: since [handoff_SEAR-BUSH.md](packet: handoff_SEAR-BUSH.md) moved both the hardened Ø3 nose dowel and Ø2 roller axle into the side cheeks, the latch load closes entirely inside the cheeks at only 183–187 MPa (`u = 0.28`, [handoff_SEAR-CHK.md](packet: handoff_SEAR-CHK.md)) while the 7 mm centre plate carries zero latch load. What forces 4140 steel is the **post-shot open-stop impact**: the frozen D2 nut kicks the sear open with ~0.27–0.47 J ([handoff_TRIG-STOPS2.md](packet: handoff_TRIG-STOPS2.md), ×1.112 in [handoff_SEAR-CHK.md](packet: handoff_SEAR-CHK.md)), which is arrested in <0.8 mm on a short ~6 mm arm (`723–1,488 N`) by a skinny cantilevered tooth (`14.2 mm²`, R1.1 undercut fillet) on the low-inertia centre plate (`18.5 %` of `I_sear` taking `78.7 %` of stop force → **861 MPa** at 600 N). Simultaneously, parking that stationary OD 6.5 TPU sleeve right beside the latched lobe forced a 1.43 mm step cut across the plates that sliced the Ø1.5 lock-pin wall down to **0.12 mm** right as that pin has to transfer `1.24–1.83 kN` of impact shear back into the cheeks.

---

### 2. Out-of-the-Box Concepts

1. **Inverted Stop — Captive TPU Block on the Sear Hitting a Bare Ø3 Frame Dowel** *(changes load path/geometry for machinable steel)*
   - **Idea:** Remove the sleeve from the frame pin and replace the sear's steel tooth with a printed TPU cushion block (+ thin curved 7075 striker cap) pocketed directly into the sear's unloaded 7 mm centre core, swinging onto a **bare Ø3 hardened dowel** at `B(-202.0, 14.5)`.
   - **Removes:** **All four** — a bare Ø3 dowel already clears the *uncut* sear lobe by 0.43–0.55 mm ([handoff_TRIG-STOPS.md](packet: handoff_TRIG-STOPS.md), [handoff_SEAR-BUSH.md](packet: handoff_SEAR-BUSH.md)), deleting the lobe step, restoring the 1.55 mm lock-pin wall, deleting the 861 MPa tooth and eccentric-sleeve mark, lowering `I_sear`, and letting the cheeks run in Gabriel's ≤525 MPa steel ([gabriel_sear_notes.md](packet: gabriel_sear_notes.md)).
   - **Costs / risks:** Needs positive pocket/pin retention so the TPU block cannot walk out over 25k cycles, plus a small lobe bump or thin collar if an unloaded +4.8° close stop is still needed.
   - **Feasibility:** High (`estimate`). **Frozen check:** Touches nothing frozen.

2. **Trigger-Pocket Roller Stop on the Stock Hardened Ø7 Bush** *(moves stop impact off the sear plates entirely)*
   - **Idea:** Delete the upper sear-stop pin/sleeve and line the bottom of the trigger halves' R10.77 roller pocket ([handoff_SEAR-BUSH.md](packet: handoff_SEAR-BUSH.md)) with a TPU bumper arc concentric with the trigger pivot, catching the sear's case-hardened Ø7 needle roller at `-34°` on its **11.0 mm arm** (`~1.9×` today's arm).
   - **Removes:** **All four** — zero stop contact on the machined sear body (no tooth, no upper sleeve, no lobe step, no lock-pin impact transfer), while the 11 mm arm halves stop force (`~380–750 N`, `estimate`) along the same cheek-axle path that already carries 428 N at 187 MPa.
   - **Costs / risks:** Arc must be strictly concentric with the trigger pivot (otherwise stop angle shifts with pull and stings the finger), and deepening the pocket by ~1.5–2 mm (`estimate`) must stay clear of the 2.94 mm trigger-neck minimum section at `B(-200.09, -3.10)`.
   - **Feasibility:** Medium (`estimate`). **Frozen check:** Touches nothing frozen.

3. **Thin Gap Sleeve (`OD 4.2`) on a TPU-Bushed "Floating" Frame Pin** *(the thin-sleeve route and what it needs)*
   - **Idea:** Because a thin (0.6–1.0 mm) sleeve on a *rigid* Ø3 pin halves stroke and either bottoms out or needs stiff polymer (`E_c ≈ 120–180 MPa`, `estimate`) that spikes force to ~1.4–1.9 kN (`estimate`), move the ~2 mm TPU thickness **into the six 7075 frame plates** as OD 7.0–7.5 printed TPU grommets supporting the Ø3 dowel across ~12 mm of plate width, leaving only a 0.6 mm thin TPU skin (`OD 4.2`) in the sear gap.
   - **Removes:** **Sleeve crush**, **lobe step** (shrinks >1.1 mm radially, restoring >1.3–1.5 mm lock-pin wall, `estimate`), and **lock-pin failure**; paired with an un-stepped buttress head, brings tooth stress toward machinable steel (`estimate`).
   - **Costs / risks:** Plate edge distance at `B(-202.5, 14.2)` is only 3.42 mm ([handoff_TRIG-STOPS2.md](packet: handoff_TRIG-STOPS2.md)), so Ø7+ grommet bores require a local plate boss checked against the Tensioner's outer arms (`|y| ≥ 3.95 mm`).
   - **Feasibility:** Medium (`estimate`). **Frozen check:** Touches nothing frozen (plates stay 7075-T6).

4. **One-Way V-Trough Friction Clip** *(changes what absorbs the energy — no elastomer)*
   - **Idea:** Replace TPU bounce with a spring-steel or bronze/PETG split V-clip on the Ø3 stop pin that stays untouched from `+4.8°` to `-32°`, then pinches a hardened Ø3 cross-pin on the sear over ~2.0–2.5 mm of sliding wipe (`-32°` to `-44°`).
   - **Removes:** **TPU sleeve** (no reel modulus testing, creep, or cold stiffening), **sear material** (flat-topped Coulomb friction over ~2 mm cuts peak force ~3–4× to `~250–380 N`, `estimate`), and shrinks/eliminates the **lobe step** and **lock-pin** overload.
   - **Costs / risks:** Wear/friction drift over 5,000 shots; wedge half-angle `α` must satisfy `tan α > μ_max` so the ~150 N·mm sear spring always pushes the sear back out to `-31.1°` without sticking open.
   - **Feasibility:** Medium-Low (`estimate`). **Frozen check:** Touches nothing frozen.

5. **Tensioner-Front Flat TPU Pad + Overhead Compression Buttress** *(changes stop support & tooth load path)*
   - **Idea:** Clip a flat 3–4 mm-thick TPU pad against the Tensioner centre plate's vertical front face (`x = -201.96, z = 17.9..23.0`, [handoff_TRIG-STOPS.md](packet: handoff_TRIG-STOPS.md)) and replace the cantilevered hook with a solid triangular sear-head buttress aiming straight at the sear pivot (`z ≈ 18.5–20` at `-34°`).
   - **Removes:** **Lobe step** and **lock pin** ([handoff_TRIG-STOPS.md](packet: handoff_TRIG-STOPS.md) §4 showed stops at `z = 18.75..20` clear the latched lobe with zero cut), **dowel bending**, and **4140 requirement** (pure radial compression buttress vs cantilever bending, `estimate`).
   - **Costs / risks:** Puts a ~500–800 N (`estimate`) post-shot pulse into the 7075 Tensioner web and its two M4 riser screws (requires Tensioner FE check).
   - **Feasibility:** Medium-High (`estimate`). **Frozen check:** Touches nothing frozen (Tensioner mount screws stay as-is per [DESIGN_LOCK.md](packet: DESIGN_LOCK.md)).

6. **Hybrid Sear — 7075-T6 Full-Arch Core + Two 1.75 mm Machinable-Steel Cheeks** *(enables 7075 + Gabriel's 6 mm home steel)*
   - **Idea:** Replace the unloaded 7 mm 4140 centre plate with a **7075-T6** spacer/buttress core (eliminating the nose-side dip so it acts like the `-y` cheek's 445 MPa buttress rather than an 861 MPa cantilever) between two 1.75 mm steel cheeks faced from Gabriel's 6 mm steel plate, joined by moved lock pin(s).
   - **Removes:** **4140 material** (keeps steel `E = 206 GPa` in the cheeks so the 15 N pull floor, creep, and pressed-pin fretting pass, while cutting core mass 64 % and lowering stop energy ~10–15 %, `estimate`) and **lock-pin failure**. *(An all-7075 sear is only viable if pins are Loctite-641 slip-bonded against fretting, beam depth grows ~45 % to restore steel bending stiffness for the pull floor, and Concept 1/2/5 cuts stop stress below ~250 MPa, `estimate`.)*
   - **Costs / risks:** Needs ~70–75 MPa TPU cap so the 7075 buttress stays under its 370 MPa 25k limit (`~280–340 MPa`, `estimate`), plus tolerance control so the stiffer steel cheek doesn't hog the sleeve edge.
   - **Feasibility:** High (`estimate`). **Frozen check:** Touches nothing frozen.

7. **Shared Stop / Cam Braking Against the D2 Nut or Nut Sleeve — DROPPED**
   - **Idea:** Arrest the sear against the nut's `design F` TPU sleeve (`B(-192.0, 22.4)`) or a reshaped nut rim.
   - **Frozen check:** Touches the **frozen D2 nut / frozen nut stop** (`design F` is sized for 0.23–0.29 J, not +0.47 J). **Dropped.**

---

### 3. Refinements of Today's Layout

1. **R1 — Full-Buttress Tooth + Lock-Pin Move (`Option A`) + `54.3–70 MPa` TPU Cap (`T2`):** Move the Ø1.5 lock pin 4.7 mm to `B(-197.94, 6.61)` (`1.64 mm` walls, [handoff_SEAR-CHK.md](packet: handoff_SEAR-CHK.md)), cap sear-sleeve test `0b` at **70–75 MPa** (standard TPU 95A, ×0.72–0.75 on 600 N stress), and fill the missing 9.1 mm² of nut-clear root steel to remove the R1.1 nose-side undercut (approaching the `-y` cheek's 445 MPa geometry → **~350–400 MPa at 600 N and ~260–300 MPa at 408 N**, `estimate`, fitting Gabriel's ≤525 MPa steel).
2. **R2 — Use Gabriel's 6.0 mm Steel Plate Directly:** Mill the centre plate from his **6.0 mm** plate ([gabriel_sear_notes.md](packet: gabriel_sear_notes.md)) and hold the 7.0 mm cheek spacing for the 6.0 mm DIN 179 bush with two stock **0.5 mm DIN 988 (`3×6×0.5`) shim washers** on the pivot/lock pin (or widen the `-y` cheek to 2.25 mm + one 0.5 mm `+y` shim so loaded sleeve width stays ~7.6 mm and 408 N floor strain stays ~0.37 < 0.40, `estimate`).
3. **R3 — Rebalance Sleeve Contact Toward the Cheeks:** Relieve the centre-plate R3.30 hollow by 0.05–0.08 mm relative to a 2.25 mm `-y` cheek so the high-inertia cheeks take a larger share of the initial stop force, cutting lock-pin transfer shear and centre-tooth stress by ~20 % (`estimate`).

---

### 4. Top 3 Ranking & Exact Follow-Up Quantities to Compute

1. **#1 — Concept 1 (Inverted Stop: TPU Block on Sear + Bare Ø3 Dowel, in Gabriel's 6 mm Steel)**
   - *Compute:* (a) 3D clearance sweep (`+4.8°..−48°`) of the bare Ø3 dowel to the uncut sear lobe/spring leg and of the sear's TPU block/cap to the D2 nut, nut sleeve, Tensioner, and spring coil (`≥ 0.20 mm`); (b) updated `I_sear` and release energies at 331 / 408 / 600 N; (c) TPU compressive strain (`≤ 0.40` at 408 N, `≤ 0.60` at 600 N), peak force, deepest sear angle (`≤ −47.5°` for ≥1° leg margin), and Ø3 dowel bending stress (`≤ 992 MPa` cyclic, `< 1,300 MPa` static) over accepted `E_c`; (d) converged CalculiX FE peak stress in the sear pocket/cheeks against Gabriel's measured steel `Sy` (≤525 MPa) and 25k S-N limit.
2. **#2 — Refinement Suite `R1 + R2` (Full-Buttress Tooth + Option A Lock Pin + ≤70 MPa TPU Cap + 6 mm Plate with Shims)**
   - *Compute:* (a) maximum nut- and Tensioner-clear centre-tooth buttress profile (`≥ 0.20 mm` clearance) and 3D wall/interference check for the `B(-197.94, 6.61)` lock pin (`≥ 1.50 mm` walls); (b) ring-law force, TPU strain (`≤ 0.40 / 0.60`) with the 6.0 mm centre plate + shims at `E_c = 54.3–70 MPa`, and lock-pin double-shear/cheek-bearing utilization; (c) converged CalculiX FE von Mises and max tensile stresses at 408 N and 600 N (`E_c = 70 MPa`), requiring `u < 1.0` for `C45+QT` / Gabriel's home steel.
3. **#3 — Concept 2 (Trigger-Pocket Roller Stop on the Hardened Ø7 Bush)**
   - *Compute:* (a) exact `P_trig`-concentric bumper profile across trigger `0°..20°` × sear `+4.8°..−45°`, checking residual torque on the trigger (`≈ 0 N·mm`, no finger slap) and deepest sear angle vs `-48.5°` leg reach; (b) Hertz/Winkler strain of the pocket TPU liner under the Ø7 roller (`≤ 0.40 / 0.60`) and Ø2 roller-axle / cheek-lug stress at 11.0 mm arm; (c) CalculiX FE of `TriggerLeft/Right` neck stress around `B(-200.09, -3.10)` under combined 600 N release / post-shot stop load (`u < 1.0` against 7075-T6 `Sy = 503 MPa` and 25k fatigue `303.4 MPa`).
