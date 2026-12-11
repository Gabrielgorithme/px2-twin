# NOCK-CHK: can the string slip over or under the bolt's flat 4 mm tab?

Frame B (x forward, y left, z up), mm, N, m/s. Build `p2_sized` (E 35, EA 222.5 kN). Study only: no CAD, no twin code,
the NutV2 untouched. Scripts and raw results: `docs/bolt/nock_chk/` (`kick.py`, `release_sim.py`, `stroke.py` and
their JSON). Run them from the repo root with `PYTHONPATH=.` and the px2-twin interpreter.

## Plain verdict (for Gabriel)

- **Over the top: no risk.** Nothing pushes the string upward past the tab. The line between the two cams sits at
  the tab's mid-height (0.01 mm off), so the string's tension always pulls it back toward the middle of the tab.
- **Under the bottom: the flat tab holds, but only just in the worst case.** The danger is the nut, not the shot.
  As the nut opens, its claws swing forward and down, and they drag the string down along the tab's flat face. The
  tab holds the string only by friction, and the claws push harder than friction can resist with the light bolt.
  - Worst case: the string drops **0.57 mm** before it leaves the claws (154 gr bolt). With 250 gr it drops
    0.09–0.46 mm, with 400 gr 0.02–0.41 mm.
  - Add the worst machining stack (0.37 mm) and the string's centre still sits **0.31 mm above where the flat face
    ends** and 0.51 mm above the tab's bottom edge. That is positive, but it is not the wide margin you would want
    when a miss means a dry fire. DRY-PAST found that a dry fire yields the cam post root at every string stiffness.
- **After the string leaves the claws it is safe.** For the whole stroke, friction holds the string where it is.
  Near brace the string slides back up toward the middle. Nothing pushes it down.
- **Recommendation: (b), a shallow cross groove in the tab's rear face.** Make it R1.5 × 0.35 mm deep, centred
  0.45 mm below the bolt axis, where the string sits in the nut. It is one extra cut on the bolt (nothing on the nut)
  and changes the mass by about −0.002 g. The groove's walls push the string back toward the middle. The worst push
  from the claws then moves the string only 0.18 mm, instead of 0.57 mm, and the flat face below the groove is still
  there as before.
  - The half-moon (c) does not fit a 4 mm tab: its lower horn would be about 0.1 mm thick.
  - The clip-on (d) does not fit under the string inside the frozen nut's slot: there is only 0.3 mm of room at the
    slot edge.
- **Bench check:** before the first shots, put a thin layer of marker on the tab's rear face. Shoot the 400 gr bolt
  first, then 250, then 154. After each shot, check that the wiped band sits on the groove and that its lower edge
  stays above the flat face's bottom. A phone's slow motion (240 fps, 4 ms per frame) is too slow to see the release,
  which takes 0.6–1.2 ms. Use it only to catch a gross miss: the bolt left behind or barely moving.

## 1. Geometry: the tab band, the string and the cam line (static)

| item | z (B) | source / label |
|---|---|---|
| bolt axis at the tang's rear face (x −181.635) | 25.50 | trough bottom 23.5543 + 0.003043 x + 2.5 (BOLT-G design §1), from CAD |
| tab band (4.0 tall, centred) | 23.50 – 27.50 | `bolts_v1.json` tang, assumed |
| flat face (edge break 0.2) | 23.70 – 27.30 | same |
| string centre at the latch, low estimate | 24.95 | latch_contact fire frame 0 (Ø3 cord in the claw cup), simulated |
| string centre at the latch, twin hand-over | 25.083 | `string_handover.NUT_GROOVE_Z_B`, cup bottom, from CAD |
| string centre, frictionless ride-up in the cup | ≤ 25.47 | +0.36 (STR-HAND §3) × play 1.0/0.914, simulated |
| CAD string sketch plane | 25.389 | `design.STRING_Z_CAD_SKETCH`, from CAD |
| cam-to-cam line (primary track) | 25.51 | `schema.primary_track_z_B`, from CAD |
| NutV2 slot floor under the tab edge (\|y\| 1.25) | 23.22 | groove R1.5 at wall bottom 24.0518, from CAD (0.28 under the tab) |

The rule for slipping off: the cord can only leave if its **centre** passes the edge of the flat face. While the
centre is on the flat, the contact normal is horizontal and only friction couples z. Below the flat, the edge break
and then the corner cam the cord further down. The "0.5 mm above and below" in the spec is the cover margin for a Ø3
cord, not the slip margin. The served cord is Ø2.5–2.85, so it hangs up to 0.3 mm below the tab in the worst case,
which is harmless.

**Tolerance stack** on (string centre − tab), all bands `assumed`:

