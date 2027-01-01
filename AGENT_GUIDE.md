# PX2 Digital Twin — Multi-Agent Collaboration Guide

This package unifies every PX2 engineering simulation in one canonical coordinate frame, typed Pydantic v2 contracts, and an auto-discovered plugin DAG.

## 1. Golden Rules
1. **Canonical Coordinate Frame (`B`):** All sims and UI panels operate in **Body frame `B`** (PX2 Load-config world, units `mm`, `N`, `MPa`, `deg`, `J`):
   - `+X`: forward (shooting direction; cams ~ `-69`, body front ~ `+0.1`, nut ~ `-186`, limb clamp ~ `-286`)
   - `+Y`: lateral (`+Y` = `LeftCam` / `Limb-1` side)
   - `+Z`: up (`rear slot z = 6.0`, `front slot z = 17.0`, `string centre z = 25.5`, `plates top z = 23.0`)
   - Never mix `P` (Preload, `x_B = x_P + 5.24` — applies only to old Run 1 reads before CAD-GND; since CAD-GND on 2026-12-04 PX2's Preload world sits at frame `B` like Load, offset 0, while `P_TO_B_X_OFFSET = 5.24` stays in `frames.py` for old snapshots), `N` (nut latch, `x_B = -185.99 - x_N`, `z_B = 17.0 + y_N`), or `C` (carriage local) inside sim outputs. Convert at boundaries using `px2_twin.core.frames`.
2. **Three-Layer State Separation:**
   - `CadSnapshot` (`data/cad_snapshots/`): read-only geometry exported from SolidWorks. CAD agents drop new versioned JSON snapshots here and never edit sim code.
   - `DesignSpec` (`data/presets/`): tunable engineering parameters & design limits.
   - `CalibrationData` (`data/test_data/`): physical measurements with provenance tags (`assumed`, `simulated`, `measured`).
3. **Never touch `Handoff_2026-11-29/` or SolidWorks files** from DigitalTwin tasks.

## 2. Adding a New Simulation Plugin
Two agents can build two separate sims with **zero file conflicts**:
1. Create a folder `px2_twin/sims/<your_sim>/` with `__init__.py`, `schema.py`, `sim.py`, and `test_sim.py`.
2. In `schema.py`, define a Pydantic `BaseModel` for your sim output (include `checks: list[CheckResult]` or return checks via the model/sim).
3. In `sim.py`, instantiate and export `SIM`:
   ```python
   from px2_twin.core.registry import SimModule
   from px2_twin.core.schema import CadSnapshot, CheckResult, DesignSpec

   class MySim(SimModule):
       name = "my_sim"
       label = "My Simulation"
       plane = "XZ"          # XY | XZ | Y | 3D | 0D
       version = "1.0.0"
       requires = ["draw_force"]
       OutputModel = MyOutput

       def run(self, design: DesignSpec, cad: CadSnapshot, upstream: dict) -> tuple[MyOutput, list[CheckResult]]:
           ...

   SIM = MySim()
   ```
4. `px2_twin.core.registry` auto-discovers every `px2_twin/sims/*/sim.py` exporting `SIM`, sorts the DAG topologically, wires it into `TwinEngine`, the CLI (`px2-twin run`), FastAPI (`/api/run`), and the Go/No-Go scorecard automatically.
5. Optional UI panel: add `px2_twin/web/panels/<your_sim>.js` exporting `render(ctx, result, cycleState)`.

## 3. Verification
Run the test files your change touches, within your prompt's time limit (invoke via `python.exe -m` because Windows Application Control blocks pip `.exe` shims). The orchestrator runs the full suite.
```powershell
C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe -m pytest -v <test files>
```
