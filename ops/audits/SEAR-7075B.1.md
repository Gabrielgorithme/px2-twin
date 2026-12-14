# Audit SEAR-7075B #1 — PASS-WITH-NOTES
Run 2, 2026-12-14T21:25:06+01:00, branch `run2/SEAR-7075B`.

I'm passing this branch with notes: no C1 defects.

**What I checked:**
- **Scope:** only `docs/handoffs/SEAR-7075B.md` and `docs/sear_7075b/*` changed. Nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`, and no limit moved.
- **Fatigue limit, by hand:** Basquin σf′ 1466, b −0.143, ka 0.838, SWT at R=0 gives 369.8 MPa at 25 000 cycles. The same formula gives 303.3 at 1e5, which is SEAR-7075's figure.
  - F3: 311.5/369.8 = 0.84, now a pass.
  - F5: 409.4/369.8 = 1.107, still a fail.
  - S9′: 486.4/460 = 1.057, a fail.
  - S12: 473.5/460 = 1.029, a fail.
  - The 25 000-cycle basis is right: DESIGN_LOCK §2 sets 5 000 shots × scatter factor 5. Mass 5.56 × 2.81/7.85 = 1.99 g, as stated.
- **Twin rows:** I re-aggregated all 76 rows in `sear7075b_twin.json`.
  - The 7075 Monte Carlo maximum break is 3.956°; adding the 0.184° face/dowel term gives 4.14°. Nominal 3.71 + 0.31 gives 4.02°.
  - Lightest pull: 16.11 − 1 N face corners = 15.11 N (4140: 15.55 N; 4140 creep 3.821 + 0.184 = 4.005°).
  - The rigid rows match TRIG-HOLD (3.59° / 16.94 N / hold −5.26°).
  - Backing the rest off 0.14° drops the floor to 14.30 N, so no rest works for 7075. I agree.
- **Design S finding (my own check):** I loaded the CAD-D2 sear sketches through `docs/fe/trig/geom.py`. The contact point B(−195.48, 15.93) lies inside the cheek outline and outside the centre-plate outline, about 3.4 mm from it, close to the 3.19 mm claimed. The sleeve spans y −5.25…+2.85, so it reaches only the −y cheek.
  - Running TRIG-STOPS' own `solve_sleeve` with the branch's design energies gives back exactly the handoff's strains: 0.92/0.75/0.62 (4140) and 0.91/0.74/0.61 (7075) at 408 N.
  - With w = 8.1 the same code gives back TRIG-STOPS' original numbers, so the finding is real. It means STOPS-CAD should hold design S until TRIG-STOPS is redone.

Verdict: the sear stays steel. The 7075 fails (S9′, S12, F5, and creep with floor together) are backed by the files.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "The design S sleeve strains at w = 1.75 mm (0.61-0.92 at 408 N; 0.69-1.12 at 600 N) appear only in the handoff's section 3 table and in no committed JSON. I reproduced them exactly with stop_designs.solve_sleeve (d_pin 3, OD 6.5, a 6.0, the branch's design energies). A later task should store them in sear7075b_checks.json so the recorded fact points to a data file.",
    "'Centre plate ends 3.19 mm lower' is stated only in a code comment and in the JSON's provenance string. My check against the CAD-D2 sear_readback outlines confirms it (B is inside CheekSketch and outside Sketch1, about 3.4 mm from it).",
    "Decision 5 leaves the 4140 sear at 4.005 deg creep on the RSS basis, 0.005 deg over R7's 4.0. That is within the bench's resolution, and bench test 5 measures it and backs off. TRIG-HOLD should take this up, as the handoff says.",
    "S12 uses the steel FE value (473.5) as the 7075 bound; the first element layer gives 527.9 (u 1.15). Either way it fails, so the verdict does not depend on it.",
    "D2 uses sigma/F 0.089 MPa/N for the cheek section, about 1.7 times plain bending (0.053 MPa/N from b 7.49, t 1.75, arm 0.87). That is conservative, and the row passes widely; it rests on TRIG-STOPS' 8.1 mm loads, which the handoff already flags for redoing."
  ],
  "summary": "Verified the 369.8 MPa / 25 000-cycle limit and the F3/F5/S9'/S12 ratios by hand, re-aggregated all 76 twin rows (creep 4.02-4.14 deg, floor 15.11 N for 7075; 4140 3.97-4.005 deg and 15.55 N), checked against CAD-D2 that the design S sleeve meets only the -y cheek, and reproduced the 1.75 mm strains with TRIG-STOPS' own law. The steel verdict and the recorded facts hold; PASS-WITH-NOTES."
}
```