| contributor | band |
|---|---|
| nut pivot height in its plates (bore Ø3.02 ±0.01, hole position) | ±0.05 |
| nut latched angle (sear seat ±0.25°, cup 1.9 from the pivot in x) | ±0.008 |
| BoltGuide trough bottom (one set-up) | ±0.03 |
| MidPlateV2 pocket floor | ±0.05 |
| MidPlate stack against the nut pivot (assembly; same as the y band in `bolts_v1.json`) | ±0.10 |
| shaft Ø5 ±0.02 → axis | ±0.01 |
| tang flats: centring ±0.05, height 4.0 ±0.05 per edge | ±0.075 |
| bolt straightness at the tang | ±0.05 |
| **worst case, linear / RSS** | **±0.37 / ±0.16** |
| cam track z (spacers, tip tilt), only sets where the string is pulled late in the stroke | ±0.30 |

The served-cord diameter does not move the centre at the cup bottom. It only changes the ride-up (one-sided, up) and
the release drop (§2, the RS 1.336 run).

## 2. Release kick (nut opening)

The latch twin (latch_contact fire frames, quasi-static, frictionless) has the nut open 32.4° over 5.99 mm of string
travel before the string is free (x −182.858 → −176.87). The string sinks 0.18 mm (24.95 → 24.77). Two points in the
first 12° matter: the claw contact climbs up the cup (normal n_z −0.29, pointing down onto the cord), and the cup
centre drops 0.59 mm. Over the full 32°, the cup centre drops 2.4 mm.

**Inertia added (hand estimate, `kick.py`).** Nut I is 1.94e-7 kg·m² (TRIG-HW §7, assumed). The string mass lumped at
the nock is 0.5 g (assumed), and F is 314.9 N (latch_contact). Every force scales with F, so the ratios are independent
of it. The claw force needed to spin the nut open, set against the tab force that accelerates the bolt, gives the
friction the tab needs to keep the cord from sliding down. The cup's own friction also drags the cord down, and it is
included.

| bolt | needed μ on the tab at μ 0.1 / 0.2 / 0.3 | worst instant | holds? |
|---|---|---|---|
| B154 | 0.220 / 0.274 / 0.329 | nut 12.3°, claw 112.5 N, tab 197.3 N, push down 43–65 N | no at all three |
| B250 | 0.135 / 0.169 / 0.203 | nut 12.3°, claw 80.9 N, tab 230.3 N | no at 0.1; yes at 0.2, 0.3 |
| B400 | 0.085 / 0.106 / 0.127 | nut 12.3°, claw 56.2 N, tab 256.1 N | yes at all three |

**How far the cord drops (`release_sim.py`).** A 2-DOF dynamic run in x-z: rigid nut on its pivot with the
latch_contact polygon, a penalty contact, regularised Coulomb friction on the tab and the cup, the bolt in x and the
cord in z with the string's vertical stiffness 2T/L. Values are drop / vertical speed at the instant the cord leaves
the claws. All of it is `simulated` on `assumed` inputs.

| bolt | μ 0.1 | μ 0.2 | μ 0.3 | free after |
|---|---|---|---|---|
| B154 (cord r 1.5, k 2e7) | 0.50 mm / 0.000 | 0.37 / 0.001 | 0.47 / 0.002 | 0.64 ms, 4.8–4.9 mm, nut 31–32° |
| B250 | 0.21 / 0.000 | 0.15 / 0.001 | 0.15 / 0.002 | 0.74 ms, 4.3–4.4 mm |
| B400 | 0.04 / 0.000 | 0.02 / −0.001 | 0.03 / −0.002 | 0.88 ms, 4.1–4.3 mm |
| B154, served cord r 1.336 | 0.47 | 0.51 | 0.45 | 0.86–0.93 ms |
| B250, r 1.336 | 0.46 | 0.37 | 0.27 | |
| B400, r 1.336 | 0.41 | 0.34 | 0.27 | |
| B154, contact stiffness ×3 (6e7) | 0.57 | 0.41 | 0.51 | |

- **Worst drop: 0.57 mm. The vertical speed at release is 0 ± 0.002 m/s in every case**, so the cord carries no
  vertical momentum into the stroke.
- The smaller served cord starts 0.16 mm clear of the cup, and the heavier bolts then drop more. The drop is not
  monotonic in μ because the cup's own friction grows with μ too.

**Worst case at the end of the release (flat tab):** the cord centre is at 24.95 − 0.57 − 0.37 = 24.01. That is
**0.31 above the flat face's end (23.70) and 0.51 above the tab's bottom edge**. On the RSS stack, the same margins are
0.52 and 0.72.

## 3. The stroke: z-band and friction margin

`shot_dynamics` has **no vertical degree of freedom**: the nock z is held at 24.952. The hand bound below uses the
model's own geometry and tension. The plan geometry is the same for every bolt; Tp is the 250 gr timeline.

