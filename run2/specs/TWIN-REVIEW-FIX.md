# TWIN-REVIEW-FIX: fix what the fresh-eyes twin review found wrong or stale

Source: the Fable review Gabriel asked for (12-13, "spawn a fable 5.2 agent to take a look and tell us its thought on
the twin"), report `C:/Users/gabri/OneDrive/PX2/TWIN_REVIEW_2026-12-13.md` (read it first; section letters below are
its own). This task does only the corrections: things the twin shows wrong, stale or inconsistently, which the look lock
allows (DESIGN_LOCK twin look: "corrections where the twin shows something wrong"). The review's feature ideas are for
Gabriel to pick; don't build them.

His own two rules come first: scientifically honest, looks like he wants it to. Caveats are small markers explained on
click (DESIGN_LOCK, 12-13), never text across the interface.

Check every finding yourself before fixing it; the review never opened the page (memory was short), so some interface
remarks come from the source only. If a finding is wrong, say so in the handoff and leave it.

## 1. The cam shows two answers, and the FE answer is for the old cam
- The twin's cam FE field (556.9 MPa, margin 0.90 at 154 gr) is the 12-12 cam before Gabriel's 14-step edit. His
  LeftCam was edited 12-13 17:02 (trial 13: converged worst 352.9 MPa, margin 1.43; FE-1212 handoff). The edit's step
  for edge 211 (trial 18, margin 1.44) is NOT applied yet.
- After CAD-TOUCH re-reads the CAD, the twin's meshes carry his edited LeftCam. Make sure the cam FE field in the twin
  is solved on that geometry (FE-AUTOREF's adaptive solve on Winder, two densities), and that it says plainly which cam
  it is. If the twin still shows the pre-edit cam's field, that's a stale field: replace it.
- Bring the Effort colour's cam row in line with the FE field (0.296 vs 0.397 MPa/N; one source of truth), so Effort and
  FE stress don't disagree.

## 2. Bolt speed: the most optimistic number, with no marker
- The headline speed implies 79 / 88 / 94 % efficiency at 154 / 250 / 400 gr. The 12-10 efficiency study puts 154 gr
  near 72 % (band 55-80 %).
- Add the twin's small "≈" marker to bolt speed and energy, with the efficiency band and its source on click. Don't
  change the number's model unless it is wrong.
- Two energy-floor checks disagree (9.79 J WARN and 12.03 J PASS). Make it one check, with the honest basis, and state
  which inputs differ. Don't change the floor.

## 3. The cocking peak is missing from the curves
From 140.8 mm of draw to the rear stop, the timeline has no draw force, hand force or limb strain, so the 0.777 % the
check warns about is never drawn. Draw that stretch from the data that already exists (TWIN-GAB5's over-travel points).

## 4. Stale warnings and clean-up leftovers
- Remove the warnings about the bolt spring and guide walls that BOLT-G replaced (12-06), and the note saying the
  handles clash (fixed by CAD-GAB3, 12-11). Check each against the CAD first.
- "Preset" in More (9 old presets) is the old build picker under another name: Gabriel asked for the picker to go
  (TWIN-CLEAN-UI). Remove it from the interface, but keep the presets reachable by link and through the API for tests.
- The colour switch sits in two places (More and Inspect): keep one.
- Don't remove the Modes links; the handoff lists them so Gabriel can say which he uses.

## 5. Two checks to look at, not to loosen
- `latch_convergence` FAILs on "3.551 deg not in (3.489, 3.551]". Find out whether this is a rounding artefact (the
  value equals the bound at the printed precision) or a real difference. If the check compares unrounded values and the
  value truly sits outside, it stays FAIL. If the comparison itself is wrong (rounded before comparing, or the wrong end
  of the interval), fix the comparison. Never widen the interval. Explain it with the unrounded numbers.
- The trigger pull is 12.3 N in the twin, judged against the 45 N cap only, while TRIG-HW established 15.6-29.0 N with
  a 15 N lower bound. Find out why the twin's run differs (springs missing from that run? a different string force?).
  Make the check judge both bounds if the 15 N bound is an established requirement (TRIG-HW, DESIGN_LOCK). If the twin's
  value is then out of range, it shows as a WARN or FAIL honestly: don't tune it in.

## Rules
- Any limit or interval change, or accepting a failed check, is Gabriel's: card it.
- Test changes only where the tests check things that were wrong or removed; list each one with the reason.
- Prove each fix with numbers (API answers, values read from the page), not screenshots.
- Speed: a new bolt mass takes 8.6 s uncached. Improve it only if it's easy and safe; otherwise note it.

Hand in `docs/handoffs/TWIN-REVIEW-FIX.md`: a plain summary first, then `## Decisions`.

## Coordinator 12-16: remove TWIN-MESH's temporary cam exemptions (Gabriel: "it must be fixed eventually")
TWIN-MESH merged the 12-14 mesh with Gabriel's temporary approvals (12-16). This task must undo every cam one, after
swapping in FE-1212's stress solved on the edited cam:
1. LeftCam / MirrorLeftCam out of KNOWN_GEOMETRY_DIFF (test_view_mesh p50 line back to all parts).
2. The 'approximate' tags on FE-CAM latched_E35_p2_sized and shot_154gr_E35_p2_sized removed, and their caveat marker.
3. The one line in tools/fe/test_fe.py (~205) that reads the 'approximate' mark on mirrored copies removed.
All three checks must then pass unchanged (minimum 20 matching nodes, p50 0.01 mm). Old vs new in the handoff. The limb
exemption is LIMB-TWIN's to remove (coordinator 12-17; LIMB-PATH replaced LIMB-RESHAPE-CHK 12-16).
