# Audit SLIDE-CHK #1 — PASS-WITH-NOTES
Run 2, 2026-12-04T22:15:48+01:00, branch `run2/SLIDE-CHK`.

I recommend **PASS-WITH-NOTES** for SLIDE-CHK. I re-ran the build myself, and the numbers in the handoff and in the facts to be recorded come out the same.

**What I checked**
- **Numbers reproduce.** I re-ran `run_build("p2_pick")`. The worst slider per path is the front 2x2: 15.76 MPa (`points`), 17.50 MPa (`hook_points`) and 18.35 MPa at the rear stop (`overtravel_points`). pv peaks at 1.728 MPa m/s. At full draw the 4.3x0 sliders read 5.79 / 6.64 MPa, against 18.56 MPa on slider_beam's Ø3 model. carriage_statics' uniform estimate at the rear stop is 419.1 N ÷ 36 mm² × 1.1 = 12.81 MPa, and 18.35 / 12.81 = 1.43, as claimed.
- **Inputs are the real ones.** The rear pin is Ø5 with bore 5.0 and 6.1 across the flats (wall 0.55), matching the CAD-C snapshot and the build definition. The front pin stays the preset's Ø3 at 4.1. The 60 MPa static limit and 30 MPa target are the preset's (assumed), as the handoff says.
- **Load balance.** At full draw the rear-pin slider loads are +79.3, −14.1, −25.9 and +74.3 N, which sum to 113.6 N against 113.7 N on the pin. The front pin balances to 360 N.
- **Rigid-pin limit.** With the dowel made effectively rigid, the front sliders at the rear stop all read 11.64–11.66 MPa, the same as the hand figure of N1 / 36 mm² = 11.64 MPa. So the 1.43× peak comes from pin bending, not from a scaling error.
- **Converged.** Quartering the grid step (0.025 → 0.00625 mm) moves the front worst from 18.349 to 18.352 MPa and the rear worst from 17.654 to 17.645 MPa.
- **Bench page port.** I read the page's `beam()` and `lateral()` code. `bench_beam` matches it line for line, including the midarm force split Fm = −C·u_z, Fp = −N2 − Fm and the flank load rule that skips each flank's first node. That rule explains the +0.2 to +5.3 % gap between the twin and the bench engine.
- **Material.** The 12-02 CAD read does give "iglidur W300 (PX2 Materials)". The "iglidur G" label comes from a naming rule in `tools/mesh_pipeline.py:72`, not from the CAD, so listing the material change for CAD-R is right.
- **Rules.** Nothing changed under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`. The test changes only add tests. Raising the slider_beam version to 1.4.0 makes the existing byte-identity tests skip, but a new test keeps that check, with only `per_slider` taken out. The per-slider unit tests pass.

**Notes (none block)**
1. The cycle samples carry the `points` path (worst 15.76 MPa). The worst figure, 18.35 MPa on the full-draw-to-rear-stop path, appears only in the mechanism summary and the cross-check table, not on the per-sample colouring.
2. The duty-averaged pv (0.087 MPa m/s) is not how igus rates the pv limit. It is only illustrative and is marked assumed. The wear bench test the handoff proposes is the real answer.
3. The model leaves out slot clearance and slider rocking, so a flank edge could see a higher peak. The 19.4 MPa worst case in the sensitivity table is about a third of the 60 MPa limit, so this is far from a pass/fail.
4. The `carriage_pin_bending` check row still treats the rear pin as Ø3. The handoff says so, and the newer `rear_pin_bending_*` rows check the real Ø5 pin.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Cycle samples carry the `points` path only (worst 15.76 MPa); the 18.35 MPa rear-stop worst (overtravel_points) appears only in mechanism_geometry/the cross-check table, not in the per-sample slider colouring. Consistent with Decision 1 (same list as the carriage forces).",
    "Duty-averaged pv (0.087 MPa m/s, one shot per 30 s) is not how igus rates pv; it is labelled assumed and not used as pass/fail. The proposed wear bench check of the front 2x2 sliders is the real settlement.",
    "Winkler model leaves out slot clearance and slider rocking (edge loading), as stated; the 19.4 MPa sensitivity worst is about 0.32 of 60 MPa, so not material.",
    "carriage_pin_bending row still uses D3 for the rear pin (stated in Decision 2; the TRIG-22 rear_pin_bending_* rows cover the drawn D5)."
  ],
  "summary": "Re-ran p2_pick and reproduced every recorded fact (18.35 MPa front 2x2 at rear stop, pv 1.73 at assumed 0.1 m/s, 4.3x0 5.79/6.64 vs 18.56 MPa, uniform 12.81 MPa); load balance, rigid-pin limit (11.64 MPa = N1/36 mm2), quarter-step convergence (<0.1 %), bench beam() port vs page JS, CAD-C D5/6.1 inputs and the W300 CAD reads all check out. No protected paths touched and no tests weakened: PASS-WITH-NOTES."
}
```
