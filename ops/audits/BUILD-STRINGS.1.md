# Audit BUILD-STRINGS #1 — PASS-WITH-NOTES
Run 2, 2026-12-23T15:34:10+01:00, branch `run2/BUILD-STRINGS`.

The task passes with notes. The sheet's lengths, twist and bedding loads hold up against my own checks, and nothing found would make a wrong or unsafe string.

- **Lengths:** The sheet's cable is within about 0.1 mm of the twin's. The twin's Ls of 166.85 mm works out to 165.20 mm from knob to throat, against 165.32 mm on the sheet. The string agrees with the twin's Lp on the same basis.
- **Hand formulas:** I recomputed the eye loops, twist shortening, post spacing, cord to cut and bolt speeds. All match the log.
- **Bow behaviour:** I re-solved the base case and the cable 1 mm short; both match the log's table. A third solve with the cable 0.455 mm long fits its slope. At limb E 37 the base case still gives 256.0 mm axle to axle. I stopped the E 37 short-cable run before it finished, so that case is estimated from the slope.
- **Bedding loads and strengths:** They match their source documents.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "docs/strings/BUILD_STRINGS.md section 4: the 0.76 % strain for a cable 1 mm short is on the nut seat. With the string on the carriage hooks at full draw (DRAW-STRETCH README: 0.747 % with membrane today) the same +0.023 % gives about 0.770 %, i.e. no margin left to the 0.77 % limit (estimated from the slope, not solved). Add the hooks figure, and say not to take up the Tensioner past 256.0 mm axle to axle, because over-tightening does the same as a short cable."},
    {"severity": "follow_up", "text": "Bedding the cables needs a scale reading at least 150 kg, a closed frame, a turnbuckle and links rated 300 kg. My search of SHOPPING_LIST.md for crane scale and turnbuckle found nothing. Confirm what Gabriel owns or list the items, otherwise the 1400 N cable bedding may be skipped."},
    {"severity": "info", "text": "TWIN-FIX4 says the twin's cable is the CAD cable with 0.71 mm taken up at the Tensioner. Most of that is the thinner cord on the cam disc: the twin's arc starts at 120 deg, the real fixed point is at 172 deg. Removing that arc gives 165.20 mm knob to throat, so the sheet's 165.32 matches with no 0.71 mm take-up."},
    {"severity": "info", "text": "The 8-turn lower bound for the string is 0.38 turn per inch, below BCY's 1/2 to 3/4. It is acceptable as a trim range, but the sheet does not say it is outside the maker's advice."}
  ],
  "summary": "Recomputed the loop, twist, post, cord-length and speed formulas, traced loads and strengths to their sources, and re-solved p2_sized: base 256.0 mm / 368.9 N / 15.45 J, cable -1 mm 253.59 mm / 385.2 N / 0.760 %, both as logged; cable +0.455 mm fits the logged slope.\nThe sheet's cable matches the twin's within about 0.1 mm; docs only, both pointers present, no design number or test changed. PASS-WITH-NOTES."
}
```
