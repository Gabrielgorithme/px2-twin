# Audit CAD-D #1 — PASS-WITH-NOTES
Run 2, 2026-12-03T11:28:39+01:00, branch `run2/CAD-D`.

I'm passing CAD-D with notes: nothing would give a wrong part, a wrong number or an unsafe mechanism, and I found no blockers. I checked each acceptance line myself, mostly by re-running the geometry against the generator in `scratch/auditD/`.

**Materials in SolidWorks**
- **Material cards:** read live, NutV2 carries 7075-T6 (SN), Sear carries 1.7225 (42CrMo4) from the DIN library, and both trigger halves carry 7075-T6 (SN). The trigger material matches TRIG-FIX §5.4.
- **Rebuild:** the four parts show no rebuild errors. The assembly's only flag is the old `MirrorA. Cam-3` warning that was already there.
- **Saved:** the part files were written at 10:17:51–57, two minutes after the backup zip (10:15, 65.2 MB). The zip holds the 11-29/11-30 versions of all four parts.
- **Change log and snapshot:** both list each part's material before and after.
- **Protected files:** the branch changes nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`.

**Line/arc table (0.01 mm limit)**
- **Fit:** I re-measured each fitted outline against the spec polygon with dense sampling. The largest gaps are 0.0050 mm (nut), 0.0049 mm (sear) and 0.0053 mm (trigger).
- **Shape:** every chain closes with zero gap, arc endpoints sit within 0.005 mm of their radius, and all three outlines are valid shapes.
- **Spot checks:** the zone A and zone B relief points lie on the spec polygon. The insert, horn-tip, hook and finger-groove numbers match TRIG-FIX, TRIG-CHK2 and TRIG-CHK1 word for word.

**The two disagreements**
- **Zone A depth:** sampling the removed piece's boundary at 1000, 4000 and 16000 points gives 0.7105, 0.7109 and 0.7112 mm, so 0.711 holds. The json's 0.05 really is a vertex-only sampling artefact in `nut_checks`.
- **Block spine end:** I re-ran `trigger_v3._st_curved_face` and `_st_blade_poly` with the spec parameters. They give back_hi (−196.4698, 1.3964), back_lo (−197.4674, −2.2067), face start (−199.1905, −1.7297) and the R6 and R1.5 centres, all as tabled. The json point is back_hi pulled back by the 0.1 edge break.

**Decisions:** all seven are sound or already covered. Decisions 6 and 7 follow the spec's source order, and the coordinator's re-scope has handed them to CAD-D3 and CAD-D4.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "docs/handoffs/CAD-D.md still says Status needs_human / 'hand to Gabriel' and decision 1 frames the table as a handoff to Gabriel; the coordinator's re-scope (run2/specs/CAD-D.md on main, last section) supersedes this. A one-line pointer to CAD-D1..D4 would stop later readers being misled.",
    "docs/cad/CAD-D.md section 2 says the json spine end 'is spine0'. In trigger_v3.py, spine0 is the spine START (-196.9051, 1.5169); the json point is the contact-chain end at the back plane minus the 0.1 edge break (spine0 + d*(tb - eb - ...)). The value used, back_hi (-196.4698, 1.3964), is correct (reproduced from the script); only the label is off.",
    "Fit check figures differ slightly from an independent dense re-check: trigger Hausdorff 0.0053 (file says 0.0072, conservative), sear fitted area 142.933 (file 142.916, sampling density). Both are well inside 0.01 mm.",
    "Live check: the four part documents are open with GetSaveFlag True after the assembly rebuild, although the files were saved at 10:17 after the 10:15 backup. The in-memory materials are correct. CAD-D1 should confirm the saved files reopen with the same materials.",
    "Table 3.2 hook-face and horn-trim endpoints are theoretical sharp corners or internal slot lines, not spec-polygon vertices (0.17-1.08 mm off), as their R0.5 corners and the slot description imply. The CAD-D1 drawer should take them from the table rows, not the polygon."
  ],
  "summary": "Read the materials live in SolidWorks (NutV2 7075-T6, Sear 1.7225/4140, triggers 7075-T6; no part rebuild errors; saved after the backup zip), re-measured the line/arc fit against the spec polygons (max 0.0053 mm), converged zone A depth to 0.711 mm, and reproduced every release-block corner from trigger_v3.py. The materials, the table and both resolutions hold; the notes cover stale handoff wording and one mislabel."
}
```
