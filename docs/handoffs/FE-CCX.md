# FE-CCX: CalculiX as the project's FE solver (tools/fe), cross-checks, stress on the twin's parts

## For Gabriel (plain)
- Agents now run real 3D FE with one call: `fe.solve(case)` meshes the part, solves on Winder with CalculiX, refines at
  the peak, checks the mesh, caches the result and prints ten lines. How-to: `docs/fe/CALCULIX.md` (one page).
- It matches textbook answers on both PCs: beam bending −0.8 %, stress around a hole +0.5 %, two steel parts pressed
  together −3.6 %.
- MID-BR's carriage-plate bridge as drawn is confirmed: 111 MPa in 3D vs 108 MPa in its 2D model (+3 %). With the
  stow groove cut, the 2D model misses the real problem: the thin wall left under the groove bends, and the stress
  piles up on the groove's sharp floor corner (over 6061's yield, and rising with every mesh refinement). A groove
  needs a rounded floor corner and its own 3D check.
- **MID-BR's pick holds (re-run 12-06 after its merge).** Both plates in 3D, tied at the front screws, with the groove
  exactly as MID-BR drew it (including its fin trim): 77 MPa at the governing cocking point, and at most 103 MPa on the
  groove floor's sharp edge at the finest mesh. MID-BR's design value is 148 MPa, so 7075 keeps a factor of at least
  4.4 there. **The fin trim is what makes it work.** Without it, the knife-edge fin tip reaches 357–404 MPa and keeps
  climbing as the mesh gets finer. The trim must be machined; it is not an optional refinement.
- The LimbClamp check (AS-SIZE-FE) changes its verdict. Same model in CalculiX: the same 347 MPa the old study called
  its governing stress. But that number sits one mesh element (0.1 mm) from a sharp inside corner at the blind end of
  the pin's half-bore, and it keeps rising as the mesh gets finer (275 → 408 → 632 MPa). The "margin 1.45" is
  therefore not a real margin: at the sharp corner the stress has no limit, and below a 0.2 mm mesh it passes 7075's
  yield. The real part will have the cutter's corner radius. That radius needs to be specified (≥ 0.2 mm was
  already advised) and checked in 3D. Also: with a real pin that can only push, the clamp tips over the pin's end
  (44.8 mm in the model). Neither model contains whatever really stops that tipping. Report only, nothing changed.
- **Incident (my fault, 12-05 23:51):** a cleanup command I typed by hand wiped `C:\PX2work` on Winder (about 11 GB).
  A `\f` in a Windows path became an invisible character that cmd read as a space. The coordinator reinstalled the
  solver. Whatever else was in that folder on Winder is gone unless you have a copy. The tool now refuses to delete
  anything on Winder except its own job folders, and a test checks that with the exact path that failed.

