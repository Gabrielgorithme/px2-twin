# Audit DRY-PAST #1 — PASS-WITH-NOTES
Run 2, 2026-12-05T18:51:18+01:00, branch `run2/DRY-PAST`.

**Verdict: PASS-WITH-NOTES.** Nothing blocks. The past-brace geometry is now solved from the real parts instead of extrapolated, the peak loads match the JSON, and the 1.95x conclusion holds.

**What I checked**
- **Diff:** five new files. Nothing changed under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`, and no existing module was edited.
- **Acceptance lines:**
  - The extrapolated geometry is listed with its source: pose, Tp, ratio, k, mu, stretch table and cam range.
  - The poses are solved with draw_force's own equations as braces of a longer primary string. No SolidWorks pose was needed.
  - The possible ends of motion are tabulated: groove end, cable unwrap, limbs free, cam stop, limb contact, BoltGuide.
  - The dry fire was re-run for (a), (b) and C, with peak time and place, margins, a verdict and a resize table.
  - The handoff has its summary and `## Decisions`.
- **Numbers:** every peak, margin, capability EA and place in the handoff matches `dry_past.json`. For (b) at EA 300: Tp 1756.7 N, Ts 3442.8 N, pin 4504.8 N, clamp 3788.7 N, all at 6.70 ms, with bow minimum at beta -6.32 mm. H1 capability is 78.7 kN at (b) and below 75 kN at C. At EA 75 (b) the peak Tp is 889.6 N, which is above the post root's 834 N first-yield load.
- **Pose claims:** static Tp is 26.0 N at beta -6.06 mm and zero at -26.8 mm. Cable wrap goes from 8.26 mm to zero at -37.7 mm.
- **Inputs:**
  - The cam stress coefficients (0.603, 0.448, 0.276, 0.296, 0.221, 0.095, 0.085 MPa/N) match the finest meshes in `cam_post_fe_r02.json` and `cam_h1_fe_r02.json`.
  - The Tensioner coefficients (322/1708, 233/1708, 440/1830, 386/1830, 445/1830 and 90/1830) match `TENS-ROOT2.md` section 3.
  - The clamp coefficients (347/1985 N and margin 1.11) match `AS-SIZE-FE.md`.
- **Cam stop:** the CAD-A3 `positions_before.json` puts the cam at z 23.3 and the ExtLimbClamps at z 31.9 and 14.7. This agrees with the claimed layers (19.1–27.5 against 10.7–18.7 and 27.9–35.9), so the cam turning freely holds.
- **Convergence:** halving the time step, changing the seam width (0.5 or 2 mm), holding mu and changing the stretch-table reach all move the peaks by 0.2 % or less. The BAL-11 losses module agrees to 0.01 N, and the energy residual is at most 3.9 mJ.
- **New tests:** I ran `test_past_brace.py` myself and all 4 pass (brace continuity, virtual work within 1 %, family columns unchanged, energy closes). No existing test or threshold was weakened.
- **My own hand check:** if all of the bow's roughly 14 J of kinetic energy at the crossing went into the string stop (k 248 N/mm per half, both halves), peak Tp would be about √(14 J × 248 N/mm) ≈ 1860 N. The simulation gives 1791 N with some bow energy still left, which is consistent. The time history shows the peak at the nock's forward turning point (s −14.7 mm), which also makes sense.

**Notes (none blocks)**
1. **The cable knob stress is overstated, in the safe direction.** The "7075 lip + 5 kN" row adds the rope-wrap peak (115 MPa/kN) and the preload peak (33 MPa/kN) as if they occur in the same place. AS-SIZE-FE's own combined FE gives less: 287 MPa at 5 kN and 1830 N, and in 7075 at 8 kN, 357 MPa from margin 1.41. On that basis the 7075 knob's real dry-fire margin is probably about 1.1–1.25, not 0.89–0.94. The 6061 row (0.70) still fails, and the M6 screw needs its own check anyway, so the recommendation stays benign. It should still be labelled an upper bound.
2. **One sentence in the plain summary goes too far.** It says the post, H1 boss, Tensioner wing, clamp wall and knob "would bend permanently … even with the softest string considered." Only the post root yields at EA 75. At (b) and EA 75 the H1 boss margin is about 1.02 and the Tensioner wing about 1.6. Section 3 states this correctly. The summary should limit "even with the softest string" to the post root.
3. **Minor wording and records:**
   - "Nock and bow both still moving forward" at the peak: the nock is at its turning point there, so it is essentially stopped.
   - The ExtLimbClamp z-layer and bounding-box clearance check relies on a "12-04 mesh set" that is not in the repo. It agrees with the CAD-A3 positions, but no committed script reproduces it.
4. **Reach of the solved poses:** poses beyond beta −26.8 mm, where Tp is negative, are not physical. They appear only in the end-of-motion table for (a). The (b) and C tables stop at −24.5 mm, and the deepest run goes to −14.6 mm, so no simulation uses them.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "CableKnob 7075 + 5 kN row adds the rope-wrap peak (115 MPa/kN) to the preload peak (33 MPa/kN) as if co-located; AS-SIZE-FE's combined FE (287 MPa at 5 kN / 1830 N; 7075 8 kN margin 1.41) implies about 50-67 MPa/kN of cable at the governing point, so the 0.89-0.94 margin is a conservative upper bound (real likely ~1.1-1.25). Label it so; the 6061 row (0.70) and the separate M6 check stand.",
    "Plain summary: 'even with the softest string considered' is true only for the cam post root (Tp 890 N > 834 N at EA 75). At EA 75 (b) the H1 boss margin is ~1.02 and the Tensioner wing ~1.6. Section 3 is correct; restrict the summary sentence to the post root.",
    "Peak place: at the Tp peak the nock is at its forward turning point (s -14.7 mm, near-zero speed), not 'still moving forward'; only the bow is still moving past brace.",
    "Cam-stop and limb-contact clearances cite a '12-04 mesh set' bbox check that no committed script reproduces; it agrees with docs/cad/CAD-A3/positions_before.json (cam z 23.3, ExtLimbClamps z 31.9 / 14.7). Consider committing the check.",
    "Solved poses past beta -26.8 mm have negative static Tp and are not physical; they appear only in the (a) end-of-motion table, and no run reaches them (deepest -14.6 mm)."
  ],
  "summary": "Checked every handoff number against dry_past.json and the stress coefficients against cam_*_fe_r02.json, TENS-ROOT2 and AS-SIZE-FE; checked the cam-stop claim against the CAD-A3 positions; ran the 4 new past-brace tests (pass); hand estimate of the string-stop peak from bow kinetic energy (~1860 N bound vs 1791 N); dt, seam, mu and table-reach sensitivities all within 0.2 %. The 1.95x verdict, peak loads, margins and recorded facts hold; the knob row is conservative and the plain summary goes too far in one sentence, as notes only. PASS-WITH-NOTES."
}
```
