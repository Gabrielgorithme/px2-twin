# TENS-TIP-CONFIG: both arm tips in his SolidWorks, as configurations to swap

## Why
Gabriel, 1 January 2027, 13:02, to the picture `docs/cards/TENS-TOPO_tip_clean.png` (Fusion's raw B above, B redrawn clean below): "Make both in cad in sw and have a config to swap temporarily".
His words are the yes to this: two more configurations of the tensioner part, to look at on the bow. They are not a yes to replace today's bar: the strength of both is unchecked.

## Inputs (not on main: take them with `git show 3ed660dbd:<path>` from branch `run2/TENS-TOPO`)
- Clean: `docs/tens_topo/result/Tensioner_swell.step` (whole bar, frame as its README and `docs/tens_topo/tie.py` say).
- Raw B: `docs/tens_topo/tip/fusion/tip_02_3axis_7075_it18.stl` (one tip, +y hand, frame B, from 25 behind the knob's axis) on the arm of "tie", cut at about 21 behind the axis, and mirrored: as in `docs/tens_topo/tip/bow_picture.py`.

## Steps
1. Backup by hash. Read the part `Tensioner` and everything mated or bolted to it (knobs, the two M6 x 10, side and bridge screws, bolt holder): which faces, axes or planes each mate holds.
2. Raw B as a real solid, off SolidWorks first: smooth surfaces through the mesh (for example a loft through its sections square to the pull, the hole and seats cut after), within about 0.3 mm of the mesh, its dents kept: he wants to see what Fusion made. Seats, holes and the mount exactly as in the clean one. If no smooth fit holds, a thinned mesh as flat faces is the fallback; say so. Fusion is not touched, no extension is enabled.
3. In the part: today's configuration keeps its name, features and dimensions, untouched. Two new ones: **`Tip B clean`** and **`Tip B Fusion`**. In them the new shape comes in as an imported body, today's own features stay first in the tree, and new features are suppressed in today's configuration.
   Mates must survive the swap: keep his faces that mates use (for example leave a thin sleeve of the old metal round each knob hole and the mount's faces, then combine), or a reference axis and plane that hold in all three. Rehearse on a copy of the bow first. Changing a mate of his: only to a reference in the same place, listed.
4. On the bow, swap through all three: knobs, screws and bolt holder stay where they are, 0 errors, 0 new warnings, no clash new against today (the cable, limbs, bolt holder, body). A clash in a new configuration: say it, don't reshape.
5. **Save with today's configuration active**, in the part and in the bow. Read back: today's shape identical (volume, faces), mass of the bow unchanged, nothing else changed. What the twin reads stays today's shape: a re-saved file of the same shape is recorded by the usual path, no mesh changes.
6. In the handoff, for him, two lines: how to swap (right-click the bar in the bow, pick the configuration in the small toolbar's list, tick) and how to go back. One picture from SolidWorks: the three configurations, same view, knob and cable on.

## Done when
The acceptance lines hold.

## Size and budget
- Size: 2 agent-hours. Test budget: 10 min. Memory class: light. needs_sw: edit. Audit tier hint: full.

## Depends on
Nothing on main (the shapes are in commit 3ed660dbd).

## Out of scope; stop and park if
Strength (TENS-TOPO, after he has compared); any change to today's bar, the knobs or other parts; `NutV2` is not opened for saving. He uses this PC: if he is working in SolidWorks, wait.
