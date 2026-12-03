# Audit CAD-TOOLS #1 — PASS-WITH-NOTES
Run 2, 2026-12-03T23:22:18+01:00, branch `run2/CAD-TOOLS`.

The round-1 blocker is fixed, and the measurements I took myself agree with the branch's new claims. One small inaccuracy remains, and it doesn't change any result.

**Round-1 blocker:**
- **Earlier result now reported:** the branch now gives the pre-Run-2 result on the `scr0_LimbClamp` copy, the same x 1 / y 3 / z 2 FAILs as today's copy. This matches what round 1 measured.
- **Blame on CAD-B dropped:** the claim that the end cap caused the FAILs is gone from `defects_found.md` section 2, the handoff (friction row 5, the defect summary, new Decision 9) and the toolbox page.
- **Fix options revised:** they now say that removing the end cap clears none of the FAILs. They offer re-orienting the part, flat bottoms with corners of R1.1 or more, or asking Gabriel to accept two set-ups.
- **New claim that x + z covers every concave round:** this follows from the counts. The only x FAIL is the half-bore, whose axis runs along z, so the z set-up cuts it. The U-bottom and Fillet1 aren't flagged in x.

**Measured in SolidWorks:** I opened `cad_scratch/scan/now/scr_LimbClamp.SLDPRT` read-only and closed it without saving. Nothing on the live PX2 assembly was touched.
- `EndWall` has 3 faces: a plane facing +x, a R2.55 half-cylinder along x at z = +12.45 mm, and a plane facing −x (314 mm²).
- `EndWallLower` has no faces of its own.
- I checked the cylinder's direction independently. The two plane faces show how this install reports face direction, and by that rule the half-cylinder is convex, not concave. The helper's `face_info` agrees (`concave: False`).
- So the recorded fact "no concave face" holds. It says "one plane", but there are two. The second faces −x, so it can't be a concave round or create an internal corner. That makes it a wording note, not a blocker.

This is a Tier 3 SolidWorks task. Rebuild errors, mates, the backup zip, the change log and the snapshot don't apply, because no PX2 CAD file changed in this delta: only the three docs did. The targeted test was not re-run because nothing in the delta could weaken it.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Recorded fact 'CAD-B EndWall faces: one plane (normal +x) plus one convex R2.55 half-cylinder' undercounts: measured on scan/now/scr_LimbClamp, EndWall has 3 faces, planes facing +x (147.4 mm2) and -x (313.9 mm2) plus the convex R2.55 half-cylinder (180 deg, axis x, z=+12.45). The 'no concave face' conclusion stands; say 'two planes (+x, -x)' when next touched.",
    "Convexity of the EndWall half-cylinder checked independently: on the two EndWall planes on this install, FaceInSurfaceSense True means face normal = -surface normal, so sense False on the cylinder means the outward normal points away from the axis, i.e. convex. Matches cad_tools.face_info (concave False).",
    "The convex end-cap top that needs 3D contouring from z is correctly labelled as not measured; CAD-FIX should confirm it before choosing a fix."
  ],
  "summary": "Round 2: checked the delta (3 docs). The pre-Run-2 result is now reported, the blame on CAD-B is dropped and the CAD-FIX options are revised. I measured EndWall's faces on the scratch copy in SolidWorks (read-only) and confirmed the half-cylinder is convex, so there is no concave face. Verdict: PASS-WITH-NOTES; the only note is that EndWall has two planes, not one, which changes no result."
}
```
