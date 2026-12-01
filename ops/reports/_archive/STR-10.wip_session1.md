# STR-10 work in progress (end of session 1, 2026-12-01)

## Done (committed on task/STR-10)
- `px2_twin/sims/draw_force/root.py`:
  - `RootOption`, `RootGeometry` and `RootModel` (two-support root); `TipGrip` (212 free / 20 rigid / axle (10, 7.76)).
  - The root is a linear beam-column FE from the butt (s −58) to s 22.
  - Point contacts on the rear holder and the crown, at the minimum of the continuous gap.
  - The face is offset by (t/2)√(1+w′²), Newton-linearised.
  - Statics moment on the loaded section s + side·(t/2)·w′.
  - Optional TPU Winkler foundation and screw-head stop.
- `sim.py`: `run_with(design, cad, root=, tip=)` → (out, checks, probes, extras). The default path is byte-identical
  to the dump taken before the change (C:\PX2work\run\STR.scratch\s10\golden_*.json; test_default_is_unchanged).
- `test_root.py`: 5 tests; `pytest px2_twin/sims/draw_force` passes (7 tests).
- `px2_twin/sims/string_opt/root_study.py` (every case → docs/strings/root_model_results.json) and
  `root_tables.py` (markdown tables).
- `docs/strings/root_model.md`: draft (method written; results section to fill).
- Requests filed: CORE-1796112189 (DesignSpec field / preset) and BAL-1796112195 (limb split 212/20).

## Numbers (E 35, root+tip, simulated, first study run; forces valid, contact positions superseded)
| quantity | rigid | root+tip |
|---|---|---|
| peak force at the nut | 517.0 N | 510.5 N |
| stored energy | 19.76 J | 19.98 J |
| fill factor | 0.2625 | 0.2687 |
| peak strain | 1.000 % | 0.972 % |
| W − ΔU | | −1.3 mJ |
| rear stop: force / strain | 611.3 N / 1.060 % | 599.6 N / 1.039 % |
| E 40, full draw | 590.9 N | 583.5 N |
| E 40, rear stop | 698.6 N | 685.2 N, over 600 |

Further results:
- Reactions at full draw: 423 N per limb at the rear holder, 457 N at the retainer.
- Root rotation about 4.3–4.6°.
- After the fix in commit 1198625, the retainer contact is on the R1 front blend at full draw: surface s 19.99
  against a blend start of 19.96; loaded section 20.18.
- The limb lifts 0.86 mm under the M3 head, so the head as drawn would overlap by 0.36 mm.
- Cushion with a stiffness raises the force: +5 to +28 N at E 35.
- Screw head as a stop: 557.9 N and 1.068 %.

## Open
1. **Convergence at refine 4** (h 0.05 / 0.25 mm). The sweep stalls: fsolve's residual floor at that mesh is about
   1e-5, the same as the 1e-5 acceptance in `converged()`. Brace, full-draw and rear-stop values at refine 4 equal
   refines 1 and 2 to the digits in the tables, but the full sweep does not complete, so W − ΔU cannot be checked
   there.
   - Tightening the root iteration (slopes 1e-10, contact s 1e-6, loose fallback 1e-8 / 1e-4) did not help:
     refine 4 then failed at full draw.
   - Ideas: the noise is probably the contact crossing element nodes at h 0.05 (Hermite load distribution).
     (a) Keep h_fine at 0.2 and halve only where the contact is not; (b) refine twice from a coarser base (0.4 →
     0.2 → 0.1); (c) measure the noise and see whether a 4-point parabola on the contact helps.
   - Do not change the 1e-5 in `converged()`.
2. Case `root+tip_tpu100w15` (TPU 100 MPa × 15 mm) fails at the start: no full-draw solution. Investigate, or
   report it as a failed case with the reason.
3. Rerun the study after any change, paste `root_tables` output into docs/strings/root_model.md section 2, write
   the findings, write ops/reports/STR-10.md, run the full pytest once, then submit.
4. Decision to log, and to state in the report: STR-03 judges on both models. On these numbers the larger force
   comes from the rigid clamp without a cushion; with the TPU or the screw-head contact the root gives more.
