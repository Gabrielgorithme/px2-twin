# Audit TRIG-HW #1 — PASS-WITH-NOTES
Run 2, 2026-12-03T23:03:52+01:00, branch `run2/TRIG-HW`.

I'm passing TRIG-HW with notes: nothing I checked gives a wrong part, a wrong number or an unsafe mechanism that would justify rework. The new hardware leaves the latch rows the same as the TRIG-NUT baseline. The branch adds files under `docs/` only: nothing under `run2/`, `ops/`, `tests/`, `CLAUDE.md` or `.gitattributes` changed.

**What I checked**
- **Twin rows:** the numbers in `hw_twin.json` match the handoff's §4.4 and §6 tables and the facts the builder wants recorded. Break is 2.80–3.38°, groove pull 15.58–29.03 N, R1 1.379, R3 0.879, R6 −4.50°.
- **Rest-stop sensitivity:** recomputed from the rest-offset rows, it matches the stated figures (+1.00° of break and 5.6–8.0 N of pull per degree). The pass window from −0.22° to +0.10° follows from it.
- **Break is measured from the rest pose.** This means Safe's 0.80° free travel stays below the 1.70° break even at +1.5° rest.
- **Preset:** `trigger_v3_candidate.json` holds 150 N·mm, so the "30 → 150 N·mm" superseded fact is true.
- **Hand calculations, all reproduced:**
  - Trigger spring: rate 3.04 N/mm, 20.8 N at rest, 150.3 N·mm, solid length 20.3, Wahl stress about 916 MPa.
  - Sear spring rate: 9.25 N·mm/deg.
  - Pins: sear pin 834 MPa and nut pin 610 MPa in bending at 600 N; plate bearing 109 MPa.
  - Eccentric bushes: they hold themselves (0.2 mm offset is under μ × r ≈ 0.49 mm).
  - Radial clearance on the slot and groove: about 0.1 mm at a ±90° bush turn.

**Notes, none blocking**
1. **Sear spring rate is about 12% high.** The torsion-spring rate leaves out the bending of the two legs (7 and 8.5 mm). Adding them gives about 8.2 instead of 9.25 N·mm/deg. The cocking balance then drops from 1.52 to about 1.34, under the builder's own 1.5 rule but still above 1. If it falls short, the bow fails to latch, which is not dangerous, and bench test 0 repeated with the spring in catches it. Fix: raise the preset angle or add a fourth coil.
2. **Rest settings beyond −1.2° lose the hold.** The bushes can turn to −1.585°, but past about −1.2° the twin finds no hold (break 0, pull 0). Only a line on the bench sheet stops this, and its "pull below 15 N → turn down 15°" loop could walk past the limit. A mechanical limit on the bush turn would be cheap.
3. **Stop-pin impact at release is still open.** The handoff's own estimate is about 4.2 GPa in the Ø2 stop pins at 600 N, which they would not survive. A dynamic model must size the stops before the first full-draw shot. The nut stop pin also has a 1.80 mm wall, under the 2.0 mm rule (flagged in the handoff).
4. **The detent groove is too narrow to machine.** At 0.6 mm wide it needs a cutter under the Ø1 strict minimum in the machining rule. Widen it to at least 1.0 mm in CAD-D4.
5. **The 15 N pull floor has little margin.** The margin is 0.58 N (3.9%), and the older statics models give 12.99–14.77 N, the same as the baseline. The rule was not changed or weakened. The bench sets the real rest from a measured pull of at least 15 N.
6. **Bench-sheet values are slightly off.** In test 7, 1.06° of Safe travel on a 32 mm arm is 0.59 mm, more than the "≤ 0.5 mm" pass line. In §3, "2.0 mm = 4°" only holds for about a 29 mm arm.
7. **The trigger spring is slender.** Free length is about 10 × its mean diameter, so it relies on the 3.9 mm channel to keep from buckling. Keep the channel width at 3.9 or more against the 3.80 spring OD and its tolerance.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Sear torsion spring rate (trig_hw.py torsion()) omits leg bending (legs 7 + 8.5 mm): n_e = 3 + 15.5/(3*pi*4.2) = 3.39, rate ~8.2 not 9.25 N*mm/deg; at the same free angle the cocking balance falls 1.52 -> ~1.34, under the builder's own 1.5 rule (still > 1; failure mode is no-latch, caught by bench test 0 with spring in). Increase preset angle or add a coil in CAD-D4/buy spec.",
    "Rest settings beyond about -1.2 deg (reachable: bushes give -1.585 deg) put the sear on another trigger surface with no hold in the twin (break 0, pull 0). Only a bench-sheet instruction prevents it, and the sheet's 'pull < 15 N -> turn down 15 deg' loop could walk past it. A mechanical bush-turn limit (stop notch) would be cheap insurance.",
    "Release impact on the Ø2 nut and sear stop pins is left open (own estimate ~1.6 kN / 4.2 GPa at 600 N, 'would not survive'); a dynamic sizing is needed before any full-draw shot. Nut stop wall 1.80 mm < 2.0 rule (flagged).",
    "Detent groove 0.6 mm wide in OutPlateV2 needs a cutter below the Ø1 strict minimum of the flat-machining rule; widen to >= 1.0 mm in CAD-D4.",
    "R8 floor margin is 0.58 N (3.9%); the legacy statics model gives 12.99-14.77 N and r38 pull 14.46 N, same convention as the baseline (rule not weakened). The bench sets the real rest from a measured pull of at least 15 N.",
    "Bench sheet: test 7 pass '<= 0.5 mm' is tighter than the design's 0.24-1.06 deg Safe travel on 26-32 mm arms (up to 0.59 mm); §3 '2.0 mm (4 deg)' only holds for a ~29 mm arm.",
    "Trigger spring free length / mean diameter is about 10, so it relies on the 3.9 mm channel to keep from buckling; keep channel width >= 3.9 against the 3.80 spring OD and its tolerance."
  ],
  "summary": "Verified hw_twin.json rows against the handoff tables and recorded facts, the 150 N*mm preset, the rest-sensitivity slopes, and hand checks of spring rates/stresses, pin bending (834/610 MPa), bearing, eccentric self-locking and slot clearances; no protected or test files touched. Numbers and labels hold; open items are the sear-spring leg correction, rest-adjust over-range and release impact, so PASS-WITH-NOTES."
}
```
