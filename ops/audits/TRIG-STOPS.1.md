# Audit TRIG-STOPS #1 — PASS-WITH-NOTES
Run 2, 2026-12-14T18:16:48+01:00, branch `run2/TRIG-STOPS`.

I've checked the session 6 delta: the spring numbers by hand and against the JSON, and the bench sheet against main. It passes, with two notes.

- **Protected files:** the branch changes nothing under `run2/`, `ops/`, `CLAUDE.md`, `.gitattributes` or `docs/established/`. Those paths only differ through the main merge.
- **Scale band against the JSON:** every number in the handoff matches `springs.final.scale_acceptance` in `sear_session4.json`. The figures recorded as established also match: 0.71–0.80 kg, cocking balance 1.506–1.567, wire 0.521–0.542 Rm, latch closing 38.3–43.1 N·mm.
- **Hand checks:**
  - **Scale readings to torque:** 0.71 kg × 9.80665 × 7.0 mm gives 48.74 N·mm, and 0.80 kg gives 54.92 N·mm.
  - **Free angle:** 198.6° − 49.9 / 8.09 gives 192.43°, so "about 192.5°" holds.
  - **Old bend:** a spring bent to 194.6° on the true 198.6° installed angle carries (198.6 − 194.6) × 8.09 = 32.4 N·mm, as the handoff says.
  - **A spring accepted on the old 197.2° jig:** fitted to design S it carries 45.3 + 8.09 × 1.4 = 56.6 N·mm, and 54.9 + 11.3 = 66.2 N·mm. Both match.
  - **Stiffest trigger spring:** 2.68 kg × g × 2.521 (TRIG-REVIEW-CHK's push factor) gives 66.26 N·mm, against the script's 66.28 N·mm.
- **Angle correction:** in `tune`, the leg S2 term has the same sign convention as the leg S1 term. The installed angle is S2 − S1 plus a constant, and S2 moves from 182.88° to 180.77°, which gives 198.6°. The torque and release results are computed from the torque at the latch, not from the angle, so they don't change. The scale check measures that torque directly in any case.
- **Bench sheet merge:** every line main had that the branch removed comes back in a changed form. Holding test 2b and the 100/300 N releases until both soft stops are fitted only makes the bench safer.

Two notes:
- The STOPS-CAD and SEAR-BUSH specs still say "S2 bent to 194.6°". Those specs are read-only to the builder, who flagged it in the handoff. The coordinator should correct them before those tasks run.
- Test 2 (self-return at 517 N, trigger spring out) still runs on the hard stop pins. This round doesn't reopen it, but decision 25's reasoning for test 2b might apply to it too.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "run2/specs/STOPS-CAD.md and SEAR-BUSH.md still say 'S2 bent to 194.6 deg'; the handoff flags it, but the coordinator should update those specs to the 198.6 deg jig / 0.71-0.80 kg acceptance before they run.",
    "Test 2 (517 N self-return, trigger spring out) still runs before the soft stops are fitted; decision 25's reasoning for 2b might apply to it too. Not reopened here (outside the delta)."
  ],
  "summary": "Session 6 delta checked: scale band, free/installed angles, the 194.6 deg and 197.2 deg jig cases, and the 66.28 N mm trigger push all match sear_session4.json and hand calculations (0.71 kg -> 48.74 N mm, 198.6 - 49.9/8.09 = 192.4 deg, 4.0 x 8.09 = 32.4 N mm); the S2 sign in tune is consistent; the bench sheet merge drops nothing and only adds gating; no protected paths touched. PASS-WITH-NOTES."
}
```
