# Audit TRIG-INSERT #1 — PASS
Run 2, 2026-12-21T15:11:10+01:00, branch `run2/TRIG-INSERT`.

**Verdict: PASS.** The one blocker from round 1 is fixed.

- **The blocker:** the handoff (`docs/handoffs/TRIG-INSERT.md`) now names the peak roll floor as the governing number. It sits at 19.82° on the meshes (19.85° in the toy pack), against the over-travel stop at 20.56° (20.51° in the toy). That leaves a nominal margin of 0.74°, or 0.233 mm at the roller.
- **Where it now reads correctly:** section 4 (lines 100–108), the test-adaptation note (lines 181–185) and Open items 1 (lines 204–207) all give these numbers. 18.43° now appears only as the rest floor with the sear fully open, and the handoff says outright that using it would overstate the margin.
- **Still open, and recorded as open:** the process-band worst case (0.86°, or 1.06° with the bench rest at its limit) is larger than the 0.74° margin. The handoff and the proposed fact both carry it to the next run, as Gabriel decided on 12-21.
- **My own check:** 0.74° is 0.0129 rad. Times a lever arm of about 18 mm that gives about 0.232 mm, which matches the 0.233 mm stated.
- **What changed since round 1:** one commit, and it touches only the handoff. No file under `run2/`, `ops/`, `CLAUDE.md`, `.gitattributes` or `docs/established/` was changed on the branch.

```run2_audit
{
  "verdict": "PASS",
  "c1_blockers": [],
  "notes": [],
  "summary": "Round 2: the delta (one handoff commit) now states the governing stop margin as peak floor 19.82 deg (19.85 pack) vs stop 20.56 deg (20.51 toy), 0.74 deg = 0.233 mm nominal, open for the next run, with 18.43 deg only as the fully-open rest floor; checked in sections 4, the test note and Open items 1; hand check 0.74 deg x ~18 mm = 0.232 mm agrees; no protected paths touched. Previous blocker resolved: PASS."
}
```
