# Audit TWIN-UI3-B #1 — PASS-WITH-NOTES
Run 2, 2026-12-05T08:30:30+01:00, branch `run2/TWIN-UI3-B`.

I'm passing this with notes. I found nothing that would give a wrong number, a wrong part or an unsafe mechanism. Only one handoff claim is slightly overstated, about the phone layout.

**What I checked**
- **Scope:** the branch adds only `px2_twin/web/3d/ws_v/b/*`, `docs/twin_ui/v_b/*.png` and the handoff. No shared file is edited, and nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` changed.
- **Headline numbers:** `b.js` computes nothing new. Each tile reads `sampleValue` from `ws/series.js`, and the units come from the same `CHANNELS` table the windows use. The only arithmetic is seconds to milliseconds for the shot clock.
- **"Simulations audited" count:** it counts `status === "audited"`. In `core/validation.py:491` that status is only set when `audit_current` is true, so this agrees with the Validation panel. "0 measured" is also hard-coded on main's `ws.html`, so it is not a new claim.
- **Hand check of the main figure:** a 250 gr bolt is 16.2 g. At 41.2 m/s that gives ½ · 0.0162 · 41.2² ≈ 13.75 J. The Energy headline shows 13.76 J, which is 91.3 % of 15.07 J, the same as the panel's table.
- **Screenshots against the read-outs:** in both shots the tile headlines match the read-out tile underneath.
  - Desktop: draw 59.2 N at 61.8 mm, front flank 1.9 MPa against 1.94 in the read-outs, hand 35.8 N.
  - Focused trigger shot: nut on sear 533.9 N in both places.
- **Acceptance lines:** the page is in place with the default build `p2_pick`, 2D and 3D show together, and all three screenshots exist. `stills_b.py` closes the browser in a `finally` and checks that none is left. No videos. The handoff has the function map, what left the main screen, the design rules and Decisions. The static test checks that every `ws.html` id is on the new page. All five Decisions keep the shared code untouched and lower no margin.

**Notes (not blocking)**
1. **Parts tree on the phone:** below 768 px, `b.css:184` hides the Parts button. `ws.html` keeps it on phones, and the handoff says "Nothing else is hidden" without mentioning it. Parts can still be picked in the 3D view, but the tree itself can't be opened on a phone. Show the button, or record this in the handoff's phone rules.
2. **Phone top bar:** it shows only three of the five figures; "coupled simulations" and "measured" are missing. The handoff doesn't list this either.
3. **Cam tile:** the headline says "axle load", but the channel is the left axle only (`pin_load_left`). Calling it "axle load (left)" would match `CHANNELS`.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Phone (<768 px): b.css:184 hides the Parts (CAD tree) drawer button, which ws.html keeps on phones; the handoff says 'Nothing else is hidden' and does not list it. Show the button or record it under the phone rules.",
    "Phone top bar shows only 3 of the 5 header figures (coupled simulations, measured are dropped); not listed under 'What left the main screen'.",
    "Cam tile headline label 'axle load' is the left axle only (CHANNELS axle = pin_load_left); 'axle load (left)' would match the channel label."
  ],
  "summary": "Checked that the diff touches only ws_v/b plus docs, that every headline is a payload read (sampleValue/CHANNELS, audited ⇔ audit_current), and the screenshots against the read-outs; hand check: bolt KE ½·0.0162·41.2² = 13.75 J vs 13.76 J shown (91.3 % of 15.07 J). Acceptance lines met, no protected file touched; passes with notes on phone-layout omissions not recorded in the handoff."
}
```
