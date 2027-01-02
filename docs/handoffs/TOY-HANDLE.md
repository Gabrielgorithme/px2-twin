# TOY-HANDLE: in Play the folding handle is grabbed by its grip and folded, both ways

## Result (session 1, 2027-01-02)
Status: ready.
Drag the grip in Play (mouse or finger): the handle runs on the existing fold rule, both ways; let go between the ends, it goes to the nearer one. Escape lets go,
Reset brings it back to untouched. Folded by hand, it stays folded when the arm comes home. Left down with the arm out, it folds out of the arm's way with no jump.
With the arm out, a dragged handle stops before it: least gap 3.1 mm over 45 arm angles x 8 folds (simulated, drawn meshes, surface points about 1 mm apart; limit 2 mm).
Untouched, Play's poses are bit for bit those of the old code path (670 poses); the timeline has no hook at all. No rule file, CAD, limit or existing test changed.
New: `px2_twin/web/3d/toy/handle.js`, `test_toy_handle.py` (9 tests). Small hooks in `animate.js` (`applyRule`), `toy/input.js`, `toy/mode.js`, `toy/toy.css`.
Check first: the two hand-written limits `STOP` and `PUSH_FROM` in `handle.js` belong to the present mesh set; `test_toy_handle.py` measures them on `p2_sized`'s meshes,
so a new handle or arm shape that breaks them fails there. That file is not in this task's targeted list.

## Numbers
| Quantity | Value | Limit / target | Label | Source file |
|---|---|---|---|---|
| Least gap handle to arm, handle dragged | 3.1 mm (arm at 85 deg) | 2 mm | simulated, drawn meshes | `test_toy_handle.py` |
| Least gap handle to arm, handle left down, arm swung out and back | 3.3 mm | 2 mm | simulated, drawn meshes | `test_toy_handle.py` |
| Least gap handle to midarm / carriage, same kind of grid (23 x 9) | 15.2 / 105 mm | 2 mm | simulated, one-off probe | not kept |
| Each handle part against the rule while dragged | < 0.01 mm | 0.01 mm | simulated | `test_toy_handle.py` |
| Pressed point to pointer during a drag | 1.6 px at most | - | simulated, headless page | `test_toy_handle.py` |
| Frame while dragged, script time, median (arm's drag) | 1.3 ms (3.4 to 4.0 ms) | no more than the arm's | timed in headless browser | `test_toy_handle.py`, probe |
| Untouched poses that differ with and without the hook | 0 of 670 | 0 | simulated, one-off probe | not kept |

## Decisions
- 2027-01-02 Decided: with the arm out, a dragged handle is limited by the 2 mm margin of `handle_fold.py`, not by the larger gap the untouched rule happens to leave
  (about 18 mm); why: the spec names the 2 mm, and the larger gap would leave the handle almost no room to open.
- 2027-01-02 Decided: a handle left down starts to fold once the arm is 72 deg off its rest, at the rule's own pace (1 deg of fold per deg of arm), fully folded at 122 deg;
  why: down, it is still 4 mm clear there, and it starts from 0, so nothing jumps.
- 2027-01-02 Decided: let go with the arm more than 72 deg off its rest, it folds even if "down" is nearer; why: the down end is not free there.
- 2027-01-02 Decided: where the trigger's enlarged touch area covers the grip, the press stays the trigger's (24 of 154 sampled grip pixels in the opening view); why: that is today's behaviour.
- 2027-01-02 Decided: the handle is saved in a session as `down` or `folded`, and only if the hand placed it; why: files of an untouched handle stay as they were.
- 2027-01-02 Decided: the "no force or hand feel" note is a quiet mark (≈) in Play's strip, shown only once the handle is hand-placed, plus a sentence in the part's own display-rule text.
- Drag and settle speeds (400 and 100 deg of fold per second) are display choices (assumed).

Not checked: the handle folded by hand while the arm is home and a shot runs, against limbs, cams and string. The path past the fixed parts is the old rule's.
In the top view the probe found no grip pixel to press, so a drag from there is untested; from six other views it works.
