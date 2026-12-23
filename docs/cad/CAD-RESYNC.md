# CAD-RESYNC-<ID>: resync the twin and the studies after a task saved Gabriel's CAD

The fixed template for the resync tasks run2 queues by itself (CAD-RESYNC-AUTO, fix (c) of
`docs/incident_stale_geom/REPORT.md`). When a `needs_sw` task that **saved** CAD files merges, run2 adds
`CAD-RESYNC-<ID>` to `QUEUE.json` (`tools/cad_resync.py`): `needs_sw`, Tier 2, after `<ID>`. The scope is in the
task itself: its first acceptance line, and the `resync` block in `QUEUE.json` (`parts`, `cad_files`, `pending`,
`how`). Only the scope changes from one resync to the next; this page does not.

Why it exists: four CAD tasks in a row left the `cad_sync` accept and the refresh of derived files to "the next
task", and nobody ran them; studies then ran on a trigger edge 1.0 mm off. This task is that "next task".

Read first: `docs/cad/CAD_SYNC.md` (guard, pending refusals, the stale command), the merged task's handoff
`docs/handoffs/<ID>.md` (what it changed and why), `run2/lock/6_solidworks.md`, and `docs/established/CAD-STALE.md`.

## Rules
- **Gabriel's CAD is read-only here.** Open it read-only through the usual route (`docs/cad/CAD_SYNC.md`), save
  no part, assembly or drawing, and show their inventory identical before and after (size, time and SHA-256 of every
  file). The only file the task may add to the CAD folder is the `cad_sync` STEP export under `STEP/`. A defect in the
  CAD is a `needs_human` card, not an edit.
- **`data/cad_sync/reference.json` stays a reviewer's file.** Do not run `accept`. Write the exact `accept` and
  `pending --close` commands for the coordinator in the handoff, one per re-validated group, with `--by` filled in.
- **The guard is not weakened**: no `cad_sync` threshold, tolerance or check changed, no test edited. A refusal is
  committed under `data/cad_sync/pending/` (never `audit_out/`), never deleted.
- Frozen and pinned files stay as they are (`pinned` rows in `data/cad_sync/derived.json`); a newer extraction goes
  beside the old file, which gets `superseded_by` (CAD-STALE decision 2).
- Stay in scope: the parts in the first acceptance line. Something else found behind goes in `ideas`.

## Steps
1. **List what is behind**, before anything else:
   `& $PY -m px2_twin.cad_stale --parts <parts> --json` (exit 0 = nothing behind for those parts, 1 = something,
   2 = no CAD folder). Save the list for the handoff. Also `& $PY -m tools.cad_sync pending`.
2. **Read the CAD**: `& $PY -m tools.cad_sync cosmetic --task CAD-RESYNC-<ID>` (`sim <parts>` for parts the registry
   flags for an FE re-validation). A PASS writes the record and, unless `--no-mesh`, the new mesh set. A refusal is
   parked under `data/cad_sync/pending/` by the tool: commit it.
3. **Re-validate** what the refusal's findings and `data/cad_sim_deps.json` name for those parts (latch checks, drift
   reads, hand rows, FE recipes): run each recipe, give each result a before/after number and its margin to the limit.
   A result that crosses a limit is a `needs_human` card (with the one picture `run2/prompts/builder.md` asks for).
4. **Accept commands for the coordinator**: one `accept <parts> --by CAD-RESYNC-<ID> --record <record>` per group
   whose re-validation passed, then `pending --close <file> --by CAD-RESYNC-<ID>`. Not run here.
5. **Re-extract every derived file** step 1 listed (outline JSONs, faces files, specs, STEP copies, snapshots) from
   the current CAD, with the recipe that made it (its row in `data/cad_sync/derived.json` names the task; that task's
   folder has the script). Update the row with the SHA-256 and mtime of the CAD files at your read (the record's
   `cad_files.files`), the read time and `CAD-RESYNC-<ID>`. Re-run the readers the row lists when the numbers move.
   A mesh set is rebuilt by `cad_sync cosmetic` only after a guard PASS: if that waits on the coordinator's accept,
   say so and keep its row as it is. The new set's run must print "plastic sliders along their slots: yes", and
   `tests/test_twin_cushions.py` must pass with the set in `meshes/index.json`. Then write the set's rule for the
   bolt-hold arm, the trigger plunger and the springs (`python px2_twin/web/3d/checks/small_movers.py --mesh <id>`;
   `px2_twin/web/3d/test_small_movers.py`).
6. **End**: `& $PY -m px2_twin.cad_stale --parts <parts> --json` again. Ready only when `"stale"` is `[]` for those
   parts and every open refusal left on them carries its accept commands in the handoff. Otherwise end
   `needs_human` with what is left: each row or part, why it cannot be done here (for example: the mesh set waits on
   the accept), and the exact commands that finish it.

## Hand in
- `docs/handoffs/CAD-RESYNC-<ID>.md`: a plain summary first; the stale list before and after (the two `--json`
  outputs, shortened); the before/after numbers; the accept commands; the CAD inventory diff (empty); `## Decisions`.
- Commit `data/cad_sync/` (records, pending, derived.json) and the re-extracted files. No CAD snapshot is needed
  unless a re-extraction is one.
- Targeted tests: `tests/test_line_endings.py tests/test_cad_stale.py tests/test_cad_sync.py tests/test_cad_resync.py`,
  plus `tests/test_twin_cushions.py` when a mesh set was made.
