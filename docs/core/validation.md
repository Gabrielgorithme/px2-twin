# Validation registry and aggregation gate (CORE-05)

`data/validation.json` says, for every simulation in the engine, which passed audit covers each file of its code and which CAD that audit ran on. `px2_twin/core/validation.py` compares it with the files on disk and the CAD of a run, and gives each sim a flag. The gate is open only when every sim in the run carries its audited code on its audited CAD, and so do all its upstream sims (NORTH_STAR section 2: subsystems are aggregated into the showcase only after their audits).

**Wording.** NORTH_STAR reserves "validated" for physical tests. The board named the file `validation.json`; inside it and in every flag the word is "audited". Nothing here is a physical validation.

## Flags

| Field | Meaning |
|---|---|
| `status` | `audited`: every code file of the sim has the bytes a passed audit saw, and the CAD is the one it ran on. `changed`: at least one difference, listed in `reasons`. `unaudited`: no passed audit covers the sim. |
| `audit_current` | `status == "audited"` |
| `chain_current` | `audit_current` and every upstream sim (`requires`, transitively) chain-current. The viewer badges on this one. |
| `upstream_not_current` | the upstream sims that break the chain |
| `audits` | the audits that cover the sim, **newest merge first** (`seed`, `record` and the report alike): task, PASS audit report, audited commit (the branch tip the auditor checked), merge commit (`null` only for the audit recorded inside the current merge), `credited_by` (why it covers the sim, see below) |
| `imported_code` | the `px2_twin` files outside the package that count as the sim's code (see below) |
| `whole_package_one_audit` | false when the files come from several audits merged together |
| `gate.open`, `gate.blocking` | aggregation gate over the sims of the run |

## What counts as the code of a sim

1. **Its package**: every file under `px2_twin/sims/<sim>/` (Python, data tables such as `moving_masses_v1.json`, tests), except `__pycache__`, `*.pyc` and dot-folders, compared by sha256 of the bytes. The repository stores bytes as-is (`.gitattributes * -text`), so disk bytes equal git blobs; a CRLF rewrite is a change. Uncommitted edits count.
2. **The modules it imports** (`code_closure`): starting from the package's non-test `.py` files, every `px2_twin` module named by an `import` (module level or inside a function, relative imports resolved), followed transitively, with the parent `__init__.py` files. Static (AST), so a new import shows up as `added since the audit` without anyone updating a list.
3. **The CAD loader**, `px2_twin/core/cad_import.py` and what it imports (`core/frames.py`), for every sim: it builds the `CadSnapshot` that the engine and the API hand to each sim, so a change in how a snapshot file is read changes every sim's input even when the file does not change.

Not followed and not counted:

- **Upstream sims' packages** (`requires`, transitively). `chain_current` covers them: an upstream sim whose code changes is itself `changed`, and every sim downstream loses `chain_current`. A sim imported *without* a `requires` edge is counted as code.
- **Interface modules** (`CORE_INTERFACE`), each with its reason:

| Module | Why it is outside the fingerprint |
|---|---|
| `core/schema.py` | pydantic models (DesignSpec, CadSnapshot, CheckResult) and their defaults; every sim imports it for types and most CORE tasks change it |
| `core/registry.py` | SimModule base class, discovery and DAG order; computes no number |
| `core/engine.py` | orchestration and `load_preset`; sims import it only inside CLI/study helpers (shot_energy `masses.main`, `study._setup`), never in `SIM.run` |
| `core/paths.py` | folder constants; the CAD files a sim reads are fingerprinted by `CAD_INPUTS` |

Today (2026-12-01) this gives: draw_force `core/sections.py` (limb second moment), `core/cad_import.py`, `core/frames.py` and the three package `__init__.py` files; every other engine sim the same without `sections.py` (stow_kinematics and latch_contact import `frames.py` directly as well). `python -m px2_twin.core.validation status --json` lists them under `imported_code`.

## What counts as the CAD

