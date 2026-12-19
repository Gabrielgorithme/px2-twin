# SEAR-CAD release lock: judgement (Fable judge, 2026-12-18), re-judged in context

**This first part replaces the first verdict.** Gabriel's criteria, in his order: solve it in context, keep what is
already solved, and size the rigour to a hobby crossbow he builds, maintains and bench-tests himself. Picture:
`verdict_context.png`. The first judgement (kept below, its numbers still hold) ranked by margin alone and stacked
μ 0.60 on the worst of 300 builds; that was the wrong yardstick.

## Verdict in context

**Keep every part as drawn. Put lubricant on the nose dowel and the sear pivot, and check each build once on the
bench with a slow-release test. Keep the Ø3 roller sleeve as the prepared retrofit, not as work to do now.**

## What the whole mechanism does about a hang (question 1)

- **In a real shot the nut is never pushed slowly.** At the break the sear loses its support at once, whatever the
  finger speed. The nut pushes it with about 600 N at 45°, and it reaches the dip 12-16° later already moving. The
  lock zone is about 2° wide. Fable's dynamic model carries the worst build through up to μ ≈ 0.45 with a greased
  pivot (0.40 with a dry one). **Estimate**, ±0.1, not re-run by me.
- **So a static lock needs one of two things:** friction above about 0.45 (degreased or galled steel), or a slow
  nut. The slow nut exists in one normal use: **de-cocking**, when the string is eased forward on the cocking
  carriage with the trigger pulled. The lock does not depend on load, so that is where a build would show it.
- **Nothing existing can push the sear through.** After the break the sear drives the trigger (it pushes it to its
  19.5° full travel), not the reverse: pulling harder moves the trigger away from the tail bush. The sear spring and
  the trigger return both push the sear closed (1.3°, counted). The hook only catches the sear at the end of its
  swing. A positive trigger-to-sear kicker would be a new feature on both trigger halves, next to the pad Gabriel
  just approved. Not proposed.

## Is dry μ 0.45-0.60 realistic here (question 2)

- The contact is hardened D2 on a hardened dowel. As handled (oxide, skin oil, preservative): **0.15-0.35**.
  Greased or with a dry film (MoS2, PTFE): **0.08-0.15**. Only solvent-degreased or galled steel reaches 0.45-0.8.
  All handbook estimates. For a bow he greases himself, 0.60 is not a use case; it is a neglected or damaged part.
- **DESIGN_LOCK line 156 gives no reason.** It reads "Oil: allowed on the sear-trigger contact. Rejected on the
  nut-sear contact." It comes from Run 1 (TRIG-03, "Option (c) oil on nut-sear" rejected, 12-02), when the nut was
  7075 with a glued insert and oil was offered to make a rule pass. It names oil, not grease or dry film. Gabriel's
  later lines read the other way: "Bare 7075, greased where parts slide" and "The sear stays bare and greased"
  (12-18). I cannot settle his intent from the files. **He must say.**
- The latch rows already cover a slippery nose: the 300-draw batch passes at μ 0.05 (0 no-latch, creep ≤ 3.80°,
  floor ≥ 16.21 N). Lubricant there costs no solved row.

## Ranking: what is kept first, margin second

"Safe to μ" = highest friction at which the worst of 300 builds still releases when pushed slowly, pivot greased
(computed dips, hand lock line).

| # | Option | What it re-opens | Safe to μ | In a real shot |
|---|---|---|---|---|
| **1** | **As drawn + lubricant on the nose dowel and pivot + one bench check per build** | **Nothing. No CAD change** | **0.22** worst build (0.26 typical); greased margin 3.7° | fires to ≈ 0.45 (estimate) |
| 2 | Ø3 sleeve on a Ø1.5 pin, same centre | Nose holes, pin and hole strength, latch at μ 0. Latch batch, hook, stop, pad, frame stay | 0.47 | by geometry |
| 3 | Ø4 sleeve on a Ø1.5 pin (first verdict) | The above + the 300-draw latch batch | 0.78 | by geometry |
| 4 | Card's (c): dowel 0.35 mm to the edge | All of Part A | 0.27 | small gain |
| 5 | Sear pivot moved 3.2 mm (Carbon) | Frame holes, new Part A | 0.58 | large cost |
| — | Card's (b) axle 0.08 mm | chain re-run | 0.22 | zero gain, artefact |
| — | Positive trigger drive | Both trigger halves, pad, hook | — | not an existing feature |

