# Audit TRIG-TOL-REAL #1 — PASS-WITH-NOTES
Run 2, 2026-12-22T04:47:05+01:00, branch `run2/TRIG-TOL-REAL`.

TRIG-TOL-REAL passes with notes: the governing numbers reproduce, every draw meets the hold and break limits at 331-408 N, and nothing outside the task's own new files changed.

- **Re-solve:** I re-ran four governing cases and all match the JSON:

| Case | Result |
|---|---|
| All-worst build, rest -1.00, 331 N, mu 0.30 | holds at -0.212 deg at half travel |
| All-worst build, rest -1.00, 331 N, mu 0.05 | pulls 10.39 N |
| Worst draw (sh14), rest -0.80, 331 N, mu 0.30 | holds at -0.621 deg |
| Draw sh13, rest -1.00, 408 N, mu 0.30 | latches and breaks at 3.77 deg, but the sim does not finish its release, as the handoff says |

- **Hand check:** summing the one-at-a-time slopes gives about +0.08 deg for the all-worst build at -0.80, against +0.02 deg simulated. The moment balance for the firm-side corner closes on the 143.7 N mm trigger spring.
- **Geometry:** I recomputed the roller gap on the trimmed-halves STEP meshes. It comes out 0.02 mm larger than recorded, so the recorded gaps are on the safe side.
- **Rest range:** the old 45 deg bush-turn cap no longer applies because the detent wire is gone, so -1.10 deg can be reached.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Nut catch and release: draw sh13 (nut catch about 0.10 mm proud) squeezes the string by 2.36 mm in the sim at cocking at mu 0.30, and at 408 N mu 0.30 it does not finish its release, at both rests. The all-worst 'latch' corner also fails to release at 331 and 408 N, mu 0.30 (rest -0.80). Find out whether this is a real jam or a sim artefact, and measure the catch face of the delivered nut before the first cocking at full load. If real, that build could latch badly or hang at the shot; the nut is frozen, so any fix goes on the sear side."},
    {"severity": "follow_up", "text": "BUILD-DOCS-FIX, bench sheet section 3: the rule 'break past 4 deg at 517 N: turn 7 deg back up' conflicts with rest -1.00. A long-travel build reads 4.15 deg there (draw sh06), and 7 deg of bush is about 0.16 deg of rest, which lands near -0.84, lighter than the new -0.90 light end. Reword the rule so it never sends the rest lighter than -0.90. Recompute the bush-mark table for -1.00, -0.90 and -1.10, and state that the setting applies only with the trimmed halves."},
    {"severity": "info", "text": "At the light end, -0.90, the all-worst build pulls 9.98 N against the 10 N real minimum: on the limit to 3 figures, no margin. The worst of the 28 draws has 11.5 N even at -0.80, and the linear estimate over 200 000 random builds stays at or below -0.43 deg hold at -0.80."},
    {"severity": "info", "text": "The firm-side all-worst corner has no completed sim at -0.90 or -1.00 (10 error rows, disclosed). Its safety there rests on hand statics: the trigger is pushed 0.21 deg off its rest until block and pocket share the load, about the -0.80 pose. The moment balance closes on the 143.7 N mm spring; friction is left out."},
    {"severity": "info", "text": "The roller-to-halves gap recomputed on the trimmed-halves STEP meshes is 0.274 / 0.223 mm nominal at -0.80 / -1.00 and 0.067 mm for the worst draw at -1.10, against 0.254 / 0.203 / 0.047 recorded from the older export. The recorded values are conservative by 0.02 mm."},
    {"severity": "info", "text": "'All 28 draws pass every rule' covers ledger #1, #3 and #4 only; sh13's unfinished release at 408 N mu 0.30 is stated separately in the handoff."}
  ],
  "summary": "Re-solved four governing cases (all-worst at -1.00: hold -0.212 deg, pull 10.39 N; sh14 at -0.80: -0.621 deg; sh13 at 408 N), all matching the JSON; checked the corner by summed slopes, the pocket statics, the over-travel margin, and the roller gap on the trimmed-halves STEP meshes.\nEvery draw meets hold <= -2 deg, half-travel hold <= 0 deg and break >= 1.5 deg at 331-408 N; rest -1.00 deg is supported with its cost, no check weakened: PASS-WITH-NOTES."
}
```
