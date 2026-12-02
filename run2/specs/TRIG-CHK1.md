# Spec for TRIG-CHK1: Distilled Live Constraints (from Run 1)

Distilled on 2026-12-02 from Run 1's board (`_archive_kit_v2_raw_specs/TRIG-CHK1.md`). Combines Run 1 verification scope of `TRIG-02` (R9a contact/spine), `TRIG-04` (all D5 rules at 517/600 N), `TRIG-06` (R4/R6 physical window), and `TRIG-07` (D12 & wide tolerance yield, dry friction).

## Outputs
- Read-only verification table (`rule, limit, value, pass/fail`) committed to `docs/handoffs/TRIG-CHK1.md` on `TRIG-03`'s final layout and route. **Verify only — do not redesign and do not edit any rule, window, or threshold.**
- Any failing rule becomes a `needs_human` decision card with `>= 2` concrete design fixes and their numbers.

## Verification Scope & Exact Rules
- **Baseline & Preset:** Evaluate `TRIG-03`'s final layout (`docs/handoffs/TRIG-03.md`, `route (b)` about `B(-185.9867, 16.0)`) side by side with as-built where comparing; use the dated trigger preset with the **as-built lever** (`R 86.4, L 125.4`) alongside `trigger_v3_candidate` if comparing `lever_rear_stop_angle` (`148.07 deg` frozen vs `139.69 deg` as-built).
- **Load Cases (true runs, never scaled):** `517 N` and `600 N` on every rule; for rules loaded by nut-sear normal force (`N_ns`), use `TRIG-12`'s envelope maximum (`985.3 N` class at `600 N mu 0.30`, never legacy `922.5 N` alone). State for each D5 rule whether its load sits at the nut once latched or on the carriage hooks at the rear stop (if `STR-03` is merged, also run rear-stop rules at `STR-03`'s largest rear-stop hook force, else `624–686.6 N` bracket; keep `517/600 N` intact).
- **Trigger Pull (R8):** `15–30 N` at `mu = 0.05..0.30` (`>= 10 N` at `0.05`, `<= 45 N` cap). Evaluate as D5 writes it: finger band on the **CAD `R 26` blade edge** (NOT old `CadSnapshot.latch.trigger_poly_rel`), upper limit at smallest arm in band, lower limit at largest arm, springs `x1`. *(Note: `DESIGN_LOCK.md` §3 flags pull was `36–39 N` at `mu 0.15` pre-check; report true value and park if it fails.)*
- **Contact Stress (R9a):** `<= 3000 MPa` at `517 N` and `600 N` along the entire loaded path including blade spine, with `2–5.6 mrad` tilt and `0.05–0.20 mm` edge breaks.
- **Tolerances & Dry Friction:**
  - All latch rules at **D12 tolerance bands** for `mu = 0.05, 0.15, 0.30` (dry `0.30` on nut-sear is REQUIRED — oil on nut-sear is rejected by `DESIGN_LOCK.md` §3).
  - Report yield per rule at **wide bands** (`outline +-0.05`, `holes +-0.04`, `seats +-0.03`). Use the converged solver; report true pass rate (no stale 900-run pre-convergence pass rate).

## Superseded / Do Not Use
- `route (a)` (`trigger_v3_candidate` mixing `z 17` nut polygon with `z 16` bore), legacy `N_ns = 922.5 N` alone, old `trigger_poly_rel` blade outline, oil on nut-sear, and Run 1 boilerplate.
