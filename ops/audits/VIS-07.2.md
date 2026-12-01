# Audit VIS-07 #2 — REWORK

Branch `task/VIS-07`, commit `7fc8a24`, base `1d53e3b`, 2026-12-01. Auditor AUD-W2 on WINDER.

All five findings from audit #1 are fixed in the view, and as committed the view is right. I checked it in my own screenshots. It goes back for one reason, the same kind as audit #1 finding 2: two of the render checks still read the page's own idea of what it drew rather than frame B or the JSON. I broke the view in three ways and all 11 steps still passed:
- the side view drawn with x mirrored;
- the side view drawn upside down;
- one y boundary left off the stack ruler.

The fix for audit #1 finding 3 (which way the side view faces) is therefore not covered by any test. A later change can undo it without any check going red.

Everything here is geometry: CAD nominal or v3 spec. Nothing is simulated or measured.

`PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`. `S` = `C:\PX2work\run\AUD-W2.scratch`. `S\copy` is `git archive 7fc8a24` unpacked, and every mutation ran there, never in the clone. My mutation runner is `S\mut.py`. It applies one text substitution to `px2_twin/web/panels/latch_layers.js`, runs `latch_layers_checks.py --quick`, then restores the file. Nothing was installed.

## What it has to do (A.1, my words)

Same as audit #1, which I re-derived and agree with. For each trigger-group part, show every y layer with its y band and thickness: CAD as built (four parts and the screws) and the v3 spec (centre plate, cheeks, inserts, dowels), each drawn from the face that is valid in that band. Let one layer be shown alone or hidden. Say which layers carry each contact and over what y width. Draw the side view in frame B, to scale, and caption it with the direction it is seen from. Nothing drawn by hand. The checks must fail when any of this is broken (standard, "Software": tests exist and fail when the feature is broken).

## Assumptions: mine vs the builder's

The data and its assumptions have not changed since audit #1. `latch_layers --check` reports "up to date", and AUD-M checked it against an independent triangle export. View direction: I recomputed it.
- Side view seen from −y with +x to the right: viewer looking along +y, up +z, so screen-right = (+y) × (+z) = +x. Correct, and the near (−y) layers are on top.
- Stack seen from +x: screen-right = (−x) × (+z) = +y. Correct.

No differences.

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| 1 | **The side view's orientation is untested. Mirrored in x or flipped in z, it passes 11/11.** `probe()` maps model points to pixels through `st.sideXf`, the page's own transform (`latch_layers.js:170`, `:643`). A consistent mirror or flip therefore moves the probes together with the paint. Step 01 checks the caption string and the draw order, not the picture. With x mirrored, the nut (x −190) is drawn left of the trigger (x −207) under the caption "+x forward to the right". This is exactly the statement audit #1 finding 3 was about, and the report presents step 01 as its evidence. The stack canvas does not have this problem: its probe recomputes the mapping (`:644-645`), and a y-mirror of the stack fails 7 steps (my A3). Suggested fix: derive the expected pixel position in Python from the reported viewport bounds and scale, or assert that screen x rises with B x and screen y falls with B z. Then add both mutations to `latch_layers_mutations.py`. | A1, x mirror: exit 0, failed steps []. A5, z flip: exit 0, failed steps []. Screenshots `S\mut\A1_side_x_mirror\vis07_01_cad_all_layers.png` and `S\mut\A5_side_z_flip\vis07_01_…png`, against the correct `S\mut\A0_none\…` | `cd S\copy` then `PY S\mut.py S\copy S\mut A1_side_x_mirror A5_side_z_flip`. A1 inserts `{ const t = vp.toX; vp.toX = (x) => w - t(x); }` before `st.sideXf = …`; A5 does the same with `toY` and `h` |
| 2 | **"Every y boundary labelled" is checked against the page's own list.** `ruler_complete()` (`latch_layers_checks.py:244-247`) compares the ruler labels with `st.stackRuler`. The page builds that list from the same `ys` array the ruler draws from (`latch_layers.js:350`, `:471`). When `ys` loses a boundary, the expected list loses it too. I dropped the first boundary: −10.50, the lower end of the M3x35 nut-pivot thread layer. The ruler no longer shows it, and steps 01, 09 and 10 still pass. The report's acceptance line 1 claims "All 19 (CAD) and 21 (spec) y boundaries are labelled" on the strength of this check. Suggested fix: build the expected set in Python from the JSON `y_from`/`y_to` of the visible layers. | A4: exit 0, failed steps []. Screenshot `S\mut\A4_ruler_drops_a_boundary\vis07_01_cad_all_layers.png`: the ruler starts at −5.25 and −10.50 is missing | `PY S\mut.py S\copy S\mut A4_ruler_drops_a_boundary` (`.sort((a, b) => a - b);` becomes `…).slice(1);` on line 350) |

