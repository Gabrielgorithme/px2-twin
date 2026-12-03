# Audit BAL-04 #1 — PASS-WITH-NOTES
Run 2, 2026-12-03T03:45:55+01:00, branch `run2/BAL-04`.

Checked `docs/handoffs/BAL-04.md` against `docs/ballistics/after_shot_pick.json` and the new driver `after_shot_pick.py`. Nothing blocks. I did not re-run any tests or simulations.

- **Diff scope:** three files added. Nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` changed.
- **Numbers:** the handoff tables match the JSON.
  - 154 gr: Tp 679.0, Ts 1310.9, axle 1702.0, clamp 1407.1 N.
  - Ratios against the full-draw statics: 679/179.8 = 3.78, 1311/501.5 = 2.61, 1702/680 = 2.50.
  - Dry fire: 858 / 1657 / 2146 N. Reversed strain 0.0485 / 0.0416 / 0.0194 / 0.1468 %.
- **Own checks:**
  - Eye-post stress scales linearly from STR-14: 679/330.5 × 65.4 = 134 MPa, matching the handoff.
  - Ringing damage at 154 gr is 31 reversals × (0.074/0.78)³ × 1e-5 = 2.6e-7 per shot, matching the handoff.
  - The bolt-case energy residuals are 0.0002 to 0.0004 J at 154 and 400 gr and 5e-6 J at 250 gr. All are far under the 15 mJ guard.
- **Decisions:** none lowers a margin or a hard limit.
  - The lumped run maxima are the nominal loads, and the distributed-model pin and clamp peaks are indication only. That is the conservative choice, since those peaks do not converge with segment count.
  - Ratios use the full-draw static, as the acceptance wording "sized for" asks.
  - dt 0.25 µs is used for every ring-down run, and no guard was changed.
- **Merge-suite failures:** the handoff blames `tests/test_px2ops_identity.py` on `GIT_CONFIG_PARAMETERS` (a bare-repo git setting), not on this branch. That is consistent with a diff that touches neither `ops/` nor `tests/`.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "§3 says the cam eye post holds at dry fire EA 300 kN. That rests on the lumped Tp of 858 N. The distributed run gives 1663 N in dry fire, which scales to about 329 MPa and is over the 276 MPa limit. Dry fire is defined differently in the two models, and the handoff's 'Tp is robust' only holds with a bolt. Say plainly that the dry-fire eye-post verdict is open.",
    "The 154 gr, EA 75 kN sensitivity run has an energy residual of 67 mJ, over the 15 mJ guard. The handoff's residual statement covers only the nominal bolt runs. The 500 N figure is only a sensitivity point, so this does not change any conclusion.",
    "The 'Tp 679/447/270 N = 3.78/2.49/1.50x' fact is against the full-draw static, not the rear stop (ratios 4 % lower). Later tasks should keep that denominator.",
    "The E 30 / 40 loads are scaled by E/35, not re-run. The handoff labels this, but it is only an assumption."
  ],
  "summary": "Checked every handoff table figure against after_shot_pick.json, recomputed the eye-post stresses and the fatigue damage, and confirmed no protected paths changed and the bolt-case energy residuals are far under the guard. The facts are labelled simulated/assumed, and no decision lowers a margin or limit. PASS-WITH-NOTES."
}
```