## What option 1 does and does not give, said plainly

- **Normal use (lubricated, or simply handled): no hang.** Greased, every build releases even pushed slowly, with
  3.7° to spare on the worst. Dry as handled, a real shot still fires by momentum on every build.
- **It does not release by geometry.** With clean dry metal pushed slowly, every build can stop in the dip. That
  corner needs the lubricant gone *and* a slow nut (de-cocking) or badly galled parts. The bench check below shows
  it at assembly, and the de-cock habit covers it afterwards. This is the accepted corner; it is not hidden.
- **The bench check (10 minutes, per build, at assembly and after any strip-down):** string held on the cocking
  carriage, trigger pulled and held, ease the string forward slowly. The nut must push the sear through without
  stopping, 10 times. Once lubricated (must pass), once wiped dry as handled (tells him how much this build leans on
  the lubricant; a stop here is information, not a reject).
- **Habit:** re-lubricate the nose dowel at each session; de-cock only on the carriage, never by knocking. A bow
  that ever hangs after the trigger is pulled: downrange, take the string back on the carriage.
- **When to pull out the retrofit (option 2):** a stop in the lubricated bench check, any hang in use, or visible
  scoring on the dowel where the nut edge crosses it. It keeps the hole centre and the contact circle, so nothing
  else moves. Its open points stay as the first judgement lists them (Ø1.5 pin and hole strength unsolved; the
  hardened Ø3 × Ø1.5 sleeve not found in stock yet).

## Corrected statement of the failure rate for Gabriel

The card's "1 build in 150 hangs dry" came from a test that left out the sear's own pivot friction and stepped over
the tightest point. Corrected: pushed slowly with dry metal, any build can hang; pushed slowly and greased, none
does (worst build 3.7° clear, not 7.8°); in a real shot, dry or greased, all fire unless the steel is degreased or
galled. So the honest risk is not "an unlucky build", it is "a dry nose during de-cocking", and a bench check plus
grease covers it.

## Question for Gabriel

"Are you okay for allowing grease (or a dry MoS2 film) on the sear's nose dowel where the nut touches it, lifting the
'no oil on the nut-sear contact' line for that dowel, for the purpose of keeping every part exactly as drawn and
going on to Part B, with one slow-release bench check per build?" If no: option 2, the Ø3 roller sleeve.

---

# First judgement (margin-first; numbers valid, ranking superseded above)