The string's vertical force on the tab is Fz = 2 Tp δ / L, with δ the cord's height from the cam line and L the plan
half length to the cam tangent. The normal force is N = 2 Tp ux. Friction holds any offset up to **δ_hold = μ ux L**,
which does not depend on Tp.

| t ms | nock x | Tp N | ux | L | N on tab | δ_hold μ 0.1 / 0.2 / 0.3 |
|---|---|---|---|---|---|---|
| 0.6 | −183.05 | 62 | 0.911 | 140.2 | 113 | 12.8 / 25.5 / 38.3 |
| 0.9 (N peak) | −182.44 | 82 | 0.909 | 140.3 | 149 | 12.8 / 25.5 / 38.3 |
| 2.4 | −173.35 | 60 | 0.884 | 139.2 | 107 | 12.3 / 24.6 / 36.9 |
| 4.2 | −151.65 | 55 | 0.795 | 137.3 | 87 | 10.9 / 21.8 / 32.8 |
| 6.0 | −116.23 | 104 | 0.568 | 135.8 | 118 | 7.7 / 15.4 / 23.2 |
| 7.2 | −80.79 | 252 | 0.287 | 136.5 | 145 | 3.9 / 7.8 / 11.8 |
| 7.8 | −58.55 | 344 | 0.114 | 137.6 | 79 | 1.57 / 3.15 / 4.72 |
| 8.1 | −46.68 | 392 | 0.028 | 136.8 | 22 | 0.39 / 0.77 / 1.16 |
| 8.2 (separation) | −42.71 | 414 | 0 | 136.7 | 0 | 0 |

The peak normal force on the tab is 152 N for 250 gr (simulated). Every number above is simulated, except that μ is
assumed.

**Z-band along the stroke (flat tab, worst case):**

| instant | cord centre z | flat face 23.70–27.30: margin below / above |
|---|---|---|
| latched (low / high estimate ± stack) | 24.58 – 25.84 | 0.88 / 1.46 |
| leaves the claws (worst drop 0.57) | ≥ 24.01 | **0.31** / – |
| mid-stroke to about 7.7 ms (friction holds: worst δ 1.80 = cam line 25.81 − 24.01, δ_hold > 1.8 until 7.7 ms at μ 0.1) | unchanged | 0.31 / – |
| last 0.5 ms before separation (δ_hold falls to 0) | slides toward the cam line 25.21–25.81 | ≥ 1.49 at the line |
| separation | between the release z and the cam line | ≥ 0.31 |

The only vertical force in the stroke pulls the cord toward the cam line, which lies at 25.21–25.81, 1.49 mm or more
inside both ends of the flat face. A cord below the line (every case after the release drop) is pulled up; a cord above
it (high latch estimate with a low cam line) comes down at most to the line. Neither gravity (string 0.01 N) nor any other part pushes the cord down after the
claws let go. **The stroke cannot cause a slip-under.** Over the top, the margin is ≥ 1.46 throughout.

**Vertical yank on the bolt (all options that hold the cord in z):** Fz ≤ 3.2 N at the nominal δ of 0.56 and
≤ 6.5 N at the worst δ of 1.13 after the release drop, both just before brace. It limits itself: the cord and tab rise
at most δ (0.56 / 1.13 mm) toward the cam line, and the force there is zero. The cause is the 0.43–0.56 mm gap between
the frozen nut's cup (25.08) and the cam track (25.51). It is not the nock (ideas).

## 4. The four options on our geometry

| | (a) flat (today) | (b) shallow groove R1.5 × 0.35 | (c) half-moon R1.5 × ~1.2 | (d) clip-on |
|---|---|---|---|---|
| capture against the release push | friction only: needs μ 0.22–0.33 with B154 and gets 0.1–0.3. Drop ≤ 0.57 | wall slope: the drop stops where tan(φ + ρ) = Fz/N. **≤ 0.18 mm** (B154 μ 0.1; 0.11 at μ 0.2, 0.04 at μ 0.3, 0.05 B250) | full cradle: ~0 | full wrap: 0 |
| worst-case cord centre vs the edge | 0.31 above the flat end (0.52 RSS) | in the groove: 0.65 from its axis against a half-width of 0.96. The flat below is as in (a): 0.70 above its end | — | — |
| fit with the frozen nut and claws | fits (today) | fits: the groove is at \|y\| ≤ 0.87 on the R1.25 round end, the tab envelope is unchanged | if centred on the cord (25.05), the lower horn is 0.1 thick (23.5–23.6). If centred on the tab, it misfits the latched cord by 0.45–0.55 and a 65 N yank on the tang at release (B154) | the lower jaw must pass under the cord inside the nut's 3.0 slot: room 0.30 at \|y\| 1.25, 0.98 at y 0, on the R1.5 slot floor. No elastic polymer jaw fits; a metal snap jaw needs 1.9 % strain |
| effect on the bolt | ≤ μN in z (friction) | same as (a) while the cord is in the groove. 0.15 N_t in z at the worst ±0.37 misfit, no more than (a)'s μN at μ ≥ 0.15 | as (b), or larger at a misfit | as (b), plus a pull-off jerk at separation; if the clip fails to open, the bolt stays on the string (a dry fire with the bolt) |
| serving wear | line contact on the R1.25 round end | cradled: smaller contact pressure | best cradle, but the horns are near-sharp | the clip lips rub the serving at every load |
| machining at home | today | one cut: a Ø3 end mill along y on the tang end (part on its side in the vise), or a Ø3 chainsaw file in a jig | the same cut 1.2 deep, plus fragile horns | a separate moulded or printed polymer part; not a home 7075/Ti/steel feature |
| mass | 0 | −0.002 g | −0.01 g | +0.1–0.3 g (assumed) |
| release force needed | – | – | – | the jaw holds z by shape, so the snap force only has to open at separation: 2–10 N (assumed); 10 N × 0.3 mm = 3 mJ, 0.03 % of 11.7 J |

