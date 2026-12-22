# LIMB-DRAW-OFF: the limbs' tip patches are back on the limb (30 mm off on the default build), and FE stress no longer switches itself off while the page starts

## Result (session 1, 2026-12-22)
Status: ready.
Two separate faults, both in the page; no FE value, limit or data file changed.
1. **What the test saw (build p2_pick).** The page puts the saved colour back when the workstation windows are ready. That
   turned off an FE stress view asked for by script (`PX2V.setFeStress`) while the page was still starting. The patches were
   then hidden, not drawn wrongly: they stopped following the limb, but still reported themselves as shown, and the test
   measured their old positions. The race dates from before 12-22. Merge 20398f6c (PLAY-FIRST-PULL-SMOOTH) exposed it: the
   windows were ready 15 s after the viewer instead of 61 to 78 s, so before the samples and not after. The single commit in
   that merge was not isolated, nor why the windows are ready sooner. A click on the page's FE button was never affected.
2. **What Gabriel sees (default build p2_sized, timeline and Play), found on the way.** Since mesh set px2_2026-12-17 the
   limb-tip frame sits at the clamp mouth (s 212) and no longer at s 182 (LIMB-TWIN). `patchBase` still added 30.158 mm, so
   the grip and tip patches were 30 mm too far out, the tip patch wholly past the limb's end. No test covered that build.
Fixes: `overlays.js` + `va_look.js` (an FE switch made during startup is kept), `fe_limb_root.js` (`shown` / `visible` say
what is on screen; `tipFrameS` tells the two tip frames apart by the limb's free length).
Slow test: passes on its own limits (run before fix 2; fix 2 does not change p2_pick's placement, the quick test pins it).
Quick test: `test_patches_follow_the_limb_through_startup`, 2 cases, 4 to 8 s each; both fail on the old code.
**50 ms target: met in the like-for-like batch for the page's own scripts (new 38 to 47 ms, old 43 to 50), not on every
page of the day.** The PC was shared and loaded. Over all 17 new pages, 5 had a frame over 50 ms of page scripts (worst
63.5); of 14 old pages, 1 (53.2). The earlier batches ran the two codes from different folders. The one per-frame step this
task touches costs the same (1.24 against 1.44 ms per pose), so I read it as load, but it is not proven. Auditor: look here.

## Numbers
Patch to limb is p50 / p95 / max, limits 0.05 / 0.25 / 1.0 mm.
| Quantity | Value | Limit | Label | Source |
|---|---|---|---|---|
| p2_pick, 3 samples, before | 0.131-0.141 / 16.9-17.5 / 16.9-17.5 mm | missed | measured in the page | slow test |
| p2_pick, after fix 1 | 0.024-0.030 / 0.147 / 0.147 mm | met | measured in the page | slow test, `audit_out/` |
| p2_sized Play, lever 2 to 90 deg, before fix 2 | 0.030 / 15.8 / 15.8 mm | missed | measured in the page | scratch probe |
| p2_sized Play, same, after | 0.026 / 0.057 / 0.057 mm | met | measured in the page | scratch probe |
| p2_sized timeline, 4 samples, after | 0.026 / 0.057 / 0.057 mm | met | measured in the page | scratch probe |
| Patch update per pose, old / new | 1.44 / 1.24 ms (median) | - | measured | scratch probe |

First pull, longest work in a frame (`play_contact_probe.py --case at_once --no-profile`, one fresh page per value, measured):
| Batch | New, all work, ms | New, page's scripts, ms | Old, all work, ms | Old, page's scripts, ms |
|---|---|---|---|---|
| New alone | 52.6 51.8 49.0 | 50.2 44.6 48.8 | - | - |
| Pairs, PC load rising | 43.9 52.3 59.2 94.0 80.3 53.1 | 43.8 52.2 47.3 63.5 39.9 53.0 | 39.0 42.6 40.7 44.6 40.5 53.3 | 38.8 42.3 40.6 43.6 40.4 53.2 |
| Alternating | 48.3 49.8 44.3 52.1 | 48.2 49.7 44.2 51.9 | 43.0 48.4 46.4 46.0 | 43.0 48.2 46.2 45.7 |
| Alternating, both from one folder | 87.4 47.0 42.2 38.3 | 42.7 46.8 41.9 38.1 | 42.9 48.7 50.0 46.2 | 42.8 48.6 49.9 45.1 |

## Decisions
- 2026-12-22 Decided: keep an FE switch made during startup in the page; alternative, make the test wait for the windows
  (hides the fault); why: any script that switches FE on early was undone.
- 2026-12-22 Decided: fix the 30 mm tip offset here; alternative, a new task; why: same file, same symptom, on the default
  build. It changes the picture (the patches move onto the limb), as a repair, not as an option.
- 2026-12-22 Decided: tell the tip frame from the limb's free length (182 or 212 mm); alternative, a field in the part map;
  why: no data file changes and older mesh sets keep their placement.
