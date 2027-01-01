# Audit TENS-TOPO-SETUP #1 — PASS-WITH-NOTES
Run 2, 2027-01-01T08:43:53+01:00, branch `run2/TENS-TOPO-SETUP`.

The setup passes, with one follow-up about a stress peak the handoff and `simple.json` leave out. I made one text-only fix to the recipe and committed it on the branch (`0bebce3fb`).

**What I checked**
- **Stresses:** I recomputed four of the 16 solves from the cached FE fields, and each matches `simple.json`. In the level dry-fire solve I opened, reactions balance the 5050 N pull, and the held nodes cover the side faces named in `setup.json`.
- **Loads and mass:** the force components, the 0.5 degree cases, the shot scaling and the 78.8 g all check by hand. The arm's vertical softness, about 1.88 mm per kN, agrees with the separate ringing model's 1.86.
- **Room:** rebuilding the free room from the STEP files gives 82 485 mm3. `check.py` skips the main string and the bolt, so I measured them: the string keeps about 1.07 mm and the bolt is over 10 mm away at rest.
- **Scope:** only `docs/tens_topo/` and the handoff changed.

**What the handoff leaves out:** the plain model's highest stress is at the top edge of the held side faces, not at any listed spot. It reads 410 MPa in the level dry fire and 462 MPa in `ring_down`, above the 368 MPa that a 1.25 safety factor allows. It comes from the way the bar is held, and it does not change the four recorded comparisons.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "TENS-TOPO: in the recommended set (side faces fixed) the highest stress on today's bar is at the top edge of the held faces, B(-230.7, 10.5, 22): 410 MPa in dry_level and 462 MPa in ring_down, against 368 allowed at safety factor 1.25. It sits on a keep body, so the optimiser may be unable to meet the factor or may add metal there for nothing. Exclude that edge when judging, or compare with the top-face hold (237 MPa at its own hold edge in dry_level). simple.json and the handoff do not mention it; the README recipe now does, without numbers."},
    {"severity": "info", "text": "check.py skips the main string and the bolt without saying so, while the README says every part was checked. Measured in this audit: string centre line 2.41 mm from the free room at the closest, about 1.07 mm after a 1.34 mm cord radius, so the 1.0 mm gap holds. The bolt is 10.7 mm away at rest."},
    {"severity": "info", "text": "The low rear edge's known value of 270 MPa is the glued ring model's. The contact solve reads 259, so the plain set is 3.5 % above that one: still well inside 10 %, and the source is stated in simple.json."},
    {"severity": "info", "text": "Today's table gives the middle u 0.55 with ringing. ring.json's mid_front spot, at (-201.2, 11.9, 18.9), reads 0.60 and is not listed. It does not govern."}
  ],
  "summary": "Recomputed four of the 16 solves from the cached FE fields, checked reactions and held nodes on the level dry fire, loads and mass by hand, arm softness against the ring model, and rebuilt the free room from the STEP files with string, bolt and limbs added. All three acceptance lines hold and no CAD file changed.\nPASS with one follow-up on the stress peak at the held faces' edge; one text-only audit fix committed (README recipe, step 4, 0bebce3fb)."
}
```
