# Play mode: open decisions after the merge (2026-12-15)

**NEEDS GABRIEL: none.** No decision below changes the locked look in a default-on way, changes a real part, costs
money or moves a limit. The coordinator decides them; the recommendations are below.

Three things for Gabriel to know (information, not questions):

1. **Letting the lever go at full draw is violent on the real bow.** Plan A's estimate: back at the catch in 25-31 ms,
   the grip at 20-25 m/s, 8.5-13.6 J in the lever, and nothing has been sized for it. It is an estimate (hand-summed
   inertias). TOY-LEVER-REF turns it into a real number. If that number says the stow stop or a part needs
   changing, that question comes to him then, in his template.
2. **The mode is called "Play".** One word in a link that is off by default. His to rename at any time.
3. **The twin's trigger rests at 0°; the bench set point TRIG-HOLD chose is −0.33°.** Play shows what the twin's
   build has. Bringing the twin build to −0.33° is a small separate task the coordinator can queue.

## Plan A's decisions

| | Decision | Recommendation | Settled by | Needs Gabriel |
|---|---|---|---|---|
| D1 | The browser computes in Play | Yes | Gabriel 12-14, DESIGN_LOCK §1 "Browser compute": allowed, each computed number tested against its Python source, smooth on a laptop and a mid-range phone | answered |
| D2 | Slow motion by itself: lever and trigger free flight at 1/20, the shot at 1/400 easing to 1/20 through the ring-down, hand-held motion at real time, the factor always shown and changeable | Yes as written | Honesty: a 30 ms snap-back or an 8 ms shot at real time is invisible, and the factor is always on screen. Look: Play is a new off-by-default mode; 1/400 is today's shot default | no |
| D3 | The optional study TOY-STOP (what the stow stop and cushions see when the lever whips back) | Hold. Decide when TOY-LEVER-REF has replaced the estimate with a model number. The study itself costs nothing and changes nothing; the coordinator may queue it then | DESIGN_LOCK §0: only a part change, money or a limit goes to him. A part change that the study might propose would | no (the study); yes later only if a real part would change |
| D4 | Which curve while cocking: hooks (380.6 N, 88.4 N hand) or the timeline's nut-seat curve (366.9 N, 85.4 N) | Play uses the hooks curve. The timeline is left as it is; the 3.7 % difference is an entry in TOY-ACC's exception table and in the accuracy card. Switching the timeline's draw phase to the hooks curve is a separate fix the coordinator can queue (numbers change, look does not). Done 2026-12-23 (TIMELINE-GAPS): the played timeline cocks on Play's hooks table | Honesty: the string is on the hooks while cocking, so that is the curve to show. Look lock: untouched either way | no |
| D5 | Firing with the carriage still back (the string would hit the hooks) | Play does not fire in that state; a marker says no model exists. With the merge, a bolt cannot even be loaded there (the timeline's own clearance rule), so this now concerns the dry fire only | "No invented motion; unmodelled cases shown as such" | no |
| D6 | Queueing, given DESIGN_LOCK §7 "Not in this run: the 3D showcase" | Queue the 17 tasks. Order in `TASKS.json`. Nothing touches a file the cutting path needs; TOY-LOADS and TOY-FE wait for TWIN-REVIEW-FIX and TWIN-FE-TIME by dependency | Gabriel asked for Play himself on 12-14 and the lock was amended for it that day. The coordinator owns the queue and may put the toy tasks behind the cutting path if workers are short | no |
| D7 | The optional TOY-FE-ARM (unit-load FE solves so the lever-chain stress is right at every lever angle) | Hold. Until then PlateArm, PlateMidarmV2, PlateSliderV3 and ArmSpacer carry the quiet ≈ marker in Play. Queue it when Winder is free; it costs compute only | DESIGN_LOCK §2 (12-08): animated FE first, accuracy later, warnings quiet | no |
| D8 | The name "Play" | Keep | An off-by-default label; see note 2 above | no |
| D9 | Bolt weights: every 10 gr from 100 to 600 plus the three reference bolts and the dry fire baked ahead (about 5 minutes of one core per build, about 1.5 MB); others on first use; nothing interpolated | Yes as written. TOY-SHOT-JS (the shot integrated in the browser so any weight is instant) stays optional and held | Honesty: each weight shown is its own run of the audited sim. Memory: one background process, under 1 GB | no |
| D10 | Which of the latch sim's four pull models Play shows (they differ by up to 0.6 N and 0.06° at the break) | One model for the line and the break (the one rule R6's hold decision uses), the spread of the four as a thin band explained on click | Honesty (one source per number, the spread stated) and "caveats behind a click" | no |

## Plan B's decisions

| | Decision | Recommendation | Settled by | Needs Gabriel |
|---|---|---|---|---|
| B1 | Default shot slow motion at the break | 1/400, easing to 1/20 through the ring-down. Same as D2; both plans agree | as D2 | no |
| B2 | Default trigger rest in Play: −0.33° (TRIG-HOLD) or 0° | Neither as a toy setting: Play takes the trigger from the build. Today that is 0° on p2_sized. No toy-only preset and no rest toggle | Honesty: one source for every number; a toy-only trigger would not be the twin's trigger. See note 3 above | no |
| B3 | Merge the static parts' outlines (changes the default view's draw path, not its picture) | Yes, as TOY-OUTLINE, first wave. Condition written in the spec before any measurement: at 6 views at most 0.05 % of pixels differ by more than 3/255. If not met, the merged path ships as an off-by-default option and only Play turns it on. `perf_baseline.json`'s limits are not edited by the task; it proposes lower ceilings for the coordinator | Look lock: the page looks as at the tag, or the change is an off-by-default option. PERF-5 had already said "worth queueing: yes" | no. One follow-up is his by the test-edit rule: lowering the draw-call ceilings in `perf_baseline.json` afterwards is a threshold edit, to be asked once the new counts are known |

## Decisions the merge added

| | Decision | Recommendation | Settled by | Needs Gabriel |
|---|---|---|---|---|
| M1 | Which integration step ships: Plan A's first-order step or the half-step variant from Plan B | Decided by measurement inside TOY-LEVER-REF and TOY-TRIG-REF: the variant only if it passes every stability test and is more accurate; else the baseline. Step sizes stay 50 µs and 10 µs | Honesty: T-step is a tested bound either way | no |
| M2 | The optional TOY-SAFE (Safe / Fire switch) | Hold until TOY-TRIG is in and SAFE-GLUE has settled the safety's geometry, then queue. It adds one switch inside Play's strip, nothing in the default view | Look lock (inside an off-by-default mode); honesty (a stop angle from geometry, the bolt's motion marked as not modelled) | no |
| M3 | Haptic tick on phones | An option, off by default (`?haptic=1`), in TOY-POLISH | Off-by-default option rule | no |
| M4 | A µ selector (0.05 / 0.15 / 0.30) for the trigger, from Plan B | Not built now. The band over µ is in the pack and on click. Note the selector in `run2_state/GABRIEL_BACKLOG.md` if the coordinator wants it kept | Scope: beyond the brief | no |