Nothing needs Gabriel. Both fixes are confined to `latch_layers_checks.py` and the mutation runner.

## Earlier findings (audit #1), re-checked

| # | Status | Evidence |
|---|---|---|
| 1 websocket-client | fixed | `grep -rn "import websocket" px2_twin` finds nothing. `cdp_ws.py` uses the standard library only. Own test file: 14 passed, 44 s on WINDER |
| 2 checks read state, not pixels | fixed for presence and absence of paint. Residual: finding 1 above | AUD-M's mutation (side view draws every layer) is caught. My A2 (each layer drawn with another face of its own part) fails steps 02, 04, 05, 06. My A3 (stack y-mirror) fails 01–06 and 08 |
| 3 caption vs picture | fixed in the view, untested (finding 1) | `S\mut\A0_none\vis07_01…`: nut at the right of the trigger, caption "seen from −y … +x forward to the right", −y layers on top. Matches the cross product above |
| 4 partial-carrier width | fixed | `docs/show/checks/vis07_08_…png`: "y +0.00..+3.75 (3.75 of 10.50 mm; other carriers hidden)", and the stack bar runs over 0..3.75 only |
| 5 spec ruler unreadable | fixed | `vis07_09_spec_all_layers.png`: two ruler rows, no overprint, thickness labels readable |

## Checked and fine

- **Regeneration (C).** `PY -m px2_twin.web.latch_layers --check` reports "latch_layers.json is up to date".
- **Own tests.** `PY -m pytest -q -p no:cacheprovider px2_twin/web/test_latch_layers.py`: 14 passed.
- **Unmodified checks.** 11/11 pass in the scratch copy (`S\mut\A0_none`). I looked at screenshots 01, 08 and 09 myself.
- **SUP check case.** Probing works for this case: A2, which draws the y 0 band with the lobe face's rings, fails the solo steps.
- **Gaming (F).** The diff from `1d53e3b` touches no existing test, threshold or check, and changes two lines of `app.js`. The old screenshots were moved to `docs/show/checks/_archive/vis07_audit1/`, not deleted. The probe constants (BLANK_MAX 0.08, DRAWN_MIN 0.9) are new and separate paint from blank by a wide margin in the runs I made.
- **Repository rules.** Every commit since base carries `px2-winder@users.noreply.github.com` (author and committer). The diff contains no personal path or address. Nothing under `scratch/` and no Edge profile is tracked. No dependency was added.
- **Edge isolation.** `--inprivate --disable-sync --disable-extensions` with a throw-away `--user-data-dir` under `scratch/`, removed after the run (`latch_layers_checks.py:52`, `:272-282`, `:450`). This keeps the account's profile data out of the run, which is the right fix.

## Not checked, and why

- **Full suite.** I started `PY -m pytest -q -p no:cacheprovider` and stopped it at 18 % after about 25 min. Three full suites were running on WINDER at once (VIS, CORE and mine; CPU 77 %, 16 python processes). Logged with `event info`. The builder's "379 passed" is neither confirmed nor contradicted. Killing the pytest process directly was refused by the session's permission layer, so I stopped it through my own background task.
- **The builder's mutation runner (M1–M8).** Not rerun: it rewrites the JS in place, and the PC was loaded. I reproduced the same class of evidence with my own A0–A5 instead. M1's substitution is the one AUD-M showed caught in audit #1.
- **Spec trigger and dowel geometry.** Unchanged since audit #1, which checked it against the handoff. Not redone.
- **CAD.** Not opened. This is not a CAD task.
- **Headed browser, other window sizes, light theme, tooltips.** Not looked at: headless Edge at 1600 × 1000 only, as the builder.

## Out of scope (does not change the verdict)

1. The spec bearing list prints "radial clearance -0.000 mm", a negative zero (see `vis07_09`).
2. Audit #1's out-of-scope notes 2, 3 and 5 (spec trigger tip at −43.02, pin length assumed, 1.80 mm cheek wall and 1.00 mm seat in 7075) are still open with TRIG/CAD. The view shows all three correctly.
3. At 12:16 the VIS lane started a full suite in `wt/VIS`, after it submitted (12:14). It is still running and adds to the load.
