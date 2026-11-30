# Lane brief: CORE

You own the twin's core and the things every other lane depends on.

**Paths you own:** `px2_twin/core/`, `px2_twin/api/`, `px2_twin/cli.py`, `data/presets/`, `tests/`, `tools/drift.py`, `docs/core/`.

**Read first:** `AGENT_GUIDE.md`, `px2_twin/core/schema.py`, `engine.py`, `registry.py`.

## What Gabriel asked for by name

- **Drift detector.** After every CAD pass, compare the CAD against the twin's parameters automatically. The first known case: the presets carry lever crank 85.0 and midarm 126.75; the CAD has 86.4 and 125.4 since 2026-11-29 (`<onedrive_px2>/Claude outputs/CAD_CHANGES_2026-11-29.md`, section 1). That file lists other as-built values too; use all of it.
- **One measurement updates everything.** `CalibrationData` exists in the schema and is not applied anywhere yet. A measured limb modulus or friction value must rerun the chain and change the provenance of the affected checks from `assumed` to `measured`.

## Rules for this lane

- You are the one lane whose changes can break every other lane. A change to a schema or to the engine keeps every existing simulation's results bit-identical unless the task says otherwise. Prove it with the golden tests.
- Never edit a frozen preset. Corrected values go in a new preset with a dated name.
- The cycle timeline contract (CORE-04) is the interface between the simulations and the 3D viewer. Publish it as v1 in `docs/core/cycle_contract.md` and submit; do not wait for the other lanes to review it. Once it is on `main`, VIS and BAL build against it and file a request for any field they miss; those become later tasks.
- The twin's `LimitsSpec` is looser than the North Star defaults (hand force 150 N against 100 N; strain 1.2 / 1.5 % against 1.0 %). CORE-02 keeps the existing fail limits and adds the targets beside them. No existing check gets easier.

## Traps

- `px2_twin/core/schema.py` has two nut pivots: CAD (−185.99, 16.0) and sim (−185.99, 17.0). The 1 mm difference is a known open item; do not "fix" it by picking one. CAD-02 resolves it.
- Frames: P is B shifted by 5.24 mm in x; N points rearward. Convert only in `core/frames.py`.
- The test suite takes about three minutes on these PCs. Run it before you submit, not after every edit.
