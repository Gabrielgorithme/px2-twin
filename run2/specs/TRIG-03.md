# Spec for TRIG-03: Distilled Live Constraints (from Run 1)

Distilled on 2026-12-02 from Run 1's board (`_archive_kit_v2_raw_specs/TRIG-03.md`). Mode: **`interactive` (Gabriel + 1 agent)**. State at Run 1 end: `rework`, 4 audits (**read `ops/audits/TRIG-03.4.md` first**). Branch `origin/task/TRIG-03` holds prior work.

## Outputs
- Generator / geometry update + `docs/handoffs/TRIG-03.md` (nut, sear, trigger halves, and insert as lines and arcs in frame B, with materials: nut `7075-T6`, sear `4140` steel, triggers per twin).

## Gabriel's Locked Decision (`DESIGN_LOCK.md` §3)
- **Option (a) picked; oil on nut-sear contact REJECTED.**
- **One nut layout change:**
  1. **Bonded insert length `>= 4.611 mm` + stated margin** (A7n had `4.471 mm`), so R9c (`bond alone <= 10 MPa`) passes at `600 N, mu 0.30` on **both** the audited segment rule and `TRIG-12`'s envelope maximum (`N_ns = 983.8–985.3 N` at `600 N`, `847.7 N` at `517 N`), and at `517 N`.
  2. **Epoxy-only retention (Gabriel 2026-12-02: no geometric hold-down):** rely on epoxy in tension past `s > 0.90 mm` (`TRIG-CHK2` owns bond peel verification). Keep the bond-lost rebate-root check as written (2D FE axial + bending, converged, `s <= 0.6 mm`).
  3. **Pivot bore stays at `z 16.0`** (as built; `TRIG-14` is built on it). Gain length only by relaxing R11 and/or extending the nut outline: state R11's old and new value, what R11 protected, and rerun everything R11 fed.
  4. **Route fixed** from `TRIG-14`'s tables (use `route (b)` / CAD bore `z 16.0` basis).
- **Manufacturability & Inspection (kept from A7n):**
  - Insert cut and **ground from pre-hardened stock** (grade/hardness labelled `assumed` until stock sourced); **no milling, no heat treatment**. State wheel/stone dressing for every insert corner/root; move reliefs to the `7075` pocket (undercut below milled floor) wherever possible.
  - Fit sequence delivering `rebate - step = 0.00..+0.02 mm` (mill 7075 pocket, measure step, grind insert rebate to fit); run tip check at thinnest tip; no feature needing `+-0.01 mm` uncalibrated Wi-Fi microscope certification (use named pin/feeler reference if needed).
  - Keep A7n's audited F1/F2 fixes and re-check **R9b (`<= 250 MPa`)** with heel bond line `0.05 +- 0.03 mm` over the whole accepted step band.
- **No other rule, check, or threshold relaxed.**

## Superseded / Do Not Use
- Option (c) oil on nut-sear, heat-treating after milling, `1.0 / 0.35 / 0.65` option A (kept only as reference if needed), moving pivot bore to `z 17.0`, and Run 1 boilerplate.
