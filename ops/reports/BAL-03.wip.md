# BAL-03 work in progress (session 1, 2026-12-01, WINDER)

Not submitted. Branch `task/BAL-03`. Scratch scripts in `C:\PX2work\run\BAL.scratch\` (t1, t3, t7 show how to drive the model; not in git).

## Done

`px2_twin/sims/shot_dynamics/model.py` (no `sim.py`, `schema.py`, tests or doc yet, so the engine does not discover it):

- `build_family(df_out, vm, post, kink_y, pin_r)`: draw_force's static family on one holder (points + over-travel on the same holder, which reaches string x −186.32), brace row first, BAL-01 virtual masses split into nock (string_primary) and bow.
- `build_wrap_table`: stretch per primary half δ(β, s) = L − Lp from draw_force's own `_primary_wrap` (nock arc, span, cam wrap) for every bow pose (axle, φ of the family; poses extrapolated linearly in β to β −6 mm past brace) and nock draw s −25 … s_max. 170 × 111 grid, 22 s. 40 cells (far corners) filled by extrapolation.
- `Fields(fam, ea, cam_polyline, wrap_table=None)`: bicubic spline of δ (forces = its derivatives), bow coordinate β = ∫ σ ds (σ = H/2Tp, work-conjugate, monotone), U_c from dU_c/dβ = −2 Tp ∂δ/∂β on the family, k(β) = EA/(Lp + (Ts/Tp)² Ls) per state, μ = m_bow/(dβ/ds)², held below 3.5 mm.
- `simulate(f, m_bolt_g, e_shot_j, x_latched_B, zeta, rail_mu, limb_loss, dt_us, ...)`: RK4 in physical time, nock + bow, separation and inelastic re-contact, rail friction (μ 0.2 assumed), optional limb loss, string damping as BAL-02 (ζ 0.05). Returns speed, exit time, partition at exit, energy residual, peaks of Tp, Ts, axle load (value, time, nock draw), tension at release, recoil with 1880.79 g, history every 10 µs.

## Numbers so far (simulated; assumed masses, EA 300 kN, ζ 0.05, E 35)

Cross-check family = the engine's own (kink 5.352, handoff string, length kink None), E 19.501 J at x −183.135:

| model | 154 gr v m/s | Tp peak per half | dry fire |
|---|---|---|---|
| this model, exact wrap (final) | **59.2008** at dt 1 / 0.5 / 0.25 µs (identical), eff 0.897, exit 8.23 ms, residual ≤ 0.22 mJ | 1504 N at s +9.9 mm (before brace, bolt on) | background run, see below |
| BAL-02 reference_2dof | 58.32 | (auditor: 1034–1338 N 2–3 mm past brace) | 147.36 m/s |
| BAL-02 closure (its result) | 57.48 | 1147 | |

250 gr (dt 0.5 µs): 47.652 m/s, eff 0.943, Tp peak 908 N at s +8.9, Ts 1215, axle 2000 N (BAL-02: 47.3). 400 gr: 38.167 m/s, eff 0.968, Tp 501 N at +6.9 (BAL-02: 38.1); residual −3.3 mJ there (look at why: largest of the three).
So at 154 gr +1.5 % on the reference and +3.0 % on BAL-02's result: inside 5 %, but it still needs the term-by-term explanation.
Partition at exit, 154 gr: bolt 17.49, bow PE above brace 0.98, bow KE 0.58, damping 0.34, nock/string KE 0.11 J.

Two earlier versions of the string geometry (in git history of this file only through this session's edits, not committed) are why the exact wrap was needed:
1. Leg from the nock arc to the family's tangent point T(β), raw: 58.12 m/s, Tp peak 1065 N, dry fire 146.1 m/s, but energy residual 43 mJ.
2. Same with T held linear below 3.5 mm: 59.17 m/s, 1548 N, dry fire 168 m/s.
The tangent point slides on the cam with the leg angle (singular in β at brace); the exact wrap removes that question. It agrees with version 2, not 1.

Build checks (draw_force via `DF.solve_at_string_x(d, cad, [-183.135], kink_y=k, length_kink_y=3.5236)`, frozen preset): nut kink 3.5236 → 506.57 N, 19.5667 J (STR-11 reproduced); nock kink 1.25 → 481.42 N, 18.685 J at the same x; 5.352 → 528.48 N, 20.330 J. Each family solve 3–8 s.

## Next (in order)

1. **Speed.** 15 s per shot at dt 1 µs: `RectBivariateSpline.ev` is called 3× per force evaluation. Resample δ, ∂δ/∂s, ∂δ/∂β once on a fine regular grid (e.g. 0.01 mm in β near brace, 0.05 mm in s) and interpolate bilinearly by hand, or vectorise. Target < 2 s per shot. Then dt 1 / 0.5 / 0.25 µs convergence table (acceptance line 2).
2. Explain 59.20 vs 58.32 term by term (acceptance line 3): run this model with δ replaced by BAL-02's G(s) − β (same masses, k held at brace, no friction) to isolate (a) the exact geometry (lagging cam turns the leg at the nock: first-order coupling, where BAL-02's demand depends on s only), (b) k(β) varying, (c) rail friction, (d) U_c vs draw_force U.
3. Build cases (SUP lines): family at the nock kink 1.25 (half of `bolt_nock_tang_width_mm` 2.5 of asbuilt_2026_12_01, assumed, no nock part in the CAD) and 3.52 and 5.35, string length kink 3.5236 (STR-11 build string, Lp 184.810), start energy = nut-held 19.567 J (rigid/loaded-length convention) and 19.512 / 19.458 / 19.351 / 19.140 J at EA 600 / 300 / 150 / 75 kN (unstretched convention, cad_string_path.md §9); E 30 / 40: 16.771 / 22.362 J. Note the nock-kink family stores less at the same x (18.685 J at 1.25), so the bow starts at a larger β: δ(0) < 0, the string is slack at release; report T_release, slack time.
4. Sweeps: bolt 154 / 200 / 250 / 300 / 350 / 400 gr × EA 75 / 150 / 300 / 600 / 1200 kN: peak Tp per half and Ts per cable with where (nock draw, time), against 264 N static per half (auditor) / latched Tp 259.8 N (STR-11); energy left in the bow at exit per bolt mass (for BAL-04); axle peak against the latched static axle load (Fx, Fy of the family point). Max 4 worker processes (SUP notes).
5. Plugin `sim.py` (`requires = ["draw_force", "latch_contact"]`, `calibration_namespace = "shot_energy"`, `run(..., calibration=None)` passing items as `load_mass_model(overrides=...)`), `schema.py` with a decimated timeline (time_s, nock x, bolt x, Tp, Ts, axle force, cam φ, axle, tip angle, limb shapes from the family's limb_xy by β) for the cycle contract §8. Then requests: CORE (adapter for the launch segment; namespace out of OUTSIDE_ENGINE_CONSUMERS; px2_twin.core.calibration is not on main yet), STR if needed.
6. `test_sim.py` (conservation, dt halving, limits: EA → ∞ against the rigid bound, heavy bolt), `study.py`, `docs/ballistics/shot_dynamics.md`, report. Tip mass: runs use BAL-01's tip (CAD 25 mm limb hardware); a 20 mm build needs a spacer 5 mm deeper (SUP 06:55): state it, give J per g from BAL-02 or a run.
7. Recoil with 1880.79 g (assumed; export 2026-11-30_v1 says 1889.32 g, it counts the stray TopCylLimbRetainer-2, 8.535 g).

## Not yet done or decided

- Default limb loss 0 (upper estimate, comparable with BAL-02); show 0.02 / 0.05.
- Axle-load direction uses the family's primary direction at the bow state (not corrected for the nock offset).
- No limb modes; limbs keep static shapes. Say so.
