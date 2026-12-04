# Audit CAD-STR #1 — PASS-WITH-NOTES
Run 2, 2026-12-04T15:24:47+01:00, branch `run2/CAD-STR`.

I'm passing CAD-STR with notes. I found nothing that would produce a wrong part, a wrong number or an unsafe mechanism.

**What I checked:**

- **Geometry is reproducible.** Rerunning `string_geometry.py` gives a `string_geometry.json` identical to the committed one, and the printed lengths match the handoff: Lp 230.655 / 230.566 mm, fixed point to throat 34.847, primary eye 37.912, H1 eye 54.697, finished primary 606.829 / 606.651, cable 157.943 / 155.331 mm.
- **Path chains checked with my own code.** All 18 path chains have no gaps, every joint is tangent within 1e-6°, and every arc end sits on its radius. Lengths fit the stated conventions: 2 × (230.655 + 34.847) = 531.004, which is the Load main path. The volume claim also holds: π·1.5²·606.829 ≈ 4289.4 mm³.
- **Knob-(b) pose claim.** The poses quoted in the handoff match row (b) of `docs/tens_opt/slot_dial.json`. Feeding them through `string_paths.py` in memory reproduces the cable at 157.573 / 157.574 mm. It is labelled `simulated`, which is correct.
- **SolidWorks, read-only, with PX2 open in the Load configuration:**
  - The three Load `_ext` parts are resolved, fixed and at identity. The three Preload `_ext` parts and all four virtual strings are suppressed, not deleted.
  - The only rebuild message is the pre-existing `MirrorA. Cam-3` warning.
  - The six parts have no external references and no rebuild errors. Their sketches contain only lines and arcs, are fully constrained, and their lengths equal my numbers to 1e-4 mm.
- **Files on disk.**
  - The backup zip exists and was written at 13:23, before the first edit.
  - Since then only `PX2.SLDASM` and the six new parts have changed, so "only PX2 saved" holds.
  - The snapshot is committed and listed in `classification.json`.
  - Nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` changed.

**Not checked:** I did not switch PX2 to Preload, to avoid a configuration switch on the shared session. The Preload state and the interference and clearance tables rest on the builder's own reads and snapshot.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Cable as drawn is 157.94 (Load) vs 155.33 (Preload) mm: these two values describe one physical cord, and the 2.6 mm gap is inherited from CAD-A3 decision 2. It is documented, and the spec says not to re-pose the limbs here. The pose fix in handoff section 3 checks out (157.573/157.574 reproduced from slot_dial.json row b), but until a limb-mate task applies it, the CAD cable length is not a build length. Use STR-03 section 8 (168.87 knob centre to throat, knob slot takes up the excess).",
    "The acceptance line 'lengths within 0.1 mm of STR-03 section 8' holds for the primary (+0.082/-0.007) and for the cable at STR-03's knob-(a) convention (160.861 vs 160.87). The as-drawn knob-(b) cable compares only with TENS-OPT (b) 157.58 (+0.36/-2.25), as noted above.",
    "Auditor checked only the Load configuration live (states, identity transforms, rebuild warning). The Preload configuration state and the interference/clearance tables rest on the builder's reads and snapshot.",
    "The -y knob sits at y -38.599 against +38.499 for the +y knob, which makes the -y cable 0.04-0.07 mm shorter. Inherited from CAD-A3 and far below shop tolerance; worth squaring when the knobs are next touched.",
    "string_paths.cable() picks tangent points using hard-coded reference angles (fang/sang per pose). For a large pose change (more than about 90 degrees) the HOWTO should say to check that the picked tangent point is still the right one. The assertions in string_geometry.py would catch a broken chain but not a wrong-side tangent that still joins up.",
    "Lock files (~$*_ext.SLDPRT) are present: the six parts are still open in SolidWorks. Close them before any file move."
  ],
  "summary": "Reran string_geometry.py (JSON identical), checked every path chain independently (continuity, tangency, arc radii, lengths vs STR-03 section 8), reproduced the knob-(b) pose cable closure from slot_dial.json, and read PX2 and the six parts live in SolidWorks (Load: identity-fixed, virtual strings suppressed, only the pre-existing warning; parts: no external refs, lines and arcs only, fully defined, lengths equal to 1e-4 mm), plus backup, mtimes and snapshot. No C1 defect; verdict PASS-WITH-NOTES."
}
```
