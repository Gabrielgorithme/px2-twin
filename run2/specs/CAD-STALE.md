# CAD-STALE: every derived geometry file names its CAD source, one command lists what is stale

Added 2026-12-18 by the coordinator. Fix (b) of the stale-geometry incident, size M. Gabriel 12-18: "Do what Fable
said" on `docs/incident_stale_geom/REPORT.md`. Read the report first (sections 2, 3 and 4).

**What went wrong.** `docs/trigger_hw/hw_geom.py` loads the trigger outline from a file read on 12-03
(`docs/cad/CAD-D3/trigL_faces_after.json`); about 25 study scripts use it. SEAR-BUSH re-cut the roller pocket on 12-16
and nothing re-pointed the file, so studies, reviews and two questions to Gabriel ran on a 1.0 mm-wrong edge. The
`tools/cad_sync.py` guard did refuse four times (STOPS-CAD, SEAR-BUSH, TRIG-STOCK, LIMB-PATH), but each task parked its
refusal record in the git-ignored `audit_out/` and left the accept to "the next task". Nobody owned it.

Tier 2. `needs_sw` only for the read-back in part 4; parts 1 to 3 need no SolidWorks.

## Rules
- **Gabriel's CAD is read-only.** No CAD file is saved; the inventory of his CAD folder (`PX2_ONEDRIVE`, see
  `tools/cad_sync_sw.py`) is identical before and after. The read-back in part 4 opens files read-only through the
  usual SolidWorks route (`docs/cad/CAD_SYNC.md`).
- **The guard is not weakened.** No `cad_sync` threshold, tolerance or check is loosened. `tests/test_cad_sync.py` is
  not edited. If committing a refusing record needs a change to
  `test_reference_holds_every_part_of_the_newest_read`, stop with `needs_human`: say which assert, why, and the exact
  change you propose. Gabriel decides.
- `data/cad_sync/reference.json` stays a reviewer's file: the task does not accept parts into it.
- Frozen files stay frozen (NutV2). DESIGN_LOCK's "CAD read-back first" rule applies.

## Part 1: a manifest of derived geometry
- Every derived geometry file that studies or the twin load records, at extraction: the CAD file it came from (path
  relative to the CAD folder), that file's SHA-256 and mtime, the date of the read and the task that made it. Outline
  JSONs, faces files, snapshots, STEP copies, mesh sets, parameter/spec files.
- Start from the report's inventory of 14 sources (section 3), and add any other loader you find (grep for the readers
  of `data/cad_snapshots/`, `docs/cad/`, `data/meshes/`, `*_spec.json`). One row per derived file. A file whose CAD
  source cannot be named is listed as such, with why.
- Keep it small: one manifest file (e.g. `data/cad_sync/derived.json`) or a sidecar per file, your choice, in
  `## Decisions`. Existing files are back-filled with the hash of the CAD file **as it was when they were read** where a
  record shows it (sync records, STEP copies, handoffs); otherwise `unknown`, which lists as stale.
- `hw_geom` (and any other shared loader) loads through the manifest and refuses a stale source unless told
  (an explicit flag or environment variable, named in the refusal message). Scripts that must run on the old file for
  a historical row say so.

## Part 2: one command lists stale sources
- One command, e.g. `python -m px2_twin.cad_stale` or `python run2/coord/cad_stale.py`: hashes the current files in
  Gabriel's CAD folder (read-only, no SolidWorks) and prints every derived file whose source changed, with both dates,
  the part and who reads it. Exit code 0 when the list is empty, 1 otherwise. A `--json` output for CUT-READY.
- Tests for it in a new test file (a temp CAD folder with a changed file shows up; an unchanged one does not; a
  missing CAD folder is a clear message, not a traceback).

## Part 3: a refusal is a queued resync, not a silent park
- Today a CAD task whose `cad_sync` run refuses moves its record to `audit_out/` because
  `test_reference_holds_every_part_of_the_newest_read` fails on a committed refusing record. Change the handling so the
  refusal is visible and owned: the record (or a short pending file next to it) is committed with the list of refused
  parts and the task that caused them, and the stale command (part 2) and CUT-READY see it.
- The pending list is what CAD-RESYNC-AUTO turns into a queued resync task. Do not hide a refusal in a git-ignored
  folder, do not delete one, and do not accept parts to make the list empty.
- If this cannot be done without changing the test, see Rules: stop and ask.

## Part 4: re-extract the 5 stale sources
- Run the stale command and confirm the 5 sources the report marks stale (trigger outline CAD-D3, the 11-30 trigger
  zone envelope, `trigfix_spec.json` sear/roller, the guard reference, the 12-14 mesh set), plus any of the 4 "may be
  stale" it confirms.
- Re-extract each from Gabriel's untouched current CAD with a needs_sw read-back, recording the new hash. Give each a
  before/after number at the place the report names (e.g. the pad contact point B: 0.000 -> about 1.0 mm). The guard
  reference is not re-written here (reviewer's file): list its accept commands instead, as CAD-SYNC2 did.
- If re-extraction is large (the mesh set, the reference backlog), do the outlines and the plate envelope here and stop
  with `needs_human` naming the follow-up task to queue (title, parts, size), so it is a queue task and not a handoff
  line.
- SEAR-CAD's own read-back (its coordinator note 3) may already have refreshed the trigger halves and plates: reuse it
  if its hash matches.

## Acceptance
- Manifest covers every derived geometry file studies or the twin load; each row names its CAD file and hash/mtime at
  extraction, or `unknown` with why.
- The stale command runs read-only without SolidWorks, is tested, and its list for today is in the handoff.
- A `cad_sync` refusal ends as a committed, visible pending list, not a file in `audit_out/`; `tests/test_cad_sync.py`
  unchanged and passing, or the task parked with the proposed test change.
- The 5 stale sources re-extracted from the untouched CAD with before/after numbers, or the follow-up named in a
  `needs_human` stop. Gabriel's CAD unchanged (inventory diff).
- `docs/handoffs/CAD-STALE.md` with a plain summary first and `## Decisions`.
