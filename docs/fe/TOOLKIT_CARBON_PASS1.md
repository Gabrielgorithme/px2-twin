# `tools/fe/` Carbon High Pass #1 — Toolkit Upgrade Note

Upgrades landed on `carbon/fe-toolkit` for the follow-up `FE-CAM`, `FE-BOW`, `FE-TRIG`, and `FE-COCK` passes. All public signatures and existing `fe_cache` keys remain 100 % backward-compatible.

## 1. Per-Fix Reaction Audit & Single-Node Kinematic Stabilizers (`FE-BOW`)
- `fe.solve()` deduplicates shared constraint nodes (`FIXALL`), strips CalculiX free-DOF load echoes on symmetry edges, and populates `r.reaction_audit` (`per_fix` `[Fx, Fy, Fz]`, `mag_N`, `pct_of_applied`, `stabilizer`, `n_nodes`, `equilibrium_error_pct`, `equilibrium_ok`, `leaking_stabilizers`).
- Loud `WARNING` lines print in `r.summary` (and `r.warnings`) if total reaction deviates from applied resultant by `> 2 %` OR any stabilizer (`stabilizer=True` on `fe.fix`, or auxiliary `fe.point` / `fe.ball` restraints alongside primary supports/contacts) carries `> 2 %` of applied load.
- Use `fe.point([x, y, z], body=0)`, `fe.stabilize([x, y, z], "z", body=0)`, or `fe.stabilize_321(p1, p2, p3, body=0)` for 1-node weak restraints instead of multi-mm `fe.ball` patches.

## 2. Asymmetric Partial-Arc `fe.bearing()` & `fe.force()` Verification (`FE-TRIG`)
- `fe.bearing()` solves a convex Winkler normal-pressure equilibrium (`p_k = max(-n_k . a, 0) >= 0`, strictly compressive normal tractions `-p_k n_k`) when the selected surface is an asymmetric partial cylindrical arc, matching the requested 3D resultant `F` without transverse drift while remaining bit-identical on symmetric bores.
- Both `fe.bearing()` and `fe.force()` verify the integrated C3D10 nodal resultant against `F` during `.inp` generation and fail loudly with a one-line `FEError` if magnitude error `> 1 %` or direction error `> 1 deg`.

## 3. `peak_in` Blind-Spot & Fake-Convergence Guards (`FE-TRIG`, `FE-CAM`)
- Whenever `peak_in` is set, `fe.solve()` also computes `r.unmasked_peak` on the governing body (`vm`, `at`, `in_peak_in`, `dist_to_clamp_mm`, `dist_to_contact_mm`), prints an `unmasked` summary line, and emits a loud `WARNING` if an unmasked interior peak outside `peak_in` exceeds `r.peak_vm`.
- `converge=True` verifies local tet/node count growth and `>= 10 %` local edge-length reduction near `peak_at`; if `h_peak` is masked by a coarser/equal `refine` or `fields` lock, `r.converged` is forced `False` with a loud `WARNING`.
- Multi-spot two-mesh scripts can call `fe.check_convergence(r_coarse, r_fine, at=spot_B, tol_pct=5.0)`, which raises `FEError` if cache keys match or local element counts/sizes did not strictly refine.

## 4. First-Class `not_converged` Masking (`FE-BOW`, `FE-TRIG`)
- `fe.mask_not_converged(X, not_converged, mirror_y=...)` and `fe.map_to_twin(..., not_converged=...)` cleanly mask explicit `vertices` or `(at_B, radius_mm)` singular regions (auto-mirroring `at_B[1] -> -at_B[1]` when `mirror_y=True`) out of `governing_peak` and `check` while keeping `peak_within_one_element` (`peak_gap <= h_peak`) 100 % strict with zero 4 mm fallback hacks.
- Passing `not_converged` in `case` to `fe.solve()` also masks sharp corners during `converge=True` so mesh refinement targets the true governing fillet and records `[coarse, mid, fine]` `values_MPa` automatically.
- `fe.export_all` now detects `not_converged` edits in `data/fe_fields/manifest.json` automatically without `--force`.

## 5. Multi-Part Checkpointing & Stable `py` Cache Keys (`FE-CAM`, `FE-COCK`)
- `fe.case_key(case)` and `fe.is_cached(case_or_key)` inspect `fe_cache` without meshing.
- `geometry={"py": "mod:fn", "cache_tag": "part_v1"}` pins the geometry hash to `cache_tag` + `args` so editing post-processing code in the same Python file never invalidates finished Winder solves.
- `fe.checkpoint_solve(ckpt_path, slot, case, post_fn=...)` persists each finished Winder solve + extracted spot stresses atomically to LF JSON and runs `gc.collect()` between parts to stay well below MSI's 2.8 GB RAM cap.
