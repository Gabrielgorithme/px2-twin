# Audit TWIN-UI4-B #1 — PASS-WITH-NOTES
Run 2, 2026-12-05T11:55:12+01:00, branch `run2/TWIN-UI4-B`.

I've finished the audit. **Verdict: PASS-WITH-NOTES.** Nothing blocks. This is a display-only change: no part, no number and no simulation changed.

- **Dark mode:** works and is remembered between visits.
- **No-value parts:** they are now the scale's 0.0 purple (#440154) with one cue, a fine diagonal hatch. One legend line explains it: "hatched purple = no sim value (not a 0.0)".
- **Effort colours off:** the parts render in their CAD materials, with the limbs black.
- **Colours:** both old greys are replaced by the scale's own 0.0 entry, so they can't drift apart. I recomputed the hatch stripe colour #d9cfe6 in the shader's colour space; it matches the code to 4 decimals. The black limb colour #0b0c0d is about 0.003 luminance, well under the 0.01 the self-test allows.
- **Materials:** the alloys agree with the design lock. The nut is D2 tool steel (the design lock froze it), the sear is 4140, and the release block is hardened. The test maps 26 named parts to their materials, and no part of the p2_pick build is left without one.
- **Screenshots:** I looked at three of the seven (desktop effort off, desktop dark, phone dark at 375 px). The limbs are black, the hatch reads, and dark mode looks consistent.
- **Protected files:** compared with `main`, the branch changes nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`. The latest commit only removes the two spec copies an auto-commit had added.
- **Recorded fact:** "the grey #8a8f98 / #c9ccd2 are replaced by the purple #440154 with a hatch, in `effort.js`" is correct.
- **Tests:** I didn't re-run them. The orchestrator already passed them, and nothing pointed to a weakened check.

Notes, none blocking:
1. In the cam view (`ws/mech.js:239`) the limb stroke still falls back to plain purple with no hatch, so a limb with no value would look like u = 0.0 there. The handoff flags this as an idea for later; it should go to UI4-A.
2. The 2D sections still use hatched light grey for no value, while the 3D view now uses hatched purple. That's two codes for one meaning, which the single legend line doesn't explain.
3. On the 375 px phone in dark mode, the legend line runs over the 3D model and is a bit hard to read. It is still usable.
4. The colours and finishes per part are display choices. They are labelled `assumed` in the code, which is correct.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "ws/mech.js:239 (UI4-A's file) still fills the cam view's limb stroke with K.noModel, now plain purple with no hatch, so a limb with no value would read as u=0.0 there; the handoff lists it as an idea and it should go to UI4-A.",
    "2D sections (section.js/mech.js) still draw no-value parts in hatched light grey while the 3D view uses hatched purple: two codes for one meaning, and the single legend line covers only the 3D one.",
    "Phone dark shot: the legend line 'hatched purple = no sim value (not a 0.0)' runs over the 3D model and is a little hard to read; still usable.",
    "Colours and finishes per CAD part are display choices labelled 'assumed' in looks.js; the alloys agree with mass_properties, the later CAD snapshots and DESIGN_LOCK §3 (NutV2 D2, sear 4140)."
  ],
  "summary": "Checked the full diff, the handoff Decisions, DESIGN_LOCK materials (D2 nut, 4140 sear, hardened release block), the self-test logic, and recomputed the hatch colour's linear RGB (matches to 4 decimals) and the limb luminance (~0.003 < 0.01). Viewed 3 of the 7 after-screenshots (desktop effort off, desktop dark, phone dark at 375 px); no file changed under run2/ops/CLAUDE.md/.gitattributes in the net branch diff; display-only change with no number touched: PASS-WITH-NOTES."
}
```
