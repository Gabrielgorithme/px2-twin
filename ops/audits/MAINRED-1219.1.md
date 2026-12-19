# Audit MAINRED-1219 #1 — PASS-WITH-NOTES
Run 2, 2026-12-19T20:39:32+01:00, branch `run2/MAINRED-1219`.

I'm passing this branch with notes. Nothing I found would give a wrong part, a wrong number or an unsafe mechanism.

**What I checked**
- **Read-only files:** the branch changes nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`.
- **Shot peaks:** `toy_shot_pack._build_series` now stores each sim peak that lands exactly on a 10 µs record at its unrounded value. It is code only: the test, timeouts, time budgets and markers are unchanged. The handoff measures the cold build (48.5 min for the file, 95 % of the build in latch_contact) and proposes remedies without applying them.
- **MidPlateV2 peak, by hand:** I read the display mesh files directly. A vertex sits 0.0003 mm from the FE peak node (2.28, 6.2, 10.714) and holds 135.75 MPa, the half-precision value of the FE's 135.78. It is the highest point within 3 mm. 135.78 / 455 = 0.2984, which matches the new `twin_u`. Both checks now read true (gap 0.000 mm, −0.00 %).
- **Check rules:** the new fallback in `tools/fe/twin.py` reuses the same lift distance rule, the 3 mm window and the 5 % limit. Nothing is loosened. It runs only when the old check on the twin's main mesh (the GLB) fails, so fields that already passed take the old path. The old numbers are kept in the file under `glb_*`.
- **Check data:** `_check/moving_5samples` is now on the 61,450-vertex display mesh.
- **Pinned numbers:** the three values in `test_fe_move.py` (121.27 / 121.27 / 0.2665 → 135.78 / 135.78 / 0.2984) are changed within the scope of Gabriel's 12-19 approval, recorded in `run2/lock/5_test_edits.md` and coordinator note 2. The twin value lands on the FE peak, inside his "within one element" condition.
- **Interpolation fix:** it only applies to points within 1 µm of an FE node that fall outside every element. It brings the cam field closer to the earlier reference (check 2: 9.49 → 3.56 %). The other 89 fields were not re-exported.

**Notes (none block)**
1. On phones, the lite level shows only 108.83 MPa at the corner, against the 135.78 colour-scale peak. The handoff records this and puts it out of scope.
2. The display mesh's highest value anywhere is 197.75 MPa, versus `part_max` 177.25. Both sit outside the peak window (held hole or load patch) and the gap was there before this branch.
3. Three tests in `tools/fe/test_fe.py` stay red: Sear, TriggerReleaseBlock and the 0be9d mesh set. They are parked with a card and need Gabriel or the coordinator to decide: a re-solve, an "approximate" tag, or a test edit.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Lite display level (phones) shows only 108.83 MPa at the MidPlateV2 corner vs the 135.78 MPa colour-scale peak; recorded in the handoff as out of scope, worth a later task.",
    "Display-mesh global max (197.75 MPa) differs from part_max (177.25, GLB vertices); both outside the peak window (held hole/load patch), was there before this branch.",
    "tools/fe/test_fe.py Sear (0 matching points), TriggerReleaseBlock (6) and the 0be9d mesh-set test stay red, parked with a card; they need a re-solve, an approximate tag or an authorised test edit.",
    "The display-mesh peak check runs only when the GLB check fails, so two fields can report peaks from different meshes; documented in Decisions, harmless as long as the viewer draws the display mesh."
  ],
  "summary": "Checked the diff, Gabriel's pin approval and its scope, that no read-only path changed, and the check logic (same lift rule and 5 % limit); by hand, read the display mesh pos/vm files: a vertex 0.0003 mm from the FE peak node holds 135.75 MPa (local max), and 135.78/455 = 0.2984 matches twin_u. Toy-pack unrounded peaks and the scoped interpolation fix are sound; PASS-WITH-NOTES."
}
```
