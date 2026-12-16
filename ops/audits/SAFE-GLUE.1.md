# Audit SAFE-GLUE #1 — PASS-WITH-NOTES
Run 2, 2026-12-16T02:55:37+01:00, branch `run2/SAFE-GLUE`.

I've finished the audit. **Verdict: PASS-WITH-NOTES.** The glued bolt fails one check (snapping into the Fire stop), and the builder correctly kept the tapped SAFE-SOURCE design.

**What I checked**
- **Changed files:** the branch adds only three files: the handoff, `docs/safe_glue/safe_glue.py` and `docs/safe_glue/safe_glue.json`. Nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` changed.
- **CAD untouched:** `SafetyBolt.SLDPRT` was last written on 12-14 at 15:41, by the SAFE-SOURCE edit. The acceptance lines say a failed check keeps the tapped design, so the SolidWorks checks (rebuild, mates, backup zip) don't apply.
- **Recorded facts match the JSON:** the snap forces are 102.3 / 170.6 / 341.1 N at 0.3 / 0.5 / 1.0 m/s. The S3 bond capacity on TRIG-GLUE's 2.4 MPa allowable is 53.09 mm² × 2.4 = 127.4 N, so it fails from 127.4 / 341.1 ≈ 0.37 m/s. With 648's average-shear reading the capacity is 223 N, so it fails from 0.65 m/s. Both are labelled `assumed` or `simulated`, which is correct.
- **My own hand checks:**
  - The bare core alone gives ρcAv ≈ 63 N at 0.5 m/s, which matches the builder's figure.
  - Treating the neck as a spring with a mass on the end (stiffness 206000·π/11.1 ≈ 5.8e4 N/mm, moving mass 1.44 g) gives about 145 N at 0.5 m/s. The chain model's 171 N is close, and the gap is reasonable for a model that includes the stress wave.
  - The glue line's shear stiffness (about 1.5e6 N/mm) is about 25 times the neck's, so treating the bond as rigid is fair.
  - The thumb-speed estimate: 9 N over 3 mm with 40 g gives about 1.16 m/s, as the handoff says.
- **Convergence:** I re-ran the impact model at 63 and 249 nodes and got 176.3 and 176.2 N, against 171 N at the default 125 nodes. That spread is too small to change the verdict.
- **Other numbers:** the tapped neck under the same snap is 170–340 N / 3.39 mm² = 50–100 MPa, as stated. The speeds where each reading fails are consistent with the table.

**The decision:** keeping the tapped design is the status quo. It lowers no margin and changes nothing that gets built, so it is the least disruptive option under section 0.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "The tapped-bolt comparison reuses the glued chain's 170-340 N; the M2.5 rod has a different mass and impedance, so its own snap force will differ somewhat. This is not used for any verdict (the tapped design is the status quo), but the line could say 'about'.",
    "The stop-impact model ignores the higher strength of adhesives at a pulse of tens of microseconds (the handoff says so). Since the failure speed (0.37 m/s) sits inside the assumed thumb range, a short test (glue one sleeve and snap it a few hundred times) would settle it if Gabriel still wants the glue.",
    "The default 125-node run gives 171 N at 0.5 m/s; 63 and 249 nodes give 176 N (about 3 %). The recorded 102/171/341 N are slightly low, but this changes no pass/fail.",
    "Item 4 says 641 fails at every speed and 648 would need to go back on the list. That is right and moot while the tapped design stays."
  ],
  "summary": "Checked the diff (3 doc/script files, nothing protected, CAD untouched since SAFE-SOURCE on 12-14 15:41), the recorded facts against safe_glue.json, a hand estimate of the snap force (lumped neck spring about 145 N vs 171 N simulated, bare-core ρcAv 63 N), node convergence (176 N at 63 and 249 nodes) and the failure speeds (127.4/341 → 0.37 m/s, 223/341 → 0.65 m/s).\nThe glued design fails the stop-impact bond check and the tapped SAFE-SOURCE design is correctly kept with the reason recorded: PASS-WITH-NOTES."
}
```