The engine's `CadSnapshot` (id and sha256 of `data/cad_snapshots/<id>.json`; a run on another snapshot, a changed file, or a snapshot edited in memory all count), plus the CAD files a sim reads directly, by pattern (`CAD_INPUTS` in `validation.py`): latch_contact reads `2026-12-01_asbuilt.json` and `trigger_v3_*.json`; stow_kinematics (its independent check `independent.py`/`stops.py`/`asbuilt_plate.py`, not the engine `sim.py`) reads `2026-11-29_baseline.json`, `2026-12-01_asbuilt.json`, `2026-12-01_asbuilt_2.json` and `cad_exports/2026-12-01_CAD-09_raw/part2_PlateSliderV3.json`; shot_energy reads the newest `data/cad_exports/<id>/` that holds `mass_properties.json`: `mass_properties.json`, `groups.json`, `transforms.json`, and the binary STL meshes that `transforms.json` names (limb and limb clamps, in `masses.py` `_mesh_xy_load`; they set `limb_tip_rigid_length`). Because those mesh paths come from data, the pattern covers every file at any depth in every export folder that holds `mass_properties.json` (`data/cad_exports/*{mass_properties.json}/**`, audit CORE-05.2 finding 1); folders without it (raw dumps, `tools/`) are never picked by `cad_export="auto"` and are left out. An edited, added or removed file there, or a new export that would become the newest, makes shot_energy `changed` until it is re-audited on it. Pattern forms: `a/*.json` matches at that depth only (a `*` never crosses `/`); `a/*/**` every file below each matching folder; `a/*{marker}/**` the same, only for folders that hold `marker` directly. A new sim that reads a CAD file directly must be added to `CAD_INPUTS` by request to CORE. Every audit so far ran on `2026-11-29_baseline`, the only file that loads as a `CadSnapshot`; the registry records that with basis `assumed`.

## Which audit covers a sim (`credits`)

A task that is `done`, merged, and whose last `ops/audits/<task>.<n>.md` starts with PASS covers a sim when either:

- its board entry lists the sim in `audits_sims` (`credited_by: "board audits_sims"`): the way to re-audit a sim without changing its package, e.g. after a change to `core/sections.py` or `core/cad_import.py`; or
- its **own** branch changes touch the sim package **and** its lane owns that package in `BOARD.json` (`lanes.<lane>.owns`) (`credited_by: "lane <X> owns the package"`). Own changes are `git diff <merge-base(main before the merge, audited commit)> <audited commit>`: diffing main against the audited commit directly would count main's own changes made after the branch was cut (audit CORE-05.1 finding 1: CORE-19 and BAL-02 were credited that way for packages they never changed).

A task of another lane that edits a sim file (a hook, a comment) is not an audit of that sim; the file then reads "not covered" and the sim `changed` until the owning lane's audit or an `audits_sims` task covers it. A change by any task to an imported module (e.g. CORE changing `sections.py`) likewise leaves the sim `changed` until it is re-audited.

Each code file is attributed to the newest covering audit whose audited commit has the file's current bytes. A covering audit thus vouches for the whole package and its imported modules as they were at its commit, including files its branch did not change (the auditor reran the sim on them). A file with no such audit gets `sha256: null`.

## What the flag does not see