## What was built (tools/fe, in git)
| file | what |
|---|---|
| `api.py` | `solve(case, where="winder")`: mesh → .inp → ccx (Winder: copy in, run, copy back, clean up) → .frd/.dat → numpy; two-density check at the peak (3 solves), peak read inside `peak_in` and away from held faces, ten-line summary, logs in `log.txt`, cache by input hash (`C:\PX2work\fe_cache`), `background=True` with `progress.json`; `load(key)` reads a finished solve without re-solving |
| `case.py` | case dict, selectors (`plane`, `box`, `cyl`, `ball`; `body`, `normal`, `tol`, `centroid`), `fix` (also in cylindrical axes, `cyl=`: a two-way pin), `force`, `pressure`, `bearing`, `contact`, materials, cache key |
| `mesh.py` | gmsh → C3D10 (CalculiX node order: gmsh's last two mid-edge nodes swapped), boundary faces, nodal loads, a meshing memory watchdog (2.8 GB), retries when gmsh's 3D step fails silently |
| `ccx.py` | .inp writer (C3D10, sets, materials with optional `*PLASTIC`, `*BOUNDARY`, `*CLOAD`/`*DLOAD`, surface-to-surface contact with friction), local/Winder runner (peak memory and time), .frd/.dat readers, `remote_rmdir` (the only remote delete) |
| `twin.py` | twin parts as FE geometry (`{"part": node}` from the twin GLB, optional `"minus"` STL cut, `"also"`: more parts as more bodies), `describe`, `map_to_twin` → `data/fe_fields/<part>/` |
| `cases.py` | the three closed-form checks |
| `__main__.py` | CLI: `solve`, `map`, `describe`, `winder`; one-line errors, exit 2 |
| `test_fe.py` | 34 tests: closed forms on both machines (incl. two tied bars sharing a load, `fe.tie`, within 2 %), Lamé tube for the cylindrical holds (−0.0003 %), cache, one-line errors, delete guard (15 refused paths incl. the `\f` one), C3D10 interpolation exactness, the demo field |

Closed-form checks (simulated vs closed form), the same on msi and Winder:

| check | FE | closed form | diff | acceptance |
|---|---|---|---|---|
| cantilever 100×10×10 steel, 100 N, tip deflection | 0.19050 mm | 0.19196 mm (Timoshenko) | −0.76 % | — |
| Kirsch plate d/W 0.1, Kt (σxx at the hole / σ) | 3.047 (converged, 0.0 %) | 3.032 finite width (Heywood); 3.0 infinite | +0.5 %; +1.6 % | ≤ 3 % ✔ |
| Hertz cylinder R10 on a block, plane strain, peak contact pressure | 1202 MPa (a = 0.216 mm, ~3 elements) | 1246 MPa at the FE's own line load 423 N/mm | −3.6 % | ≤ 10 % ✔ |

## Cross-checks: in-house FE vs CalculiX (report only, no design change)
| study | point | in-house | CalculiX | diff | why | margin sign |
|---|---|---|---|---|---|---|
| MID-BR bridge, as drawn, L1 cocking at string_x −138.64 (171.4 N E40), share 1.0 bound, front free | bridge peak (−0.34, 12.1) | 107.6 MPa (2D LST, h0 0.2; 104.9 at 0.35) | 111.3 MPa at (−0.34, 4.16, 12.10), converged +3.5 % | +3.4 % | 3D through-thickness variation (peak at |y| 4.2 on a 4.0 plate) that a membrane averages | positive in both (u 0.39 / 0.40 of 276) |
| MID-BR bridge, groove 66.1 mm², same load | groove peak | 297.9 MPa at (1.25, 13.14), not converged (+12.8 % from h0 0.35) | ≥ 330 MPa along the groove floor's sharp edge (|y| 6.2, x 0.9–3.2, z 10.4–10.5), not converged: 212 → 232 → 350 MPa as h goes 0.39 → 0.20 → 0.10 (singular corner); 137–156 MPa at MID-BR's 2D peak spot | 2D under-reads the governing spot | the 1.3 mm web under the groove bends out of plane; its floor is a sharp internal corner in both models | negative in both (u 1.08 in 2D; > 1.2 in 3D at every mesh below 0.2 mm); no sign change |
| MID-BR, as drawn / groove, string_x −130.14 (140.7 N) | as above | — | 110.9 (+5.4 %) / 309.8 (+23 %) | — | — | as above |
| **MID-BR pick** (D1, merged 12-06): MidPlateV2 7075-T6 + OutPlateV2 6061-T6 tied at the two front screws (`fe.tie`, mean ring displacement = MID-BR's 2D tie), rear holes of both held, front rings held in y (MID-BR's 3D submodel boundary), L1 cocking string_x −130.14 (140.7 N E40), share 1.0; **groove 66.1 sweep, untrimmed** (the basis of MID-BR's design values) | fin tip on the groove floor (−7.74, \|y\| 6.17, 17.64) | 3D submodel 95.7 (h 0.40) → 113.8 (h 0.30), not converged; design 147.9 (× 1.3 notch allowance) | 109.7 (pass 1, local h ≈ 0.6) → 240.1 (h 0.185) → **356.9** (h 0.09), +33 % last step, NOT converged; front y free: 152.6 → 297.7 → 403.6 | same point; +0 to +15 % at the coarse mesh | knife-edge fin tip meeting the groove floor: a 3D corner, stronger than the 90° edge MID-BR's 1.3 allowance assumed (growth ×1.49 per halving vs its 1.14) | positive at L1 (455/404 = 1.13) but the 1.3 allowance does not bound it; this geometry is **not** what is drawn |
| same, **groove as drawn** (MID-BR `groove_outline.json`: sweep + fin trim + R1.1, 68.41 + 2.83 mm², cut 0.02 mm wide of the outline so no face lies on the slot flank; removes 193.9 mm³ vs 188.4 expected, +2.9 %) | reported peak: groove floor at the lower front flank (−3.09, \|y\| 6.46, 14.85) | design 147.9 (untrimmed, fin trim "not credited") | **76.8** (front y held) / **78.1** (y free): 71.0 → 73.5 → 76.8, +4.3 %, converged by the tool's 5 % rule | −48 % vs the design value | the trim removes the fin tip; the peak returns to the 2D "as drawn" spot (−3.07, 14.83) | positive: SF 5.8 on 455 |
| same, drawn groove, the floor's sharp edge at the upper flank (−11.1, 6.2, 19.1), refined by hand (tool's passes refine only at the reported peak) | groove floor edge | — | 74.3 (h ≈ 0.6) → 89.6 (h 0.15) → **102.7** (h 0.075): +15 % per halving, slowly singular (90° re-entrant edge, exponent ≈ 0.2) | −31 % vs 147.9 | a real cutter's floor corner caps it near these values; at this rate 147.9 needs an edge sharper than ≈ 0.01 mm | positive: SF ≥ 4.4 on 455 (MID-BR: 3.08) |
| AS-SIZE-FE LimbClamp 7075-T6, brace, 154 gr E40 (c), clamp 1985 N; like for like: rigid frictionless two-way pin (radial hold on the loaded arc 0–135°, z −17..−9.1, `fix(..., cyl=)`), same point holds | half-bore blind-end corner (governing) | 347.5 MPa at L2 (h 0.1), called "converged +4.6 %" | 275 → 408 → **632** MPa at local h 0.25 / 0.2 / 0.1 (+35 % last step, NOT converged); **347.0** at 0.1 mm above the corner edge, 274 at 0.2, 199 at 0.5 | 0.0 % at the same distance from the edge | sharp internal corner (CAD has no radius) next to the pin's end: singular. The in-house 347 is the value one 0.1 mm element from the edge, not a limit | **changes sign at the corner:** 1.45 in-house → 0.80 at h 0.1 and falling. No finite margin exists for a sharp corner; the governing number needs the real corner radius |
| same, tension wall as a plate (z −7..14.8) | wall band | 176.8 | 197.1 at its lower edge (z −6.7, in the bore end's gradient); 152 above z −6 | +11 % / −14 % | where the band's edge sits in the gradient; wall mesh 0.6 here vs 0.4 in-house | positive in both (2.85 / 2.55) |
| same, tab and wall root | below the blind end | 258.0 | 356.0 at (13.39, −6.52, −9.13), 0.03 mm from the held arc's end | +38 % | at the end of a rigid hold, a support artefact in both models | not comparable (support edge) |
| same, real steel pin in frictionless one-way contact (penalty 5 E, 1 increment) | whole clamp | — | **invalid:** the clamp tips about the pin's end, max displacement 44.8 mm (u_y −40.6 at z 22.6, +10.3 at z −17); 533 MPa at the corner, 12.3 GPa contact pressure | — | the limb's 720 N in y act about 14 mm above the pin's mid-length: a ~10 N·m couple about x. A pin that only pushes cannot react it with these supports. In-house, the two-way springs pull the clamp at one end of the pin | a support gap: what really stops the clamp tipping (its split face on the cam, the limb pocket, the spacer screws) is in neither model |

MID-BR's pick (merged 12-06: MidPlateV2 in 7075-T6, groove with fin trim, governing static SF 1.54 on the L4 bound,
fatigue SWT 1.93) **holds** on its governing L1 case, re-run in full 3D on Winder with both plates tied
(`docs/fe/crosscheck/mid_br.py pick / away / edge`, `mid_br_pick_results.json`). Like for like (untrimmed sweep),
CalculiX reproduces MID-BR's 3D number at a comparable mesh (109.7 vs 95.7–113.8 MPa, same point). But that point is
the fin tip, and it grows past the 1.3 allowance (357 MPa at h 0.09). With the groove as drawn, the fin tip is gone:
77–78 MPa at the reported peak and 103 MPa on the floor's sharp edge at h 0.075, both under the 147.9 design value. So
the design values are conservative for the drawn part, provided the fin trim (MID-BR D3) is cut. Front y held or free
moves the drawn peak by 1.7 % (negligible, checked); untrimmed, by 39 % at the coarse mesh. Not re-run: L3 handling and
L4 hand stowing (the governing SF 1.54), whose peaks may sit elsewhere. Scaling them by the L1 ratio (103/147.9 = 0.70)
would give L4 bound ≈ 205 MPa, SF ≈ 2.2 (estimate, assumed). The earlier "Mid alone, front free" rows above stay as
the bound they were.

Files: `docs/fe/crosscheck/mid_br.py` (+ `inputs/`, `mid_br_results.json`), `docs/fe/crosscheck/limb_clamp.py`
(+ `limb_clamp_rigidpin_results.json` like for like, `limb_clamp_results.json` one-way contact). Labels: stresses simulated; loads simulated (MID-BR / STR-08), share and supports assumed as in the original studies.

## Stress on the twin's parts (prepared, no viewer change)
`data/fe_fields/SliderBody_MidPlateV2/L1_cocking_string_x_-138_64_as_drawn.{vm,u}.f16` + `.json`: 2684 values each
(one per GLB vertex, GLB order, float16), allowable 276 MPa (6061-T6), `scales_linearly: true` (linear elastic, no
contact). Mapping check: the twin's governing peak is 109.4 MPa at the vertex nearest the FE peak (0.66 mm away, gap
0.00 mm), −1.7 % from the FE's 111.3 MPa; 225 vertices that coincide with FE nodes agree within 3.2 % (95 % within
0.6 %). The JSON also gives the part's highest vertex (253.9 MPa at a held rear hole, a support artefact) so the
stress-texture task can scale its colours on the governing peak.

