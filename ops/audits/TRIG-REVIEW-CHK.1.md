# Audit TRIG-REVIEW-CHK #1 — PASS-WITH-NOTES
Run 2, 2026-12-14T13:27:27+01:00, branch `run2/TRIG-REVIEW-CHK`.

I've checked the round-1 blocker against the raw twin rows and the edited list and bench sheet. The blocker is resolved: **PASS-WITH-NOTES**, with two notes and nothing blocking.

**What I checked**
- **Raw twin rows:** every "held" value in the handoff matches the twin's own output in `audit_out/trig_review_chk/twin.jsonl` at 331 N, μ 0.30:

  | Case | Held position |
  |---|---|
  | Old springs (158.7 / 28.1) | +0.14° (self-opening, R6 fails) |
  | Trigger spring 151 N·mm | +0.01° (fails) |
  | Trigger spring 143.7 N·mm | −0.05° and −0.27° (passes) |
  | Trigger spring 136.4 N·mm | −0.27° and −0.15° (passes) |
  | Rest −0.5° | −0.55° (only the band fails, at −5.65°) |
  | Fallback, rest −0.2° | −0.16° at 331 N; −1.51° at 517 N |

- **Handoff and recorded fact:** the self-opening at 331 N, μ 0.30 is now stated in both. Decision 3 is redone against it, and it holds. The trigger spring's top is cut from 2.09 to 2.00 kg. The default stays inside the hold band and keeps the break at or under 3.96°. Rest −0.2° is a bench fallback with a hard limit (marks down 7°, never further). No rule or limit is loosened, so it didn't need Gabriel.
- **Bench sheet:** new test 2b checks self-return at 331 N, spring out then in. Test 9 now repeats it in the bow (hold at half creep, let go, 20 times) before the knock test. That is what round 1 asked for.
- **My own sanity check:** I converted the scale band back to spring torque with the 7.226 mm arm. 19.6 N × 7.226 = 141.6 N·mm at rest, and +1.4 % at 3° gives 143.6, the passing case. The old top works out the same way: 20.6 N gives 148.9, then 151.0, the failing case.
- **Protected files:** nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` changed.

**Notes**
1. **Cited file:** the recorded fact names `docs/trig_review_chk/review_twin.json`. That file holds only whether R6 passes or fails per case, not the held angles. The angles (+0.14, +0.01, −0.05 to −0.27, −0.16) are only in `audit_out/trig_review_chk/twin.jsonl`, which git ignores. The numbers are right and can be re-run. Adding a held-angle field to `review_twin.json` would back up the citation.
2. **Margin:** the worst accepted corner is −0.05°, inside the twin's ±0.15° scatter. The handoff says so honestly, and bench tests 2b and 9 with the fallback cover it. The bench result decides, not the twin.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "The recorded fact cites docs/trig_review_chk/review_twin.json for the held angles (+0.14, +0.01, -0.05 to -0.27, -0.16 deg), but that file stores only R6 pass/fail per case. The angles are in audit_out/trig_review_chk/twin.jsonl (git-ignored), and I checked they match exactly. Add a held-angle field to review_twin.json so the citation is self-contained.",
    "The worst accepted real-load corner (143.7 N mm with sear closing 36.5, -0.05 deg) is inside the twin's ~0.15 deg scatter, as the handoff says. The rest -0.2 deg fallback breaks at 4.26 deg at 331 N, mu 0.30, over the 4 deg feel limit; the bench sheet labels this a feel limit, not a safety one. Bench test 2b and in-bow test 9 decide."
  ],
  "summary": "Round 2: checked the real-load R6 self-opening blocker against the raw twin rows (all held angles match), the S1 band's force-to-torque conversion (19.6 N x 7.226 x 1.014 = 143.6 N mm), redone Decision 3 and new bench tests 2b/9; no protected files touched. The blocker is resolved without loosening any rule: PASS-WITH-NOTES."
}
```
