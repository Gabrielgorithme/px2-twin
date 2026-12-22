# Audit TOOL-RULE-SWEEP #1 — PASS-WITH-NOTES
Run 2, 2026-12-22T10:47:43+01:00, branch `run2/TOOL-RULE-SWEEP`.

I found no blocker, and the branch merges cleanly with `run2/PLATE-ROUNDS-CAD`, which also edits `MACHINING_NOTES.md`.

- **Cam values:** I recomputed the governing u values from their source files, and they agree:

| Spot | FE stress | At 190 gr (x 0.9606) | u on 338 MPa |
|---|---|---|---|
| H1 boss root | 330.6 MPa | 317.6 MPa | 0.940 |
| Floor to lobe wall | 329.7 MPa | 316.7 MPa | 0.937 |
| String-post root | 326.5 MPa | 313.6 MPa | 0.928 |
| R4.5 corner top edge | 336.0 MPa | 322.8 MPa | 0.955 |

- **Other rows:** the plate, sear, clamp and tensioner values match their source files. The SHA-256 prefixes match his current CAD for all seven parts named.
- **Coverage:** my own grep for the cutter rule found no capped corner missing from the ranking. It found three spec lines missing from the hit table; none changes a u or a rank.
- **Scope:** only three docs changed. Nothing under `run2/`, `ops/`, the tests or the CAD was touched.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Cam: queue one study combining proposals A and B of docs/mfg/FLOOR_FILLETS.md (wide low blends at the H1 and string-post roots, plus the raised-floor plate thickness and floor-to-lobe round). Why: five or more cam spots sit at u 0.918-0.955 in fatigue at Ts 1348.7 N (up to 0.994 at BOLT-190's 1404.3 N), over the 0.85 target, and fillets alone leave the R4.5 top edge at 0.955."},
    {"severity": "follow_up", "text": "Sear: re-solve the sear-stop case (408 N, secant 200 MPa stiff block) on the current Sear with its R0.75 step rounds. Why: the last solve predates the rounds and gives 292.4 MPa, u 0.865 at the nose-dowel hole edge, and 283 MPa, u 0.837 at the nose-arm corner. That is higher than the 0.498 ranked for the layer steps, and the expected drop is not simulated."},
    {"severity": "info", "text": "Three spec lines that carry the old cutter list are missing from section 3's hit table: run2/specs/PLATE-FIX.md:18 ('0.2 / 0.5 / 0.75 corner radius; the biggest that fits'), run2/specs/HSS-FATIGUE.md:49-50 and run2/specs/STOPS-CAD.md:12. They add no new capped corner: PLATE-FIX's other two spots were an existing R1.5 and a contact-patch edge, not a cutter limit."},
    {"severity": "info", "text": "The handoff sources the floor strip widths 0.89 / 0.27 mm to GABRIEL_CAM_EDIT.md, but neither number is written there. 0.27 follows from the points listed at its line 100; I did not recompute 0.89. Neither feeds a u or the ranking."},
    {"severity": "info", "text": "The hub comparison (490 to 313 MPa) that supports proposal A comes from coarse first-pass solves of successive cam trials, not a controlled change of the blend alone. The doc labels it as coarse screens; treat it as a reason to study, not a predicted gain."}
  ],
  "summary": "Recomputed the cam u values from factors.md, fe_results.json and FE-1212, checked the plate, sear, clamp and tensioner rows and the CAD hashes against their sources, and re-ran the cutter-rule grep: all numbers agree and no capped corner is missing.\nDocs-only diff, no protected file touched, clean trial merge with PLATE-ROUNDS-CAD; both recorded facts are supported and labelled simulated. PASS-WITH-NOTES."
}
```
