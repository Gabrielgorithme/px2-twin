# Audit CAD-STALE #1 — PASS
Run 2, 2026-12-19T22:27:25+01:00, branch `run2/CAD-STALE`.

I checked the one blocker from round 1, and it is fixed. I also confirmed the facts the builder wants recorded match the file they cite.

- **The round-1 blocker (direction of the pad-point fact):** the delta since round 1 is one commit, `d6d5f97d`, which changes only `docs/handoffs/CAD-STALE.md`. The summary and the before/after table now say that point B(-205.187, 2.248) is on the old 12-03 outline, 1.023 mm outside the real trigger material, and that the real edge lies 1.02 mm inside the old outline. That matches `docs/cad/CAD-STALE/before_after.json`: old edge distance 0.0, new edge distance 1.023, point not inside material (`new_point_inside_material: false`), split face at z -5.25. The recorded fact now uses the wording round 1 asked for.
- **The other facts:**
  - **Plate top over the trigger:** 25.397 mm for MidPlateV2 and 25.379 mm for OutPlateV2 and MidPlate2, as in the file.
  - **Sear roller:** radius 3.5 (Ø7.0) at (-201.845, 0.646), against the old radius 3.0 (Ø6.0), as in the file.
  - **Labelling:** the file says "measured from CAD (SolidWorks read-back)", so calling these numbers measured is correct.
- **Read-only files:** nothing under `run2/`, `CLAUDE.md`, `.gitattributes` or `ops/` changed on the branch.

As the rules say, I did not re-run the targeted tests; the commit since round 1 touches only the handoff.

```run2_audit
{
  "verdict": "PASS",
  "c1_blockers": [],
  "notes": [],
  "summary": "Round 2: the only change since round 1 is a handoff-only commit (d6d5f97d). It now states the pad-point direction correctly (B on the old outline, 1.023 mm outside the real TriggerLeft, real edge 1.02 mm inside), matching before_after.json. The plate-top (25.397/25.379) and roller (r 3.5 at -201.845, 0.646) facts also match that file, and no protected path changed. Verdict PASS."
}
```
