# Audit LIMB-ROOT-TWIN #1 — PASS-WITH-NOTES
Run 2, 2026-12-12T14:43:52+01:00, branch `run2/LIMB-ROOT-TWIN`.

**Verdict: PASS-WITH-NOTES.** Nothing blocks; the facts hold. One table in the handoff is out of date and should be refreshed.

**What I checked**
- **Pack against the source fields:** all 12 source-file hashes in `data/fe_fields/limb_root/twin_limb_root.json` match the files in `data/fe_fields/limb_root/`. Every root state is on f_R300e, and the extremes of each drawn grid equal LIMB-CROWN2's `geo=f_R300e|state=…` rows to 6 dp (full draw 0.675110 / −0.700137 %). The contact figures also match: −0.6944 % at full draw, −0.7168 % at the rear stop.
- **Hand check:** at full draw the compression face reads 0.700 / 0.78 = u 0.90 on the display scale, under the 0.77 % limit. That is consistent with LIMB-CROWN2's material range of −0.693..−0.695 %.
- **Browser record:** `audit_out/limb_root_twin_browser.json` exists and carries the f_R300e peaks.
- **Nothing loosened:** no file under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` changed against main. No shared test or threshold changed (the 1.15 gate and the distance limits are untouched). The only test change is the branch's own new `test_limb_root_twin.py`, updated to f_R300e.
- **Gate fact:** 0.961 / 0.960 / 0.968 is in the handoff file it names. It agrees with PERF-FE3's runs with these patches (0.926–0.974), and the orchestrator's `test_fe_tex.py` pass confirms the ratio stays at or under 1.15.

I re-ran none of the targeted tests. I stopped the background search I started, so nothing is left running.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "The handoff's 'In the page' table under ## Numbers is still stale: it shows the R 40 crown peaks (0.687981 / -0.842679 %) and the old distances (p95 0.056-0.089, max 0.849/0.860 mm). The current f_R300e figures are only in ## Tests (0.675110 / -0.700137 %, p95 = max 0.033-0.038 mm), and the frame-time table and the 15,548-segment mesh line are also from before f_R300e. Refresh that section.",
    "The gate ratios 0.961 / 0.960 / 0.968 have no saved record of their own beyond the handoff text. They agree with PERF-FE3's 0.926-0.974 runs with these patches, and the orchestrator's test_fe_tex pass confirms <= 1.15.",
    "The distance check samples every 37th patch vertex, so p95 equals max; a denser sample would make p95 meaningful (carried from the earlier review).",
    "At sample 0 (return phase), FE-LIMB's case_map (latched_E35 -> full) shows the full-draw state on the limbs. The mapping is FE-LIMB's, but the return-phase display is worth a look."
  ],
  "summary": "Recomputed the pack against LIMB-CROWN2's f_R300e table rows: source hashes current, all root peaks equal to 6 dp, contact -0.694 / -0.717 % match, browser record present; no locked file, shared test or threshold changed against main. Facts hold; one stale table in the handoff is a note, not a blocker: PASS-WITH-NOTES."
}
```