## Lines for the coordinator to add (protected files: I may not edit them)
- `run2/DESIGN_LOCK.md` section 6 (or a new short section): "**FE:** new FE studies use `tools/fe` (CalculiX, Winder
  by default), how-to `docs/fe/CALCULIX.md`; in-house Python FE only for quick estimates."
- worker `CLAUDE.md`, section "How Run 2 works": "New FE studies use `tools/fe` (CalculiX, Winder by default; how-to
  `docs/fe/CALCULIX.md`); in-house Python FE only for quick estimates. Never send your own delete or `cd X && ...` to Winder."

## Decisions
1. **Kept the earlier session's five modules** (api, case, ccx, mesh, __init__) and fixed them in place, no
   rewrite. Bugs fixed: local runs went through `powershell` (not on PATH from Python; now psutil); scp read `C:` as a host
   (local side now a bare file name in the working folder); the Winder tar ran in the outer shell (`cmd /c cd X && tar`:
   now `tar -C`, one quoted command); PowerShell's empty ExitCode; the summary added reactions of sets that share edge
   nodes (now per set); a race in the background mode (the child could see its parent's pid as "running").
2. **Winder incident and guard (coordinator asked for both here):** my hand-typed debug command
   `"cmd /c \"rmdir /s /q C:\\PX2work\\fe_jobs\\dbg1 ...\""` lost a backslash on the way into Python. `\f` became a form
   feed, which cmd treats as a space, so `rmdir /s /q C:\PX2work` ran on Winder (~11.4 GB, 23:51). I reported it at once.
   The coordinator reinstalled ccx and is handling recovery with Gabriel. The guard: `ccx.remote_rmdir` is the only
   remote delete. It refuses anything but `C:\PX2work\fe_jobs\<letters, digits, _ ->` before any command is built, and
   passes the path quoted. Case names are limited to the same characters. Tests: 15 refused paths (the `\f` path,
   spaces, `&`, `..`, `.`, tab, other drives, `fe_jobs` itself) send nothing; a source test checks that no other line
   sends a delete. Later, cleaning up an interrupted job of mine, I used only that function and stopped only
   `ccx_dynamic.exe` started from `C:\PX2work\tools_ext\ccx_solver`. A stray `out.tgz` (4.3 MB, from the
   mis-scoped tar) landed in Winder's `C:\Users\gabri` and was removed. Since then, I put remote commands in files
   written with the file tool, never in shell heredocs.
3. **DESIGN_LOCK and CLAUDE.md lines not edited:** both are protected (`run2.py` blocks the merge if they change).
   The exact lines are above for the coordinator. Alternatives: edit them and fail the merge.
4. **Cache key includes the machine when it is not Winder:** a `where="local"` test is then a real local run and not
   Winder's cached result. Winder keys are unchanged.
5. **Twin parts are meshed from the twin's GLB (frame B), not from STEP:** the field must sit on the viewer's
   vertices, and every twin part is there in the right pose. The GLB is faceted (0.05 mm), so for parts: straight
   mid-edge nodes, curvature sizing off (it read every facet as a curve: 337k nodes instead of 69k), and no high-order
   optimiser (it aborted the process on facets). STEP and `py` geometry keep curved C3D10.
6. **Field check defined on the governing peak:** the part's highest vertex sits at a held hole (a support artefact).
   The check therefore uses the peak the solve reports (inside `peak_in`, away from held faces). "Within one element" means the
   twin's highest vertex near it is the vertex nearest to the FE peak; "matching points" are twin vertices within
   1 µm of an FE node (at 10 µm, points next to sharp gradients just outside the remeshed surface read up to 11.5 % off).
7. **Contact settings:** the default penalty is 20×E. Contact surfaces are limited to where parts can touch (the
   Hertz case with whole-face contact needed about 1.5 min per iteration and was stopped). LimbClamp: one increment and
   5×E after the 4-increment run chattered.
8. **Meshing memory:** the first MID-BR and LimbClamp meshes passed 3 GB on msi (curvature sizing on facets; 0.4 mm
   walls with 0.15 balls on the clamp) and were stopped. Meshing now stops itself at 2.8 GB with one line. The clamp
   walls are 0.6 mm and the convergence passes refine the peak to 0.1 mm (in-house L2: 0.1).
9. **Cross-checks chosen:** MID-BR (asked for) and AS-SIZE-FE's LimbClamp (a governing margin of 1.45 that rested on a
   rigid spring pin; CalculiX gives it a real pin in contact). STR-16 and TENS-ROOT were not re-run.

