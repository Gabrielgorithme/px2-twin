# DRYFIRE-SETTLE: notes behind the handoff

All numbers per side, limb E 37 GPa, `simulated` on `assumed` inputs unless said otherwise. Runs: `runs.json` (a run is refused if its energy drifts over 1 %, its static residual is over 1 N or it stops early). To rerun: numba 0.68.1 and llvmlite on `PYTHONPATH` (used here from `scratch/settle/nb`, the venv is unchanged), then `python -m docs.dryfire.settle.study <group>`, `.checks`, `.why`, `.parts_fe`, `.parts`.

## 1. The model (`model.py`)
Shares no code with `free_check.py` or `free_tip.py`; it takes only the drawn shapes and masses. The limb is a bending beam with its own mass, the tip a rigid piece, the cam a free body on an axle spring. String and cable are chains of small masses over their whole length that lie on the cam's tracks by contact and can only pull. One or two sides.

| Check with a known answer | This model | Reference |
|---|---|---|
| Latched: string / cable / hook pull | 211.3 / 606.3 / 387.8 N | 211.0 / 606.6 / 389.7 N (`draw_force`) |
| At rest: string / cable | 32.2 / 86.3 N | 31.4 / 84.7 N |
| Pull through the draw | within 0.4 % at 141.6 mm, up to 2.2 % low early on | `draw_force` |
| Limb with tip and cam ringing, first two | 36.97 / 343.8 Hz | 36.98 / 344.4 Hz (beam equation) |
| Energy kept over a dry fire | within 0.012 J of 17.3 J (0.07 %) | 1 % asked |
| 190 gr shot, cable / bolt speed | 1457 N as the older models hold the cords, 1240-1260 N with real supports / 47-48 m/s | 1376 N, 46.4 m/s (tied); 1290 N, 48.4 m/s (free) |

The one review by a second reader found no error above 5 %. It found the knob spring stiffened by mistake (fixed, all "real" runs redone after it) and confirmed the cam's mass and inertia from the STEP (17.5 g, 6570 g mm2) and the limb's modes with its own FE.

## 2. The same case as before (EA 313, damping 0.05, cords on rigid ends)
**Cable 4903 N at 6.73 ms**, string 1980 N at 6.50 ms, axle 4651 N at 6.69 ms, limb end 4021 N at 6.65 ms. The older free model: 4838-4899 N.

| Varied | Cable, N |
|---|---|
| Cord pieces 5 / 2.5 / 1.7 mm | 4880 / 4903 / 4921 |
| Limb pieces 12 / 24 / 36 | 4903 / 4903 / 4904 |
| Half the time step | 4909 |
| Two sides equal / one limb 5 % softer | 4909 / 4884 |
| Groove contact x0.3 / x2 | 4880 / 4912 |
| Cord EA 222.5 / 272 / 340 kN | 4129 / 4573 / 5125 |
| Damping 0 / 0.025 / 0.05 / 0.10 / 0.20 | 5519 / 5138 / 4903 / 4665 / 4609 |
| Cable end on a 1e7 / 3e6 N/m spring | 4531 / 3894 |
| Bearing friction 0.15 / limb loss 0.05 / tip +5 g | 4816 / 4896 / 4904 |

## 3. Why the older two differ (`why.png`, `why.json`)
The older 3585 N model makes **two** changes to the bow, and they belong together (`px2_twin/sims/shot_dynamics/model.py`: "the primary half in series with its cable"): it **ties the cam to the limb**, as if the cable could not stretch, and it **lends the cable's stretch to the string**, whose stiffness drops to 21 % of its real value (0.160 against 0.765 of EA). Same inputs as section 2, one change at a time:

