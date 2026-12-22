# STRING-PATH-REAL: where the twin draws string or cable inside a part: real contact, or only the drawn line

## Why
TEST-TRUTH un-capped `string_clearance.py`. On p2_sized, mesh px2_2026-12-21, the drawn centreline runs inside parts. TWIN-UI2 (12-04) called the first two "contact-line paths" and closed them, but its proof ("never deeper than one radius") was the cap. A real rub would wear or cut the string; a wrong line is only a drawing fault. This settles which, once.

## Inputs to use, not re-derive
- `docs/handoffs/TEST-TRUTH.md` "Clearance depths" and "Real contacts"; `docs/handoffs/TWIN-UI2.md` lines 40-55 (contact-line reading, STR-MODEL item 1); `docs/handoffs/CAR-W.md` line 28 (where the string bears on the plates); `docs/handoffs/KNOB-M6X20-CAD.md` (cable to screw gap, 3.2 mm at the shank); `docs/cam_floor/clear_rampdown.json` and `string_clear.py` (string and cable over the cam).

| Place | Deepest | Near |
|---|---|---|
| Cable in the knob screw / CableKnob, every phase | 2.33 / 1.50 mm | x -187, y +-41, z 21.29 |
| String in PlateSliderV3 and _M, pull-away | 1.94 mm | x -181, y +-4.9, z 24.8 |
| Cable in LeftCam, after the shot (0.30 before) | 1.20 mm | x -78, y 136 |

## Lock lines
`run2/DESIGN_LOCK.md` (string and cable sizes); ledger #19.

## Files
- Read: above, the CAD mesh set px2_2026-12-21 (no SolidWorks)
- Change: `docs/string_path_real/`, `docs/handoffs/STRING-PATH-REAL.md`; the drawn offset only if one sign or one radius in the path code is plainly wrong, with its test
- Must not change: CAD, string lengths, cam laws, loads, any check's limit

## Steps
0. First, which drawn path is right. TEST-TRUTH's audit (12-22): the 1.94 mm in the slider plates appears only in the raw timeline answer (string at x -182.83, another wrap). In the cached answers with `smooth: true`, which `tools/twin_motion_check.py` says the viewer requests, the string clears both plates by about 0.31 mm in the same segment. Measure all three places on both answers, say which one the viewer shows and which one matches the plates' real bearing edge. No change to the plates before that.
1. For each place: the part's real surface there, where a round string of its real diameter must lie on it (tangent, off the surface by its radius), against the drawn line. Output: picture data and mm, per place.
2. Verdict per place: drawn line only / real contact meant by the design (string bears there: radius of the edge it bears on) / real rub nobody meant.
3. If only the line: does the wrong line change any computed length, clearance or angle? Output: yes or no with the number.
4. A bearing edge with a radius under the string's own, or a rub: the smallest change that removes it, as a proposal.

## Done when
Three verdicts, each with its number and what it changes.

## Size and budget
- Size: 1 agent-hours.
- Test budget: 10 min (run `px2_twin/web/3d/checks/test_string_clearance.py`, it comes with TEST-TRUTH).
- Memory class: light
- needs_sw: none
- Audit tier hint: full

## Depends on
- TEST-TRUTH: the un-capped check.

## Out of scope; stop and park if
A real rub that can cut the string or cable in normal use: finish the three verdicts, then park with it in plain words.
