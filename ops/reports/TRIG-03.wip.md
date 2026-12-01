# TRIG-03 work in progress: rework 4 (after audit TRIG-03.3 and SUP 18:40), PARKED

2026-12-01, Winder, branch `task/TRIG-03`. Not submitted: parked with a question for Gabriel (`ops/parked/TRIG-03.md`). Earlier notes and reports: `ops/reports/_archive/TRIG-03.*`.

Design note: `docs/trigger_v3/trig03_rework4.md`. All numbers below come from:
- `docs/trigger_v3/trig03_rework4_tables.json`;
- `docs/trigger_v3/trig03_root_fe_tables.json`.

Loads are `simulated`; every stress is `assumed`; the steel grade is `assumed`. Nothing is validated.

## Done and committed

- **A5 archived** in `docs/trigger_v3/_archive/`: the milled groove and the heat-treat route, superseded by 18:40.
- **A6** (`trig03_optA6_params.json`): Gabriel's 1.0 / 0.35 / 0.65.
  - Insert ground from stock bought hardened.
  - Root radius = dressed wheel corner (≥ 0.03, drawn 0.05).
  - 7075 step-top chamfer 0.02–0.05, filed; floor reliefs 0.04, filed.
  - Generator keys, all opt-in, released and A4 unchanged (tested): `top_chamfer_mm`, `process: ground_prehardened` (feature texts).
- **Shoulder flat with the bond line (F1).** It passes over every band: worst 0.19 → 235.9 MPa (w 6.4, 286.8 N), 242.7 (295.1 N), 243.1 (295.6 N). The clearance rule c ≥ r − g is verified on the polygons.
- **R9c.**
  - Reliefs counted as bonded: 9.44 (956.0) and 9.71 (983.8 run max), w 6.4.
  - Segment rule without the reliefs: 9.98 / 10.27.
- **Fit sequence, build and inspection spec** under Gabriel's means: section 6 of the design note.
- **Latch audit on A6:** captured, released, break 3.759°, pull 27.14 N (as A4).
- **Tests:** `test_trig03_rework4.py`. The bond-lost root test is a strict xfail that names the park.

## Why parked

2D plane-strain FE of the root (`trig03_root_fe.py`), bond lost, all of the drag to the shoulder: the root peak is above the allowables. The numbers are in `ops/parked/TRIG-03.md` and the FE tables.

The shoulder reaction sits 0.5–0.6 below the tip axis, so the root is a bolt-head fillet. The audit's root model (axial + N_ns bending, stepped-bar Kt) leaves that moment out and passes by two to one, which is not real.

Inside 1.0 / 0.35 / 0.65:
- a root radius ≥ 0.10 is needed;
- that radius needs a chamfer ≥ 0.08;
- the R9b flat then fails.

FE, run-maximum N_ns:
- A6: bond-lost root 968 / 1124 MPa (517 / 600) against 763.5 / 1000; converged within 0.6 %.
- A6 with r 0.10: 787 / 913, flat R9b 355.
- A7 (1.2 / 0.45 / 0.75, r 0.10): 742 / 861, flat 200.5. It passes, with a thin margin at 517 N.
- A8 (1.2 / 0.55 / 0.65): 844 / 980.

The full table is in section 5 of the design note.

## Next session, by Gabriel's answer

1. **He picks an alternative** (thicker insert or tip):
   1. Add its params file.
   2. Rerun `trig03_rework4.py` with `PARAMS` pointed at it, then `trig03_root_fe.py`, `trig03_optA_spec_and_render.py <variant>`, `r9c_runs.py` (4 workers), and `trig03_bond_asbuilt.py` rows (R11, R5).
   3. Update the tests and the design note, write the report, run the full suite once, and submit.
2. **He accepts the bond as the bond-lost backup** (a rule change): only he can. The xfail test then goes, with his decision quoted.
3. **Either way**, report to TRIG-09 / TRIG-21:
   - tip face tension about 940 MPa at 600 N on the FE (bond intact, `no_wedge`, load at the catch edge). That is about 810 at 517 N against 763.5, and it holds for the released blade too.
   - bond-lost tipping with the dowel at s 1.345 (0.008 outboard of the last 7075 under the tip).

## Commands and times on a loaded Winder

- `python docs/trigger_v3/trig03_rework4.py`: 10–15 min.
- `python docs/trigger_v3/trig03_root_fe.py`: A6 at 3 meshes + 4 alternatives.
- Unit-load FE scaled to every N_ns: the compression-only pattern does not change under proportional load.
