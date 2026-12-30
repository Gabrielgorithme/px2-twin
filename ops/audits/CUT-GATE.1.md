# Audit CUT-GATE #1 — PASS-WITH-NOTES
Run 2, 2026-12-30T13:23:47+01:00, branch `run2/CUT-GATE`.

The page holds up: hashes, piece counts and the main load levels match their sources. I corrected five lines of wording in `docs/mfg/CUT_GATE.md` and committed them on the branch (`dd711790c`). No number changed, and `tests/test_line_endings.py` still passes.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Tools list: add the 0.6 mm ball mill (R0.3, neck at least 3 mm free) for the screw recess of PlateSliderV3_M. It is a must-buy on no list, and the recess cut with a 0.2 corner instead reads u 0.96. The phone page now says so, but docs/procurement/tools_list.csv still lacks it."},
    {"severity": "follow_up", "text": "Rear limb holder and riser: the 10 mm pin hole is opened to 9.8 and reamed 10H7 through both parts, with the holder screwed in place (HOLDER-PINHOLE apply.py, SHOPPING_LIST.md line 428). The page only said '10H7 hole'; I added the shared hole to the holder's row. Put the same line in docs/mfg/MACHINING_NOTES.md, which has no riser section, so the riser's hole is not finished alone and the pin ends up misaligned."},
    {"severity": "info", "text": "The 37 'ready' pieces include the bolt guide, whose lugs are fitted to the middle plates' finished pockets, and those plates wait for the coupon. The page and the handoff both say 'after the middle plates', so 36 pieces can really start today. All reamed holes also need the T01 reamer set, not bought, and the handle's reamed parts need their pins on the table; both are only in the details."},
    {"severity": "info", "text": "Cam line, corrected in the audit fix: the page offered 'a neck 3 mm wider' as about 1.3 times stronger. The solved shape (CAM-FEET n1) also has a larger string seat, a smaller window and the cable post's hole filled, and the neck alone was never solved. The page now names the neck and the larger seat, not the last two changes."},
    {"severity": "info", "text": "Known-and-left list, corrected in the audit fix: it said limb posts and riser pass 0.85 in the hardest dry fires. POST-SWING gives the posts 0.79 at most, and RISER-CORNER-CAD gives the R6 corners 0.74 at most (0.85 at the 10 mm pin's hole with a smooth push that reads high). The bolt guide's front lug, 0.94 to 1.00 in the worst of 30 (GUIDE-LUG), is not in that list."},
    {"severity": "info", "text": "The Tensioner's 'highest load level' cell gave only the rear corner's 0.78, while its low edge reads 0.97 when it rings. That was already listed under 'Known and left as is'; the row now points there."}
  ],
  "summary": "Hashed every CAD file in the tables against today's OneDrive files (all match), recounted 65 pieces = 37 / 26 / 2 / 0 and compared them with reference.json, re-ran cad_stale (clean, exit 0), and traced most of the governing u values, the cam margins and the 765 N cushion gate to their source files.\nPASS-WITH-NOTES: every machined part has one state and one reason; five wording lines in CUT_GATE.md corrected in one 'audit fix:' commit (dd711790c), no number changed."
}
```
