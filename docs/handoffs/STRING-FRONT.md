# STRING-FRONT: yes, the string hits the bolt guide in every shot, mostly on its flat top; the guide stands it

## Result (session 2, 2026-12-28)
Status: ready. All `simulated` on `assumed` inputs, limb E 37 GPa unless said (190 gr leaves with 14.1 to 14.4 J here, the twin says 12.5: the hard side).
- **Does it touch? Yes, in all 53 shots run with the guide in the way:** 12 to 54 touches in the first 80 ms, most of them light. The hardest is 235 N typical and 332 N at most over the 32 shots (154 to 400 gr, both clamps, E 37 and 35); 241 N typical, 879 N at most over 18 other sets of inputs.
- **Where:** mostly the flat top at x -30 to -70, because the string also swings up and down. The front slope (ahead of x -29) is touched in 20 of the 32 shots, 30 N typical, 242 N at most.
- **Does the guide stand it? Yes, no shape change.** At 25 000 cycles, every shot as bad as the worst one run: slope's foot u 0.42, front lug 0.42, bar 0.44. Rear lug: 109 MPa at worst, u at most 0.64 by hand (171 MPa allowed if the stress fully reverses).
- The inner plates' rear pocket, which holds the guide, is the highest: u 0.69 (7075, target 0.85).
- **Serving:** a typical hardest hit squeezes the string's centre at about 150 MPa on each 0.66 mm wall for 0.2 ms (hand estimate). No simulation here gives wear: look at the centre serving where it crosses the walls (3 mm each side of the middle).
- **The two models agree once the same swing is compared.** First swing: x -31 to -34 for 190 gr in both. The second and later swings go further, to x -23 typical. The old -32.65 was the first swing only, before the strings stretched.
- Trust `docs/string_front` for touches and forces: it alone has the string's height and the guide. Its later swings are chaotic: read them as a crowd, never one run.

Check first: `study.py` `case`, `outlines`; `strength.py` `life`, `worst`; the bolt term in `docs/dryfire/swing/model.py`.

## Touches per bolt
First 80 ms, touches over 1 N; force on the whole guide, both walls. `docs/string_front/runs.json`; simulated. Old / new = today's limb clamp / LIMBCLAMP-ONE's.

| Bolt, E 37 | Touches | Hardest, N, at x | On the slope: touches, hardest N | Furthest x, mm |
|---|---|---|---|---|
| 154 gr old / new | 30 / 39 | 242 at -28.8 / 264 at -46.1 | 10, 242 / 3, 58 | -4.1 / -19.3 |
| 186 to 194 gr old, 5 bolts | 26 to 41 | 124 to 295 | in 2 of 5; 123 | -25.6 to -23.3 |
| 186 to 194 gr new, 5 bolts | 26 to 42 | 233 to 332 | in 3 of 5; 63 | -31.0 to -19.2 |
| 190 gr old / new | 26 / 38 | 130 at -35.0 / 310 at -39.9 | 0 / 1, 31 | -24.3 / -23.8 |
| 250 gr old / new | 41 / 54 | 245 at -60.9 / 176 at -19.5 | 3, 24 / 14, 176 | -7.2 / -14.3 |
| 400 gr old / new | 22 / 32 | 301 at -45.0 / 122 at -52.4 | 0 / 1, 34 | -31.0 / -13.1 |
| All, E 35, 16 shots | 22 to 48 | 139 to 294 | in 10 of 16; 177 | -32.4 to 5.0 |
| 18 input sets, 190 gr | 12 to 51 | 71 to 879 | in 12 of 18; 236 | -29.8 to 12.0 |

The touches fade: hardest per 20 ms, typical of the 32 shots, 100, 222, 106, 66 N. Runs stop at 80 ms.
The wall's stiffness (assumed 1e6 N/m) sets the peak: 111 N at 1e5, 721 N at 1e7. The guide's stress hardly follows (bar 67 and 73 MPa), as those hits are short. The bolt loses nothing: 48.4 m/s with contact, 48.3 without.

## Fatigue
25 000 cycles (5 000 shots x 5); u = share of the stress allowed; higher of two spring fits and of 0.05 and 0.15 mm lug play. One density (GUIDE-LUG's second mesh was within 3 %). `docs/string_front/strength.json`.

| Spot | Peak, MPa: typical shot / worst | u, average shot (190 gr group / input sets) | u, every shot as the worst run |
|---|---|---|---|
| Slope's foot, R20 | 48 / 91 | 0.28 / 0.35 | 0.42 |
| Front lug | 57 / 90 | 0.34 / 0.37 | 0.42 |
| Bar, bending | 61 / 93 | 0.34 / 0.37 | 0.44 |
| Rear lug (6061), by hand | - / 109 | - | at most 0.64 (109 / 171) |
| Plates' rear pocket (7075) | 137 / 223 | 0.45 / 0.52 | 0.69 (400 gr) |

6061-T6: MIL-HDBK-5's smooth-bar curve quoted from memory, x 0.85 for a machined face, 264 MPa from 0 to max at 25 000 cycles: the project's value (HOLDER-SLIP), `assumed`. 7075: 338 MPa, rule 24.

## Why the two models disagreed
| 190 gr, furthest x | First swing | Later | When |
|---|---|---|---|
| Twin, before STRETCH-ON (withdrawn) | -32.65 | not looked at | - |
| Twin today (`CAD-RESYNC-MOUNT/string_front.json`) | -33.7 | -29.5 | 8.3; 19.4 ms |
| LIMBCLAMP-ONE, repeated here to 0.01 mm, old / new clamp | short of -34 / -32.6 | -27.0 / short of -34 | 17.5 / 7.7 ms |
| This model, guide in the way, old / new | -33.2 / -31.1 | -24.3 / -23.8 | 17.7; 42.9 ms |

At the furthest point of the first swing the string is taut (about 300 to 500 N); on later swings anywhere from slack to 570 N. LIMBCLAMP-ONE's -11 with 400 gr is a later swing too (19.4 ms, 33 N, nearly slack). It crosses the slope at up to about 40 m/s (59 in the input sets). The twin's path is flat, with no height swing, so it cannot say whether the string touches.

## Decisions
- 2026-12-28 Decided: no shape change to the guide; why: every spot is under u 0.85.
- 2026-12-28 Decided: the bolt was added to STRING-SWING's model (`bolt_kg`, off by default); alternative the twin's flat path; why: only the former has the string's height.
- 2026-12-28 Decided: 18 sets of inputs and E 35 beside the asked bolts; why: later swings are chaotic, one run is chance.
- 2026-12-28 Decided: strength read on GUIDE-LUG's FE fields, cycles counted per spot; alternative a new FE; why: same guide (R20 foot), and those spots are under u 0.5.

## Limits of this result
- The plates and carriage beside the guide take hits too (168 N typical, 946 N at most); only the rear and front pockets' stress was read here.
- The guide mesh is `px2_2026-12-27` (same file as main's).

## Next steps
None for this task. `guide_real.py`'s comment over `SHOT_STRING_X` (left alone, spec step 5) may now say: "The string does touch the guide in ordinary shots, mostly its flat top, about 235 N at the hardest in a typical shot; on the slope about 30 N. The guide stands it, u 0.64 at most at 25 000 cycles (simulated, docs/handoffs/STRING-FRONT.md)."
To rerun `strength.py`: `scratch/gh_branch` must hold only `git archive fd99c1e7 docs/dryfire/guide_hold`.
