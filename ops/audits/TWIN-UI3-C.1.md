# Audit TWIN-UI3-C #1 — PASS-WITH-NOTES
Run 2, 2026-12-05T08:05:09+01:00, branch `run2/TWIN-UI3-C`.

I passed TWIN-UI3-C with notes; nothing blocks. The page is layout only and computes no numbers.

**Scope.** The branch only adds files: `px2_twin/web/3d/ws_v/c/{index.html, c.css, c.js}`, the handoff and three PNGs. No shared module, nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` is touched, and the new files have LF line endings.

**Wrong-number risk.** `c.js` only moves tiles between the stage and the rail and reads `samples[i].phase`. Every value comes from the shared `viewer.js` and `ws/workstation.js`, loaded unchanged.

**Missing ids.** I compared the element ids against `ws.html`. Each id this page drops (`ws-shot-toggle`, `ws-sub`, `cam-presets`, `w-*`, the drawers) is used only by `ws.html`'s own inline script and CSS, never by the shared modules. So nothing breaks silently and every value has somewhere to go. The 15 windows and the 14 miniatures match the handoff.

**Sanity check.** The section screenshot is consistent across the page:
- The latch readouts show nut on sear 533.8 N and sear on trigger 185.2 N, matching the section labels and the strip.
- The headline numbers (15.07 J, 41.2 m/s, 48/54) are identical on all three screenshots.
- At trigger pull the trigger section came onto the stage by itself, as the handoff says.

**Acceptance.** The page path, the default build `p2_pick`, the three screenshots, and 2D with 3D together by default are all there. The handoff has the function map, what left the main screen, the design rules and Decisions. None of the decisions touches a margin or one of Gabriel's goals. The orchestrator's targeted run passed and I saw no sign of a weakened test.

**Notes (not blocking):**
1. **The NOT AUDITED badge is hidden on the phone** (`c.css:177`). The handoff says it "stays on screen", which is only true on desktop. It should stay visible on the phone too, or the handoff should say it doesn't.
2. **The phone hides more than the handoff lists:**
   - the units on the cursor values (`c.css:208`): "draw force 329.6" with no N;
   - cursor values 9 to 12 (`c.css:205`);
   - the strip lanes;
   - the speed selector and the loop toggle (`c.css:222`). These two can't be reached from the phone at all.
3. **The phone layout is cramped:**
   - the pinned timeline covers part of the cursor values;
   - the miniature row doesn't appear in the phone screenshot;
   - the headline row is cut off on the right ("sir… 8").
4. **One claim I couldn't check without a browser run:** that `selftest=shot` fails `slider_ok` and `dry_ok` on `ws.html` as well. If it's true, that's a gap in the existing workstation worth its own task.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Phone hides the 'N sims NOT AUDITED' badge (c.css:177) while the handoff says that badge 'still says it on screen': true on desktop only. Keep it visible on the phone or say so.",
    "Phone also hides the readout units (c.css:208), readouts 9-12 (c.css:205), the strip lanes, and the speed/loop controls (c.css:222). Speed and loop are not reachable on the phone at all; the handoff's phone list names only the band names, event tags and shot status.",
    "Phone screenshot: the pinned timeline overlaps the second row of cursor values, the miniature row is not visible, and the headline row is clipped at the right edge.",
    "Handoff says selftest=shot fails slider_ok and dry_ok on ws.html as well (two timeline posts where one is expected). Not reproduced here. If true, it is a gap in the existing workstation worth its own task."
  ],
  "summary": "Verified the diff adds only ws_v/c/{index.html,c.css,c.js}, the handoff and 3 PNGs (no shared or protected file), that every element id ws.html drops is used only by ws.html itself, and that the screenshot readouts match the section labels and headline numbers (arrangement only, no value computed). Acceptance met; phone-layout and handoff-wording gaps are notes: PASS-WITH-NOTES."
}
```
