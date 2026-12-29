# TWIST: do the carriage plates twist, and how thick can they get? (29 December)

## Your IF
**With the screwed spacer: no. Tape on the outer faces is enough.** The two plates hold each other: the side pull (136 N per side at the rear stop) goes through the spacer, not into the body. Neither plate reaches the inner face at any draw position: at least **0.49 mm** of the 0.70 is left. The plates touch the outer tape with under 1 N per side, about 0.3 N of friction in total.

**With two loose plates, as on the prototype: yes, you are right.** Each plate leans in at the top (0.36°) and presses 181 N on the inner sheet and 27 N on the outer one: it rubs on both. That is about 83 N of friction at 0.2, and the inner pressure peaks at 85 to 190 MPa on one edge. No tape survives that. **So the spacer and its screw decide this, not the tape.**

## Thickness: 2.40 mm, one thin tape on all four faces (case e)
Do it for strength, not against twist: a thicker plate moves the same.

| | Today | Draw |
|---|---|---|
| Plate in the lane, both plates | 1.90 | **2.40**: +0.35 on the inner side, +0.15 on the outer side |
| Full width of the plate, with head | 6.10 | 6.25 |
| Round, lane to head wall, right plate | 1.2 | **1.0** (2 mm ball mill). With 1.2 only 0.13 is left when folding |
| Same round, left plate | 0.75 cutter | same |
| Spacer | 7.80 | **8.00, cut last** so the carriage has 0.20 total side play on the tape |
| Tape | 0.5 sheets | one layer of 0.12 (0.12 to 0.17 with glue, assumed) on all four faces; trim the inner one about 0.3 back from the round |

The inner tape is only a guard: no contact in normal builds, 0.6 N if every error adds up. On paper, builds don't jam up to 2.40; 2.45 can jam with a 0.17 tape.

**Check before drawing**
1. **Cord to the window post.** The +0.15 outside takes it from the outer gap: worst figure 0.22 becomes **0.07**. If that is too tight, keep the outer side as today, plate 2.25, with the 0.30 glass-cloth tape outside and the thin one inside (its stress was not solved).
2. **Spacer screw: no reserve today.** With the current loads the margin is 1.07, and 1.01 at the design load E37 (hand formula; the old 1.08 came from older loads). Case e gives 1.08 and 1.03. Move the spacer's rear edge back 0.5: about 1.25 (estimate). If the screw drops to 300 N the joint opens 0.015, but the room left inside is unchanged (solved on case c).
3. **Closer bushing on the nut:** overlap 0.81 becomes 0.71 from the wider spacer (cases c, d and e). Not checked here.

## Cases (simulated, friction 0.2, worst of both plates)
| | a: loose plates | b: today, four 0.5 sheets | c: tape outside, 1.90 | d: 2.40, bare inside | **e: 2.40, four thin tapes** |
|---|---|---|---|---|---|
| Rear stop: lean / turn / bow | 0.36° / 0.20° / 0.066 | 0.05° / 0.01° / 0.012 | 0.04° / 0.53° / 0.019 | 0.03° / 0.53° / 0.014 | 0.05° / 0.49° / 0.017 |
| Force on outer / inner face, per side | 27 / 181 N | 16 / 0 N | 0.8 / 0 N | 0.6 / 0 N | 0.9 / 0 N |
| Outer / inner peak pressure, MPa | 10 / 191 | 11 / 0 | 2.2 / 0 | 1.8 / 0 | 1.7 / 0 |
| Face friction at 0.1 / 0.2 / 0.3, total | 41 / 83 / 125 N | 3 / 7 / 10 N | 0.2 / 0.3 / 0.5 N | 0.1 / 0.3 / 0.4 N | 0.2 / 0.3 / 0.5 N |
| Room left inside, rear stop | none | 0.084 | 0.57 | 0.062 | 0.11 |
| Same, worst single error (0.05) | none | none: +0.05 tape jams, 273 N, 172 N of friction | 0.49 | **touches bare metal**, 0.5 N | 0.04 |
| Builds that jam | - | 53 % | 0 % | 0 % | 0 % |

- **Turn** in c, d and e is the carriage drifting in its play, not bending.
- **By position, loose plates, inner force per side:** 0.5, 6, 30, 86, 161 and 181 N from rest to the stop. With the spacer, c and e stay under 1 N everywhere.
- **Where they touch:** loose plates at the inner top and the outer front and bottom; linked ones only at the outer edges. Aluminium on aluminium (0.3 to 0.5) never comes into play in c and e.
- **What is left is the pins in their slots:** about 120 N at the stop with friction 0.2 (assumed), the same in b to e. Tape does not change it.

## Strength (right plate, design load, limit 338 MPa in fatigue, simulated)
| Lane thickness, round | Corner | Screw recess | Folding gap (aim 0.2) |
|---|---|---|---|
| 1.90, r 1.2 (today) | 0.85 | 0.82 | 0.25 |
| 2.20, all inside, r 1.2 | 0.77 | 0.75 | 0.18 |
| 2.40, all inside, r 1.2 | 0.72 | 0.72 | -0.04, touches |
| 2.40 as drawn above, r 1.2 | 0.74 (two meshes) | 0.74 | 0.13 |
| **2.40 as drawn above, r 1.0** | **0.77 (two meshes)** | 0.74 | **0.24** |
| 2.40 as drawn above, r 0.75 | 0.84 (two meshes) | 0.76 | 0.25 |

- **The gain is real but modest:** about 9 % less stress. The hook notch stays near 0.41. The left plate goes from 0.70 to 0.60.
- **Mass:** about +0.4 g per plate. The carriage is folded away during the shot, so it costs no bolt speed.
- **Milling:** same set-ups; the lane face is just cut less deep. The blank must give 6.25 instead of 6.10.
- **Other parts:** pins and front spacer are unaffected; nothing new sits in the added layers. Tooth to groove side drops from 0.30 to 0.20.

## The 0.12 tape
- **Pressure is no problem with the spacer:** 2 MPa at worst, against about 14 for glass-filled PTFE and 7 for plain PTFE (Carpenter & Paterson slide-bearing guide, read as a [copy](https://www.scribd.com/doc/86204803/PTFE-Sliders)). No limit was found for this exact tape. Loose plates would crush it.
- **Don't stack two layers.** The glue between them can creep and it doubles the thickness error. Better one thicker tape.

## Bench proof
Blue both faces of both plates, cock 20 times, look. Right: light marks on the outer faces only. Blue gone at the inner top edge means the screw is loose or the spacer is wrong.

## How sure
Nothing is measured. All cases converged. Assumed: body plates rigid (the real outer ones give at mid-stroke), tape and sheet stiffness, slot play 0.05, equal limbs. The peak pressures on edges are elastic, so read them as "crushes" or "doesn't".
Cross-check of the loose plate in CalculiX, a separate solver, on the same assumptions: lean 0.34° against 0.35, inner force 160 N against 180, peak 191 MPa against 188. The outer force agrees less well: 6 N against 26. Cases b to e were not cross-checked.
Fields for the picture: `fields/<case>_<position>.npz`, 30 files (a, b, c, d5, e), with `fields/parts.json`.
