# Spec for TWIN-PLAN: plan the full 3D digital twin (load and shoot, every force shown, parts coloured by effort)

Added 2026-12-03 22:20 by the coordinator. Gabriel's words (going to sleep): "start the next step which will be: moving towards a visually cool full 3D digital twin that simulates the crossbow using the different sims together; loading and shooting with all the forces displaying, components changing colors with effort, variable bolt weight etc; a full digital twin."

The current goal (DESIGN_LOCK section 0): a 3D digital twin with plenty of important simulations, all correct, components optimised and ready to manufacture.

This is a **planning** task (Fable 5.2, method work). Opus workers build what it plans, through the queue, starting tonight if possible.

## What exists (survey it; don't assume)
- `px2_twin/`:
  - `core`;
  - `sims`: draw_force, shot_energy, shot_dynamics, bolt, latch_contact, carriage_statics, slider_beam, stow_kinematics, string_opt;
  - `api/server.py`;
  - `web/`: index.html, app.js, `3d/`, `panels/`, view_switch.js.
  - Tests are in `tests/`; presets and baselines are in `data/`.
- The handoffs in `docs/handoffs/` hold the validated numbers: STR-03 (picked build), BAL-04 (after-shot and dry fire), AS-SIZE (part sizing and allowables), TRIG-* (latch), TENS-OPT (cable anchor, in progress).
- The CAD: `C:\Users\gabri\OneDrive\PX2\Assemblies\PX2.SLDASM`, frame B. Configurations are Preload (brace) and Load (full draw). CAD tasks are still changing parts (CAD-A3, CAD-D4, CAD-R, CAD-Z are queued), so any geometry pipeline must be re-runnable. SolidWorks is one job at a time and the CAD queue holds it; plan SolidWorks exports as one small, late, re-runnable task.

## Questions the plan answers
1. **What the 3D twin shows and does:**
   - loading: brace to full draw, the latch engaging;
   - shooting: release, power stroke, bolt launch and exit, after-shot;
   - dry fire as a mode.
   Then:
   - force arrows (string, cables, limb tips, axles, nut and sear, hand);
   - each part coloured by effort (utilisation = stress / allowable from AS-SIZE and the handoffs, with a legend);
   - bolt mass as a slider that re-runs the shot;
   - read-outs: draw force, stored energy, bolt speed, efficiency, peak loads, margins.
2. **How the sims combine:** which sim supplies which state over time. Coupling is a time-indexed state: cam angle, limb tip, string path, forces. Which results are pre-computed tables and which run live. What's missing to make one continuous load-and-shoot sequence. **The viewer shows the validated sims; it is not a new physics engine.** Plan a consistency test: the viewer's numbers match the sims' and presets' outputs.
3. **Geometry:** how the 3D parts get into the viewer.
   - Check what `web/3d` already uses.
   - Compare: SolidWorks export per part (STL or glTF in frame B, one late task), STEP converted in Python (only if a library already in the `px2-twin` venv can do it), or simple parametric shapes for the moving parts. Recommend one, with a simple or cheap option next to it.
   - Map each CAD part to a sim body, and say how the parts move in each pose (cam rotation, limb bending as a deformed mesh or as segments).
4. **"Effort" per part:** which number per part. Where it comes from (sim stress, a hand formula from AS-SIZE, FE results scaled with load). Which parts have no stress model yet, and the cheapest correct way to add one. **Never invent a stress:** a part with no model shows grey with "no model", not a guessed colour.
5. **Tech:**
   - Build on the existing web app.
   - New dependencies only if needed: list them (name, size, why); the coordinator decides.
   - It runs locally (and can be reached through the existing dashboard tunnel later); nothing is published.
   - Performance on his PC, and a phone view if cheap.

## Output
`docs/handoffs/TWIN-PLAN.md`:
1. The plan in plain words. Gabriel reads it in the morning: half a page, with what he'll see at each milestone.
2. The architecture: data flow from the sims to the time-indexed state, the viewer, and the tests.
3. **Ready-to-queue task specs:** for each task, an ID (`TWIN-<n>`), title, tier, needs_sw, deps, tests, acceptance lines and spec text. Requirements:
   - each is sized for one Opus worker session (1–3 h);
   - non-SolidWorks tasks first, so they can run in parallel tonight;
   - at most one small SolidWorks task, late, after CAD-R;
   - also write them as JSON in `docs/handoffs/TWIN-PLAN_tasks.json`, matching the shape of `run2/QUEUE.json` task entries, so the coordinator can add them directly.
4. The risks, what's missing (sims or data that don't exist yet), and `## Decisions`.

## Rules
- Read-only on the code apart from the two output files. Run whatever you need to understand the code (the web app, tests), but change nothing else.
- Every existing function and test is kept.
- Touch nothing outside `C:\PX2work` and the OneDrive PX2 folder; nothing published, nothing downloaded.
