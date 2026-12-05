# Audit TWIN-UI4-A #1 — PASS-WITH-NOTES
Run 2, 2026-12-05T12:06:03+01:00, branch `run2/TWIN-UI4-A`.

I found nothing that blocks this branch. My verdict is **PASS-WITH-NOTES**.

**What I checked**
- **Protected files:** the branch changes nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` compared with `main`. The two spec files that were committed by mistake were taken out again in `3b8519a6`.
- **Item 1, front page:** "/" now redirects to `/web/3d/ws_v/a/index.html?build=p2_pick`. `tests/test_api.py` checks that target and that the page loads, and it still checks that `/web/3d/ws.html` and `/panels` load. The old check for "PX2 Digital Twin" moved to the `ws.html` page; nothing was weakened.
- **Item 4, cam outline:** the stored file gives the string track within 0.024 mm of the CAD rim (max). The cable track is off by up to 4.55 mm (1.93 mm at the 90th percentile). The handoff states this and explains it: the sim's cable track is a full R11 circle, but the CAD hub is not round where the cable is anchored. The holes match the handoff: bore r 4.98, post r 3.49, four lightening holes.
- **Right cam:** I built the real p2_pick timeline. The right cam's position is the left one mirrored and its angle is the left angle with the sign flipped (278.74° and −278.74°). With those values, the code's mirror formula gives exactly the left cam mirrored across the centreline. The top-view screenshot agrees.
- **Item 3, held cam:** on the 241-sample timeline, zero-based indices 112–126 have no cam pose. The samples on either side are at 174.81° and 174.68°, so holding the nearest pose shows a state that really was simulated at full draw. The badge "held: cams at s. 112" and the 174.8° footer match.
- **Item 2, closer bushing:** it uses the sim's own outline from the payload and is drawn around the closer rod, hatched and labelled.
- **Item 5, top view and pin loads:** the "Pin loads" button brings back the unchanged pins view. The top view's footer also shows the worst slider pressure per pin.
- **Decisions:** none of the choices in the handoff lowers a margin or a limit. Each is a display choice and the least disruptive option.
- **Screenshots:** I looked at three of the "after" pictures (items 2, 3 and 5). Each shows what the handoff describes.

**Notes (none block)**
1. The handoff's sample numbers in item 3 are off by one. It says samples 112–126 (index 111–125); the empty ones are really zero-based index 112–126, which is s.113–127 counted from 1. The held samples it names (s.112 and s.128) and the badge are right.
2. The page draws the cable track as a full R11 circle on top of a CAD hub that is not round. Up to 4.55 mm of the gap shows where the cable anchors. This is disclosed and is only a display question here, but someone should eventually decide whether the sim's cable track or the CAD hub is the true shape.
3. The closer bushing is matched to the closer rod by a "within 3 mm" rule. If no outline is within 3 mm, the page quietly falls back to drawing only the rod, with no message saying so.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Handoff item 3 sample labels are off by one: on the 241-sample p2_pick timeline the empty cam poses are 0-based index 112-126 (s.113-127), not 'samples 112-126 (index 111-125)'. The held samples it names (s.112 / s.128) and the badge are correct.",
    "Disclosed: the build's cable track (full R11 circle) is up to 4.55 mm from the CAD cable-layer rim (p90 1.93 mm) where the cable anchors on the non-round CAD hub. Display only here; a later task should decide whether the sim's cable track or the CAD hub is the true shape.",
    "TriggerSection picks the closer bushing by a 'centroid within 3 mm of closer_rod_C' rule; if that fails it falls back to the bare rod with no message. A console warning would make that visible."
  ],
  "summary": "Checked the diff (no protected paths), the redirect and tests, the cam_outline JSON numbers against the handoff, the right-cam mirror maths against a real p2_pick timeline (angle and y negated), the held-cam gap and its edge angles (174.81/174.68 deg), and three of the after screenshots. All 5 items are delivered and the claims are backed; only a labelling off-by-one and disclosed display notes remain: PASS-WITH-NOTES."
}
```
