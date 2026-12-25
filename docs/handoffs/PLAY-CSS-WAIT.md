# PLAY-CSS-WAIT: Play opens with its style loaded; the look self-check waits for the saved choices

## Result (session 1, 2026-12-25)
Status: ready.
- **Play** (`toy/mode.js`): `toy.css` is asked for beside Play's table packs, and Play places its strip and hint only once
  it has loaded. A missing file, or none after 5 s, does not keep Play from starting (it then opens unstyled, as before).
- **New test** `test_toy_polish.py::test_play_waits_for_its_style_sheet[late|missing|never]`: `late` holds `toy.css` for
  1 s. Old code: red, hint 1600 px wide, right edge at 1604 px (the merge failure's own numbers). New code: green, 157 px.
- **Look test**: the spec's guess (localStorage not written before the browser ends) is wrong. A failing visit was
  caught with both choices stored and read (`dark`, `materials`) but not yet applied: the self-check starts from a 50 ms
  poll of the ready flags, `bootLook` applies the choices from a 100 ms poll, so on a busy PC the check could read first.
  `?lookcheck=2` now waits (10 s at most) until the choices were applied. The page a person opens is unchanged.
- No assert or limit of the two tests changed. The second visit still reads the choices from the browser profile.
- Repeats: **4 of the 5 rounds asked for ran, all green** (both files; round 3 beside a merge's full suite). Round 5 was cut
  off before any browser test started (time limit of the background job) and not restarted: the coordinator asked for the
  PC to be left free. The orchestrator's targeted run is the fifth. The phone-size self-test is nightly and was skipped.

Auditor, first: `lookCheck` in `ws_v/a/va_look.js` (is the wait bounded, does a choice never applied still fail) and
`addStyle` in `toy/mode.js`.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Hint width when Play appears, `toy.css` 1 s late, old code | 1600 px | under half the page (800 px) | fails | measured (headless browser) | `test_toy_polish.py` |
| Same, new code | 157 px | 800 px | passes | measured (headless browser) | `test_toy_polish.py` |
| Both files in a row, new code | 4 of 4 completed rounds green | 5 of 5 | 1 round short | measured | this handoff |
| Look check on one processor core, old check | 1 failure in 8 | 0 | - | measured | trial script, not kept |
| Look check, `bootLook` poll slowed to 2 s, old check / new check | fails / passes (1 run each) | passes | - | measured | trial script, not kept |

## Decisions
- 2026-12-25 Decided: wait for the style sheet beside the packs, at the top of `enterPlay`; alternative: re-place the hint
  when the sheet arrives; why: that would still show the unstyled flash.
- 2026-12-25 Decided: 5 s time-out; why: the file is local and small, and Play must still open without it.
- 2026-12-25 Decided: fix the look self-check's start, not the way the browser is closed; alternative: close it over CDP
  (spec); why: a page writing its two choices 0 to 20 s apart kept both in 8 of 8 `--dump-dom` visits, so the exit saves them.
- 2026-12-25 Decided: `?lookcheck=2` also reports what was stored, shown and applied, so a later failure names its cause.
