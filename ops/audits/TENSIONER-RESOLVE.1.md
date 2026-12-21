# Audit TENSIONER-RESOLVE #1 — PASS-WITH-NOTES
Run 2, 2026-12-21T19:15:54+01:00, branch `run2/TENSIONER-RESOLVE`.

I passed TENSIONER-RESOLVE with notes: the main results check out, and the one open question is the root edge at the dry fire's true peak load, which the handoff already reports honestly as open.

**Geometry.** Gabriel's `Tensioner.SLDPRT` in OneDrive hashes to c86d93de…. That matches the 12-20 resync record and the source the STEP export came from. The SolidWorks volume is 19 772.8 mm3, so the analysis runs on the part as it is in his CAD.

**Loads.** I recomputed the dry-fire load scale-up from `dry_loads.json`. At E 35 and E 40 the ratios give 1.9081 at EA 222.5 and 1.876 at EA 272, which reproduces Ts 2798 / 3117 N. Today's twin load at the brace crossing (1466 N) is within 1.4 % of the earlier dry-fire study's value interpolated to E 37.

**Rows.** I checked the stress-per-kN times load arithmetic:
- Wing at the true-peak dry fire, EA 272: 108.55 × 3.117 = 338 MPa, u 0.736.
- Root 0.6 mm from the edge: u 0.851.
- Root on the sharp edge itself: u 1.016. The builder calls this singular, and the passes back that up: +16 % on the last mesh halving, right on the edge.

The old values quoted for comparison (188.5 / 136.4 and 114.2 / 144.0 MPa/kN) are in the files named.

**Hand checks.**
- **Wing:** a rough lug and plate-bending estimate gives about 60 MPa/kN nominal, so 108.5 with a stress concentration around 1.5–2 is plausible.
- **M4 riser screws:** I re-derived 2348 N per screw and 1352 N of friction capacity, and the 2.37 shear margin for grade 12.9.

**Rules.** Nothing under `run2/`, `ops/`, `tests/` or `docs/established/` was changed, and no test was weakened. The allowables 460 / 338 MPa are rule 24, and the dry-fire rule is row 28.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Tensioner root edge (block side y 10.5 / plate underside z 17.9, x -220.8..-216.0): at the true-peak dry fire EA 272 the band is u 0.85-1.02 against rule 28 (no yield, real limit), with the top singular. Once DRYFIRE-EA-LOAD fixes the load, solve that edge with the cutter's real corner radius (r 0.2/0.5/0.75) on an exact OCC solid, with the docs/tens_resolve/cases.py loads, to get an actual number."},
    {"severity": "follow_up", "text": "Wing peak 108.5 MPa/kN sits exactly on the 4.5 mm exclusion radius around the knob axis (4.53 mm), so the reported wing value is set by the mask, not by a local maximum. Inside the mask the slot-edge value reaches 166 MPa/kN, which is 517 MPa at the true-peak dry fire EA 272 (> 460). TENS-ROOT2's convention treats it as a load-model artefact covered by AS-SIZE's bearing hand check. Confirm with a contact model (M6 shank in the slot) before the dry-fire verdict is closed."},
    {"severity": "follow_up", "text": "M4 riser screws slip at the true-peak dry fire for every grade (2348 N per screw vs 1352 N friction for 12.9) and then carry the load in shear (8.8: margin 1.38). Check the bought grade in the BOM and the hole bearing after slip when the dry-fire load is fixed."},
    {"severity": "info", "text": "The 'root R2 corner' row is called converged from passes 1->2 (+0.5 %), but pass 2 added only ~400 nodes; it is fair as the low end of the band, not as a converged peak of the part, which is how results.json words it."},
    {"severity": "info", "text": "The cove variant (key 2ff59a81...) is not used in any row, and manifest.d marks it INVALID / do not export, as the handoff says."}
  ],
  "summary": "Checked the CAD hash (OneDrive SLDPRT c86d93de... = 12-20 record) and the 19 772.8 mm3 volume, the dry-fire load ratios recomputed from dry_loads.json, the per-kN x Ts rows (wing u 0.433 shot / 0.736 true-peak dry), the old-vs-new sources, wing and M4-joint hand estimates, and found no protected files or weakened tests. PASS-WITH-NOTES: the root edge at the true-peak dry fire (band to u 1.02, singular) stays open and is correctly reported as open."
}
```
