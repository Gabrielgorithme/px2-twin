# Audit STR-SIZE #1 — PASS-WITH-NOTES
Run 2, 2026-12-04T21:47:33+01:00, branch `run2/STR-SIZE`.

I'm passing STR-SIZE with notes. Every number I checked by hand holds, the JSON rebuilds identically, and nothing protected was touched.

**What I checked**
- **Diff:** the branch differs from `main` in three files: `data/string_spec.json`, `docs/handoffs/STR-SIZE.md` and `docs/strings/str_size.py`. The latest change on the branch is only the merge from `main`, so nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` came from the builder.
- **Rebuild:** I re-ran `str_size.py` and the working tree stayed clean, so the committed `string_spec.json` is exactly what the script produces.
- **Hand checks:**
  - **Strand data:** 0.2221 g/m, 556 N break, fibre area 0.2096 mm², strand EA 17.0 kN, so primary EA 170 kN and cable EA 238 kN.
  - **Twin EA:** the series formula matches `shot_dynamics/model.py:17` (k = EA / (Lp + r² Ls)) and gives 222.6 kN.
  - **Cable dry fire at the top of the EA band:** BAL-04's 708 / 1657 N, interpolated log-log and scaled ×1.2005, gives 1,865 N. The knob eye leg (7 strands, about Ø1.586 bare) has D/d 7.57, bend efficiency 0.818 and strength 4,776 N, so SF 2.56.
  - **Primary shot at the nock:** 797 N against a 2,356 N strength gives SF 2.95.
  - **Tightest fit:** the served centre is at most 2.846 mm in the 3.0 mm hook notch, leaving 0.154 mm.
  - **Creep:** the cocked cable holds 8.2 % of its strand sum, under the 10 % target.
- **Limits:** the cam dry-fire limits the handoff cites (271 kN at knob setting (b), 266 at (c), both at E35) match `docs/established/TENS-OPT.md`. The handoff uses the lower 266, which is the conservative choice. The three seat-geometry sources the script relies on (`cam_grooves_hooks.md`, `bolt.md`, TRIG-NUT §6) I did not re-read; their values were taken from the script as given.

**Why notes and not a blocker**
The main issue is the cam comparison in §5 and decision 2. It sets this cord's EA band, used with loads scaled to E40, against cam limits stated at E35. AS-SIZE's own conversion (320 kN at E35 is about 270 at E40) puts the cam limit near 225–230 kN at E40. At that level the top of the band (270 kN) is about 18 % over, not 1.6 %. The 12-strand alternative (top 240 kN) is also over, so the choice between 12 and 14 strands doesn't flip. The nominal 222.5 kN is still roughly at the limit. Earlier tasks also state the cam limits at E35, and the handoff labels them E35, so I'm recording this as a note.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Section 5 and decision 2 set the cord's EA band (used with loads scaled to E40) against the cam dry-fire limit at E35 (266/271 kN). At E40 the cam limit is about 225-230 kN (AS-SIZE: 320 at E35 is about 270 at E40), so the band top of 270 kN is about 18 % over, not 1.6 %. The 12-strand option (top 240) is also over, so the 14-strand choice stands. The handoff should say 'E35' next to the 1.6 % and give the E40 figure, and the measured-EA step in the build notes is what settles it.",
    "Gabriel picked knob setting (b), and TENS-OPT gives 271 kN there. The handoff's 266 kN is setting (c), which is conservative. At (b) and E35 the band top of 270.2 kN sits just under the limit.",
    "'Both runs survive the lock's EA 1200 kN dry fire (SF 1.33 / 1.08)' rests on assumed realised strengths and falls below 1 at -19 % strand break. Better worded as 'EA 1200 is not reachable with these cords (top 289 kN)', as decision 3 already argues.",
    "The 556 N strand break is a retailer figure and is the input that moves the result most. The primary nock shot factor drops to 2.39 against 2.5 at -19 %. Add a one-bundle break to the pull test in the build notes.",
    "Serving compaction (0.8-1.0 of the thread diameter per side) is a rule of thumb, and the hook-notch and cam-groove fits have only 0.154 mm clearance. The 2.9 mm caliper go/no-go in the build notes is the right guard."
  ],
  "summary": "Checked the 3-file diff (no protected paths), rebuilt string_spec.json (identical), and hand-checked strand mass/break/EA, the twin series EA (222.6 kN, matches shot_dynamics), cable dry fire (1865 N, SF 2.56), nock shot SF 2.95, the hook-notch fit (0.154 mm) and creep 8.2 %; all hold. The only issue is the cam dry-fire limit quoted at E35 against E40 loads; it does not flip the 12- vs 14-strand choice, so PASS-WITH-NOTES."
}
```
