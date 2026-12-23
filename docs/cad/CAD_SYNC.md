# Bringing a SolidWorks change into the twin (CAD-SYNC)

One command after you edit the CAD. It never saves or changes a SolidWorks file: it opens PX2 from disk, reads it,
exports a STEP copy and closes it without saving, then checks that every CAD file has the same size and time as
before.

Open PowerShell in the repository folder (`C:\PX2work\...`), with SolidWorks running and your edits **saved**:

```powershell
$PY = "C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe"
```

## 1. A cosmetic change (fillets, chamfers, a nicer outline): about 15 minutes

```powershell
& $PY -m tools.cad_sync cosmetic
```

What it does, in order:

1. **SolidWorks (read-only, 3–5 min):** opens PX2 in Load, rebuilds it, compares the rebuild errors with the known
   list (a new error stops it: fix the CAD first), exports `data/cad_exports/<date>_CAD-SYNC_raw/PX2_<date>.STEP` in the repo (never overwrites:
   `_b`, `_c`...), measures the cam axle, reads every part (mass, material, centre of mass, size, bores and slot ends,
   positions), closes PX2 without saving, and checks the CAD file list is identical.
2. **The guard:** every part against the reference (`data/cad_sync/reference.json`: the CAD the simulations were
   checked on). It **refuses** and tells you why, in plain words, when:
   - a part's **mass changes by more than 1 %** (or its material changes),
   - something a simulation reads moved: a bore, a slot end, a pivot, a plate level, a part's position, a dimension
     the twin reads (`drift`'s tolerances, 0.01 mm),
   - a part is new and the registry (`data/cad_sim_deps.json`) doesn't say what it is.

   Example: `Tensioner: mass 44.249 g -> 43.690 g (-1.26 %, over 1 %). Re-validate: python -m tools.cad_sync sim Tensioner.`
   Adding a fillet, a chamfer, rounding a corner or trimming a part where nothing is measured passes.
3. **Only if it passes:** the new mesh set for the 3D view (frame check), the part map (every animated part within
   0.5 mm), and a headless check of the viewer (the new set is drawn, its badge says it matches the build, the
   simulated axle is within 1 mm of the CAD axle). The part map step also makes the carriage's ten plastic sliders
   parts of their own, turned along their slots; the run prints "plastic sliders along their slots: yes", or what is
   wrong and exits 1 (CUSHIONS-BACK: the sets of 12-20 to 12-22 had lost them). It ends with the list of files to commit and the tests to run.

If you changed a part **no simulation reads** (the registry says "no load model", e.g. the IgliCoating liner) and
the guard refuses only because its mass moved more than 1 %, you can accept it yourself:

```powershell
& $PY -m tools.cad_sync cosmetic --accept IgliCoating
```

`--accept` never works for a part a simulation reads.

## 2. A change that needs the strength re-checked (e.g. you reshaped the Tensioner)

```powershell
& $PY -m tools.cad_sync sim Tensioner        # or: sim all   (every part the guard flagged)
```

Same export and guard, plus the part's re-validation from the registry. For the Tensioner: the part's own STEP is
exported and TENS-ROOT2's finite-element model is run on it as drawn (the knob at (b), at C, 2 mm down the take-up
leg and at the leg end; a 154 gr shot at E40, the rear stop, one dry fire at the cam's limit), three mesh densities
to prove the stresses converge (< 5 %). About 45 minutes, up to 3 GB of memory. You get a table:

| part | check | before | after | margin | verdict |
|---|---|---|---|---|---|

`before` is TENS-ROOT2's margin, `after` today's. **PASS** (every margin ≥ 1.0 in 7075-T6, converged): the part
becomes the new reference and the twin is updated. **FAIL**: said plainly, nothing is marked validated, the twin is
not updated; put the shape back or ask for a task.

Parts with no automatic re-validation (most of them: sliders, cams, plates, trigger...) print a **to-do line** with
what has to be re-run ("needs a task"). Send it to the coordinator.

## 3. Then

```powershell
& $PY -m pytest tests/test_line_endings.py tests/test_twin_partmap.py tests/test_twin_cushions.py tests/test_drift.py tests/test_cad_sync.py px2_twin/web/3d -q
git add data/meshes/px2_<date> px2_twin/web/3d/meshes px2_twin/web/3d/twin data/cad_snapshots data/cad_sync data/cad_exports
git commit -m "CAD-SYNC: <what you changed>"
```

## When the guard refuses: a committed pending resync (CAD-STALE, 12-19)

A refusing read is no longer parked in the git-ignored `audit_out/`. `cad_sync` moves its record to
`data/cad_sync/pending/<date>_<tag>.json` and writes `<date>_<tag>.pending.json` beside it: the refused parts, the
task whose run refused (`--task`, default `$RUN2_TASK`), the guard's messages and how to clear them. **Commit
`data/cad_sync/pending/` with your task.** `records/` keeps only reads the reference holds (as
`tests/test_cad_sync.py` requires); nothing is accepted automatically and no check is loosened.

- `& $PY -m tools.cad_sync pending`: the open ones (exit 1 if any).
- Clearing one (the resync task CAD-RESYNC-AUTO queues): re-validate each part, `accept <parts> --by <task> --record
  data/cad_sync/pending/<file>.json`, then `pending --close data/cad_sync/pending/<file>.pending.json --by <task>`,
  which closes it only when the guard on that record passes against the reference. The record may then move to
  `records/`.

## Which derived files are behind the CAD (CAD-STALE, 12-19)

`data/cad_sync/derived.json` lists every derived geometry file the studies or the twin load (outlines, snapshots,
STEP copies, mesh sets, specs) with the CAD file(s) it came from and each one's SHA-256 at the read.

```powershell
& $PY -m px2_twin.cad_stale          # read-only, no SolidWorks; exit 0 when nothing is behind, 1 otherwise
& $PY -m px2_twin.cad_stale --json   # for CUT-READY / the coordinator
```

It also lists the open pending refusals. A task that re-extracts a derived file updates its row with the hash taken
at its own read (records now carry `cad_files.files`, each CAD file's SHA-256). `docs/trigger_hw/hw_geom.py` loads
through it and refuses a stale source unless `PX2_ALLOW_STALE_GEOM=1` (or `historical=True` for a historical row).

## Other commands

- `& $PY -m tools.cad_sync guard --record data/cad_sync/records/<file>.json`: the guard alone, no SolidWorks.
- `& $PY -m tools.cad_sync registry`: lists CAD parts that are in neither list of the registry.
- `& $PY -m tools.cad_sync accept <part> --by <task>`: after a task has re-validated a part by hand, its new values
  become the reference.
- Options: `--no-mesh` (stop after the guard), `--no-viewer`, `--discard-open` (if SolidWorks has unsaved documents
  open you want to drop: by default it stops and asks you to save or close them).

## Files

| File | What |
|---|---|
| `tools/cad_sync.py` | the command |
| `tools/cad_sync_sw.py` | the SolidWorks read (pywin32, read-only) |
| `data/cad_sim_deps.json` | which sims and checks read each part, and how each is re-validated |
| `data/cad_sync/reference.json` | the CAD the simulations were validated on, per part |
| `data/cad_sync/records/` | one read per run |
| `docs/tens_root/sync_fe.py` | the Tensioner FE on a STEP |
