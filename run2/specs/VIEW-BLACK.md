# Spec for VIEW-BLACK: a black (OLED) theme, and quiet accuracy tags

Added 2026-12-08 by the coordinator, on Gabriel's direction (12-08): "My main priority is trigger system, cams,
carriage and arm in cool looking FEA that looks good animated. [...] I'm fine with accuracy warnings as long as they
don't clog the view and are elegantly placed to keep the design minimalistic." He also wants a "black" mode with an
all-OLED-black background.

### Why
- Dark mode today uses a dark grey background. On an OLED screen Gabriel wants true black (#000000) behind the
  crossbow, with the FE colours standing out.
- Some FE fields are knowingly approximate (first: FE-MOVE's moving field, Gabriel's option (a) of 12-08). The twin
  must say so without cluttering the view.

### Work
1. Black theme.
   - A third choice "Black" in the Theme row (`ws_v/a/va_look.js`, next to Light and Dark), remembered in
     `px2.va.theme` like the others; `?theme=black` works like `?theme=dark`.
   - Black is dark with every background at exactly #000000: page, 3D viewport clear colour, every sub-window and
     2D figure paper (`ws/theme.js`: reuse the dark colour map and swap only the paper and panel backgrounds),
     menus and panels.
   - Ink, outlines, grid and legends keep the dark theme's colours unless the contrast check below fails on black;
     then lighten only those.
2. Accuracy tags.
   - A field entry in `data/fe_fields/manifest.d/<ID>.json` may carry
     `"accuracy": {"level": "approximate", "note": "<one short line>"}`. The server passes it through with the field.
   - Viewer: when a shown field has it, a small muted mark (for example "≈") sits next to that part's name in the
     part panel and next to the legend's title. The note shows on hover (desktop) or tap (phone) only.
   - Nothing is drawn over the 3D view. No banner, no pop-up, no extra colour.
   - A field without `accuracy` looks exactly as before.
3. Keep light and dark exactly as they are.

### Acceptance (checked by numbers, no screenshots for Gabriel)
- Theme check run in black: background pixels of the page, the 3D viewport and every 2D sub-window read (0, 0, 0).
  No light leftovers (the same offender lists as the dark check, all empty). Text and legend contrast at least
  4.5 : 1 against black, measured.
- Light and dark: `test_va_theme.py` and `test_va_look.py` pass unchanged.
- Accuracy tag: a test field with `accuracy` shows the mark in the part panel and the legend, with the note in the
  title or tooltip. A field without it adds no element (DOM count unchanged). No element over the canvas.
- `fe_stress.js` untouched. `docs/handoffs/VIEW-BLACK.md` with `## Decisions`.
