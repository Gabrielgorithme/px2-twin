# Spec for CAD-SYNC: one tool, two ways to bring a SolidWorks change into the twin (cosmetic, or sim)

Added 2026-12-04 by the coordinator, from Gabriel: "We should have 2 ways to update: cosmetic only, and sim. For example when I touch up the SW manually I may add fillets to the IgliCoating, which is cosmetic only, and I will change the Tensioner to make it look better too, but that part will need to be validated again strength-wise."

Today a CAD change reaches the twin's 3D view only through TWIN-13's manual how-to (`docs/cad/TWIN-13_export.md`, about an hour as an agent task), and never reaches the simulations by itself: the sims read their own frame-B tables and presets, and `tools/drift.py` reports CAD-vs-preset mismatches. Build one command Gabriel can run himself after editing, with two modes.

## Mode 1, `cosmetic` (target: about 15 minutes, no agent needed)
1. Export (TWIN-13 steps 1-3, scripted): PX2 opened from disk in Load, `EditRebuild3`, rebuild errors compared with the last export's known list (a new error stops it), dated STEP copy, axle reference measured; nothing saved, CAD file list identical before/after. Drive SolidWorks over COM from Python (pywin32, the same calls GG-SolidWorks-MCP's `sw_helpers`/`cad_tools` use), so it runs from a terminal with SolidWorks open, or from an agent through sw_run_script.
2. Mesh set + part map (TWIN-13 steps 4-5) for the new export, the build mapped to it; quick viewer checks (frame check, residuals, pose check).
3. **The cosmetic guard (the point of the mode):** for every part that changed since the last export, compare what the sims depend on: the dimensions and points drift reads, and mass / volume / centre of gravity per part from CAD. Thresholds: mass change ≤ 1 % and no drift-read value outside its tolerance → cosmetic OK; otherwise **refuse** and print, in plain words, which part and value changed and which sims and checks depend on it ("Tensioner: mass 44.25 → 46.10 g (+4.2 %), root section changed: run `sim` mode").
4. Tests that a cosmetic update needs (line endings, part map, drift classification, the viewer's mesh checks) and a ready commit (or a clear "commit these files" list), so the run merges it like any task.

## Mode 2, `sim <part> [<part> ...]` (re-validation of the parts named, or of every part the guard flagged)
1. Everything in mode 1.
2. A **dependency registry** (`data/cad_sim_deps.json`, new): for each CAD part, the sims, effort rows and checks that use it, the values they read (drift keys, mass, sections), and the **re-validation recipe**: what to re-run and how. It's the heart of the tool, so fill it for every part a sim or check uses. Examples: Tensioner → TENS-ROOT2's FE on the new geometry (`docs/tens_root/` scripts, geometry from the new STEP through `geom_occ.py`, the 154 gr shot at E40, the rear stop, dry fire to the cam's EA limit, convergence < 5 %), its hand check, AS-SIZE's Tensioner rows, the twin's mass. IgliCoating → none (cosmetic: liner, no load model). Sliders → SLIDE-CHK's flank model and slider_beam. Cam → cam mass/inertia (TWIN-1C) and the cam FE rows. Parts with no recipe are reported as "no automatic re-validation: needs a task".
3. Runs the recipes for the parts concerned, updates the CAD-read values in the presets (with source and date), and prints a verdict table: part, check, before, after, margin, PASS/FAIL. A FAIL is stated plainly and nothing downstream is marked validated.
4. Anything that can't be re-validated automatically (a new feature the FE can't mesh, a part with no recipe) becomes a clear to-do line for a task.

## Deliverables
`tools/cad_sync.py` (`python -m tools.cad_sync cosmetic` / `sim Tensioner`), `data/cad_sim_deps.json`, `docs/cad/CAD_SYNC.md` (a short how-to for Gabriel, plain words, PowerShell commands), tests for the guard and the registry (a fake changed part must be refused in cosmetic mode). Demonstrate both modes on the current CAD: a cosmetic run (no change → PASS, the set unchanged), and a `sim Tensioner` dry run on TENS-ROOT2's geometry reproducing its margins within the FE's convergence.

## Rules
Read-only on the CAD (never save; `CloseAllDocuments(True)` after; the file-list check). NutV2 is frozen. SolidWorks one job at a time, the CAD toolbox, the three crash lessons (DESIGN_LOCK §6). FE runs under about 3 GB each. `docs/handoffs/CAD-SYNC.md` with `## Decisions`.

Note (2026-12-06): the last merge failure was test_px2ops_identity[powershell] FileNotFoundError — the merge runner's PATH, fixed in the launch. Re-check the branch against today's main, rerun your targeted tests, and change nothing else.
