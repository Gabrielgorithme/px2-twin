# CAD-RESYNC-BOW, history

## Session 2, 2026-12-29
- Trigger gap: WebCorner_R 2.25 gave 1.82 mm, Web_Y 16.9 gave 1.90, 16.85 gave 1.94. Backup `PX2_backup_2026-12-29_CAD-RESYNC-BOW_run2_round3.zip`.
- Trigger touch at 150 N, worst case: 0.60 / 0.54 mm at gap 1.95 (0.5 wanted), about 0.45 at 1.81, about 0.59 / 0.53 at 1.94 (estimate). Arms never touch.
- Shots, E 37, J: 154 gr 13.6, 190 gr 14.5, 250 gr 14.9, 400 gr 15.4 (simulated).
- Page's bow, E 35, old -> new J: 154 gr 11.77 -> 12.15, 250 gr 13.23 -> 13.49, 400 gr 14.16 -> 14.29 (simulated).
- Clamp picture: the first solve's peak lies on the flat pocket face, 2.55 mm from any twin vertex, with 1.52 mm elements. The finer solve `7d7c6d03035c64c2` has 0.79 mm there: 153.2 MPa both ways.
- TriggerReleaseBlock's picture shares 6 points with its mesh instead of 20. Registered as approximate since 12-08 (Gabriel, option a); unchanged.
- Outer plate solve: the M3 hole at (-202.5, 14.18) is gone from the CAD; hole list updated.
