# Carbon on the sear release lock: checked summary (2026-12-18)

Raw answer: `carbon_answer.md` (Gemini Carbon, agy, gemini-4-carbon-high, accept-edits, file tools only, 18 min, this
isolated packet). Picture: `carbon_ideas.png` (blue bars = Carbon's hand estimates, not simulated).

## What Carbon says
1. **The twin's lock model is too optimistic.** `free()` in sim.py checks only the contact cone. Friction in the sear's
   own Ø3 pivot adds asin(mu_p x 1.5 / 5.09): +2.0..2.5 deg greased, +4.9..7.0 deg dry. The sear spring adds about
   +0.75 deg (estimate). Momentum and kinetic friction help, but only while the parts keep moving. If they stop inside
   the cone, the bow hangs.
2. **Friction (estimates, handbook basis):** at the dip, the nut touches the **stock hardened Ø3 nose dowel**, not
   7075. Carbon is sure of this, and the twin code agrees. D2 on a hardened dowel, dry: 0.28-0.45 in the shop, 0.45-0.70
   clean, 0.55-0.85 worn. Greased: 0.08-0.14. Hardened dowel in a 7075 bore, dry: 0.38-0.58; galled: 0.7-1.1. So
   **mu 0.30 is not a dry upper bound.** With a clean, dry contact, all 300 builds sit inside the static lock and fire
   only on momentum.
3. **Ideas, ranked:**
   - (1) Move the sear pivot about 3.2 mm, to B(-198.00, 11.50), and press two stock 3x4.5x5 PTFE-lined (SF-1) bushes
     into the sear: +17.5 deg (worst build at 33.8 deg; dry contact friction up to 0.62 survives). This means a new
     Part A and moved frame holes.
   - (2) A stock Ø4 nose dowel 0.5 mm outboard plus the PTFE bushes: +6.5 deg (worst at 22.9 deg). Changes the sear
     only.
   - (3) A sleeve roller on a pin: +1.9 deg. Needle rollers do not fit.
   - (4) The Ø3 dowel 0.5 mm outboard: +3.3 deg.
   - (5) An assist spring: +1.7 deg per 100 N.mm. It breaks the latch.
   - (6) A pressed hardened insert: about 5 GPa on the nut's R0.125 corner, rejected.
   - (7) Reshaping the 7075 profile: rejected.
4. **Options:**
   - (a) breaks DESIGN_LOCK "Oil ... Rejected on the nut-sear contact". Grease also wipes off and holds grit.
   - (b) is a mirage: "v" moves only the tail roller axle. The pivots and the nut-dowel contact are the same at v -0.52,
     -0.60 and -0.65, so the curve is the same. The 18.3 deg at v -0.60 came from the twin stepping over the dip.
   - (c) is recommended.
   - A bow hung only by friction is a serious unintended-discharge risk. De-cock it by taking the string back with the
     cocking aid, aimed at a backstop.

## Checked against the files
- **Right:** the pivot-friction arithmetic (r_f = 1.5 x 0.15 / 1.011 = 0.223 mm, asin(0.223/5.085) = 2.51 deg). The
  "lever" check -0.0224 N.mm/N matches diag_jam.
- **Right:** the contact is on the nose dowel. sim.py `_resolve_ns_exact` says so, and the handoff (session 7, next
  steps) says "the nut presses on the sear's cross dowel". So the coordinator's framing "D2 nut on bare 7075" is wrong
  for the release contact: it is D2 on a hardened steel dowel.
- **Right, and it matters most:** option (b) is a stepping artefact. `pivots_sim` is identical in the v -0.52 and
  v -0.60 diag_jam files. The v -0.60 trace jumps from sear -12.17 deg (push 18.33) to -14.58 deg (20.92), right over
  the -13.5 deg trough. The same 2 deg jumps appear on the "firing" builds 0 (-12.00 to -13.86) and 12 (-10.71 to
  -12.96). So **the reported dips (16.3-20.9 deg) are upper bounds**, and the "2 of 300" count depends on step size. The
  true rate at mu 0.30 is probably higher. That is not computed; the twin would need a finer release step to show it.
- **Right:** option (a) conflicts with DESIGN_LOCK line "Oil: allowed on the sear-trigger contact. Rejected on the
  nut-sear contact". The card and the handoff's "greased" margin (mu 0.15 at the nut-sear contact) never mention this
  line. The handoff's own grease list is "pivot, boss faces and pad", not the nut-sear contact.
- **No misuse of the frozen nut or a steel sear.** The nut is untouched. Ideas 1-3 use stock parts in the 7075 sear.
  Idea 6 (a ground insert) Carbon itself calls a disguised steel sear.
- **Overstated:**
  - Idea 1's "+17.5 deg" and "low risk, 2-3 sessions" come from a single hand roll-over construction. Moving the pivot
    about 3.2 mm moves the whole latch: break, creep, floor, R1, R3, hook, stops and pad. Carbon's "creep <= 3.8,
    floor >= 16 N, R3 0.85-0.95" are guesses. Treat it as a new Part A, with risk at least medium.
  - The Ø4.5 bores for the PTFE bushes in the 7075 sear thin the pivot boss. S12 has room today (275 MPa vs 460 on the
    two-half sear), but it must be re-run.
  - Whether the frame or trigger plates may move holes is not settled in DESIGN_LOCK. Ask Gabriel.
  - "300/300 lock statically when clean-dry" holds only if the clean-dry values apply. In a real trigger, momentum
    carries the parts through, which is why real sears often work. It is a reason to bench test, not proof that the
    bow will hang.
- **Small points:** the friction ranges are plausible handbook values. The energy balance (531 vs 444 mJ) is rough,
  because string and limb inertia are not in the files.

## Bottom line (mine)
Carbon's strongest points are checked and hold:
- The dip curve does not depend on v, so option (b) is not a fix.
- The twin's dips are upper bounds.
- Pivot friction makes things worse by 2-7 deg.
- Option (a) needs Gabriel to lift his own "no lube on nut-sear" rule.

A robust dry release needs the dip pushed well above about 31 deg: atan(0.6) for the contact, plus the pivot term
unless PTFE bushes cut it. Only a geometry change of the kind in idea 1 or 2 does that. Before choosing:
1. Re-run the twin's release with a fine step, to get true dips and a true lock count.
2. Simulate idea 2 (sear-only) and idea 1 (pivot move).
