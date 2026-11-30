# Latch run files and visuals

Everything here reads the run files the Gate 3 driver saves. Start any new plot, video or analysis from `load.py`.

## Where the runs are

| Folder (under `audit_out/review_runs/`) | What | Made by |
|---|---|---|
| `corners/` | 66 one-at-a-time band ends (33 deviations × μ 0.05 / 0.30) | `gate3_tolerance.py corners` |
| `mc777/` | Monte Carlo, 300 as-built instances × μ 0.05 / 0.15 / 0.30 (seed 777) | `gate3_tolerance.py mc 300 777 … 0.05,0.15,0.30` |
| `r14/` | the 20 worst runs again, with the twin's half-step check on | `gate3_tolerance.py r14 20 …` |
| `fine/` | v3 nominal at the 3 μ; v3 nominal at μ 0.15 with 0.025 mm / 0.03125° steps; today's parts (`frozen_cad_nut_z16`) at μ 0.15 | `scratch/rv/fine_runs.py` (reviewer) |
| `*.jsonl` | one summary row per run (same as each file's `summary` plus `dev`) | the driver |
| `index.csv` | one row per run file: case, μ, perturbation, summary metrics, path | `load.py index` |

On Windows, the driver needs `scratch/rv/gate3_win.py` (it asks multiprocessing for `fork`).

## Run-file schema (`<case>_mu<μ>.json.gz`, gzip JSON, Frame B, mm / deg / N)

| Key | Content |
|---|---|
| `case`, `mu`, `frame` | name, friction, `"B (mm, deg)"` |
| `perturbation` | the as-built deviations (empty = nominal): `tol_ns_face_mm`, `tol_st_face_mm` (insert faces, + = proud), `tol_nose_dowel_B` / `tol_tail_dowel_B` [dx, dz], `tol_offset_mm` {nut, sear, trigger} (outline offset), `edge_break_mm`, `_piv` {nut, sear, trigger: [dx, dz]} (pivot shift incl. pin clearance) |
| `nominal_parameters` | generator parameters of the released spec (`trigger_v3_spec_B.json`) |
| `solver` | `latch_travel_step_mm`, `latch_trigger_step_deg`, `latch_convergence_check` |
| `latch_spec` | the preset's `latch` block as run (μ, nut pivot, spring torques, …) |
| `pivots_B` | resolved pivots {nut, sear, trigger} for this instance |
| `polygons_B_at_rest` | as-built outlines in B at sim angle 0: `nut`, `sear` (whole fork, side view), `trigger`, `sear_vs_nut` (the rings the nut meets: centre plate + cross dowel) |
| `frames[]` | every sim frame: `t_mm` (carriage travel), `phase` (`approach` → `rear_stop` → `pull_away` → `trigger_pull` → `fire`), `rear_pin_B`, `nut_deg`, `sear_deg`, `trigger_deg`, `string_B`, `holder` (`slider` / `nut` / `free`), `contact_ns_B`, `fn_ns_B` (unit normal), `N_ns_N`, `contact_st_B`, `fn_st_B`, `N_st_N`, `F_trigger_N` (pull at 38 mm). `null` = no contact |
| `trigger_curve[]` | per trigger step while held: `trigger_deg`, `sear_deg`, `nut_deg`, `N_ns_N`, `N_st_N`, `F_trigger_N`, `sear_held`, `neutral_deg` (hold angle, + = self-opening) |
| `summary` | `captured`, `released`, `break_deg`, `neutral_deg`, `pull_N`, `N_ns`, `N_st`, `max_interf_mm`, `interf_what`, `min_push_deg`, `th_rear` (nut overtravel at the rear stop), `at_latch` {ns: {nut, sear}, st: {sear, trigger}} contact-to-corner mm (st.trigger = R3), `checks` {id: {status, value}}, `solver`, and `R14` in r14 runs |

**Placing a part:** a part at sim angle `a` is its `polygons_B_at_rest` outline turned by **−a** about its pivot in B (`load.place`, same as the twin's `_place_b`). The carriage only translates: slider / closer / rear bushing = CAD snapshot outline (C frame) + `rear_pin_B` (`scene.carriage`). The midarm is posed from `rear_pin_B[0]` with the lever linkage (`scene.midarm`, same model as `envelope_check.py`).

## Files

| File | Use |
|---|---|
| `load.py` | `load_run(path)` → frames as numpy arrays, `pose(run, i)` → every outline at frame i, `index_runs(dir, csv)` |
| `scene.py` | material layers of the nominal parts (blade inserts, dowels, lock pin vs 7075 bodies) from the generator, carriage, midarm, frame plate |
| `style.py` | colours, MP4 writer (H.264 yuv420p via `imageio-ffmpeg`), GIF |
| `hero.py`, `ghosts.py`, `dashboard.py`, `before_after.py`, `scrubber.py` | the renders below |

Needs `matplotlib` and `imageio-ffmpeg` in the venv (`python.exe -m pip install --no-warn-script-location imageio-ffmpeg`). Run every command from `DigitalTwin/`.

## Renders (final picks in this folder, full set in `audit_out/viz/`)

The list with rebuild commands is at the end of `docs/trigger_v2/05_review.md`.
