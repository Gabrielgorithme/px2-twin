# CAD-03 wip (session 1, 2026-12-01)

Backup: OneDrive PX2/_backups/PX2_backup_2026-12-01_CAD-03_SW.zip (157 files, 56.4 MB, testzip None), before any edit.

Done and saved in SolidWorks:
1. P2: SliderBody_MidPlateV2 `Cut-MidRearRelief` ReverseDirection False -> True (start offset 2.0 = D19, through all). It cut the OUTER half (y 5.5..7.5) behind x -189.5; now it cuts the inner half. MidPlateV2-1 faces: y 3.5 for x >= -189.5, y 5.5 for x <= -189.5, y 7.5 full length. Mirror follows (rebuilt, saved). Volume unchanged 14460.603 mm3.
   Knock-on: A. Slider mates Coincident35 (TriggerSpringSupport), Distance3 (TriggerLeft 0.25), Distance4 (Sear 0.25) referenced that face; its normal flipped, so they went error 47. Alignment flipped 0 -> 1 on all three (A. Slider standalone; in-context ModifyDefinition returns False). Nothing but the support moved.
2. IF-3: MidPlateV2 Sketch10 hole (Fixed point, d1.6, Cut-Extrude5; Concentric30 places the support on it) moved z_B 12.8194 -> 13.0500 (sketch x -12.8194 -> -13.05), x unchanged. Support moved +0.2306 z only. Gap trigger boss R4 vs support lower R2 corner 0.383 -> 0.607 for trigger rotation -30..+30 deg (scratch if3_after.py).
3. #10: HandleStock-1 ExcludeFromBOM True, stays hidden and RESOLVED (suppressing turned the handle parts' in-context refs 3 -> 4, reverted). Mass PX2 Load: 2069.035 incl; 1897.745 without HandleStock (-171.290); 1889.322 with all hidden excluded (BoltSpring, IgliCoating-5/-6 are hidden too).
SolidWorks hang 13:2x: script opening the part while PX2 open + sketch edit -> killed PID 15136, restarted (event logged). Do sketch edits in small calls.

Next: #9 + midarm stow interference (centre pair, fix from history), Preload float note, list-only items, change log, snapshot/export regen, report.
