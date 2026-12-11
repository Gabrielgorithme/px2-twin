# Audit BOLT-WING #1 — PASS-WITH-NOTES
Run 2, 2026-12-11T09:43:33+01:00, branch `run2/BOLT-WING`.

I'm passing this with notes (PASS-WITH-NOTES). Nothing I checked would give a wrong part, a wrong number or an unsafe mechanism.

**Diff.** The branch only adds files under `docs/cad/BOLT-WING/` and the handoff. Nothing changed under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`, and there are no CAD or twin edits. All five acceptance items are in `docs/handoffs/BOLT-WING.md`: the clearance table, the options table with labels, the recommendation, the edit list and `## Decisions`.

**Hand checks.** These are my own independent recalculations:
- **Stability, option A on B250:** I redid the Barrowman fin term myself (height 8, chords 36/12, shaft 5, swept leading edge). It gives 17.55 against 2 for the nose. The combined centre of pressure comes out at 138.4 mm from the tip, which matches the file's 138.4. With the centre of mass at 103.1 the margin is 7.06 cal; the file says 7.07. The bare bolt gives (6.7 − 100.0)/5 = −18.66 cal, matching −18.67.
- **Mass:** each vane is 192 mm² × 0.8 × 1.24 = 0.190 g plus 0.02 g of glue. The half-shell saddle is 5.37 mm² × 36 = 0.240 g. The total is 0.871 g, as claimed.
- **Speed:** holding energy constant would give 39.23 m/s on B250. The file's 39.38 m/s corresponds to the +0.77 % energy gain it reports, so it is consistent. Energy changes are +2.37 % (B154) and +0.17 % (B400), inside the recorded +0.2 to +2.4 %.
- **Recorded facts:** all three match `options.txt` and `clearance.txt`, including −16.9 to −18.7 cal bare, 5.9–7.1 cal with vanes, 4.75–5.47 cal with body lift, and Δv 1.44 / 0.89 / 0.51 m/s.

**Mechanism.** The bolt only moves forward. That includes loading, which ends at the seated pose, so the swept-x scan is the right test. The BoltHold arm's foot rests on the shaft at ξ 19 and its body ends at x −154.80, 2.17 mm behind the top vane. The carriage lifts the arm only when no bolt is loaded. The D1–D6 choices all keep the finished parts and Gabriel's limits intact.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Follow-up edit list item 7 asks the CAD task to confirm 'BoltGuide >= 1.5' but the same line expects the saddle edge at phi +-90 to clear the guide's zone B wall top by only about 0.66. Set the check to about 0.5, or trim the saddle, so the follow-up task does not report a false failure.",
    "The +-8 deg roll check covers only the vanes. The half-shell saddle edge (r 3.15 at phi +-90) rolls down about 0.44 below the axis toward the guide trough wall. The follow-up CAD should check the saddle at +-8 deg roll, or end the saddle at about +-80 deg.",
    "Recorded fact 1 says the parts below the axis reach x +9.2 to +14.0. That is the blocking extent ahead of the frame; close to the shaft (r 2.6-4) the BoltGuide stops at about x -13. The conclusion (no vanes below the axis) is unchanged."
  ],
  "summary": "Checked that the diff is docs-only and all acceptance items are present. Hand-checked the Barrowman centre of pressure and margin (B250 A: 138.4 mm, 7.06 cal, matches), the vane and saddle mass (0.871 g), the speed and energy trend against constant energy, the bare-bolt margin, the swept-x clearance logic against how the BoltHold arm and carriage move, and each recorded fact against its file. No C1 defect; notes on the follow-up guide-gap threshold and saddle roll clearance."
}
```
