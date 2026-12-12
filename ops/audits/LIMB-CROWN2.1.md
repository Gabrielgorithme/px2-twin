# Audit LIMB-CROWN2 #1 — PASS-WITH-NOTES
Run 2, 2026-12-12T05:20:57+01:00, branch `run2/LIMB-CROWN2`.

I'm passing this with notes. The headline numbers are in the files they cite, the CAD is clean, and the last commit only merges main.

**What I checked**
- **Diff:** nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` changed. The final merge commit (21ae0acc) only touches the `classification.json` conflict. It keeps both the BOLT-NOCK and LIMB-CROWN2 entries, and the file still parses as valid JSON.
- **Numbers:** I re-read `docs/fe/limb_crown/summary2.json` for f_R300e:

  | Case | Compression face |
  |---|---|
  | Full draw | −0.6944 % |
  | Rear stop | −0.7168 % |
  | Mesh ×2 | −0.6940 % |
  | Soft material | −0.6934 % |
  | Stiff material | −0.6946 % |
  | TPU30 cushion | −0.6950 % |
  | E 40, full draw | −0.6936 % |
  | E 40, rear stop | −0.7157 % |

  The handoff and both recorded facts match these. The finer mesh moves the result by 0.0005 points, so it is converged.
- **Hand check:** the bending part (−0.668 % at t/2 = 2.5 mm) implies a limb bend radius of about 374 mm, which fits the crown geometry. The margin on the 0.77 % limit is 1.11.
- **SolidWorks, read live:**
  - CylLimbRetainerStock has no errors. Its Sketch4 is fully defined (R 10 / R 300 / R 15 / R 0.6, 101.885°, 176°, mirrored symmetric) and the sketch audit comes back empty.
  - Top and Bottom CylLimbRetainer have no errors.
  - The backup zips are in `_backups`, and the change record and snapshot are classified.
- **Choice:** the builder kept the crown symmetric instead of one-sided. That is a sound call under section 0. The four retainers are rotated copies, so a one-sided crown would face backwards on two of them. Inside today's boss the best one-sided option also only reaches −0.703 %. Symmetric puts the gentle face forward on every retainer, which meets the acceptance line.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Rear-stop slope spare 2.05 deg at nominal (soft/E40 near 1.9-2.0 deg) sits at the 2 deg criterion; rear stop is WARN-only, accepted as recorded in Decisions.",
    "Options table leaves some non-picked rows incomplete (c_R300 one-sided has no shear, spare or rear-stop row; c_R350 and f_R450 have no rear-stop rows). Pick rows are complete.",
    "Twin peak limb strain rises slightly with f_R300e (twin_compare.json); still under 0.77 %, worth a line in the handoff.",
    "Latest delta is a main merge: classification.json keeps both BOLT-NOCK and LIMB-CROWN2 entries and parses as valid JSON."
  ],
  "summary": "Re-read the f_R300e numbers in summary2.json (full -0.694 %, rear stop -0.717 %, mesh x2 / soft / stiff / cushion / E40 worst -0.695 %): they match the handoff and facts; bending part checked by hand (R about 374 mm). Live SolidWorks: Stock Sketch4 fully defined R300/176/101.885 deg, symmetric, sketch audit empty, 0 errors on Stock/Top/Bottom; backups and classification present; no protected files touched. PASS-WITH-NOTES."
}
```
