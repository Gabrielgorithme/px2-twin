# NUMBERS: does the twin tell the truth?

Read on main 3ae98522 (12-22 19:45), build `p2_sized`, before the CAD resync of 12-22 lands. "Page numbers" come from the stored build result `run2_state/twin_build_cache/p2_sized_944e46...json` and its stored page answers (250 gr shot, dry fire); no page was opened. All are simulated unless labelled. "My estimate" is a hand calculation.

## 1. Verdict
The simulators are honest: I recomputed draw force, cable load, shot energy and trigger pull by hand and found no error in them. The page is less honest than the simulators: its stress colours judge the cam and the cable knob by a kinder rule than your design rules do, and its dry-fire "peak" loads are about half the real peak. No number here blocks a cut by itself, but a green page must not be used as proof that a part is ready to cut.

## 2. Findings, worst first

**1. The page cannot show a part that fails by repeated shots; the cam looks fine while the design rule says it is at its limit.**
- Evidence: the cam and every other 7075 part loaded by the shot is judged on yield, 460 MPa. The 338 MPa fatigue limit (25 000 shots, ledger #24) has one active row in `px2_twin/effort/rows.json`, the sear's stop lug. The cam stress field also uses 460. Page cam peak: u 0.57 at 250 gr, about 0.70 at 190 gr. The audited figure is u 1.02 (190 gr, limb E 37; FOLLOW_UPS line 49).
- Size: at the page's own 250 gr load, fatigue would read about 0.80, not 0.57 (my estimate, scaled from 1.02).
- Sure: high. Tried to disprove it: searched the 52 page checks, `targets.py`, the lock, the queue specs and FOLLOW_UPS. The cam shape is queued (CAM-STRONGER-CAD); the missing rule on the page is not.
- Fix: one fatigue row per shot-loaded 7075 part, and a page check "worst fatigue u at 190 gr, E 37". Before cutting: not for the design. CUT-GATE must take margins from the tables, not the page.

**2. The cable knob's weak spot is not in its stress picture: the page reads 0.29 where the ruling table reads 0.91.**
- Evidence: dry fire, EA 222.5. `fe_fields/CableKnob/dry_fire_brace_knob.json` scaled to 2897 N gives u 0.292 (cable groove). `docs/dryfire/rejudge/table.md` gives the thin lip beside the screw head 418 MPa, u 0.91, at 3005 N (1.01 at the ruling 3481 N). The field glues the screw head to the knob, so the lip never bends. No effort row covers the lip either.
- Sure: high. The 4 % load difference does not explain a factor of 3. FE-KNOB.md names the glued seat; the page does not say the lip is left out.
- Consequence: DRYFIRE-GAINS will reshape this lip and the last resync will still show 0.29, before and after.
- Fix: a lip row from the contact solve, or a note on the knob's field. Before cutting: no.

**3. In a dry fire the page prints "peak" loads that are half the real peak.**
- Evidence: `px2_twin/web/3d/hud.js:28-56` takes the "peak" from the brace crossing. The same page's timeline goes on to the first stop.

| Per side, EA 222.5, E 35 | "peak" shown | highest in the timeline |
|---|---|---|
| Cable | 1466 N | 2897 N |
| String | 670 N | 1416 N |
| Axle | 1864 N | 3792 N |

- Sure: high in the code and the data. DRYFIRE-RING kept the old row on purpose, but its label stayed "peak". Speed on the same panel is correctly labelled "at the brace crossing". The effort colours do use the true peak.
- Fix: take the maximum over the samples, or change the label. Before cutting: no.

**4. The page never says that parts are judged at a stiffer limb and a stiffer cord than it shows.**
- Evidence: every load is at E 35 (nominal, correct by the lock). The design case is E 37 (Gabriel 12-14, `2_build.md:26`). At 190 gr the cable is 1349 N on the page and 1416 N in the design case (+5 %). Dry fire: 2897 N against 3481 N (+20 %, EA 313). The page's cord choices have no 313 (`service.py:39`), and no text on the page mentions E 37.
- Sure: high. Fix: one line, "parts are judged at E 37, 190 gr; dry fire at EA 313", with those loads. Before cutting: no.

**5. The "more than 11 J" check uses an old efficiency, and its margin depends on the limb.**
- Evidence: `core/targets.py:71` and `panels.js:14` say the best estimate at 154 gr is 74 % (12-12). E37-SWITCH.md:212 lowered it to 70 % (heavier limb tips). The check applies the 74 % to the 190 gr bolt and gets 11.43 J (assumed).
- My estimate for 190 gr with today's losses: 75 %, 11.6 J. So the pass stands, by luck. It needs a limb E of at least 33.1 GPa. Bench values run from 32.4 to 35.5 (measured): 10.8 J at the lowest, 11.3 J at the mean of 34.
- Fix: refresh both numbers; a chronograph settles it (42.3 m/s at 190 gr is 11 J). Before cutting: no.

**6. The hand-force target reads the wrong curve (small).**
- The lock says "hook-held value" (`2_build.md:32`). `hand_force_target` uses 85.4 N, with the string on the nut seat. On the hooks it is 88.4 N (`carriage_hand_force_hooks`), about 93 N at E 37 (my estimate). All are under 120 N. That hooks row still compares with 150 N.
- Fix: point the target at the hooks value.

**7. Old or contradicting labels (no number wrong on the bow).**
- "Limb E assumed" in the shot, energy and floor notes; "measured" on the draw rows and in `measured_inputs.json`.
- Limb stress cases are named `..._E35` but solved at E 37 (their own `load_applied`); the colours are right.
- `docs/established/STR-MODEL.md` still gives 317.6 N, 14.55 J and 48.47 m/s as facts. Today: 368.9 N latched, 15.45 J, 48.91 m/s (154 gr).
- Crossbow mass 1880.8 g dates from the 11-30 export. It only feeds recoil speed, but read it as old.

## 3. Checked and sound
- **Draw force:** 372 N at full draw, 386 N on the hooks, 404 N at the rear stop; force times travel equals stored energy (15.63 J) within 0.002 J.
- **Cable at full draw:** moment balance on the cam gives 578.3 N, same as the twin.
- **Limb strain:** 0.730 % at full draw, 0.758 % at the rear stop, limit 0.77 % at full draw. My rigid-clamp estimate is 0.771 %, 5 % higher; the soft clamp explains it.
- **Energy, 190 gr:** all terms add to 15.447 J against 15.446 J put in. My string-stretch energy is 1.6 to 1.8 J against 1.93 J (about 10 %).
- **Bolt, 154 / 190 / 250 / 400 gr:** 48.9 / 45.3 / 40.7 / 33.3 m/s and 11.9 / 12.7 / 13.4 / 14.4 J. Mass stated, marked "upper estimate".
- **Trigger, 368.9 N, friction 0.15:** pull 12.51 N and hold -4.54 deg, both exact by hand. The sim leaves out pin friction, about +1 to 2 N (my estimate): the real pull is heavier, the safe direction for the 10 N minimum.
  The page's value is for the old block; CAD-RESYNC-NEXT already brings the new one (16.9 N), so not a finding.
- **Latched force band 331 to 408 N:** older than the current model, but still covers it (about 341 to 390 N for E 32.4 to 37, my estimate).
- **Over-travel:** the lock's 1.8 mm is carriage travel; the 2.5 mm in the draw data is string travel. No contradiction.
- **Limb E:** 35 for page loads, 37 in the design tables, 35.5 only as the bench value. Used as intended.

## 4. Could not judge
- What the screen really draws: no page was opened.
- Every efficiency and speed: no chronograph shot exists yet.
- The true mass (no current total found), friction and cord stiffness (assumed inputs).
- The twin after the 12-22 resync, which was not on main yet.
