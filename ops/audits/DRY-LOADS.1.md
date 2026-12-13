# Audit DRY-LOADS #1 — PASS-WITH-NOTES
Run 2, 2026-12-12T23:31:30+01:00, branch `run2/DRY-LOADS`.

I've checked the fix for round 1's blocker against the JSON files and with my own hand calculation. It holds, so the verdict is a pass with two small notes.

**The blocker is fixed.** The groove's required arc now runs until each straight leg's cord clears the flange circle, plus the 5° run-out.
- **Hand check of where the cord leaves the flange.** The cord's centreline sits at r = 4 − 1.5 + 1.336 = 3.836 mm, 12 mm from the throat, so the tangent half-angle is 71.4°. The cord's inner edge is 2.5 mm from the post centre and crosses R4 at atan(3.12/2.5) = 51.3° past the tangent point. That puts the cord leaving the flange at 266.1 ± 20.1° = 246.0 / 286.2°. The JSON says 246.1 / 286.1°, so the free arc of about 251–281° is right.
- **Round post limits.** Both tight spots (main 216°, H1 292°) now fall inside the arc the groove must cover. `cutter_envelope_b.json` gives a largest round post of R4.094 (main) and R8.207 (H1) at 0.2 mm per side, the same as with the groove all the way round. The recorded fact is correct.
- **Margins.** (4.09/4)³ = 1.069, which takes the post root from 0.80 to 0.86 with the stops and from 0.64 to 0.69 at today's peak. The 2 mm shank posts check out too: R5.09 gives ×2.06 (the handoff says ×2.07) and R9.21 gives ×1.53 (it says ×1.52).
- **Stadium post (`stadium_post_trial4.json`).** It now uses the same corrected groove arc. The cutter clearance stays at 0.292–0.293 mm (main) and 0.401–0.402 mm (H1) for every stretch from 0 to 12 mm. Interpolating the section ratio gives ×1.25 at 3.2 mm, ×2.13 at 5.7 mm (the handoff says ×2.11), ×1.56–1.68 at 4.3–4.6 mm, and for H1 ×1.23 at 6.2 mm and about ×2.1 at 11.3 mm. All match the handoff's recorded facts and tables.
- **Rest of the handoff.** The eye loop length at R4.09 works out to 38.26 mm against 38.27 recorded. The summary, B.3, B.4, B.5, the margins, Decision 7 and DRY-FIX steps 4–5 are all updated, with the stadium post now the main option. R4.33 and R9.15 appear only as the superseded first version.
- **Files.** Nothing changed under `run2/`, `ops/`, `CLAUDE.md`, `.gitattributes` or `tests/`.

I did not re-run the targeted tests, since the orchestrator already passed them on this HEAD and I saw no sign of a weakened test.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "docs/dryfire/cutter_envelope.py:135 comment still opens with 'Groove on the eye's arc only'; the code below it is correct (cord arc), only the wording is stale.",
    "Summary says the groove can be left out over 'the last 30 degrees next to the throat': true for the main post (251-281), H1's free arc is 54 deg (235-289); wording only."
  ],
  "summary": "Re-checked round 1's blocker: by hand the main cord leaves the flange at 246.0/286.2 deg (JSON 246.1/286.1), round post limits R4.094/R8.207 (as with the groove all round), margins 0.86/0.69, stadium post 0.293/0.401 mm cutter clearance at every stretch with x1.25 at 3.2 mm, x2.11 at 5.7 mm and 2 mm shank R5.09/R9.21 all match the JSONs and recorded facts. Handoff, decisions and DRY-FIX steps corrected, no protected files touched: PASS-WITH-NOTES."
}
```
