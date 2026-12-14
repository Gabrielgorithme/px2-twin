# Audit SEAR-BEARING #1 — PASS-WITH-NOTES
Run 2, 2026-12-14T08:21:26+01:00, branch `run2/SEAR-BEARING`.

**Verdict: PASS-WITH-NOTES.** The main result holds: no stock miniature ball bearing can carry the sear roller load. Every number that feeds a pass/fail matched my hand check or the file it names. The Ø7 bush recommendation stays inside the 2–4° creep (R7) limit at the D12 process band, but only by 0.02°. That makes the follow-up CAD task's full tolerance Monte Carlo the real gate. Nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` was changed, and no CAD was touched.

**What I checked by hand**
- **Load capacity:** today's nine-needle roller works out to 1214 N static rating (ISO 76). Against the 380.3 N roller force at 600 N, the safety factors are 3.19 for today's roller, 0.26 for one 692 and 0.52 for two side by side. The 380.3 N matches the TRIG-NOBLOCK table.
- **Hertz on the 7075 block:** I get 905.9 MPa for today's Ø6 roller and 861.7 MPa for the Ø7. A single 692ZZ ring gives 1136 MPa. The race contact stress of 6600 MPa also checks.
- **Physical sense of the Ø7 result:** the axle moves 0.500 mm along the contact normal, and I confirmed that distance from the two coordinates. Because the line of force through the fixed contact point doesn't change, an identical trigger pull is what you'd expect, and only the break angle shifts.
- **Plain bushing friction:** the effective friction range (0.017–0.05 on a Ø2 journal, 0.025–0.075 on Ø3) checks. The pull and break-angle values in `feel_table.json` match the handoff.
- **Needle clearance in the stock bush bore:** 0.002–0.024 mm checks.
- **Tolerance stack:** I recomputed the RSS at D12 from the per-term values and got 0.371°, which gives 3.984°. The D12 scaling (faces at the same band, pivots 0.048/0.088) matches the tolerance bands in `chk1.py`. The Ø6 RSS of 3.65° against TRIG-CHK1's Monte Carlo max of 3.63° supports the method.
- **Hobby rule:** excluding "grind the bush to Ø6" is consistent with the 12-14 hobby rule in `DESIGN_LOCK.md` (no turning or hardening steel).

**Notes (none block)**
1. **The CAD gate is too narrow.** Section 4.3 accepts the Monte Carlo on R7 alone. It should require every latch rule. Trigger pull (R8) at D12, 600 N, μ 0.30 has only 0.07 N of margin, and the Ø7 tolerance corners were run only at 517 N μ 0.30.
2. **"Equal to 0.01" is nominal only.** The recorded fact "R1/R3/R4/R6/R8 equal to Ø6 to 0.01" holds for the nominal rows only and should say so.
3. **The sear's thinner section isn't checked.** The fork-floor-to-pivot section goes from 6.21 to 5.90 mm, roughly 10 % more bending stress, and the CAD task's owed checks don't list it. Only the trigger halves get an FE re-solve.
4. **Run counts disagree.** The Files list says 20 tolerance runs, section 4.3 says 44 (24 + 20).
5. **Two geometry numbers aren't in the file named.** The trigger sliver centroid and the inscribed radius (2.25 → 2.18) are not in `od7_geom.json`.
6. **The 692 rating rests on one source.** The NSK value of 98 N wasn't independently confirmed, but even 30–40 % higher leaves every ball bearing well short of a safety factor of 1.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "CAD gate (handoff §4.3) accepts the D12 Monte Carlo on R7 only; it should require every latch rule, especially R8 (TRIG-CHK1 D12 600 N mu 0.30 margin 0.07 N), since the Ø7 tolerance corners were run only at 517 N mu 0.30.",
    "Recorded fact 'R1/R3/R4/R6/R8 equal to Ø6 to 0.01' holds for the nominal rows (od7_table.json) only; label it nominal.",
    "Sear fork-floor-to-pivot section drops 6.21 -> 5.90 mm (~10 % bending stress) and is not in the CAD task's owed checks (§5.6); add a sear stress check next to the trigger-halves FE re-solve.",
    "Files section says 20 true runs for od7_tol; §4.3 says 44 (24 od6 + 20 od7). Fix the count.",
    "Trigger sliver centroid B(-205.03,1.81) and inscribed radius 2.25->2.18 are quoted from od7_geom.py but are not in od7_geom.json.",
    "NSK 692 C0 98 N comes from a single catalogue source; even a 30-40 % higher value leaves s0 well below 1, so the verdict stands."
  ],
  "summary": "Hand-checked ISO 76 C0 1214 N, s0 for the needles / one 692 / two 692s (3.19/0.26/0.52), Hertz 906/862/1136 MPa, the race-contact stress, the 0.500 mm axle move, the bushing mu_st range, the needle clearance and the R7 D12 RSS (3.984 deg); all numbers match the JSON files and DESIGN_LOCK limits. The no-ball-bearing conclusion and the Ø7 stock-bush proposal hold; thin R7 margin is disclosed and gated, so PASS-WITH-NOTES."
}
```
