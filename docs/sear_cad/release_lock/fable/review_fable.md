# SEAR-CAD release lock: independent review (Fable)

2026-12-18. Read-only on the repo and the run. Everything here was written under `docs/sear_cad/release_lock/fable/`.
Not read: the Carbon review (`../carbon/`).

Labels: **computed** = my own exact kinematics on the task's own outlines (the spec files of draws 0, 1, 12, 96, 154 in
`wt2\w3\audit_out\sear_cad\diag\spec\`, the frozen nut outline, the Wide samples of `chk1.sample`, seed 1214);
**hand** = closed-form on computed geometry; **estimate** = my judgement or a crude model; **handbook** = from memory
of standard tables, no source opened in this session.

## 0. Five things the card does not say

1. **The contact that locks is hardened steel on hardened steel, not steel on 7075.** At the dip the D2 nut's catch
   edge sits on the Ø3 nose cross dowel (ISO 8734, hardened; DESIGN_LOCK materials line). The nut never touches the
   7075 during release (computed: picture `geom_stuck154_zoom.png`). So the handbook steel-on-aluminium number is the
   wrong one for this contact. It is the right one for the **sear pivot** (Ø3 hardened pin in the reamed 7075 bore),
   which the lock test leaves out and which matters (point 3).
2. **Option (b) is a numerical artefact.** Moving the roller axle 0.08 mm does not move the nut, the sear pivot or the
   nose dowel. The exact dip of draw 154 is **16.71° at v −0.52 and 16.71° at v −0.60** (computed). The twin "fires" at
   v −0.60 because its nut step jumped over the dip: its trace goes from sear −12.17° (18.33°) straight to −16.56°
   (25.9°); the dip is at −13.55°. Same reason v −0.65 "locks again".
3. **The dip is under-sampled by the twin, so "2 of 300" is low.** Exact dips over the same 300 Wide builds
   (computed): **16.06° to 20.49°, median 18.47°; nominal build 18.40°** (draw 0, shown on the card as the typical
   build, is a good one: 20.29° exact, 20.93° sampled). **12 of 300 are below 16.70°** (4 %), not 2. The 8 lowest
   builds in my list (125, 98, 287, 33, 281, 111, 138, 121) are all in the handoff's 14 "R12_interf" draws, which the
   task filed as nut/slider noise: most likely the same event seen another way (correlation, not proven).
   My model agrees with the twin where they can be compared: draw 154 16.71° against the twin's 16.28-16.46°
   (the twin's polygon contact reads about 0.3° low), draw 0 20.29° against 20.93° (sampled above the true minimum).
4. **DESIGN_LOCK line 156 says "Oil: allowed on the sear-trigger contact. Rejected on the nut-sear contact."**
   Option (a) "always greased" is a rule on exactly that contact. Either that line is lifted by Gabriel or (a) is not
   available as written.
5. **With the sear's own pivot friction, every build is statically locked at 0.30 / 0.30** (section 1).

## 1. Is the lock criterion right?

The test "push angle φ ≤ atan(μ) → locked" is the correct Coulomb condition **for the nut-dowel contact alone**, with φ
measured at the contact point (normal arm 1.45-1.76 mm, friction arm 4.76-4.86 mm about the sear pivot; computed).
The task's hand check with the real slip direction confirms friction acts the bad way. What it leaves out:

**Sear pivot friction (adds to the lock).** The pivot pin carries the whole contact force, N·√(1+μ²). Its friction
torque is μp·rp·N·√(1+μ²), with rp = 1.5 mm (bore Ø3 H7) and the contact at R = 5.08 mm from the pivot. Opening needs

    sin(φ − atan μ) > μp · rp / R = 0.295 · μp        (hand, on computed geometry)

so the lock angle is **φ_lock = atan μ + asin(0.295 μp)**, plus about **1.2°** for the sear spring (36-45 N·mm) and
the trigger spring pushing back through the roller (≈ 24 N·mm), against N ≈ 606 N at the dip (hand: 517 N × 8.83 mm
string arm / 7.53 mm contact arm).

| nut contact μ | pivot μp | lock angle (with springs) | builds of 300 below it (computed dips) |
|---|---|---|---|
| 0.15 | none (the card's line) | 8.5° | 0 |
| 0.15 | 0.10-0.15 | 10.2-11.1° (11.4-12.3°) | 0; worst margin **3.8-5.9°**, not 7.8° |
| 0.30 | none (the card's line) | 16.7° | 12 |
| 0.30 | 0.10 (greased pivot) | 18.4° (19.6°) | 142 (273) |
| 0.30 | 0.30 (dry pivot) | 21.8° | **300** |
| 0.45 | 0.15 | 26.8° | 300 |
| 0.60 | 0.60 | 41.2° | 300 |

Read the other way: with a greased pivot the worst build stops being statically locked only when the nut contact is
below **μ ≈ 0.22** (hand). Grease gets there; "dry as handled" is marginal; degreased is not.

**The latching dowel.** It is the same Ø3 dowel. The geometry is simple (computed): while the dowel slides on the nut's
flat catch face the push angle falls steadily (45.7° latched, about 1.4° lost per degree of nut rotation); the minimum
is the instant the dowel centre is above the catch edge; then the dowel rounds the edge and the angle shoots up. So
the dip depends only on the two pivots, the edge and the nut angle at that instant. The shape of the sear nose changes
nothing except through that angle: "reshape the profile" and "less overlap" are the same lever.

**Rolling vs sliding.** The dowel is pressed in, so the contact slides (about 1.5 mm per shot under ≈ 600 N).
If the nose could turn, sliding would become rolling. This is the strongest lever (section 3).

**Dynamics (helps).** The twin is quasi-static. After the break the sear is accelerated for 12-16° before the dip and
the lock zone is narrow. Because the sear turns 5.2× faster than the nut at the dip, the nut cannot wedge it harder
than ≈ 600-700 N (hand). My crude two-body model (`dyn.py`, penalty contact, kinetic Coulomb friction, pivot friction,
sear spring, trigger inertia riding on the sear; **estimate**): build 154 fires at μ 0.15, 0.30, 0.40 and 0.45 with a
greased pivot, and **hangs at μ 0.45 with a dry pivot (0.30) and at μ ≥ 0.50**. So a real bow most likely fires dry at
μ 0.30 on every build, by momentum. Uncertainty of that threshold: at least ±0.1 in μ (inertias guessed, no finger, no
string model).

**Consequence for the bench gate.** Twenty dry shots test the momentum, not the lock. A build can pass them with no
static margin at all, and then hang on the day the edge has galled or the sear is slowed. The gate as written proves
less than it seems.

**Also not modelled:** nut tolerances are not in the 300 builds (frozen-nut rule). The nut face band ±0.08 mm is worth
about ±0.9° on the dip (hand). Contact pressure when the catch edge (break 0.05-0.20 mm) crosses the dowel: Hertz line
contact ≈ 4.5 GPa at a 0.19 mm break, more at 0.05 (hand, 606 N on 6.4 mm), above the task's own 3000 MPa allowable.
The edge will bed in; dry, that is where galling starts.

## 2. Realistic friction (handbook and judgement, no test data)

| Pair, state | μ | Rationale |
|---|---|---|
| D2 58-61 HRC on hardened dowel, **greased, boundary** | **0.08-0.15**, typ. 0.12 | Hard-on-hard steel lubricated: 0.03-0.12 sliding, 0.11-0.23 static in the standard tables. GPa line contact = pure boundary film. Grease is wiped off a line contact; without re-greasing expect drift to 0.15-0.25 |
| same, **dry "as handled"** (oxide, finger oil, preservative) | **0.15-0.35** | The twin's 0.30 is a middle value for this state, not an upper bound |
| same, **degreased dry** | **0.4-0.8** static, ≈ 0.4 kinetic | Hard steel on hard steel dry: 0.78 static / 0.42 sliding in the standard tables |
| same, **after wear or galling, dry** | **0.5-0.8+**, stick-slip | Adhesive wear at 3-5 GPa edge contact |
| Hardened pin in bare 7075 bore (sear pivot), greased | 0.10-0.20 | Conformal, keeps its grease |
| same, dry | 0.3-0.6 | Aluminium transfers onto steel; Al on steel dry ≈ 0.6 static / 0.47 sliding |
| DLC-coated pin on steel, dry | 0.1-0.2 | Typical for a-C:H in room air; humidity-dependent |

So the coordinator's worry is right in substance (dry can be well above 0.38) but for a different pair, and the pivot
adds 2-10° on top.

## 3. Ideas to make release robust even dry

Worst-build numbers = nominal result − 2.34° (worst of 300 minus nominal, computed for the drawn geometry and assumed
unchanged for the variants). Target for "does not lock even pushed slowly": 20.4° for μ 0.30, 27.9° for μ 0.45,
34.7° for μ 0.60 (greased pivot 0.15 and springs included).

| Idea | Worst-build dip | Gain | Re-opens | Risk / burden |
|---|---|---|---|---|
| As drawn | 16.1° computed | 0 | nothing | locks statically above μ ≈ 0.22 |
| (b) axle 0.08 mm | 16.1° computed | **0** | hook, stop, close-stop, S12, batch | pure cost |
| Tighter pivot-hole positions (half the bands) | ≈ 17.2° estimate | +1.1° | new Wide band | he has no metrology |
| Ø4 nose dowel, same latched contact | 17.2° computed | +1.1° | latch batch, nose hole stress | small gain |
| **(c) as proposed:** dowel 0.35 mm toward the catch edge | 19.1° computed | **+3.0°** (0.87° per 0.1 mm) | all of Part A (overlap 1.54 → 1.19 mm, latched push 45.7 → 42.9°) | still locked at μ 0.30 with pivot friction |
| Dowel 0.8 mm toward the edge | 23.0° computed | +7.0° | all of Part A | overlap 0.74 mm: not a safe latch |
| Sear pivot moved 0.7 mm (0.5, 0.5 away from the nut and up) | 20.6° computed | +4.6° | frame holes, every sear and trigger check (latched push 45.7 → 53.2°: more load on the trigger) | large |
| Sear pivot moved 1.4 mm | 25.0° computed | +9.0° | same, latched push 60.6° | very large; still short of μ 0.45 |
| Assist / over-centre spring | — | ≈ 1° per 53 N·mm (hand) | latch, pull | needs ≈ 0.5 N·m at μ 0.45; fights latching. No |
| Pressed-in hardened insert at the contact | — | 0 | — | the contact already is a hardened stock dowel |
| DLC-coated stock Ø3 pin as the nose dowel (drop-in) | 16.1° (dip unchanged) | dry μ 0.1-0.2 instead of 0.3-0.8 (estimate) | press fit only (g6 pin instead of m6) | coating life at the 4.5 GPa edge unknown; it is a bought coated part, not anodizing: Gabriel to say if that is inside his rule |
| **Roller sleeve: stock hardened sleeve Ø3 × Ø1.5 (ejector-sleeve type, cut to length) turning on a stock Ø1.5 hardened pin** | **≈ 30° equivalent, estimate** | friction at the nut contact halved and moved into a closed, greased journal: lock needs journal μ > ≈ 0.45 dry, instead of 0.22 | nose hole and hook stress (Ø1.5 holes, cheek bearing ≈ 115 MPa instead of 58), pin bending (≈ 0.9 GPa hand: needs a proper check), nose compliance in pivot3d, the pull-floor row at lower friction (floor is governed by the μ 0.05 case; the roller goes below it) | **the contact circle is unchanged, so the latch geometry and the 300-draw batch stay**; two Ø1.5 holes instead of two Ø3; sleeve cut ±0.1 in length is garage work |
| Roller sleeve Ø4 on a Ø1.5 pin (drill-bush type) | ≈ 39.5° equivalent, estimate | friction × 0.375 | as above + latch batch (new circle) | more margin, more rework |
| Needle-bearing nose roller (like the tail) | far past every band (estimate) | μ ≈ 0.005 | whole nose, nut notch clearance unknown | full redesign |

No small geometric move gets past μ 0.45, because the push angle is only 45.7° when latched and each degree of nut
rotation costs 1.4°. The way out is to take the sliding out of the contact, or to make the low friction not depend on
a film that wipes off.

Free and worth doing in every option: **keep the sear pivot greased** (worth 2.5-7.5° at μ 0.30-0.60 on the nut).

## 4. Verdict

- **(b): reject.** It changes nothing physical (computed). Its "fix" and its "0.13 mm locks again" are step-size luck.
- **(a) alone: not acceptable as written.** Its numbers are optimistic (12 of 300, not 2; greased margin 3.8-5.9°,
  not 7.8°; every build statically locked at 0.30 once the pivot is counted), it contradicts DESIGN_LOCK line 156
  unless Gabriel lifts that line, and its bench gate tests momentum rather than the lock. In practice a greased bow
  will fire, and a dry one most likely too (estimate: up to μ ≈ 0.45), so (a) is not reckless. It leaves the safety
  resting on grease and on momentum.
- **(c) as written (+3°): not worth Part A.** It moves the static limit from μ ≈ 0.22 to ≈ 0.27 (with pivot friction)
  and costs a fifth of the latch overlap.
- **Recommended: the Ø3-on-Ø1.5 roller sleeve, plus the grease rule on pivot and journal, plus two gates.**
  Gate 1, slow release at low load: the lock does not depend on load, so test it safely with the nut pulled by a cord
  at 20-50 N, parts degreased, and the sear let open slowly by hand. The nut must push through without stopping.
  Gate 2: the 20 dry + 20 greased shots.
  If the sleeve's pin and hole checks fail, fall back to (a) with the DLC pin and the same two gates.
- **A bow hanging cocked on friction** is the one state a latch must not have: no positive engagement, the full
  517 N string load, margin of a fraction of a degree of friction cone, trigger already pulled, safety not
  re-engageable. A knock, a temperature change or letting go of the trigger can fire it. It must be designed out or
  shown by a per-build test not to exist, not handled by a rule. If it ever happens: bolt pointed downrange, nothing in
  the string path, de-cock by taking the string load back on the cocking carriage.

## Files

- `docs/sear_cad/release_lock/fable/review_fable.md` (this)
- `docs/sear_cad/release_lock/fable/fable_ideas.png` (ideas vs lock bands)
- `docs/sear_cad/release_lock/fable/geom_stuck154.png`, `geom_stuck154_zoom.png` (the stuck pose: nut edge under the dowel)
- `docs/sear_cad/release_lock/fable/fast.py`, `study.py` → `study_mc.json` (300 exact dips), `ideas.py` → `ideas.log`, `ideas2.py` → `ideas2.log`, `ideas2.json`
- `docs/sear_cad/release_lock/fable/dyn.py` → `dyn.log`, `dyn.json` (dynamic estimate)

Limits of my model: nut outline against the dowel circle only (rigid, hard contact, the compliance offsets already in
the spec files); nut tolerances not sampled; variants computed on the nominal build and three draws (12, 96, 154);
friction values from memory of standard tables; the dynamic model is a rough estimate.