- **A result-changing edit to an interface module** (`schema.py` defaults, how `engine.py` passes data, `registry.py`, `paths.py`). The golden tests do not close this gap: `tests/test_golden.py` checks with tolerances (±5 N, ±8 N, ±0.3 J, ±0.5 J, a 15–18 MPa band), not bit-identity. What does: the CORE lane rule (results bit-identical unless the task says otherwise), proved per task with `docs/core/check_presets_bit_identical.py` (sha256 of every preset's full result, before and after). A CORE task that does change results there must say so; the supervisor then opens re-audit tasks with `audits_sims`.
- **Upstream results after an upstream re-audit.** When draw_force changes and is re-audited, its downstream sims stay `chain_current` although their numbers moved with it. The chain says "every sim on the path passed an audit of its current code", not "these downstream numbers were reviewed".
- **The preset and design overrides.** A sim audited on the frozen presets reads `audited` at any preset (audit CORE-05.1, O2). The badge means the code and CAD, not the numbers at this preset.
- **A measured calibration** (`calibration` in `POST /api/run` and `/api/cycle`, CORE-03). Like the preset and the overrides, it changes the numbers without changing the flag (audit CORE-05.3, O2). The flag still means the code and CAD that were audited; the provenance of the calibrated checks (`measured`) is carried by the result, not by this flag.
- **Data files outside the package and the CAD folders.** A sim that reads another lane's output file is fingerprinted neither by its code nor by `CAD_INPUTS`. Known case (CORE-37, 2026-12-02): `bolt` (`design.STR11_METRICS`) reads `docs/strings/cad_string_path_metrics.json` (latched string strain and z, STR-11); a change to that file changes bolt results without changing the flag. Files inside the package (`bolts_v1.json`) are covered as code.
- **Imports by string** (`importlib.import_module("px2_twin...")` with a computed name). None in the sims today.
- **CAD files read under a path not in `CAD_INPUTS`.** `test_cad_inputs_cover_the_cad_files_sims_name` scans the sims' non-test code for `cad_snapshots`/`cad_exports` strings and folder constants, and fails if a sim names them without any entry. It checks that an entry exists, not that the entry covers every file: a path built from data (the meshes named in `transforms.json`) is invisible to a code scan. That is why shot_energy's entry takes whole export folders, and why `test_real_registry_covers_every_mesh_shot_energy_names` reads `transforms.json` and checks that every mesh it names is in the registry. A latch `profile_spec_file` override that names a snapshot outside `trigger_v3_*` is not covered either (falls under the preset and overrides limit above).

## How the registry is kept

- `python -m px2_twin.core.validation seed` rebuilds it from `ops/state/*.json` (state `done`, with the audited commit), `ops/audits/<task>.<n>.md` (last report `PASS`), `ops/BOARD.json` (lanes and `audits_sims`) and git (task merges on the first-parent line of the ref first, then the rest of the graph, so a task branch also sees the merges its `merge origin/main` brought in). `seed --check` tells whether the file on disk matches. About 18–20 s on Winder.
- `python -m px2_twin.core.validation record --task <ID> --commit <sha>` adds one audit to the sims `credits` accepts; it goes first in `audits`. `--sims a,b` forces the sims (tests, manual repair); the next `seed` keeps only what the board and the branch support.
- `px2ops.py merge-audited` runs `seed` (picks up every task already done) and then `record --at-merge` for the task being merged, inside each merge, and amends the merge commit, so `main` carries an up-to-date registry. If it fails, the merge goes on, the registry stays as it was (the sims the task changed then read `changed`, the safe side) and an `info` event is written.
- `python -m px2_twin.core.validation status` prints the table.

## Where to read it

- Python: `TwinEngine().validation(cad=load_snapshot(...), targets=None)` returns a `ValidationReport`. It reads files only; it runs no sim (about 0.1 s on Winder).
- HTTP: `GET /api/validation?cad_snapshot=<id>`; `POST /api/run` returns it under `validation` (for the run's targets and CAD); `POST /api/cycle` under `validation` (contract 1.1.0).

## State on 2026-12-01 at task/CORE-05 (origin/main 7519c83 merged)

| sim | status | chain | audits covering the code (newest first) |
|---|---|---|---|
| draw_force | audited | current | STR-10 |
| carriage_statics | unaudited | not current | none (owner STR) |
| stow_kinematics | audited | current | STOW-01 |
| slider_beam | unaudited | not current | none (owner CORE) |
| latch_contact | audited | current | TRIG-11 |
| shot_energy | audited | current | BAL-02 |

Gate: closed, blocking carriage_statics, slider_beam. Reproduce: `python -m px2_twin.core.validation status`.
