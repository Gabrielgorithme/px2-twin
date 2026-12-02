# Audit STR-16 #1 — PASS-WITH-NOTES
Run 2, 2026-12-02T20:40:10+01:00, branch `run2/STR-16`.

**Verdict: PASS-WITH-NOTES.** I found nothing that would give a wrong part, a wrong number or an unsafe mechanism.

**What I checked**
- **Latest delta:**
  - The gmsh fix restores the process environment after `build_round_mesh`, and a new test checks that git still runs afterwards. No existing test or threshold was weakened.
  - Nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` changed.
- **Numbers in the JSON:** Every headline number is in the file it names: 226.9 / 234.7, 224.4 / 235.7, 238.3, 333.2, 945, 192.3, strut force 1255.6 (rounded to 1256 in the doc), and 510.4 / 518.3 for the sharp edge.
- **My own hand checks:**
  - **Load scaling:** E 40 resultant force is 466.8 N. Full draw scales by 0.8205, which matches the 0.820 in the table. The overload case (314.5 / 354.7 N) scales by 1.0155, and 234.7 × 1.0155 = 238.3 MPa, as recorded.
  - **Full-draw check:** the scaled value (192.5 MPa) and the direct solve (192.3 MPa) agree within 0.1 %.
  - **Spacer and screw:** 1255.6 N / 3.77 mm² = 333 MPa. The strut and screw reactions balance the side load (1256 − 945 = 311 N against 309.7 N). The M3 takes 945 × 1.0155 ≈ 960 N, which is 191 MPa over 5.03 mm², and the thread shear is 91 MPa.
  - **Fatigue:** σ'f (2×10⁵)^−0.143 = 255.9 MPa. That gives a smooth limit of 361.9 MPa and a machined limit of 303.4 MPa, so SF 303.4 / 242.7 = 1.25. All match the doc.
  - **Convergence:** the R1.5 peak moves less than 1 % between mesh levels, and R0.5 and R1.0 are honestly reported as not converged.
- **Acceptance lines:** all are covered:
  - Both materials and all three load cases are run.
  - The minimum edge break is stated (R1.5; R ≥ 3 does not fit the 1.9 mm plate).
  - The spacer verdict is stated (it must change to 7075-T6).
  - The CAD table is in `docs/handoffs/STR-16.md`.

**Notes (none blocks)**
- **Stray `AGENTS.md`:** it was auto-committed in 4d52e519. It is a copy of `CLAUDE.md` with "CLAUDE.md" replaced by "AGENTS.md", so it calls itself read-only and drops `CLAUDE.md` from the protected list. It is outside the task, and `run2/` never refers to it. It should be removed before merge rather than land on `main`.
- **Three notes from the earlier review are still not applied:**
  - §5 should say the R1.5 peak is flat over the three mesh levels.
  - The "Open" list in the handoff should name the elastic strut next to the M3 preload.
  - §3 should point to where the 517 N in the "E 35 × 600/517" case comes from (the nominal E 35 peak hook force).
- **Sharp-edge SF:** wherever the 0.97–0.99 figure for the sharp edge is quoted, keep the "not convergeable" qualifier with it.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "AGENTS.md was added at repo root by the auto-commit 4d52e519. It is a copy of CLAUDE.md that swaps 'CLAUDE.md' for 'AGENTS.md' in the read-only list, so it misstates which files are protected. It is unrelated to STR-16 and nothing under run2/ refers to it. Drop it from the branch before merge.",
    "Earlier review notes still not applied: in s5, say the R1.5 peak is flat over the three levels (224.4/227.1/226.9 and 235.7/234.0/234.7); in the handoff's Open list, name the elastic strut next to the M3 preload; in s3, point to baseline.md for the 517 N nominal E 35 hook force.",
    "Keep the 'not convergeable' qualifier wherever the sharp-edge SF 0.97-0.99 is quoted."
  ],
  "summary": "Checked the latest delta (gmsh environment restore and its test; no protected paths touched) and that every headline number is in the JSON it names. Hand-checked the load scaling (466.8 N; 0.8205; 1.0155 -> 238.3 MPa), the strut bearing 1255.6/3.77 = 333 MPa, the force balance, M3 and thread stresses, and the fatigue limits (255.9 -> 361.9/303.4, SF 1.25): PASS-WITH-NOTES."
}
```