## 5. Recommendation and bench check

**(b): a shallow cross groove in the tab's rear face.**

- Groove: R1.5 (Ø3 tool), axis along y, axis at **z 0.45 below the bolt axis** (B 25.05, where the cord sits in the
  cup) and 1.15 behind the tang's rear face, giving **0.35 deep**. Chord z 24.09–26.01. Both groove edges broken
  R0.2.
- It is a straight cut across the R1.25 round end, so it exists at |y| ≤ 0.87, which is where the string bears.
- The tab outline (2.5 × 4.0 × 18, R1.25 in plan) is unchanged, and so are the slot clearances (0.28 to the slot floor
  at |y| 1.25) and the BoltHold setting.
- If the cut is ever misplaced, the flat below still gives today's margin.

**Bench check** (the first shots):
1. Latched, with the bolt loaded, look from the side with a loupe. The served cord's centre should be at the groove
   (z ±0.4 of the groove axis). The cord centre is about 0.45 below the shaft axis.
2. Thin marker on the tab's rear face. Shoot in this order: 400 gr, then 250, then 154. After each shot, the wiped band
   should be centred on the groove, and its lower edge should not reach the flat below the groove.
3. Slow motion at 240 fps catches only a gross miss (the bolt left in place, a dry-fire sound). The release is
   0.6–1.2 ms, under a third of one frame.
4. If the band creeps down shot after shot, a light hold-down on the tang end is the next fix, not a nut change. The
   BoltHold foot is already 1 mm ahead of the tang step.

**Follow-up edit list (no edit made here):**
1. `px2_twin/sims/bolt/bolts_v1.json` `tang`: add `rear_groove: {r_mm 1.5, depth_mm 0.35, axis_below_bolt_axis_mm
   0.45, edge_break_mm 0.2}` with its source line (NOCK-CHK). The mass change of −0.002 g is below the rounding of
   the target lengths.
2. BOLT-VANES (queued) or the bolt drawing task: draw the groove on B154/B250/B400.
3. Twin bolt mesh: optional, display only.

## Decisions

- **Recommend (b) over keeping (a).**
  - The alternatives: (a) keep the flat, because the worst case still clears by 0.31 mm; (c) half-moon; (d) clip-on.
  - The spec says to keep (a) only if the worst case clears by a wide margin. 0.31 mm against a 0.37 mm worst-case
    stack and a 0.57 mm hand-model drop is not wide, and the miss mode is a dry fire, which yields the cam post root
    (DRY-PAST).
  - (b) adds safety margin for one cut on a part not yet made, and does not touch the frozen nut. Under section 0 that
    is a coordinator call.
  - (c) does not fit a 4 mm tab with the groove where the cord sits. A taller tab hits the slot floor: 0.11 mm at
    |y| 1.25 for a 5 mm tab.
  - (d) has no room under the cord in the frozen nut's slot.
- **Groove centred on the latched cord (25.05), not on the tab (25.50).**
  - At release the tab load is highest: 197–256 N. A cord sitting on a groove wall there would yank the tang down by
    about 0.32 N_t.
  - Late in the stroke the tab load is low and only ≤ 6.5 N goes into z, so the offset belongs there.
- **Release kick estimated with a purpose-built 2-DOF hand model, not added to the twin** (study only). The twin's
  latch_contact frames give the geometry; inertia and friction are added outside.
  - Its inputs are assumed: nut I, cord mass, contact stiffness, μ.
  - The sensitivity was run once per input: contact stiffness ×3 moves the drop +0.07; served cord r 1.336 moves it
    −0.03 for B154 and up to +0.37 for B400. The table quotes the worst of all variants.
- **Shot-model vertical DOF:** none in `shot_dynamics`. Bounded by hand (§3) rather than adding one.
