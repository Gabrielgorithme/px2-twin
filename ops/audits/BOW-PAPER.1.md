# Audit BOW-PAPER #1 — PASS-WITH-NOTES
Run 2, 2026-12-14T15:29:55+01:00, branch `run2/BOW-PAPER`.

**Verdict: PASS-WITH-NOTES.** Both round-1 blockers are fixed.

**Blocker 1 (knob head lifting in a dry fire):** fixed.
- The new band is 5.0-5.6 N·m. At K 0.20 and K 0.16 that gives 4.17-5.83 kN of clamp.
- Keeping the head seated in the worst dry fire needs 4.07 kN. I got the same figure by hand: the dry-fire cord load scaled to E37 is 3194.6 N, and 4/π × that is 4.07 kN.
- The upper cap is the 7075 knob lip at 6.20 kN, also confirmed by hand.
- The loose-head numbers are correct: 2278 MPa at C E40 and 2349 MPa at the E37 dry fire, margin 0.40.
- I re-ran `bow_paper.py`. It rewrote the JSON with no difference. The margins quoted in the handoff match the JSON:
  - Shot: 1.03 (10.9) and 1.21 (12.9).
  - Seated dry fire: 0.65-0.70 elastic.
  - Load factor to bend through: 1.20-1.28.
- The handoff text, both CSVs, the shopping list (K17, C02, S11, assembly note) and the OneDrive Excel all carry the new band.

**Blocker 2 (HK0608 assembly note):** fixed. The note now says every shot loads the bearing above its static rating (S0 0.72-0.93), and that the bearing is kept under the inspection rule.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "The E37 shot cord load is scaled linearly (1829.8 x 37/40 = 1692.6 N), but the dry fire is scaled by E^0.58. Scaled the same way, the shot load would be about 1749 N, and the 10.9 shot margin at the top of the band would drop from 1.03 to about 1.00 (3 %, below the materiality bar; the lip cap at 6.20 kN still governs the band top). Worth stating, or using one scaling for both.",
    "The low end of the band is only 2.4 % above the seated limit (K 0.21 would already lift the head). The note's 'aim at 5.3 N·m' and the torque-driver requirement carry this; a torque driver is not on TOOLS_LIST, which the handoff leaves for Gabriel.",
    "The seated dry fire leaves the 7075 lip at 0.90-1.00 against yield (under its tensile strength): a small mark, consistent with the inspect-after-a-dry-fire rule already accepted."
  ],
  "summary": "Checked the round-1 blockers in the delta: the knob band now keeps the head seated in the worst E37 dry fire (4.07 kN needed, 4.17-5.83 kN given). I confirmed 4/π·Ts, the E^0.58 scaling, the lip cap and the loose-case 2349 MPa by hand; the script re-run reproduced the JSON exactly, and the list, CSVs, Excel and the HK0608 note match the results. PASS-WITH-NOTES."
}
```
