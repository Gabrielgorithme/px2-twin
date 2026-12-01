# STR-10 work in progress (session 1, 2026-12-01)

Done:
- `px2_twin/sims/draw_force/root.py`: RootOption / RootGeometry / RootModel (two-support root, linear beam-column
  FE from the butt s -58 to s 22, point contacts on rear holder and crown, optional TPU Winkler and screw stop),
  TipGrip (212 free / 20 rigid / axle (10, 7.76)).
- `sim.py`: `run_with(design, cad, root=, tip=)` returns (out, checks, probes, extras). Default path bit-identical
  (checked against a dump taken before any change: C:\PX2work\run\STR.scratch\s10\golden_*.json).
- `test_root.py`: 5 tests, all pass with the draw_force tests.
- `px2_twin/sims/string_opt/root_study.py`: every case; writes docs/strings/root_model_results.json.

Numbers (E 35, root only, simulated): peak 512.7 N, 20.05 J, 0.977 %, W-dU 0.8 mJ, crown contact s 19.80 at full
draw (blend starts 19.96), root rotation 4.35 deg, reactions 425 / 459 N per limb, lift-off under the M3 head
0.86 mm (gap -0.36 mm).

Tried and failed (do not redo): fixed contact samples (kinks of 1e-5 mm stall fsolve at refine 4); linearised
face offset S'(t/2)w' (wrong on the R1 blend, non-convex gap, oscillation); lagged 1/cos face term without its
moment (W-dU 13 mJ).

Next: run the study (`python -m px2_twin.sims.string_opt.root_study`), write docs/strings/root_model.md and the
report, requests to CORE (DesignSpec field) and BAL (limb split 212/20), full pytest, submit.
