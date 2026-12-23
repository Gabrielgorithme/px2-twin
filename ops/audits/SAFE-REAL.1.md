# Audit SAFE-REAL #1 — PASS-WITH-NOTES
Run 2, 2026-12-23T04:08:15+01:00, branch `run2/SAFE-REAL`.

The round-1 blockers are fixed, and the corrected shares hold up against an independent check. The new CAD pocket still has to be drawn before the trigger halves are cut.

- **Method:** `free_many()` now solves every random build, and none are dropped by interpolation.
- **Closed-form check:** on fresh random builds I counted a pocket as too narrow when the radial error exceeds the pocket radius less the bolt radius. This matches every recorded share:

| Pocket | Hole and pocket band | My closed-form share | Recorded share |
|---|---|---|---|
| Today, R2.08 | ±0.05 mm | 6.02 % | 6.0 % |
| Today, R2.08 | ±0.1 mm | 34.2 % | 34 % |
| New, R2.15 | ±0.05 mm | 0.0003 % | 0 % |
| New, R2.15 | ±0.1 mm | 6.14 % | 6.1 % |

- **Direct check:** the builder's own `free()` on 680 sampled builds gave the same fit verdict every time, with pocket ends within 0.0003 deg.
- **Text:** the handoff, bench sheet, Decisions and the established facts agree with the regenerated JSON. The nominal, stack and worst-case margins did not change.
- **Files:** no protected file or test was touched.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Queue the CAD task before the trigger halves are cut: in TriggerLeft's SafetyKeyholeSketch, replace the two-ended R2.08 pocket by one round R2.15 pocket centred at (6.308, 1.814) mm from the trigger pivot in the part frame. Then read back a Safe stop of 1.29 deg from the drawn pose and resync the twin. With today's pocket about 1 build in 17 does not take the bolt (1 in 3 at +-0.1 mm), and the nominal margin is 1.54 instead of 2.12 deg."},
    {"severity": "follow_up", "text": "Hold the safety's plate hole and pocket to +-0.05 mm when machining, and state it on the drawing or CAM notes. At +-0.1 mm, even with the new pocket, Safe refuses to engage in about 18 % of random builds and about 0.05 % have a margin under zero at 408 N, so bench test 7a must be passed before the bow is used."},
    {"severity": "info", "text": "Random-build margins are given only for builds the Safe bolt fits into. The handoff says so."}
  ],
  "summary": "Round-1 blockers fixed: random builds are now solved one by one, and an independent closed-form count on fresh draws gives 6.02 / 34.2 % (R2.08) and 0.0003 / 6.14 % (R2.15), matching the recorded shares; free() agreed on the fit verdict for all 680 sampled builds.\nHandoff, bench sheet, Decisions and facts match the regenerated JSON, single-case margins are unchanged, and no protected file or test was touched: PASS-WITH-NOTES."
}
```
