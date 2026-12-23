# CAM-DRYPROOF-CAD: the cam that just holds in a dry fire, in his CAD since 2026-12-23 20:38

Backup: `C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-23_CAM-DRYPROOF-CAD_run2.zip` (both cams as DRYFIRE-GAINS left them). Against it, 2 of 231 files
differ: `LeftCam`, `MirrorLeftCam`. Hashes and read-back: `data/cad_snapshots/2026-12-23_CAM-DRYPROOF-CAD.json`. 0 rebuild errors, every sketch fully defined.

Script `edit.py` (outlines in `loops.json`, from `docs/cam_dryproof/shapes.py` d13), rehearsed on a copy, replayed in four calls, saved once. Part frame, +z = string side.

| Step | Feature | What |
|---|---|---|
| 1 | `Sketch15` edited (his window sketch) | window by the string's dead end: rim radius 6.0 -> 5.2, lower edge level, upper edge at 38.3 deg, corner R2.3. Its R1 edge rounds stay |
| 2 | `Sketch_PostBlendTrim` edited | the post's foot blend follows the wider arm |
| 3 | `Boss_NeckPlate`, `Boss_NeckWall_z42`, `Fillet_NeckWall_R075`, `Cut_NeckWallPocket_R9R15` | wider plate between hub and cable post, z -0.6..0.6, full-height wall on it, R0.75 foot, round pocket left free for the groove cutter |
| 4 | `Boss_ArmWide` | string post's arm wider on the pull side, z -4.2..0.1 |
| 5 | `Boss_HubNotch_z42`, `Boss_HubShelf_z06` | notch under the hub filled |
| 6 | `Boss_Rib`, `Boss_RibPlate`, `Fillet_Rib_R2`, `Cut_RibTrim` | unused arc of the hub's cable groove filled, R2.0 round |
| 7 | `Combine_DryProof` | joins them to the cam |

Boolean of the exports (`boolean.json`): 645.4 mm3 added in four places, 0 removed. New metal stays inside the radius the old cam already swept at the same height (`swept.json`).

Machining: same set-ups. The R0.75 foot is his r 0.75 end mill, the R2.0 round a ball mill of diameter 3 or 4, the pocket foot R1.5 a ball mill of diameter 3.
The foot of the filled notch's wall on its 0.6 mm shelf is drawn sharp: the cutter's own corner radius stays there, which only adds metal.
One leg of the cable groove's run-out is a slot milled from the cable side, as in CAM-DRYPROOF.

SolidWorks crashed about 20:27 with no call of this task running (the last had ended about 20:21, the working copy saved): the graphics driver, by the
coordinator's reading. The copy was re-opened and re-read before his files were touched.
