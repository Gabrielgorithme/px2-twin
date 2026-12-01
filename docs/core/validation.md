# Validation registry and aggregation gate (CORE-05)

`data/validation.json` says, for every simulation in the engine, which passed audit covers each of its files and which CAD that audit ran on. `px2_twin/core/validation.py` compares it with the files on disk and the CAD of a run, and gives each sim a flag. The gate is open only when every sim in the run carries its audited code on its audited CAD, and so do all its upstream sims (NORTH_STAR section 2: subsystems are aggregated into the showcase only after their audits).

**Wording.** NORTH_STAR reserves "validated" for physical tests. The board named the file `validation.json`; inside it and in every flag the word is "audited". Nothing here is a physical validation.

## Flags

| Field | Meaning |
|---|---|
| `status` | `audited`: every file of the sim package has the bytes a passed audit saw, and the CAD is the one it ran on. `changed`: at least one difference, listed in `reasons`. `unaudited`: no passed audit has covered the package. |
| `audit_current` | `status == "audited"` |
| `chain_current` | `audit_current` and every upstream sim (`requires`, transitively) chain-current. The viewer badges on this one. |
| `upstream_not_current` | the upstream sims that break the chain |
| `audits` | task, PASS audit report, audited commit (the branch tip the auditor checked), merge commit |
| `whole_package_one_audit` | false when the files come from several audits merged together (e.g. latch_contact: TRIG-16 and TRIG-18 changed different files; neither auditor saw the merged package as a whole) |
| `gate.open`, `gate.blocking` | aggregation gate over the sims of the run |

## What counts as code and as CAD

- **Code**: every file under `px2_twin/sims/<sim>/` (Python, data tables such as `moving_masses_v1.json`, tests), except `__pycache__`, `*.pyc` and dot-folders, compared by sha256 of the bytes. The repository stores bytes as-is (`.gitattributes * -text`), so disk bytes equal git blobs; a CRLF rewrite is a change. Uncommitted edits count.
- **Not code of the sim**: `px2_twin/core/`. Core changes are audited in their own tasks and must keep every sim's results bit-identical (CORE lane rule, golden tests and `docs/core/check_presets_bit_identical.py`). A core change that is not bit-identical is not caught by this flag; it is caught by the golden tests. Imports between sims are covered by the chain flag (an upstream sim's code is checked as that sim).
- **CAD**: the engine's `CadSnapshot` (id and sha256 of `data/cad_snapshots/<id>.json`; a run on another snapshot, a changed file, or a snapshot edited in memory all count), plus the CAD files a sim reads directly, by pattern (`CAD_INPUTS` in `validation.py`): latch_contact reads `2026-12-01_asbuilt.json` and `trigger_v3_*.json`; shot_energy reads the newest `data/cad_exports/*/` (`mass_properties.json`, `groups.json`, `transforms.json`). A new CAD export therefore makes shot_energy `changed` until it is re-audited on it. A new sim that reads a CAD file directly must be added to `CAD_INPUTS` by request to CORE.
- Every audit so far ran on `2026-11-29_baseline`, the only file that loads as a `CadSnapshot`; the registry records that with basis `assumed`.

## How the registry is kept

- `python -m px2_twin.core.validation seed` rebuilds it from `ops/state/*.json` (state `done`, with the audited commit), `ops/audits/<task>.<n>.md` (last report `PASS`) and git. A file is attributed to the newest merged audit whose branch changed the sim package and whose audited commit has the file's current bytes; a file with no such audit gets `sha256: null` (not covered). `seed --check` tells whether the file on disk matches.
- `python -m px2_twin.core.validation record --task <ID> --commit <sha>` adds one audit. `px2ops.py merge-audited` runs `seed` (picks up every task already done) and then `record --at-merge` for the task being merged, inside each merge, and amends the merge commit, so `main` carries an up-to-date registry. If it fails, the merge goes on, the registry stays as it was (the sims the task changed then read `changed`, the safe side) and an `info` event is written.
- `python -m px2_twin.core.validation status` prints the table.

## Where to read it

- Python: `TwinEngine().validation(cad=load_snapshot(...), targets=None)` returns a `ValidationReport`. It reads files only; it runs no sim.
- HTTP: `GET /api/validation?cad_snapshot=<id>`; `POST /api/run` returns it under `validation` (for the run's targets and CAD); `POST /api/cycle` under `validation` (contract 1.1.0).

## State on 2026-12-01 at the cut of task/CORE-05 (origin/main 0be01a0)

| sim | status | chain | audits covering the files |
|---|---|---|---|
| draw_force | audited | current | STR-11, BAL-02 |
| carriage_statics | unaudited | not current | none since the bootstrap import |
| stow_kinematics | unaudited | not current | none (STOW-01 in progress) |
| slider_beam | unaudited | not current | none |
| latch_contact | audited | not current (upstream stow_kinematics) | TRIG-18, TRIG-16, CORE-19 |
| shot_energy | audited | not current (upstream latch_contact, stow_kinematics) | BAL-02 |

Gate: closed, blocking carriage_statics, stow_kinematics, slider_beam, latch_contact, shot_energy. Reproduce: `python -m px2_twin.core.validation status`.
