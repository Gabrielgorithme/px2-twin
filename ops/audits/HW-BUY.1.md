# Audit HW-BUY #1 — PASS-WITH-NOTES
Run 2, 2026-12-14T03:19:02+01:00, branch `run2/HW-BUY`.

I checked the round-1 blocker on the S1 trigger spring (P01) and it is resolved. The branch now tells Gabriel to cut the spring to free length 31.5, close and grind the ends, count the active coils n, and accept the piece only if n is between 17.5 and 25.9. The fixed "24.4 total coils" instruction, which quietly assumed a coil pitch of 1.34 mm, is gone from all three files. It survives only in the handoff, as the explanation of what was replaced.

I recomputed every number in the new procedure by hand and they all hold:

- **Spring rate:** G·d⁴/(8·D³·n) with G 81.5 GPa, d 0.70, D 3.30 gives 68.06/n N/mm, matching the stated 68.1/n.
- **Force at rest (L 24.66):** 465.8/n N. That is 26.6 N at n 17.5 and 18.0 N at n 25.9, so the 18–31 N band holds across the accepted range.
- **Stress at the working length (L 21.87):** force is 655.8/n N. The stress factor comes out at 32.6 MPa per newton (index C 4.71, Wahl factor 1.332). At 37.5 N that is 1224 MPa, half the assumed strength of 2449 MPa, which sets the lower limit at n ≥ 17.48. Using the stress limit rather than the force band is stricter than what round 1 asked for.
- **Solid length:** (n+2)·0.7 is 19.5 at n 25.9, below the 21.87 working length.
- **Never squeeze it solid:** at solid length the stress reaches half the strength at n 24.07, matching the "below 24.1" warning.
- **Pitch range:** 1.16–1.72 mm checks out.
- **Out-of-band example:** pitch 2.0 cut to L0 29 gives n 13.8, 21.4 N at rest, 35.2 N at the working length and solid 11.1. All correct.

The two facts the builder wants recorded match the files, including the "assumed material" label. The branch doesn't touch `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`. I did not re-run the line-endings test; the orchestrator already passed it.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "S1 upper bound: n 25.9 gives F_rest 17.98 N, at the 18 N edge; n <= 25.8 would sit cleanly inside the band. This is rounding, not material.",
    "S1 'stretch the piece' for n > 25.9: stretching a cut spring cold-sets it unevenly. Advise re-measuring L0 after a few full compressions to the working length before running the three checks."
  ],
  "summary": "The round-1 S1/P01 blocker is fixed: P01 is now accepted on the counted active coils n (17.5-25.9 at L0 31.5) with force, stress and solid-length checks. I recomputed the rate (68.06/n), the forces at both lengths, the stress factor (32.6 MPa/N), the limits n 17.48 and 24.07, the pitch range and the out-of-band example by hand, and all match. No leftover wrong instruction, no protected file touched. PASS-WITH-NOTES."
}
```
