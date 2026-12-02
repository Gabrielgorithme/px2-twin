# Audit CAD-13 #1 — PASS
Branch `task/CAD-13`, commit `f30037de3f7a` (base `1b41e1c11e7a`), 2026-12-01, auditor AUD-M on MSI. SolidWorks read under lock (`AUD-M`, task CAD-13), opened read-only, nothing saved, lock released.

## What it has to do (A.1, my words)
Each of the four limb roots has a TPU 95A cushion (7.5 mm thick, on FrontLimbHolder's limb-side face at n 9.5) that presses the limb's tension face opposite the retainer crown. Gabriel intends a 0.85 mm preload (0.35 crown + 0.50 TPU). The M3 screw only has to hold the cushion in place. Its head must seat on metal, not on TPU, so the joint has a hard stop and doesn't depend on TPU creep. Tightening it must hold the TPU against the holder. No part of the screw may reach the limb's tension face when the limb is seated on the crown (n 2.85). Before this task (CAD-09): the M3x6 head sat in a counterbore inside the TPU, on 3.5 mm of TPU, 0.15 mm from the seated limb, and a loose screw would back out toward the limb.

## Assumptions: mine vs the builder's
| Item | Mine (primary source) | Builder | Match |
|---|---|---|---|
| Limb tension face | n 2.50 straight, 2.85 on crown apex (CAD-09 `asbuilt_2.json` limb frames) | same | yes |
| Holder | 6061-T6, wings 3.0 thick (z 0…3 in part frame), n 9.5…12.5; holes at x ±18, now Ø3.1 (`part_FrontLimbHolder.json` faces: cyl r 1.55, `D2@Sketch4` 3.1) | same | yes |
| Cushion | TPU 95A, 15 × 17 base, 7.5 high, 5 × 7 top flat; Ø2.5 pilot through at (−0.5, 0); counterbore gone (`part_LimbCushion.json`: cyl r 1.25, z 0…7.5; no Ø6 face) | same | yes |
| Screw | M3x8 SHCS, part extents z −11…0 (head 3 + shank 8) | same | yes |
| Loads | none computed on the screw; the cushion is held in n by the limb preload and laterally by the screw shank | squeeze `assumed`, not computed | consistent, honestly labelled |
| Moving neighbours | A. Arm, A. Slider, A. Handles move in x–z only (lever axis Y, slider along x) | same argument | verified, see below |

No difference found.

## Findings
| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| — | None that changes the verdict | | |

## Checked and fine
- **Rebuild from the generator (C).** `git archive HEAD data` into scratch, then `python data/cad_exports/tools/build_cad13.py` → `37/37 checks pass`; the snapshot, `transforms.json`, `mass_properties_delta.json` and `checks.json` are byte-identical to the committed files (`cmp`).
- **Tip clearance, my own derivation (A, G).** I put the screw's part-frame points (underside z −3, tip z −11) through the committed Load transforms and projected them onto the CAD-09 limb frames. All four roots: underside n 12.500 (holder outer face), tip n 4.500 at s 11.935, w ±1.1, opposite the crown (s 9.77…20.91). Tip to limb on crown **1.65 mm**, to straight limb **2.00 mm**. Same as the report.
- **Mesh clearance, every part, Load and Preload (G).** I used the CAD-01 meshes and transforms with the CAD-13 delta meshes swapped in, and sampled surface distances for each M3x8 against every part whose box is within 8 mm (`C:\PX2work\run\AUD-M.scratch\clear.py`). The screw touches only its holder (≤ 0.004, head on face) and its cushion (thread in pilot). Drawn limb: 2.217 Load and 2.077 Preload (sampling reads slightly high, against SolidWorks `ClosestDistance` 2.205 and 2.052). Retainers 6.68, M5x50 ≥ 8.8. Nothing else within 8 mm.
- **Tool access and assembly (E).** No part comes within 4 mm of the screw axis for 100 mm outboard of the head, in Load or Preload (`access.py` in scratch). A 2.5 hex key reaches the screw with the bow assembled. Order: cushion on the holder (Concentric14 / Parallel3 / Coincident19), then the screw through the Ø3.1 hole into the pilot. Possible.
- **Moving-pose argument (CAD: interference at catch, mid-stroke, full draw, rear stop, stowed).** Max |y| over all meshes, Load and Preload: A. Arm 19.1, A. Slider 21.5, A. Handles 45.0. Screws are at |y| 79.8…91.6. Those subassemblies move in x–z only, so no pose reaches the screws. The limbs and cams are the other moving parts. Limbs were checked in both configs above. Cams are at x −83…−60, against the screws at x −281…−275. Cable posts are at x −188 (`docs/strings/cad_string_path.md`).
- **Part sanity (E).** Holder: the Ø3.1 hole is in the 3.0 mm wing, 5.45 mm of 6061 to the end face and 6.95 mm to the sides. The Ø5.5 head lies fully on the z 3 flat: 5.45 clear of the step at x 9.8, inside the R6 corner (outline y 8.24 at the head's outer x). The 16.2 mm² bearing annulus on 6061 is ample for an M3 at TPU-limited torque. Cushion: at the tip depth the TPU wall around the pilot is > 4 mm. Machining is re-drilling Ø2.5 → Ø3.1 through 3 mm of 6061, trivial. The cushion is reprinted.
- **Back-out direction.** Before: toward the limb, 0.3 turn to contact. After: away from the limb. That removes the CAD-09 failure path 1.
- **CAD state in SolidWorks (my own read).** PX2 opened read-only in Load: What's Wrong empty. Instances `A. Riser-1/M3x8-1..4` resolved to `Fasteners\M3\M3x8.SLDPRT`. No `M3x6` left in A. Riser (only `A. Slider-1/M3x6-1`, a different screw). A. Riser has 46 mates and 0 mate errors, and What's Wrong is empty. `Coincident43` (FrontLimbHolder-1 ↔ M3x8-1) and `Concentric20` (LimbCushion-1 ↔ M3x8-1) are unsuppressed in both Preload and Load. A. Arm and MirrorA. Cam showed dirty after open, as the builder noted. I closed them without saving: `A. Arm.SLDASM` mtime is still 13:41:56.
- **Backup.** `OneDrive\PX2\_backups\PX2_backup_2026-12-01_CAD-13_SW.zip`: 157 entries, `testzip()` None, written 18:04:45. FrontLimbHolder was saved 18:05:58 and LimbCushion 18:06:15, so the backup came first. The zip holds the pre-edit parts (dated 2026-11-29).
- **No renamed file or title.** Part paths unchanged. Instance names follow the part file, as SolidWorks does.
- **Change log.** `docs/cad/CAD_CHANGES_2026-12-01_CAD-13.md` has before and after, clearances in mm, a length table and alternatives. Decision logged in `ops/decisions/CAD.md` (18:17:51).
- **Gaming (F).** `git diff --name-only 1b41e1c HEAD` touches no test, threshold, check or drift file. The 1.65 mm clearance is not tuned to a limit: the next stock length, M3x10, touches (−0.35).
- **Provenance (H).** Geometry is CAD, distances derived, masses and the squeeze mechanism `assumed`, nothing `measured` or "validated". Labels are true.
- **Tests.** Targeted: `python -m pytest -q -p no:cacheprovider px2_twin/sims/shot_energy tests/test_calibration.py tests/test_drift.py` → shot_energy and calibration pass. Exactly the 5 drift tests the report names fail, with `STALE: CAD export(s) ['2026-12-01_CAD-13'] ... not classified in ... KNOWN_EXPORTS`. That is the stale gate working as designed. The supervisor's ruling (BOARD note, CAD-03 line (d), and `ops/decisions/SUP.md` 18:37:14) is that a CAD lane that can't classify its own snapshot files one request to CORE. That request is CORE-1796145375, folded into CORE-28 at priority 1. Full suite: `python -m pytest -q -p no:cacheprovider` on `f30037d`, MSI: exit 1. The only failures are those same 5 `tests/test_drift.py` stale-gate tests. Everything else passes. Log: `C:\PX2work\run\AUD-M.scratch\pytest.txt`. These 5 turn green only when CORE-28 merges, and that is outside the CAD lane's paths. The first full run took over 10 min and was cut off by the tool timeout. The second completed. That is the suite's length, not a PC fault.

## Not checked, and why
- **Clamp force and the hold of an M3 machine thread formed in a printed TPU 95A Ø2.5 pilot.** Not computable from the CAD, and the builder labels it `assumed`. Expect a spongy feel and a strip torque well below a normal M3 torque. If it strips, the shank still locates the cushion, the limb preload still holds it in n, and the screw can only fall outboard. The failure is benign and can't reach the limb.
- **Limb motion toward +n under draw, shot or dry fire at s ≈ 12 (CAD-09 path 2).** That is STR-10 / STR-08 work. With the tip 1.65 mm inside the TPU, contact would need the cushion compressed a further 1.65 mm locally. Not quantified here.
- **Drift detector run.** Blocked by the stale gate until CORE-28 classifies `2026-12-01_CAD-13` and the new snapshot. Not run with `--allow-stale`, because the drift readers don't know the new files yet.
- **Full CAD export pack.** Not regenerated (CAD-07). Only the delta folder was checked.
- **SolidWorks interference in Preload and in the individual mechanism poses.** I did not run these in SolidWorks myself. My mesh check covers Load and Preload, and the y-envelope argument covers the poses.
- **Right-hand screws in SolidWorks.** I read mates for the seed instance only (M3x8-1). The three copies follow the pattern/mirror and are all present and resolved. Their positions agree in the export (all four give n 12.5 / 4.5).
- **Physical holders already machined with tapped holes.** Not known. Opening them to Ø3.1 is the builder's stated to-do.

## Out of scope (no effect on verdict)
- Option B (a metal compression sleeve under a limb-side head) would give a geometrically defined squeeze, which A does not. The builder rejected it with numbers: head 0.45 mm from the seated limb, and back-out still toward the limb. I agree with the choice. Worth one line in the build handoff: tighten the M3x8 snug only, because it threads into TPU.
- The new Ø2.5 open hole in the cushion's 29.66 mm² limb flat changes the root contact model. STR has been told (STR-08).
