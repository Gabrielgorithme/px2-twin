# Audit TWIN-UI4-C #1 — PASS-WITH-NOTES
Run 2, 2026-12-05T13:05:23+01:00, branch `run2/TWIN-UI4-C`.

**Verdict: PASS-WITH-NOTES.** Nothing blocks. I found no wrong part or number and no unsafe mechanism, and the branch doesn't touch `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`.

**What I checked myself**
- **Reproduced the swivel numbers.** I built the p2_pick timeline (250 gr, 300 kN) and re-ran `swivel_clearance.py`. The output matched the committed rule file exactly, and the working tree stayed clean:
  - travel +44.5° to −86.0°
  - 2 mm margin lost below lever −137.5°
  - clash onset −138.55°
  - 57.7 mm³ at the rear stop, about 6.16 mm from the bolt
  - with the swivel left static: clash from −115°, 3000 mm³
- **Checked "turning the swivel can't clear it" a second way.** At the rear stop (−139.69°) the overlap is 3000 / 1899 / 1590 / 57 mm³ with the swivel at 0 / −30 / −60 / −86°. Turning further back, past the stop, only brings it to 41–48 mm³, so the clash really can't be avoided within the swivel's travel. The arm keeps 1.88 mm from the bolt (the handoff says 1.9). The boss is roughly 5.7–6 mm in radius around the bolt.
- **Checked the rule table.** It is monotone. It keeps at least 2.0 mm down to −137.0°, and the swivel starts turning just past −113.5° (−0.76° at −114°), as the handoff says.
- **Checked the code.** The viewer turns the swivel the same way and about the same pivot as the Python check. The trigger is driven by `poses.lever`-style contract angles through the same `deltaMatrix`, with 0° as the reference. The `na_marked` self-test change is a narrow adaptation that is written up in Decisions; it does not weaken the check. The −135° screenshot shows the swivel swung back toward the grip.
- **Acceptance lines:** Safe, Fire and release screenshots are present, browser cleanup is handled through `browser_life.Headless`, there are no videos, and the handoff has a `## Decisions` section.

**Notes (none blocks)**
1. The second recorded fact says "~58 mm³ at the rear stop whatever the swivel angle", which reads as if the overlap were the same at any angle. It isn't: it is 3000 mm³ with the swivel left static and 1590 mm³ at −60°. The 58 mm³ figure is the best case, at the −86° stop. Suggested wording: "the clash cannot be cleared at any swivel angle; at least ~58 mm³ (best case, swivel at its −86° stop)". This doesn't change any decision or what gets built.
2. The real finding is that the arm plates reach the swivel boss 1.14° before the rear stop. This is CAD, not display, so it should reach whoever next touches the rear-stop or arm geometry. The 140° crank cap doesn't fully clear it on the 12-04 export.
3. The rule file names the first angle where the margin is lost (−137.5°, `margin_lost_below_lever_deg`), but the handoff names the last angle where it holds (−137.0°). Both are right; the handoff should say which convention it uses.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Recorded fact 2 wording: '~58 mm3 at the rear stop whatever the swivel angle' overstates; volume is 3000/1899/1590/57 mm3 at swivel 0/-30/-60/-86 deg. Reword to 'cannot be cleared at any swivel angle; >= ~58 mm3 (best case, swivel at its -86 deg stop)'. Not material to any decision.",
    "The arm-plate vs HandleSwivel-boss clash from lever -138.55 deg (1.14 deg before the rear stop) is a real CAD finding; worth carrying to the next rear-stop / arm geometry task (the 140 deg crank cap does not fully clear it on the 12-04 export).",
    "Rule JSON 'margin_lost_below_lever_deg' = -137.5 (first table point failing) vs handoff 'below -137.0' (last point passing): consistent, but state the convention."
  ],
  "summary": "Re-ran swivel_clearance.py on a freshly built p2_pick timeline: travel, onset -138.55 deg, 57.7 mm3 rear-stop clash, 3000 mm3 static case and the table all reproduce exactly; independently confirmed the clash can't be avoided by sweeping swivel angles and the bolt clearance (1.88 mm); reviewed animate.js/viewer.js pivot and turn direction and the self-test change. PASS-WITH-NOTES: one recorded fact's wording overstated (not material)."
}
```
