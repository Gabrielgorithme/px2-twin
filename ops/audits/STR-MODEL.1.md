# Audit STR-MODEL #1 — PASS-WITH-NOTES
Run 2, 2026-12-06T15:29:38+01:00, branch `run2/STR-MODEL`.

Audit of `run2/STR-MODEL` (Tier 3, round 1) is complete. No C1 blockers were found; verdict is **PASS-WITH-NOTES**.

### What was verified
- **Scope, read-only paths & latest commit (`0b08599b`):** Confirmed `git diff main...HEAD` touches no files under `run2/`, `CLAUDE.md`, `AGENTS.md`, `.gitattributes`, or `ops/`, and weakens no tests. Confirmed [frames.py](file:///C:/PX2work/wt2/w1/px2_twin/core/frames.py) has zero diff against `main` while the CAD-GND `P_TO_B_X_OFFSET = 5.24` note is recorded in [AGENT_GUIDE.md](file:///C:/PX2work/wt2/w1/AGENT_GUIDE.md#L10) and Decision 12 of [STR-MODEL.md](file:///C:/PX2work/wt2/w1/docs/handoffs/STR-MODEL.md#L209). Ran `tests/test_validation.py`, `tests/test_drift.py`, and `tests/test_drift_classification.py` (188 passed, 0 failed).
- **Inputs & hand checks ([string_model.py](file:///C:/PX2work/wt2/w1/px2_twin/core/string_model.py), [p2_sized.json](file:///C:/PX2work/wt2/w1/data/twin/builds/p2_sized.json)):**
  - Verified all offsets (`primary_delta = 0.164 mm`, `cable_delta = 0.379 mm` → `R10.621`, `nock_kink = (0, 2.586)` from [bolt.md](file:///C:/PX2work/wt2/w1/docs/ballistics/bolt.md#L85), `carriage_hx_shift = 0.164·cos(10.18°) = +0.1614 mm` from [2026-12-01_cam_grooves_hooks.json](file:///C:/PX2work/wt2/w1/data/cad_snapshots/2026-12-01_cam_grooves_hooks.json#L710)), EA (`222.5 kN`, band `158.9–270.2 kN`), and densities (`4.4220 g/m` exact analytical KE integral vs `4.4224 g/m` numeric, `3.11 g/m` cable) against [string_spec.json](file:///C:/PX2work/wt2/w1/data/string_spec.json).
  - Verified `_offset_chain` preserves G1 tangency (`max_gap = 1.58e-4 mm` unchanged from reference; `0.00 mm` on cable) and `length_corrections` cancels the arbitrary R11 polyline start angle identically, holding the brace ratio check `Ts/Tp = dp/ds = 2.60681` vs `2.60682` (`p2_pick`: `2.53190`).
  - Reproduced all `p2_pick` vs `p2_sized` numbers in [STR-MODEL.md](file:///C:/PX2work/wt2/w1/docs/handoffs/STR-MODEL.md) (F1–F7, EA band `158.9 / 222.5 / 270.2 kN`, every check moving > 1 %, R14 one-quantum `latch_convergence` lattice mismatch, and all 6 proposed recorded facts).
- **Convergence (halved steps):**
  - `draw_force` (`cam_polyline_step_mm` `0.025 → 0.0125`, `draw_step_mm` `0.5 → 0.25`, `length_corrections` recomputed): `U = 14.554255 → 14.554254 J`, `F_full = 317.5920 → 317.5921 N`, `F_rs = 370.4499 → 370.4500 N`, `strain = 0.74918 %` (`< 0.001 %`).
  - `shot_dynamics` (`dt_us` `0.50 → 0.25 µs` at EA `222.5 kN`): `154/250/400 gr` speeds `48.4705/39.9395/32.3642 m/s` identical to 4 decimals; dry-fire nock speed `119.0854 → 119.0849 m/s`, `Tp/Ts` within `0.01 N` (`< 0.001 %`).
- **CAD tool & handoff ([string_paths.py](file:///C:/PX2work/wt2/w1/docs/cad/CAD-A3/string_paths.py), [string_geometry.py](file:///C:/PX2work/wt2/w1/docs/cad/CAD-STR/string_geometry.py), [STR-MODEL.md](file:///C:/PX2work/wt2/w1/docs/cad/STR-MODEL.md)):** Verified [string_geometry.json](file:///C:/PX2work/wt2/w1/docs/cad/CAD-STR/string_geometry.json) matches `string_geometry.py` (`preload_dx = 0.0`, all lengths match to `< 1e-9 mm` and match STR-SIZE), `## Decisions` and `## To finish (task STR-MODEL-CAD)` are present.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "docs/handoffs/STR-MODEL.md §1 (F2, line 32) lists p2_sized brace primary lever arm dp as 27.070 mm (-2.8 %), whereas the actual p2_sized brace dp is 27.687 mm (-0.59 %, i.e. 27.851 - 0.164 mm). Stale cell from before length_corrections; does not affect any recorded fact, margin, or simulation result.",
    "docs/handoffs/STR-MODEL.md §1 (F1, line 28) rounds sliders rear-stop force 370.4499 N to 370.5 N (0.05 N rounding). Also §1 (line 43) and §5 (line 129) report E 40 peak string force on the latched nut (359.9 N, full-draw nut 363.0 N); on STR-SEAT Decision 11's conservative rear-stop sliders basis it is 423.4 N (still well under 517 / 600 N).",
    "docs/cad/CAD-STR/sw_build_strings.py line 156: build_string_part() calls _sweep() without passing sk.get('d'), so building a part from scratch would still sweep at CORD_D = 3.0 mm (resize_string_part() passes sk['d'] properly, which is what STR-MODEL-CAD uses).",
    "px2_twin/twin/build.py line 363: summary['build']['hooks'] calls hand_on_hooks() without kink_r=seats['sliders'].kink_r_mm (88.33 N vs seat-aware carriage_statics 88.22 N, 0.12 %; handoff correctly cites 88.2 N).",
    "data/twin/builds/p2_sized.json line 57: string_seat.source retains an appended copy-paste paragraph from p2_pick mentioning shot_nut 'nut_kink_y' even though line 56 sets 'seat'."
  ],
  "summary": "Verified p2_sized inputs, physics, CAD string path geometry, all 6 recorded facts, validation/drift tests (188/188 passing with frames.py reverted), EA band, and halved-step convergence in draw_force and shot_dynamics (<0.001 %) via independent hand checks. No C1 blockers; PASS-WITH-NOTES."
}
```
