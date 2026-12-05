# Audit STR-SEAT #1 — PASS-WITH-NOTES
Run 2, 2026-12-05T18:49:14+01:00, branch `run2/STR-SEAT`.

**Verdict: PASS-WITH-NOTES.** The two commits since round 2 hold up, and nothing in them changes a margin or what gets built.

**What changed:** the twin's main build, `p2_pick`, no longer computes the shot energy on the new nut seat. Both builds now keep BAL-04's nut kink (3.5236) for the shot, so `p2_pick` again differs from `p2_pick_strbal` only in the cam. TWIN-1C's audited test requires that, and the builder may not edit it. The handoff records this as decision 12.

**How I checked:** I ran the `p2_pick` build once.
- The shot uses the kink 3.5236 and gives 15.068 J.
- The build's seat summary gives 328.33 N on the nut at the latched x and 14.941 J of nut-held energy. Both recorded facts match.
- The test change in `tests/test_string_seat.py` only follows decision 12; no check was loosened.
- No file under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` changed.

**Decision 12 is acceptable:** on the nut seat the shot loses 0.84 % of its energy and 0.3 % of its bolt speed, below this task's 1 % line. Keeping the old shot energy errs on the safe side for the margins that count: the STR-SIZE shot (154 gr) and dry-fire loads come out about 0.3–0.7 % higher, so the safety factors go back to the earlier 2.95 primary and 3.10 cable, still above the 2.5 target.

**Notes, none blocking:**
- Section 6 now quotes STR-SIZE shot and dry-fire safety factors from a shot run on the nut seat, which the twin no longer uses.
- Decision 12 says "the before values are the higher loads". That isn't true for the 400 gr primary string peak (264.7 N before, 268.4 N on the seat). No margin is judged on that row.
- The round-2 note about "331.1 × 40/35" in row 147 of the handoff is still there.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "docs/handoffs/STR-SEAT.md section 6: the STR-SIZE shot/dry-fire SF rows (2.97/3.12, 3.21/2.57) are from the shot on the nut seat; the twin's shot now keeps BAL-04's kink (decision 12), so the twin's own values are the 'before' ones (2.95/3.10 etc.). Still above target; say which shot each row is.",
    "docs/handoffs/STR-SEAT.md decision 12: 'the before values are the higher loads' is not true for the 400 gr Tp peak (264.7 before vs 268.4 on the seat, +1.38 %). No margin uses that row, so nothing changes; reword.",
    "docs/handoffs/STR-SEAT.md:147 (carried from round 2): 'full draw on the nut 331.1 x 40/35' uses the pre-change value; non-governing."
  ],
  "summary": "Round 2 delta (decision 12): ran p2_pick; shot on BAL-04 kink 3.5236 = 15.068 J, seat summary nut-held 328.33 N / dU 14.941 J match the recorded facts; test change follows the decision, no protected paths touched, keeping the old shot energy is conservative for the governing STR-SIZE shot/dry-fire margins. PASS-WITH-NOTES."
}
```
