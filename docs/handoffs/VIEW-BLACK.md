# VIEW-BLACK: Black (OLED) theme and quiet accuracy tags

Gabriel 12-08: a true-black mode for the OLED screen, and approximate FE fields marked without cluttering the view.

## What changed
- **Theme row: Light / Dark / Black** (`ws_v/a/va_look.js`). Black is remembered in `px2.va.theme`; `?theme=black`
  works like `?theme=dark`. The body carries `va-dark` and `va-black`, so every dark rule still applies and
  `a.css` (VIEW-BLACK block) only swaps the surfaces to `#000`: page and `<html>`, panels, drawers, menus,
  sub-windows, timeline, tooltips, controls. The 3D viewport gets a flat black background texture.
- **2D figures** (`ws/theme.js`): `setPaintTheme("black")` uses the dark map and turns only the paper (white and
  white-alpha) into `PAPER_BLACK = #000000`. Light is untouched (`paint()` still returns its colour as given);
  `ws/sec2d.js` caches its base layer per theme (dark / black / light).
- **Accuracy tags.** `px2_twin/twin/fe_fields.py` `registry_accuracy()` reads `manifest.json` + `manifest.d/*.json`;
  `discover_fe_fields` adds `"accuracy": {"level", "note"}` to a field summary whose `(part, load_case)` entry (mirror
  parts included, both the plain-name and the dict `{part, mirror_y, mirror_z}` forms) carries it, and adds no key otherwise. The viewer (`fe_accuracy.js`, hooked from `viewer.js` and
  `ws/workstation.js`; `fe_stress.js` untouched) puts a muted "≈" after the part's name in the parts tree and the part
  panel, after the FE legend title (right drawer and contour legend) and after the part's rows in the drawer's field
  list. The note is the mark's `title` (hover) and shows inline after it on tap (CSS `::after`); nothing new floats
  over the 3D view.
- **Checks**: `?themecheck=black` (`theme_check.js`, same walk and offender lists as Dark plus the black surfaces) and
  `?acccheck=1` (`acc_check.js`), read by `ws_v/a/test_va_black.py`.

## Numbers (measured, headless Edge, 1600 x 1000, `test_va_black.py -s`)
- Page and `<html>` background `rgb(0, 0, 0)`; 3D viewport: most frequent pixel (0, 0, 0) on 90.1 % of the
  1576 x 908 canvas (the rest is the crossbow), four 12 x 12 corner patches max channel 0.
- 13 2D sub-window canvases: paper `#000000` in all (`canvas_not_black` empty), before and after the pop-outs.
- Dark check's lists in Black: `canvas_offenders`, `dom.offenders`, `dom.light`, `unmapped` all empty; no non-black
  chrome surface (`nonblack` empty).
- Contrast on black: figure text/ink min 7.08 : 1, series min 8.04 : 1, page text min 5.74 : 1 over 1962 texts in
  11 states (worst: parts + inspect drawers). All above 4.5, so no ink was lightened.
- Accuracy tag (synthetic tag on the active field's part, MirrorLeftCam#1, 3 fields): 7 marks (contour title, tree,
  part panel, drawer legend title, 3 list rows), element count +7 exactly, back to 2759 = baseline when removed;
  0 marks without the key; marks static inside existing panels; note hidden (`::after` none) until tapped.
- `test_va_theme.py` and `test_va_look.py` pass unchanged.

## Decisions
- **Black = Dark + black surfaces**, not a third colour map. Alternatives: a separate black map for the figures and a
  separate CSS block of colours. Chosen: least new code, and Light and Dark cannot move (their rules are unchanged;
  Black only adds rules under `.va-black`).
- **Ink kept from Dark.** The spec allowed lightening ink that failed 4.5 : 1 on black; measured minimum is 5.74
  (page) and 7.08 (figures), so nothing was lightened.
- **What stays non-black in Black:** verdict badges (green / amber / red backgrounds are signal), data swatches
  (energy split, effort bands) and the timeline slider's native track (a control: a black track would vanish on
  black). The black check skips exactly these (`NOT_SURFACE` in `theme_check.js`); everything else with a background
  must be black.
- **Accuracy read from the registry at discovery**, not copied into each field's exported metadata. Alternative:
  have `tools/fe export-all` write it into the field JSON (needs a re-export of every tagged field). Chosen: tagging
  a field is a one-line manifest.d edit that takes effect at the next page load; a field JSON that does carry
  `accuracy` itself is honoured first. `fields_signature` already hashes `manifest.d/`, so the cached answers refresh.
- **Mark only where that field is the one shown** (field state `fe`, or the pending entry in the legend); a stale or
  refused field shows effort colours, so it gets no mark.
- **Tap shows the note inline** (`::after` on the mark, inside its panel) rather than a pop-up, so nothing is drawn
  over the 3D canvas. The contour legend is itself an existing overlay at the stage's edge; the mark adds no element
  of its own outside it.
- **The browser test tags a field in memory** (`fe.setCatalog`, the path a real `/api/fe_fields` answer takes)
  because no field on main carries `accuracy` yet (FE-MOVE is not merged); the server pass-through is tested on a
  temporary copy of the field metadata with a manifest.d entry, including a dict-form mirror part
  (LimbClamp -> LimbClamp_Lower), which crashed `/api/fe_fields` before the audit fix.
- **Merge with main (rework 12-09):** FE-TRIG, merged meanwhile, tags its own field
  (`TriggerReleaseBlock/L2_latched_600N_mu030_O1_D2`, "approximate") in `manifest.d/FE-TRIG.json`, so main is no
  longer untagged and the two checks that assumed it failed at merge. Chosen: keep every check, but separate main's
  real marks from the test's own: the server test now asserts each real field's `accuracy` equals what
  `registry_accuracy()` reads from the registry (none invented, none lost), and `acc_check.js` counts only marks
  carrying its test note for the add/remove arithmetic, while requiring main's real marks (2: tree name and legend
  row of TriggerReleaseBlock) to carry the note of a really tagged field and to stay the same count in baseline,
  tagged and restored. Alternative (untag FE-TRIG or hardcode its field) rejected: it would undo FE-TRIG's choice or
  break at the next tagged study. Measured after the merge: base 2 real marks / 2793 elements, tagged +7 test marks
  (+7 elements), restored 2 / 2793; pass.
