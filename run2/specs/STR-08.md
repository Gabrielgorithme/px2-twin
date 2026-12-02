# Spec for STR-08: Distilled Live Constraints (from Run 1)

Distilled on 2026-12-02 from Run 1's board (`_archive_kit_v2_raw_specs/STR-08.md`). State at Run 1 end: `rework`, 1 audit (**read `ops/audits/STR-08.1.md` first**). Existing work is on `origin/task/STR-08`.

## Outputs
- `docs/strings/clamp_edge.md` + `px2_twin/sims/` limb root contact model + CAD frame-B dimensions committed to `docs/handoffs/STR-08.md` for `CAD-B`.

## Live Engineering Basis
- **As-is Limb Root Stack (`CAD-09` + `CAD-13`):**
  - Compression face bears on `6061` **`CylLimbRetainer`** cylindrical crown: `R 100.0 mm` (not a flat), apex at `s = 15.343 mm`, `R 1.0 mm` end blends (front blend `s 20.04..20.76`), `0.35 mm` overlap into straight `5.000 mm` limb (`15.000 deg` axis, `s = 0` at `B(-286.43, 72.74)`). Retainer is fixed (M5x50 + two M3x16) and cannot rock. `FrontLimbHolder` does not touch the limb.
  - Tension face bears on **`LimbCushion` (TPU 95A)**, `7.5 mm` thick, `0.50 mm` overlap (`s 6.2..17.6`). Total intended preload squeeze = `0.85 mm` (`0.35 + 0.50`, `DESIGN_LOCK.md` §2).
  - **Post-`CAD-13` screw (`data/cad_snapshots/2026-12-01_CAD-13_limb_root_screw.json`):** `M3x8` from outer `FrontLimbHolder` face (head seated on `6061` at `n 12.5`, `5.0 mm` thread in `dia 2.5` pilot, tip at `n 4.5`, `1.65 mm` clear of straight limb / `2.205 / 2.052 mm` drawn Load/Preload). Cushion counterbore is gone; limb-side flat `29.66 mm2`. Use this screw/root as the as-is baseline.
- **Root Model & Alternatives:**
  - Extend `STR-10`'s two-support root model (do not invent an unrelated model). Give contact pressure + surface strain on both faces along root at brace, full draw, and rear stop, on **STR-03's picked build** (and `5 mm` / frozen build for comparison). Show discretization convergence.
  - Criterion: crown radius `< limb radius of curvature` AND long enough to span root rotation from brace to rear stop so contact never reaches the `R 1.0` blend.
  - Compare: retainer as drawn (`R 100`), tighter/longer crown (`R 100` down to `R 40`), larger end blend, compliant liner/tape, combinations — each machinable on Genmitsu 3030 with `>= 2 mm` end mill (describe machining). No invented clamp-edge fatigue allowable: report strain at last metal contact as a fraction of peak and note the coupon test that would settle it.
- **Tip Clamp (`LimbClamp`):**
  - Currently `5.0 mm` slot, zero clearance, sharp `6061` exit edges, `2.0 mm` walls. Size fit clearance on `5.0 mm` slot + radius on both exit edges; report contact stress at full draw and rear stop, and stress in `2.0 mm` walls.
- **Peak strain stays `<= 0.77 %`.** Label all numbers `simulated` / `assumed`.

## Superseded / Do Not Use
- Bare `FrontLimbHolder` edge bearing, flat retainer with `R 0.4` corners, `M3x6` screw sitting on TPU `0.50/0.52 mm` from limb, `5.10 mm` limb, `14.90 deg` angle, and Run 1 boilerplate.
