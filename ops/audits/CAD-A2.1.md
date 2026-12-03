# Audit CAD-A2 #1 — PASS-WITH-NOTES
Run 2, 2026-12-03T17:02:00+01:00, branch `run2/CAD-A2`.

**Verdict: PASS-WITH-NOTES.** The round-1 blocker is fixed. The backup docs now say what each zip actually holds, and I checked that against the zips themselves.

**What changed since round 1:** one docs-only commit (`be0e1df4`) touching three files: `docs/cad/CAD-A2.md`, `docs/handoffs/CAD-A2.md` and the snapshot's new `backup_note`. No protected path (`run2/`, `ops/`, `CLAUDE.md`, `.gitattributes`) was touched.

**How I checked the backup claims** (opened all three zips; each passes the integrity check and holds 279 entries):
- **`PX2_backup_2026-12-03_CAD-A_run2.zip` (13:31):** holds `25mm Limb` and `LimbClamp` dated 11-29, before any CAD-A2 edit. It is a valid pre-CAD-A2 source, as the docs now say, when combined with CAD-A's recorded edits.
- **`..._CAD-A2_run2_round2-start.zip` (16:06:06):** holds the round-1 state. `25mm Limb` is dated 15:34:58, `LimbClamp` 15:40:48 and `PX2.SLDASM` 15:51:48. This matches the docs.
- **`..._CAD-A2_run2.zip` (16:19:40):** holds the round-2 state, with `PX2.SLDASM` dated 16:12:36 and `A. Arm` 16:11:10. On disk, the newest SolidWorks file is `PX2.SLDASM` at 16:12:37, so the claim "unchanged since the last save at 16:12" holds.

I did not re-run SolidWorks or the targeted tests. This round's delta is docs-only, and the orchestrator already passed the tests on `HEAD`.

**Notes (none block):**
1. The CAD-A2 name was overwritten a second time at 16:19, after the round-1 finding. That rewrite is honestly documented and an earlier copy is kept, but the next round should write `_roundN` names from the start, as the change log now promises.
2. The zips also hold SolidWorks `~$` lock files. They are harmless, but they should be ignored if a backup is ever restored.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "The CAD-A2 zip name was overwritten a second time (16:19:40) after round 1 flagged it. This is documented and a round2-start copy exists, but future rounds must use the _roundN names from the start, as docs/cad/CAD-A2.md now commits to.",
    "Backup zips include SolidWorks ~$ lock files; skip them on any restore."
  ],
  "summary": "Round 2: checked the one docs-only commit against the zips on disk (timestamps inside each zip, integrity check, SW file times). The CAD-A zip predates every CAD-A2 edit, the round2-start zip holds the round-1 state, and the 16:19 zip matches the 16:12 last save. The backup wording is now true and no protected path changed. PASS-WITH-NOTES."
}
```
