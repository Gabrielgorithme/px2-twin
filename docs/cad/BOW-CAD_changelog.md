# BOW-CAD CAD change log (2026-12-14)

Backup before the first save: `OneDrive\PX2\_backups\PX2_backup_2026-12-14_BOW-CAD_run2.zip` (220 files, tested).
Every save: `save_verified` 0 errors / 0 warnings; free commit checked first (4.6 GB, later 7.3 GB with mem_guard).
CAD read after the edits: `data/cad_sync/records/2026-12-14_bowcad.json` (PX2 opened from disk in Load, rebuilt:
**What's Wrong empty**, 168 files identical before and after; STEP copy `OneDrive\PX2\STEP\PX2_2026-12-14_c.STEP`).

| file | change | check |
|---|---|---|
| `Assemblies\A. Cam.SLDASM` | + `HK0608-1` (`Bearings\HK0608.SLDPRT`): Concentric12 (bearing OD ↔ LeftCam Ø10 bore, rotation locked) + Distance2 0.2 mm (bearing end face ↔ cam outer face z 4.2) | fully defined; nothing moved (`snapshot_all` diff empty); interference: none on the bearing or the cam |
| `Assemblies\MirrorA. Cam.SLDASM` | + `HK0608-1`, same two mates on `MirrorLeftCam-1` (cam face z -4.2) | same; bearing at z -4.0 … 4.0 |
| `Bearings\HK0608.SLDPRT` | material: none → Alloy Steel (SOLIDWORKS Materials) | 402.12 mm³, 3.096 g; geometry untouched |
| `Components\Tensioner.SLDPRT` | `Boss-Extrude5` D1 5.00 → 7.50; `Sketch10` D3 9.45 → 10.45 | 0 errors, 180 faces, Chamfer1 68 edges kept, 19772.79 mm³, 55.56 g; inventory_diff: only "convex R9.450 faces 2 → 0" |
| `Components\LimbClamp.SLDPRT` | + Fillet `BlindBoreCornerR0.5` (R0.5) on the edge between the Ø6.05 half-bore (Cut-Extrude1) and its blind floor at z_loc -9.0 | 0 errors, 4474.24 mm³ (+0.39), inventory_diff clean; STEP `docs/fe/inputs/LimbClamp_R05.step` |
| `Components\MirrorLimbClamp.SLDPRT`, `SDSliderTest\MirrorLimbClamp1.SLDPRT` | derived (MirrorStock of LimbClamp): rebuilt and saved with the fillet | 4474.17 mm³, 2 torus faces like the parent |
| `Components\LimbClampSpacer.SLDPRT`, `Components\MirrorLimbClampSpacer.SLDPRT` | material PLA black (3D printed) → POM Acetal Copolymer (SOLIDWORKS Materials); appearance black low gloss plastic | 0.779 → 0.873 g each |
| `Components\LeftCam.SLDPRT` (continuation 1, backup `PX2_backup_2026-12-14_BOW-CAD_run2_round2.zip`, `unzip -t` clean) | GABRIEL_CAM_EDIT step 10 after `Loft_RunoutA_128_138`: `Sketch_LedgeFill` (Top Plane; 2 converted floor-outline edges + B→B'→A'→A→start; A coincident with the lobe-wall vertex, B'B and A'A ⟂ that edge, 1.00 mm, A'B' ∥; fully defined), `Boss_LedgeFill_45` (−z, blind 0.58, draft 45° inward, merge), `Fillet_LedgeFillEnd_R04` (R0.4, 2 edges), `Fillet_FlankWall_R01` (R0.1, 3 edges) | one body, 0 errors; volume 6240.3788 → 6240.4393 → 6240.4475 → **6240.4473 mm³** (sheet: 6240.4390 / 6240.4475 / 6240.4474), 17.5357 g |
| `Components\MirrorLeftCam.SLDPRT` | derived (MirrorStock): rebuilt and saved | 6240.4402 mm³ (the same −0.0071 mm³ mass-property offset to the parent as before the edit: 6240.3717 vs 6240.3788) |

Interference on A. Cam and MirrorA. Cam: 14 hits, all modelled threads (M4x14 in M4 nuts and washers 10.36 /
3.01 mm³, M3x8 countersinks in LimbClamp 4.43 and ExtLimbClamp 0.07 mm³), none involving a part changed here.
Not done: the HK0608 Washer (0.6 mm) does not fit the 0.4 mm cam-to-clamp gap; the CableKnob screws are still the
M6x16 parts in the assembly (the screw list carries M6x20; screws are Gabriel's).

After step 10 (continuation 1): PX2 rebuilt in Load, What's Wrong empty; interference of LeftCam / MirrorLeftCam
with 6X25, HK0608 and the strings: no hit on the pin or bearing; the only hits are the in-context virtual
strings/cables wrapping the cams, none within the ledge-fill zone (cam-local z −0.6 … 0, y 15.7 … 17.4). PX2 closed
without saving (a rebuild shifts the SearNeedles 0.018 mm, another task's change). CAD read refreshed in place
(`2026-12-14_bowcad.json`, LeftCam 6240.4473 mm³).
