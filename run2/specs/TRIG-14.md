# Spec for TRIG-14: Distilled Live Constraints (from Run 1)

Distilled on 2026-12-02 from Run 1's board (`_archive_kit_v2_raw_specs/TRIG-14.md`). State at Run 1 end: `auditing`, 3 audits (`ops/audits/TRIG-14.1.md`, `.2.md`, **read `ops/audits/TRIG-14.3.md` first**). Existing work is on branch `origin/task/TRIG-14`; close the last audit's blockers only — no new study.

## Key Engineering Facts & Active Geometry
- **CAD Pivot Bore:** Coaxial at `B(-185.9867, 16.0)` (`z 16.0`), `N(0, -1)` relative to old sim pivot `N(0, 0)` (`z 17.0`). The bore does NOT move (`DESIGN_LOCK.md` §3).
- **Nut Outline & Pivot Coupled:** Polygon and pivot replace together — NutV2 flank `R 5.4652` about `N(-0.003, -1.000)` with bore at `z 16.0` (never mix the `z 16` pivot with the old simulator polygon `R 6.750`). NutV2 is `6.8 mm` wide with `3 mm` groove.
- **As-built Geometry & Loader:** Use `px2_twin/sims/latch_contact/asbuilt_geometry.py` (or the merged snapshots `data/cad_snapshots/2026-12-01_asbuilt_3.json` + `2026-12-01_CAD-03_edits.json` if `CAD-03` is on `main`; say which).
  - Real `y`-band overlaps: nut-sear common width `6.8 mm` outside the `3 mm` slot. Do not use a part thickness where `y` bands do not overlap.
  - Saved free pose: nut-sear interference `0.0140 mm` (`nut_sear_least_distance`), sear-trigger `0.0423 mm`, nut head `3.31 mm2` outside flat outline for `1.5 < |y| < 2.9`.
  - Trigger: R 26 blade (`CadSnapshot.latch.trigger_poly_rel` differed from CAD blade); spot-face notch on rear tab (`B(-222.047, 6.917)` .. `(-226.202, 7.535)`) exists only for `|y| < 2.1`; outside `|y| 2.1..5.25` tab top is straight.
  - Sear blind hole (`dia 1.6` mid-plane `|y| < 0.8`, mouth `B(-206.527, 12.534)`, floor `(-204.779, 10.746)`): `0.201 mm` wall at mouth, `1.167 mm` behind floor — cover mouth + floor in section check at `517 N` and `600 N`.
  - `TriggerSpringSupport-1`: `T(-213.9848, 5.5, 13.05)` after CAD-03 (`0.607 mm` gap to trigger boss over `-30..+30 deg`); check reach over travel.
- **Route Comparison & Deliverables (`docs/trigger_v3/nut_pivot.md`):**
  - True runs at both pivots, v3 nominal + reviewer's worst 20, `mu = 0.05 / 0.15 / 0.30`, `517 N` and `600 N` (`capture`, `break angle`, `R3`, `R4`, `R7`, `hold angle`, `trigger pull`, `nut torque arm`), with each latch rule's result per route so `TRIG-03` can fix the route.
  - Compare routes (a), (b) re-derived about `16.0`, and (c) bore at `17.0` with numbers; note corner distance at latched contact.
  - Step & lattice independence holds; test failing if committed tables go stale is kept; no rule/threshold relaxed; no `trimesh` import in committed tests.
- **Pre-generated tables:** Reuse `audit_out/trig14r5` under `C:\PX2work\_archive_run1` if present; otherwise cap worker processes at 4.

## Superseded / Do Not Use
- `0.095 mm` nut-sear gap (superseded by `0.0140 mm` interference), `1.0 mm` assumed sear tail wall (superseded by `0.201 mm` mouth / `1.167 mm` floor), `1.878 mm2` nut head figure, and Run 1 boilerplate.
