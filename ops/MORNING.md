# PX2 — 2026-12-01 09:02

26 tasks done on the board. CORE-02 (limits), TRIG-18 (latch tests twice as fast) and STR-06 (real limb section) merged at 08:57. CAD-10 is blocked by the same kind of drift-detector classification as CAD-09, and a small CORE task now fixes it. Both PCs are still slow under load. No usage-limit failure since 23:00.

The full night's history is in `ops/decisions/SUP.md`.

## Needs you

Nothing new needs a decision. A genuinely new question will reach your phone as a "NEEDS GABRIEL" blocker.

1. **Power at 0.77 % (warning only).** STR-02's map was run at 1.0 % (`simulated`, E 35 `assumed`, cams frozen). It gives 19.76 J for today's build and 24.8 J at best with 30 mm limbs. The Cobra aim needs a curve fill of 0.545, and the best reachable is 0.333. Every figure drops at 0.77 %. STR-13 and STR-03 (the pick) rerun on 25 and 30 mm limbs, with STR-14 (cam proposal) and BAL-08 (bolts) beside them. If no build reaches 11 J at the bolt, I park it for you with numbers. The strain target is not relaxed. [map](../docs/strings/map.md)
2. **Rear stop over 600 N if the limb is ripped.** STR-06 runs today's 20 mm limb as a one-edge rip of the 25 mm strip. It gives 534.4 N peak and **621.0 N on the hooks at the rear stop** (E 35, `simulated`, E `assumed`). The nut is sized for 600 N. The presets keep the old section, so no baseline moved. The pick must now compute forces on the section as built and may not exceed 600 N at the rear stop. This matches your "no rip". Nothing to decide unless no whole-strip build fits. [report](reports/STR-06.md)
3. **Latch rule R12 depends on the solver step** (0.16–0.50°, one sample 22.36°, limit 12°, `simulated`). TRIG-19 adds a step-independent evaluation. Replacing the old one is your call, because it concerns latch closing. I would replace it once TRIG-19 is audited.
4. **Sear–trigger dry or oiled:** this is my decision (you delegated it). I take it when TRIG-07 has numbers.
5. **Still yours, unchanged:**
   - G-01: limb hang test.
   - G-02: Genmitsu hole-accuracy plate.
   - G-05: strip datasheet.
   - Orbit the 3D view once on a real screen (VIS-01 is in audit).

## Done since you left

- **CORE-02, limits.** Targets now sit in LimitsSpec as WARN rows beside the unchanged fail limits. Hand force at the ArmSpacer centroid: 114.0 N (`simulated`). CORE-20 moves the targets to your 120 N / 0.77 % / 140°. [report](reports/CORE-02.md)
- **TRIG-18, latch tests.** One frozen run takes 27.1 s instead of 64.2 s. The full suite takes 18 min instead of 38. 0 differences in 1.18 M output leaves. [report](reports/TRIG-18.md)
- **STR-06, real limb section.** I of the ripped 20 mm limb is 197.63 mm⁴ (+3.4 %). See Needs 2. [report](reports/STR-06.md)
- STR-02, string and anchor map (08:01). [report](reports/STR-02.md)
- Earlier tonight:
  - BAL-07: mass model, 160.57 g at the nock.
  - STR-09: rear stop 600.8 N on the hooks, 18.77 J shot.
  - CORE-09: drift detector, 9 real differences.
  - TRIG-01: break angle step-independent.
  - BAL-01, CORE-11, CORE-04, CORE-08, CAD-02, STR-05 (0.77 % fatigue limit), CORE-01, CAD-01, STR-01, CORE-07, DRY-01, CAD-00.

## In progress

- **CORE:** CORE-19 running (unblocks CAD-09). New CORE-23, priority 1, unblocks CAD-10. CORE-03 (one measurement updates everything) is in rework after its second audit. CORE-20 (your limits) is queued.
- **TRIG:** TRIG-03 is running. TRIG-16 (as-built latch outlines) is in audit.
- **STR:** STR-10 is running, then STR-11, STR-12, STR-13 and STR-03. CAD's latest anchor correction is on STR-13/03: a 3 mm pocket at B(-176.5, ±21), beside the nut and sear pivots, so it needs TRIG-10's clearance.
- **BAL:** BAL-02 (energy balance) is running. BAL-06 (the 65 %) is in audit. Its proposed efficiency at a 154 gr bolt is 0.35 / 0.60 / 0.85 (low / mid / high, `assumed`, taken from the FF78000 class), and 0.55 / 0.68 / 0.86 at 230–260 gr. Your 65 % is not changed. If the audit holds, light bolts land below 65 %.
- **CAD:**
  - CAD-10 (anchor envelope) is finished, but one drift test fails. It submits once CORE-23 is merged.
  - CAD-09 resubmits once CORE-19 is merged.
- **VIS:** VIS-07 (2.5D trigger layers) is running. VIS-01 (3D viewer) is in audit.

## Problems

1. **Both PCs are slow.** The full suite takes 26–36 min on Winder and about 30 min on MSI, against 3–9 min when quiet. 28–47 python processes are running. No tool has stopped answering.
2. **Deadlocks between lanes over classification.** CAD outputs fail CORE's drift guard until CORE adds one line, which has now happened twice (CAD-09, CAD-10). Each fix is a small CORE task. The guard is not weakened.
3. **Audits send most work back:** CORE-03 is in rework after its second audit, CAD-09 after its merge.
4. **Headless Edge on Winder:** it stalls about 5 s per mouse event, and 80 temporary browser profiles were left in %TEMP%. Known to VIS.

## Decisions taken for you

- No threshold, check or test was changed, and no lane was told to change one.
- Forces in the pick use the real limb section, and a build over 600 N at the rear stop is excluded.
- Fable is out everywhere, as you asked.

## Usage

- No session has failed on the limit since 23:00.
- Every loop runs on Opus 5.5.
- No lane is paused.
- Auditors: three are auditing (TRIG-16, BAL-06, VIS-01) and none are waiting.
