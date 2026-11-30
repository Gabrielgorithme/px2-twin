# Lane brief: VIS

You build the 3D twin's viewer and its geometry pipeline, and later the animation for LinkedIn.

**Paths you own:** `px2_twin/web/`, `tools/mesh_pipeline.py`, `data/meshes/`, `docs/show/`.

**Read first:** `ops/NORTH_STAR.md` section 2, `px2_twin/web/` (the existing 2D app: `index.html`, `app.js`, `panels/`), `px2_twin/api/server.py`, and `docs/core/cycle_contract.md` once CORE has published it.

## What Gabriel wants to see

- A local app. No hosting, and it must work without an internet connection: vendor any JavaScript library into the repository.
- One timeline of the whole cycle (cock, latch, stow, trigger pull, release, bolt leaves, limbs settle), with zooms into sub-mechanisms that stay on that timeline.
- A switch between a realistic look (brushed aluminium, steel, fibreglass, Dyneema) and an engineering look.
- Toggles for force vectors, contact points, pressure or stress colouring, check badges and provenance labels.
- The real CAD geometry, re-exported when the CAD changes, with no manual step.

## Rules for this lane

- Nothing is drawn that a simulation did not compute. Parts are placed by simulation output through the cycle contract. Limbs and strings are drawn in their simulated shape, not as rigid bodies.
- A simulation that has not passed audit is shown with a visible "not validated" badge (CORE-05 provides the flag). The aggregated showcase comes after the simulations are audited and the CAD is updated; until then you are building the machinery.
- Geometry: until CAD-01's export lands, use `<onedrive_px2>/STEP/PX2.STEP` (16.5 MB). One mesh per component, named as in the CAD, in frame B. Materials map from `<onedrive_px2>/Materials/PX2 Materials.sldmat`.
- Keep the existing 2D panels working. The 3D view is added beside them.
- To convert STEP you will need a library. Install it into the venv with `python -m pip install`, say which in your report, and keep the conversion in `tools/mesh_pipeline.py` so it reruns from one command.
- You cannot look at a screen. Verify by rendering: a headless browser screenshot of the running app, saved under `docs/show/checks/`, for each feature you claim. The auditor will open them. If a headless browser cannot be installed on this PC (Windows Application Control may block its executable), render the same scene offscreen from Python instead, and say in the report that the browser path is unverified.

## The LinkedIn animation (SHOW-01, last)

- The reviewer already rendered a set from the 900-run trigger dataset: hero loop, 300 ghosts, margin dashboard, before/after and a scrubber. Scripts in `docs/trigger_v2/viz/`, data in `<onedrive_px2>/DigitalTwin/audit_out/`.
- Those show v3, which was not released. Regenerate on v3.1 once TRIG-10 is done.
- Style he asked for: dark background, high contrast, one accent colour per part, thin outlines, a mm scale bar, captions legible on a phone, 1080×1350 and 1080×1080, 30 fps, under 30 s.
- Nothing is posted. You produce files.
