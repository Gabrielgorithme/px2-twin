# SEAR-7075D: judgement of the two reviews (Fable judge, 2026-12-17)

Read: both reviews, SEAR-7075D.md, docs/sear_7075d scripts and JSON, DESIGN_LOCK. I ran no solve; "checked" = read in the file or arithmetic on its numbers.

## Verdict
**All-7075 is still on. It is not ready to cut, and "passes every row with margin" is not shown.** Both reviewers trust the route (R3, stop on the bush, bosses, trigger-pad close stop) and so do I. No row is shown failing at nominal. But:
- three of the study's scripts were never re-solved at the final axle, so the hook, stop and S12 rows belong to a design that is no longer the design (Carbon's finding, confirmed);
- S12 like for like is 412 MPa (u 0.90), and 453-469 (u 0.99-1.02) with the study's own +10 % tolerance estimate (both reviewers, confirmed);
- the close-stop clearance row says "pass" at 0.185 mm against a 0.2 mm rule, and is 0.09 mm on the stack the study uses two rows higher (confirmed);
- the latch rows rest on 12 draws.
How close: every known gap is a few percent or a few hundredths of a mm, with a cheap fix on the table for each. What is unknown is the stale geometry: it can move the hook channel, so it is solved first.

## Claims checked
| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 1 | S12 mask stops 0.35 mm off the boss face; like for like is 412 / 426 / 425, not 396 / 407 / 405 (both) | **confirmed** | pivot3d.py:178 mask 3.70..5.05 for every variant; :180 `S12_boss_interior` 5.05..5.20; pivot3d.json 412.1 (boss 0.15), 426.2 (boss 0.12), 424.6 (hold y 6.0). Gain 471.3 → 412.1 = −12.6 %. ×1.10 = 453 (u 0.985) and 469 (u 1.02) |
| 2 | hook.py, stop_dyn.py, pivot3d.py still use the old axle, rest and close (Carbon) | **confirmed** | hook.py:38, stop_dyn.py:33, pivot3d.py:41: axle (−201.8449, 0.6459) = B2 + (−0.52)·D_LINE (bush_twin.py:45-46), so v −0.52; v −1.00 is (−201.382, 0.518). hook.py:41 rest −0.8053, :72 close 4.8, :81 latch 2.8; stop_dyn.py:123 rest −0.8053. Only hook.py:224 (cheek cut) uses −1.55. hand_rows clearances come from hook.json, so they are stale too |
| 2b | "the 0.48 mm shift exceeds the 0.261 mm open-rest clearance" (Carbon) | **unverifiable** | magnitudes right (0.537 − 0.276 = 0.261); the direction of the shift relative to the liner at −31° is not computed anywhere. Reason enough to re-solve, not a shown collision |
| 3 | latch twin runs on "d2_7075", not "p3d" (Carbon) | **confirmed, but disclosed** | latch_wide.py:37; the handoff's Decisions say so. Worse than claimed: "p3d" cannot run as is: `COMP_RUN = "today_h080_y55"` (line 34) is not a run in pivot3d.json and no run holds `u_rel_600_mm` |
| 4 | close-stop gap: 0.185 (study) / 0.089-0.164 (Fable) / 0.044 (Carbon) | **study wrong; Fable's is the like-for-like value; Carbon's is a pessimistic bound** | close_ear.py:175 stack = 0.188 (one hole per pivot, one play); hand_rows.py:8-9 stack = 0.276 for the same two parts. 0.365 − 0.188 = 0.177; 0.365 / 0.374 / 0.44 − 0.276 = 0.089 / 0.098 / 0.164. Carbon subtracts the latch spread too (0.045): arithmetic right, but that spread comes from the same outline and pivot tolerances, so it is partly counted twice. RSS: 0.365 − 0.107 = 0.26. Nothing touches in any stack; the row fails the 0.2 rule in every linear stack |
| 4b | pad normal 99.6 % radial to the trigger pivot (Carbon) | **unverifiable** | the normal is not in close_ear.json as read; consistent with the rest sensitivity (±0.1° → 0.01°) |
| 5 | bounce energy 33-54× the 3.7 mJ snap (Carbon) | **arithmetic confirmed, premise unverifiable** | stop_dyn.py:35 U = 0.2470 / 0.4026 J; ×0.5 / 3.7 mJ = 33.4 / 54.4. The 50 % restitution is assumed, and nothing shows the rebound lands on the pad (the trigger is pulled, the sear's open rest is at −31°). Both reviewers agree the rebound is not modelled: true (stop_dyn ends at Fn = 0) |
| 6 | 12 draws are not a bound (both) | **confirmed** | 0.95^12 = 54 %; 12 of 12 bounds the failure rate below 22 % only. The σ estimates (1-4 % of builds failing a row) are estimates |
| 7 | S12 fails fatigue: 390.6 > 369.8 at 517 N (Carbon) vs "not a fatigue row", p1 ≈ 240 (Fable) | **open** | both arithmetics right (412.1 × 517/600 × 1.10 = 390.6 von Mises; p1 280.5 × 517/600 = 242). The study judges S12 statically only. Which measure the 25k rule takes at a contact bore must follow what SEAR-7075C did for F3, not be chosen here |
| 8 | split sear cuts S12 by 33.7 MPa (Carbon) | **confirmed on coarse meshes only** | 467.9 → 434.2, both coarse; the refined boss run is already 412.1 and there is no refined hub run |
| 9 | SF-1 bush in the frame plates lowers S12 by 8.7 MPa (Carbon) | **wrong reading** | 493.4 → 484.7 is the sharp edge value of the hold-further-out run; the judged value in that run goes up, 412.1 → 424.6. A softer hold more likely raises S12 |
| 10 | stiff liner ×2 → Ø2 axle 754 > 700 (Fable) | **arithmetic confirmed, law assumed** | 2^0.4 = 1.32; 571 × 1.32 = 754 |
| 11 | drop: about 200 g opens the trigger with the hook (both) | **arithmetic confirmed, radii assumed** | 0.00906 × 28 × 1962 = 498 N·mm vs 17.36 × 29.1 = 505 |
| 12 | fast pull: 8.25° in 2 ms, past the 5.0° cap (Carbon) | **arithmetic confirmed, the 2 ms is assumed** | hook.py:72 TH_IMP_HI = 5.0 |
| 13 | Carbon's 0.15 mm pad closes at latch + 3.06° | **confirmed, and it leaves the study's own 1.9-2.6° window** | pad_scan slope 0.28° per 0.05 mm from 8.278° at 0.20 |

Fable missed claim 2 (the biggest finding). Carbon's bore clearance of 10-20 µm is high for a reamed H7 bore on an m6 pin; the study's play is 0.008.

## Kept
| What | Why | Cost to Gabriel | Verified by |
|---|---|---|---|
| Re-solve hook, stop and S12 at v −1.00 / rest −1.55 / latch 5.49 / close 7.71 | rows are for the old design; effect unknown | none | the three scripts on one shared set of constants |
| S12 on a mask that follows the face, with boss 0.12 + hold out + bore play in one solve | tells whether the row is u 0.90 or 1.02 (today: an estimate) | none | pivot3d |
| If that fails: boss Ø7 × 0.18 faced to the measured slot; then the two-half sear | about −11 MPa per 0.03 mm (from 426 → 412); hub −7 % on coarse meshes | same setup; or 2 new parts with 2 setups each | pivot3d, refined |
| Line-ream the sear's pivot bore with the three plates pinned | cheek-to-cheek misalignment is not in the model; size unknown (×1.5-2 locally is an estimate) | one Ø3 H7 reamer if he has none, one setup | the pivot dowel as a go gauge |
| Close-stop pad drawn 0.40, filed to a measured 0.35-0.45 mm gap, bedded on both halves | makes the gap a measurement; 0.35-0.45 gives latch + 2.0..2.6°, inside the window | 10 min of filing, feeler gauges, marking blue | feeler gauge, blue |
| Latch twin: ≥ 300 Wide draws, corner cases, common cutter offset; second variant with the rest set per draw on the existing eccentric bushes | 0 fails in 300 bounds the rate below 1 %; the eccentric bushes are already in his design | CPU; a bench procedure | latch_wide |
| stop_dyn through the rebound (damped, 10 ms), 2× stiff liner, trigger at 2..19.9° at impact | rebound energy 0.1-0.2 J (estimate) has no row; axle fails if the liner is 2× stiffer | none | stop_dyn |
| TPU drop coupon, room and fridge | the liner law is assumed and sets axle, needle and hook loads | one evening, no purchase | dent depth vs 1.3-1.7 mm |
| Drop / jar-off number from CAD mass properties | about 200 g with the safety off (estimate) | none | hand, on CAD mass |
| Sear left bare, greased; boss edge break ≤ 0.1 mm, no chamfer | anodise costs 7075 fatigue (general knowledge, not computed); S9 / F3 are at u 0.81 / 0.85; a 0.2 chamfer read 505 MPa | none | build sheet |
| Liner retention checked with the glue at zero | the lock's rule for the trigger: no check may rely on glue; the liner's top 15° is glued only | none, or a redesign if it fails | hand check and a pull test |

## Rejected
- **Pocketed TPU close-stop pad (Carbon):** 0.15 mm proud on a ±0.1 mm printed part sets the stop at 0.28° per 0.05 mm, so the stop angle is not controlled; it closes outside the 1.9-2.6° window; one more part. Reconsider only if the rebound solve loads the bare pad beyond its limit.
- **Ø1.5 cross-pin through the liner (Carbon):** a steel pin 1.6 mm above the floor leaves 2.4 mm of TPU over it against 1.66 mm of compression: local strain about 0.69 against the 0.60 limit (my estimate). No evidence the liner comes out.
- **SF-1 bushes in the frame plates (Carbon):** claim 9; re-bores frozen frame plates; wear life unknown.
- **Thinner pad 0.15 / 0.25 (Carbon, and Fable's own test):** 0.25 leaves 0.14 on the 0.276 stack; 0.15 leaves the window.
- **Anodise on the sear, steel sear, any made-to-order part:** against the lock.
- **Fretting factor 1.5 on the turning pivot pin:** the study's F6 rule says no; not reopened without evidence.
- **Full misaligned-cheek FE (Fable):** only if line-reaming is refused.

## For Gabriel
1. Rule: may the close-stop pad, a face designed to touch the sear 2.2° later, be judged by a measured 0.35-0.45 mm gap at assembly in place of the calculated 0.2 mm rule? (I did not find the 0.2 mm rule in DESIGN_LOCK; it comes from the task specs.)
2. CAD edits to the sear plates and trigger halves: asked after the working copy, with a picture.
3. Tools: Ø3 H7 reamer, feeler gauges, marking blue, a pull gauge, if he has none.
4. Whether he planned to anodise the sear or the trigger halves.
