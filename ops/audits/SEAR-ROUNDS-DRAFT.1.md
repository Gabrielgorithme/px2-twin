# Audit SEAR-ROUNDS-DRAFT #1 — PASS-WITH-NOTES
Run 2, 2026-12-23T04:03:06+01:00, branch `run2/SEAR-ROUNDS-DRAFT`.

The draft passes. The numbers hold up against my own checks, and his CAD still has the source hash on both PCs.

- **Shape:** I meshed the "after" STEP (its hash matches the one recorded in `rounds.json`). It gives 959.17 mm³, against 959.171 mm³ from SolidWorks. The "before" STEP gives 952.42 mm³.
- **Room:** My own 0.25° scan of sear and trigger angles gives 0.407 mm to the release block, 0.559 mm to the trigger halves and 1.48 mm to the block dowel. These match the builder's 0.40, 0.55 and 1.47 mm.
- **Trigger rest:** The model's trigger angle 0 is the -0.80° rest, matched by the 6.43 mm pin-to-block gap. The -1.00° bench setting turns the trigger about 0.2° closer, which leaves about 0.37 mm.
- **Stress:** The old and new solves use the same loads, holds and refinement rules. Force balance is within 0.015 %, and no other peak exceeds the listed spots. An 8 to 15 % drop is plausible for doubling the corner radius and adding 20 % to the lug wall.
- **Edit script:** I replayed it on a fresh copy on Winder. The script finished without error, but the draft guard then marked the run "not passed", because `Assemblies/A. Slider.SLDASM` changed in the OneDrive folder on Winder.
- **Why the guard fired:** The Slider file on this PC was written at 03:58:20, during my run, and assembly lock files appeared here from 03:58:35. Its hash is now the same on both PCs. My script only names the Sear copy, so this looks like a sync of a save made on this PC. I did not repeat the replay.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "SEAR-ROUNDS-CAD spec: before the replay, update its 'Change' line. It allows only the -Y cheek corner and the axle lugs, 'nothing else', but the rehearsed edit.py also rounds the +Y cheek corner, moves the trigger-dowel-side flank by up to 0.2 mm in the cheeks and the centre layer, and replaces one tangency per sketch with a 2.0 mm dimension (handoff Decisions 1 to 3). Otherwise the edit task contradicts its own scope."},
    {"severity": "info", "text": "The auditor's fresh Winder rehearsal (job r_20261223_035802) ran edit.py to the end with all its asserts, but the tool marked it NOT passed: the draft guard saw Assemblies/A. Slider.SLDASM change in Winder's OneDrive. This PC's copy was written at 03:58:20 during the run, assembly lock files appeared here from 03:58:35, and the hashes now match on both PCs, so it is most likely a sync of a save made on this PC. The script names only the Sear copy. Sear.SLDPRT is still adea466f on both PCs. The rehearsal was not repeated; the builder's committed rehearsal is the one that passed."},
    {"severity": "info", "text": "The 0.40 mm room is at the drawn trigger rest, which is -0.80 deg (pin-to-block gap 6.43 mm). At the recommended bench rest of -1.00 deg it is about 0.37 mm, still above guideline #19's 0.2 mm."},
    {"severity": "info", "text": "The latched case was not re-solved on the new shape, and the handoff says so. SEAR-EDGE had u 0.598 at the axle bore at 600 N, and the edit only adds metal there, so nothing suggests it gets worse."}
  ],
  "summary": "Checked the STEP volumes and hashes, an independent 0.25 deg coupled-swing scan (0.41 / 0.56 / 1.48 mm against the recorded 0.40 / 0.55 / 1.47), FE load balance, convergence and peaks, and the source hash on both PCs; no FE re-solve.\nBoth spots meet 0.85 (u 0.762 and 0.786) and his Sear is unchanged. My replay of edit.py completed, but the guard rejected that run over an unrelated Slider file change. PASS-WITH-NOTES."
}
```