10. **LimbClamp like for like added (12-06):** the contact run (37 min on Winder) came back with the clamp tipping
   (44.8 mm), so it cannot be compared with anything. I added `fe.fix(..., cyl=[point, axis])` (ccx `*TRANSFORM`,
   radial-only hold = AS-SIZE-FE's rigid frictionless pin), checked it on a Lamé tube (−0.0003 %), and re-ran the
   in-house model exactly (6 min). Alternatives: guess a real anti-tipping support (not mine to invent; it changes
   the model, not the solver), or a third study (STR-16, TENS-ROOT: their custom loads would take the rest of the
   session). The contact run stays in the table as the finding that the supports are incomplete.
11. **Reading the singular corner:** the tool's convergence check flags it (+35 %). I report the value by distance from the
   corner edge (0.1 / 0.2 / 0.5 mm) rather than a single "peak", and the in-house 347 is matched at 0.1 mm. No
   corner radius was added to the geometry: that is the design's choice (report only).
12. **Winder cleanup this session:** stopping a mis-keyed re-run left one `ccx_dynamic.exe` (PID 17736, path
   `C:\PX2work\tools_ext\ccx_solver`, started 01:54 by me). I checked its path and start time, then stopped it, and
   removed my two job folders (`xc_limbclamp_brace_515552309` from the stopped session, `_518476471`) with
   `ccx.remote_rmdir` only, from a script file. `fe_jobs` is empty; `tools_ext` untouched. Nothing else on Winder was
   touched.

13. **MID-BR re-run after its merge (12-06):** built what it needed into tools/fe instead of a one-off: two twin parts
   as two bodies (`geometry={"part": A, "also": [{"part": B}]}`) and `fe.tie` (ccx `*EQUATION`, mean displacement of
   two face sets: MID-BR's 2D penalty tie), with a closed-form test (two tied bars share a load, within 2 % on both
   machines). Ran both the untrimmed sweep (MID-BR's design basis) and the groove as drawn, because the difference
   between them is the finding. Alternatives: re-run only the untrimmed case (it says the allowance fails, about a
   part that will not be made), or drive a submodel with MID-BR's 2D field (it would repeat its method, not check it).
14. **Two meshing failures turned into checks in `mesh.py`:** gmsh can mesh one body of two and leave the other empty
   with no error (now: one-line error and the existing retry), and a boolean cut can leave sliver facets that give a
   flat tetrahedron (ccx "nonpositive jacobian"; now caught before the solve with its location). For the drawn groove
   a 0.3 mm local size at that spot (−167, 3.5, 23, far from the bridge) meshes cleanly. The groove outline is cut
   0.02 mm wide (mitred) so that no face is coplanar with the slot flank.

## Not done / limits
- MID-BR's let-down rows, L3 handling and L4 hand-stowing cases were not re-run in 3D (L1 cocking, the case its 3D
  factor and allowance come from, was).
- The LimbClamp STEP is `OneDrive/PX2/STEP/LimbClamp.step` as of 12-04 17:42; AS-SIZE-FE used a copy exported at 04:33
  (after CAD-B). That copy is no longer on disk. The corner value one element away (347.0 vs 347.5) suggests the
  geometry is the same.
- LimbClamp with the real corner radius and the real anti-tipping support: not modelled (needs the CAD's radius and
  the assembly's reaction; a design/sizing follow-up, not this task).