| Cam | Cords | Cable, N | String then, N | Cam's own inertia adds to the cable, N | Limb's give against the real bow (hand) |
|---|---|---|---|---|---|
| free | real (this model) | **4903** | 560 | +2920 | 1 |
| free | string softened | **3811** | 990 | +990 | 1.80 |
| tied | real | **7511** (8151 with a 10x softer tie, 7662 with the tip's path tied too) | 3400 | -1460 | 0.21 |
| tied | string softened (older model) | **3751** (3789 with the tip's path tied too; its own answer 3585) | 1670 | -790 | 1.01 |

- **Neither change alone is "the" reason.** Softening the string alone gives nearly all of the drop; tying the cam alone raises the load. Each alone also gives the limb the wrong total stiffness (last column), and that sets the direction: force goes about with 1 / sqrt(give), so 3660 and 10700 N would be expected from it alone (a rough guide: close for the first, 40 % high for the second). Only the pair keeps the bow's total stiffness, and only the pair is the older model.
- **At the right total stiffness**, cam free, the cable's stretch moved step by step into the string: 0 / 50 / 80 / 95 % gives 4903 / 5101 / 4672 / 4425 N. Tying the cam as well gives 3751 N. So of the 1150 N gap about 480 N comes with the misplaced stretch and about 670 N with the last step to a fully tied cam. This split depends on the order of the steps; the total does not.
- **What happens in the bow** (first and last rows): with its real stiffness the string stops the cam at 6.4 ms, before the limb has stopped. The cable can stretch, so the cam swings back 7 deg, the string goes nearly slack, and the cable must hold the limb and turn the cam round again. In the older model cam and limb stop together: the string still pulls 1670 N at the peak and the cam's inertia takes load off the cable.
- **Which one to believe:** the real cable stretches itself and nothing ties the cam to the limb, so both older changes are simplifications the bow does not have. The free model needs neither.

The tied rows' cable is read from the cam's moment balance (0.12 ms mean). They land 5-6 % from 3585 N: the assumptions are reproduced, not the older code's exact number.
Other single changes to the free model: tip held on its slow path 4897 N; limb's mass put on the tip 4639 N; cam without its own turning inertia 4531 N.

![why](why.png)

## 4. Damping and stiffness
The older "damping 0.05" grows with speed: at the stop (about 5200 rad/s) it equals a loss factor of 0.18; 0.025 equals 0.09, 0.10 equals 0.37.
- Measured on the fibre (SK76 yarn): tan delta 0.028 at 10 Hz down to 0.010 at 100 Hz (ARL-TR-9874, table 2). Dyneema fact sheet: 0.02 at 5 Hz (seen in a search extract only).
- The stiffening with speed already sourced in `docs/dryfire/ea_load/SOURCES.md` implies 0.02-0.04.
- No value found for a twisted, waxed bowstring; rope papers (Davies 2011; Lian et al., Ocean Engineering, abstract only) give no usable number.

So of the three, only **0.025 is defensible**, as an upper end; 0.05 and 0.10 damp too much and flatter the load. Used here: a loss factor of 0.05 that does not grow with speed (assumed, between the fibre's 0.02 and a generous 0.1).
Supports: the knob gives 0.055 / 0.160 mm at 1349 / 3245 N in the contact FE (`docs/tens_resolve/slot_contact/results.json`), 2.0e7 N/m; axle and needles 5e7 N/m (assumed).

| Settled model | Cable, N |
|---|---|
| **EA 313, loss 0.05** (cam t5 / older outline / d13) | **5048 / 5057 / 5052** |
| Half time step / finer cords / finer limb / two uneven sides | 5056 / 5058 / 5055 / 5069 |
| Loss 0.02 / 0.1 | 5157 / 4944 |
| EA 222.5 / 272 / 340 | 4351 / 4733 / 5259 |
| Knob 1.4e7 / 3e7 N/m | 4953 / 5130 |
| Older damping law 0.025 / 0.05 / 0.10 | 4902 / 4670 / 4456 |
| Low corner: EA 272, loss 0.1 / high corner: EA 340, loss 0.02 | 4623 / 5348 |

Peaks of the first swing (these runs stop at 8 ms; the string's later swings pull up to 3100 N, `docs/dryfire/swing/README.md`), cam t5: string 2490 N at the nock (6.59 ms) and 2630 N at the cam (7.10 ms), cable 5048 N (6.83 ms), axle 4746 N (6.86 ms), limb end 3923 N (6.93 ms). When the cable peaks: string 0-350 N, axle about 4200 N, limb end about 3620 N, nock 13 mm in front of its rest line.

## 5. Published forces
No measured dry fire and no measured compound cable force found. Normal shots of simple bows only, in Kooi's thesis, section 4.8: Taylor's tests, highest string force "usually about twice the maximum static force"; Kooi's computed H bow 2.2x the braced force and 3.7x the bow weight. Ours: cable 2.1-2.4x and string 2.8-2.9x their highest static force in a normal shot, so the shot is of the published order. The dry fire is about 8x for the cable (5050 / 606 N) and 12x for the string (2490 / 211 N): nothing published backs or contradicts it.

## 6. Ways to lower the load (cam t5; nothing applied)
| Change | Dry-fire cable, N | Bolt energy, 190 gr, J | String past its rest line, shot, mm | Verdict |
|---|---|---|---|---|
| As drawn | 5048 | 14.4 | 8.1 | |
| 2 g on the string's middle | 3973 | 12.7 | 29 | hits the BoltGuide's cradle (about 17 mm) in every shot |
| 4 g | 3128 | 10.97 | 31 | same, and just under his 11 J |
| Cable of 12 / 10 strands | 4726 / 4345 | 14.1 / 13.6 | 10 / 11 | its strength falls faster than the load |
| Cable of 18 strands | 5593 | 14.2 | 7.9 | cable u 1.06 -> 0.91; metal parts 11 % worse |
| Cable fibre a quarter as stiff | 2729 | 13.1 | 14 | creep and strength of such a fibre not checked |
| Knob on a 3e6 N/m seat | 4054 | 13.4 | 10 | needs a rubbery seat about 1.4 mm deep under 5 kN (hand: 4054 / 3e6) |
| Cam inertia x1.5 | 4931 | 13.7 | 16 | no help |
| String 2 mm shorter per half | 5123 | 15.1 | 8.0 | no help |

No cheap change brings the metal parts to the 0.85 target and keeps the bow as it is.

## 7. Part solves (`parts_fe.json`, table in `parts.md`)
Models unchanged from `docs/cam_tracks/run.py`, `docs/dryfire/clamp_bore/bore.py` and `docs/tens_resolve/slot_nose/cases.py`; only the loads move. The shapes are the ones those tasks read from his CAD; no new CAD read-back was made. The clamp's own next mesh (0.22 mm) failed in the mesher, so 0.28 mm is the second one. The spot of 0.5 % strain 0.15 mm under the dent's rim seen by DRYFIRE-SIGN disappears on it. The mouth of the cap's bore yields on both: 0.289 / 0.278 % permanent strain, over 0.1 % down to 2.4 mm deep.