Read: the card, both reviews and their pictures, Fable's scripts, the handoff on branch run2/SEAR-CAD, the spec with its
12-18 note, DESIGN_LOCK. Read-only on the repo, the run and SolidWorks. Everything here is in
`C:\PX2work\scratch\sear_lock_judge\`.

Labels: **computed** = exact kinematics (Fable's `fast.py`, re-run by me) on the task's own outlines and its 300 Wide
samples (seed 1214); **hand** = closed-form on computed geometry; **estimate** = judgement or handbook value;
**web** = a listing seen in a search today, nothing bought, price and stock not checked.

## First verdict (superseded)

1. **The card's "2 of 300 dry, fine when greased" is wrong in three ways, all against us.** The true count on the
   card's own test is 12 of 300. With the sear's pivot friction and springs counted, **every build is statically locked
   dry** (300 of 300 at μ 0.30 on the contact and 0.30 in the pivot). Greased, the worst build has 3.7° of margin, not 7.8°.
2. **Options (a), (b) and (c) as written are all rejected.** (b) changes nothing physical. (a) rests the safety on a
   film on a line contact and on momentum, and DESIGN_LOCK line 156 forbids lubricant on that contact. (c) as written
   (+3°) does not get out of the lock.
3. **Chosen fix: a roller nose.** Replace the pressed Ø3 nose dowel by a stock hardened drill bush Ø4 × Ø1.5 × 6
   (DIN 179 A) turning on a stock hardened Ø1.5 pin pressed in the two cheeks, placed so the latched contact point and
   direction are unchanged. The nut then rolls on the nose instead of sliding. Sear stays 7075, nut untouched, frame
   holes untouched. Worst-of-300 margin: **+4.7° / +2.1° / −0.2° dry at μ 0.30 / 0.45 / 0.60 with a dry pivot at 0.30;
   +7.1 / +4.5 / +2.2° with the pivot greased; +10.1° greased** (dips computed, lock lines hand).
4. **It is not proven until two strength checks are solved**: the Ø1.5 pin in bending and the cheek hole edge (F3).
   The reviewers disagree by a factor of four on the pin (0.9 vs 3.5 GPa); my estimate is 0.5-0.9 GPa. This is the
   go / no-go and it is step 1 of the addendum.
5. **DESIGN_LOCK's no-oil rule stays satisfied.** The nut-sear contact runs dry. Grease goes in the sleeve's journal
   and on the sear pivot, both closed joints; the pivot is already on the task's grease list. Grease is then a margin,
   not the thing that makes it fire.

## Settled facts

| # | Question | Result | Label |
|---|---|---|---|
| 1 | Does the exact model agree with the twin? | Draw 154: 16.71° exact vs 16.28° twin (sampled at the dip). Draw 0: 20.29° vs 20.93° (twin sampled 0.15° of sear angle off the dip). Fable's 300 dips reproduce to 0.000° on my re-run | computed |
| 2 | True dip distribution, 300 Wide builds | **16.06° to 20.49°, median 18.47°, nominal 18.40°**. The card's 16.3-20.9° are upper bounds (Carbon right in principle, Fable right in number) | computed |
| 3 | Lock count on the card's own test (contact only, μ 0.30) | **12 of 300**, not 2 | computed |
| 4 | Pivot-friction term | asin(1.5 · sin(atan μp) / R), R = 5.07 mm: **+1.7° at 0.10, +2.5° at 0.15, +4.9° at 0.30, +7.0° at 0.45**. Carbon's friction-circle form is the exact one; Fable's 0.295·μp is 0.2° high at 0.30. Springs add 1.3° (69 N·mm against 606 N) | hand |
| 5 | Lock count with pivot and springs | Table below. 0.30 / 0.30: **300 of 300**. 0.15 / 0.15: 0, worst margin **3.7°** | computed dips + hand |
| 6 | Largest contact μ with no static lock on any build | **0.22** with the pivot greased (0.15), **0.17** with the pivot dry (0.30) | computed + hand |
| 7 | Which contact | D2 nut edge on the hardened Ø3 nose dowel; the 7075 is clear. Both reviewers agree, the outline picture confirms it. The coordinator's "steel on 7075" applies to the sear pivot, not to this contact | computed |
| 8 | Option (b) | Same dip, 16.71°, at v −0.52 and v −0.60. The twin stepped over the dip. Zero gain | computed |
| 9 | Option (a) vs DESIGN_LOCK | Line 156: "Oil: allowed on the sear-trigger contact. Rejected on the nut-sear contact." The task's own grease list is pivot, boss faces and pad | read |
| 10 | Does the Ø3-on-Ø1.5 sleeve keep the contact circle? | Yes: same centre, same Ø3. Journal clearance of 0.05 mm moves the centre 0.025 mm and changes the dip by +0.3° (it helps). The latch batch stays valid except the low-friction bound (item 14) | computed |
| 11 | What the Ø3 sleeve buys | Friction at the contact becomes asin(0.5 · sin(atan μj)): 8.3° / 11.8° / 14.9° at journal μ 0.30 / 0.45 / 0.60. Worst margin **+1.6° / −1.9° (95 lock) / −5.0° (300 lock)** dry, +8.0° greased. Static-safe to journal μ **0.37** (pivot dry), **0.47** (pivot greased). Fable's "≈ 0.45" holds only with the pivot greased | computed + hand |
| 12 | Ø4 sleeve on the same pin, same latched contact | Dips **17.17° to 21.60°** (300 builds), latched push 43.8-47.6° (unchanged), overlap 1.41-1.67 mm (unchanged). Ratio 0.375: 6.2° / 8.9° / 11.1°. Static-safe to journal μ **0.59** (pivot dry), **0.78** (pivot greased) | computed + hand |
| 13 | Carbon's pivot move to B(−198.0, 11.5) | Worst dip **33.46°** (Carbon: 33.8°, confirmed), nominal 36.06°. But the contact still slides: **−3.0°, 168 of 300 lock at 0.60 / 0.30**. Latched push goes 45.7° → **74.9°**: the nose lever arm rises 3.63 → 5.59 mm (+54 %), so the trigger and tail loads, pull, floor and every stress row change. Frame holes move. Carbon's "low risk, 2-3 sessions" is not credible | computed |
| 14 | Carbon's Ø4 dowel 0.5 mm outboard | Worst dip **21.09°** (Carbon: 22.9°, overstated by 1.8°). Overlap falls to 0.91-1.17 mm. Still slides: locks 102 of 300 at 0.30 / 0.30 | computed |
| 15 | Fable's dynamic "fires by momentum up to μ ≈ 0.45" | Not re-run. A crude two-body model with guessed inertias. Treated as: a real bow probably fires dry today, and that is exactly why 20 dry bench shots do not test the lock | estimate |

### Builds of 300 statically locked, design as drawn (computed dips, hand lock line, springs included)

| contact μ \ pivot μ | 0 | 0.10 | 0.15 | 0.30 | 0.45 |
|---|---|---|---|---|---|
| 0.15 | 0 | 0 | 0 | 0 | 13 |
| 0.20 | 0 | 0 | 0 | 42 | 270 |
| 0.22 | 0 | 0 | 2 | 159 | 300 |
| 0.25 | 0 | 17 | 77 | 295 | 300 |
| 0.30 | 93 | 278 | 300 | 300 | 300 |
| 0.38 and above | 300 | 300 | 300 | 300 | 300 |

(The "0" pivot column still has the springs; the card's test had neither, which gives the 12.)

### Worst-of-300 release margin, degrees (dip − lock angle). Negative = hangs if pushed slowly

| Design | dry 0.30 / pivot 0.30 | dry 0.45 / 0.30 | dry 0.60 / 0.30 | greased 0.15 / 0.15 | Label |
|---|---|---|---|---|---|
| Today, fixed Ø3 dowel | −6.8 (300 lock) | −14.3 (300) | −21.1 (300) | +3.7 | computed |
| Ø3 sleeve on Ø1.5 pin (Fable) | +1.6 | −1.9 (95) | −5.0 (300) | +8.0 | computed dips, hand roller term |
| **Ø4 sleeve on Ø1.5 pin (chosen)** | **+4.7** | **+2.1** | **−0.2 (2)** | **+10.1** | same |
| Ø4 sleeve, pivot greased or PTFE-bushed (μ ≤ 0.15) | +7.1 | +4.5 | +2.2 | +10.1 | same |
| Ø4 sleeve + 0.3 mm toward the catch edge | +6.9 | +4.3 | +2.0 | +12.4 | same; overlap 1.11-1.37 mm |
| Carbon: pivot moved 3.2 mm, sliding | +11.3 | +3.8 | −3.0 (168) | +21.6 | computed |
| Carbon: Ø4 dowel +0.5, sliding | −2.2 (102) | −9.7 (300) | −16.4 (300) | +8.5 | computed |

For the roller the μ of each column is the journal's; the nut-sear contact can be anything (if it is slipperier than the
journal, it slides at that lower value, which is better). Not in the 300 builds: the nut's own tolerance, worth about
±0.9° (Fable, hand). In normal service (contact dry, journal and pivot greased) the chosen design has **+10.1°**.

## The two reviews

**Fable**: right on the dips, the count, option (b), the latching-dowel mechanics, the bench gate testing momentum, and
on the idea that matters: stop the sliding. Too optimistic on the Ø3 sleeve ("≈ 30° equivalent", "lock needs journal
μ > 0.45"): that holds only with a greased pivot, and it does not reach the 0.60 / 0.30 target. Its fallback, a
DLC-coated Ø3 pin, has no stock source I could find. Its Ø1.5 pin bending figure (0.9 GPa) is a hand number.

**Carbon**: right on the pivot term (exact form), on (b), on the dips being upper bounds, on the DESIGN_LOCK conflict,
and its pivot-move geometry is confirmed. Wrong ranking: it scored the sleeve at +1.9° because it took a Ø2.5 pin
(ratio 0.56) after computing 3.5 GPa on a Ø1.5 pin as a free beam, which ignores that the sleeve is 15 times stiffer
than the pin and carries the bending. Its two top ideas keep the sliding contact, so they still lock at μ 0.60. Its
"3×4.5×5 SF-1" bush is not a size I could find: SF-1 lists start at 3×5.

## First chosen plan (now option 3)

**Roller nose, Ø4.** Parts, all stock, no cutting of hardened parts:
- drill bush DIN 179 A 1.5 × 4 × 6, hardened HRC 62 ± 2 (carbonitrided): **web**, listed at a German industrial shop
  (eHorst, Ganter no. 1402372), 2 needed + spares. Not found on Amazon.fr or AliExpress in my searches.
- hardened dowel pin ISO 8734 / DIN 6325 Ø1.5 × 10: a standard size; **availability on Amazon.fr / AliExpress
  unverified**.
- optional: SF-1 PTFE-lined bushes 3 × 5 × 5 for the sear pivot (**web**: marketplace listings; 3 × 4.5 not found).

Machining change, sear only: the two cheek holes at the nose become Ø1.5 (pressed pin) at a centre 0.5 mm further from
the nut face along the latched contact normal; the nose between the cheeks is relieved so the Ø4 bush turns freely
(about 0.5 mm more than today behind the dowel, where the centre plate is about 2 mm thick: to check in CAD).
**No frame hole moves. Nut untouched.**

What it re-opens in SEAR-CAD:
- **New, first:** pin bending and shear; cheek hole edge (F3, today u 0.87 on Ø3; bearing pressure doubles to
  ≈ 200 MPa average on Ø1.5, with more wall around the hole); bush contact stress; nose relief vs the reset lobe.
- **Re-run:** the latch twin with a Ø4 circle at μ_ns 0, 0.05 and 0.30 (no-latch, creep, floor, R1, R3) on the 300
  draws; the release row with a 0.02° sear step and pivot friction in `free()`; pivot3d nose compliance; S9 upper
  cheek; the cocking sweep (A5) with the Ø4 nose; nut notch clearance over the whole release.
- **Stays valid:** hook and channel, stop, close-stop pad (Gabriel's 0.25 mm decision), axle position v −0.52, tail
  bush, S12 pivot (unless the PTFE bushes are added), the frame, the trigger halves.

Fallbacks, in order:
1. If the Ø1.5 pin or F3 fails: Ø4 × Ø2 hardened sleeve on a Ø2 pin (ratio 0.5) plus 0.3 mm toward the catch edge.
   Computed dips, hand lock line: +4.9 / +1.3 / −1.8° dry with a dry pivot, +0.7° at 0.60 with a greased pivot. Weaker, and
   the overlap falls to 1.11-1.37 mm.
2. If the nose cannot take a Ø4: Fable's Ø3 × Ø1.5 sleeve (cut from an ejector sleeve; **availability unverified**,
   MISUMI Europe lists hardened sleeves from bore 1.5) with the pivot greased: +4.0 / +0.4 / −2.7°, static-safe to journal
   μ 0.47. The latch batch stays.
3. If neither: Carbon's pivot move **with** a roller. A new Part A and moved frame holes; Gabriel decides.

## Corrected statement for Gabriel

As drawn, the sear does not get out of the nut's way by geometry. It gets out because parts are slippery or already
moving. Pushed slowly with dry metal, every one of the 300 simulated builds would hang (not 2). Greased, all fire,
with 3.7° to spare (not 7.8°). A real dry bow would most likely still fire, carried by its own momentum, which is
why bench shots cannot show the problem. The roller nose makes the worst build release by geometry with dry metal
up to friction 0.59 (0.78 with the sear pivot greased), with no lubricant on the nut.

## Files
- `JUDGEMENT.md` (this), `SEAR-CAD-addendum.md` (spec addendum draft), `verdict.png` (picture)
- `jcalc.py` → `v_*.json` (300 exact dips per variant), `judge.py` → `judge.json` (margins, lock table), `pic.py`
- `study_mc.json` (my re-run of Fable's 300 dips), copies of Fable's `fast.py`, `kin.py`, `study.py`, `geom.py`

Limits: rigid 2D contact of the nut outline on a circle; nut tolerances not sampled; friction values are handbook
ranges; the roller's lock line assumes the bush turns freely on the pin (no grit seizure, no side rub on the cheeks);
no strength solve was run; web searches found listings, not confirmed stock or delivery to France.
