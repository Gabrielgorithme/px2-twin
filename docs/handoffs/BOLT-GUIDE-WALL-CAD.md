# BOLT-GUIDE-WALL-CAD: the bolt guide's wall is 0.2 mm higher in his CAD; a dry fire's string still gets over it

## Result (session 1, 2026-12-23)
Status: ready.
Decided: edit made, since the higher wall gives the string nothing new to catch on.
- **His BoltGuide has the 1.98 mm wall** (was 1.78). One dimension, `D4@Sketch1`; metal only added (0.79 mm3), 0 rebuild errors, nothing else changed.
- **Bolt's hold, from the new export:** wall left over the 1.35 mm guideline after 0.05 of machining is **0.27 mm at the design case** (was 0.08), 0.24 with the string low at the latch (0.04), 0.21 on the old 11-29 build (0.01) (simulated).
- **Dry-fire string:** it has to climb **1.50 mm instead of 1.30** at today's drawn string height (BOLT-GUIDE-REAL's 1.54 / 1.34 used a string 0.04 lower). Same 20 deg slopes both ways; all the new metal is above 1.5 mm. Peak push of the wall on the string is unchanged, 140 N forward and 88 N back; it lasts longer, so the kick is 7 % and 10 % larger (simulated).
- **There is no clearance over the crest, before or after:** the string rides on it. Nothing stands within 60 mm above the string there, so the extra 0.2 mm of lift has room.
- **Not computed:** the string's height when it comes back. Between crossings it goes slack and the model can't follow it. If it returns 0.5 to 1 mm low it meets the round front end at 38 to 53 deg, on the old wall as on the new.
- Backup: `C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2026-12-23_BOLT-GUIDE-WALL-CAD_run2.zip`. The coordinator still has to accept the new file in `cad_sync`; the twin shows the old wall until the next resync.
Auditor first: `docs/cad/BOLT-GUIDE-WALL-CAD.md`, then `string_pass.py` and `margins.py` in the folder of that name.

Picture, old against new: `docs/cards/BOLT-GUIDE-WALL-CAD_done.png`.

## Numbers
| Shot, mu 0.1 | nose lift | wall left, old -> new | margin over 1.35 after 0.05, old -> new | label |
|---|---|---|---|---|
| 190 gr, 183 mm (assumed bolt) | 0.340 | 1.48 -> 1.67 | 0.08 -> **0.27** | simulated |
| 190 gr, 225 mm (assumed bolt) | 0.178 | 1.62 -> 1.82 | 0.22 -> 0.42 | simulated |
| 250 gr | 0.274 | 1.53 -> 1.73 | 0.13 -> 0.33 | simulated |
| 400 gr | 0.322 | 1.49 -> 1.69 | 0.09 -> 0.29 | simulated |
| 154 gr (regression row) | 0.350 | 1.47 -> 1.66 | 0.07 -> 0.26 | simulated |
| 190 gr, 183 mm, string at z 24.93 at the latch | 0.381 | 1.44 -> 1.64 | 0.04 -> 0.24 | simulated |
| frozen 11-29 build, 154 gr, mu 0.2 | 0.412 | 1.41 -> 1.61 | 0.01 -> 0.21 | simulated |

1.35 mm is BOLT-G's guideline, not a limit. Source `margins.json`. The old shape's export, put through the same steps, gives the same margins as `guide_real`'s mesh.

| Dry-fire string over the crest, old -> new | first pass, forward | first return | label |
|---|---|---|---|
| String speed / tension at first touch | 90 m/s / 160 N | 76 m/s / 75 N | simulated (twin) |
| Peak push of the wall (10 us average) | 140 -> 140 N | 88 -> 89 N | simulated |
| Same, string 4.0 to 6.9 g/m, or tension x 1.5 | 113 to 166 N, unchanged | 71 to 105 N, within 1 N | simulated |
| Total kick | 4.17 -> 4.46 mN s | 3.50 -> 3.85 mN s | simulated |
| Steepest slope climbed | 20 -> 20 deg | 20 -> 20 deg | CAD geometry |
| Climb if the string runs at the CAD sketch's height (z 25.39) | 0.89 -> 1.09 mm | same | CAD geometry |

The 16 later crossings are slower and weaker (59 N at most). Source `string_pass.json`.

| Other clearances | value | label |
|---|---|---|
| Parts below the string's path, lever stowed | 1.04 mm (FrontLock, mid plates), unchanged | drawn string, CAD meshes, `room.py` |
| Carriage spacer over the wall in its stow swing | 0.69 mm | BOLT-GUIDE-REAL, not redone |

## Decisions
- 2026-12-23 Decided: make the edit; alternative leave the wall; why: every surface the string can meet below 1.5 mm is the old one, and above it the same 20 deg slope just runs on.
- 2026-12-23 Decided: a one-way contact model, each crossing run alone from a still string, with the arrival height varied. A first version ran all crossings in one go; it diverged once the string went slack and was dropped.
- 2026-12-23 Decided: seven shots re-run on the new export instead of the whole BOLT-GUIDE-REAL list: every bolt, plus its two governing cases.
- 2026-12-23 Decided: rehearse on Winder, then replay with `tools/cad_rehearse.py`; it saved and matched the rehearsal.

## Next steps
None for this task. At the next resync: accept the new hash, new mesh set, then `MESH_SET` in `guide_real.py`.
