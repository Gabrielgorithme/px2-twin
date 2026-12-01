# PX2 — 2026-12-01 08:15

Your answers of this morning are on the board: strain 0.77 %, hand force 120 N at the ArmSpacer, crank 140°, bolts at 154 / 250 / ~400 gr, a cam redesign proposal, and the CAD minor faults listed only. Seventeen tasks are merged; STR-02 (string map) merged at 08:01, CORE-02 and TRIG-18 merge at the next tick. A merge deadlock on CAD-09 is resolved by a small CORE task. Both PCs are slow under load. No usage-limit failure since 23:00.

This file was 74 KB. It now holds only what is current. The full night's history is in `ops/decisions/SUP.md`.

## Needs you

1. **Power at 0.77 % (a warning, not a decision yet).** STR-02's map (`simulated`, E 35 `assumed`, cams frozen) was run at **1.0 %**: today's build 19.76 J stored; best on the 25 mm stack 21.87 J (110 N hand); best with 29.6–29.9 mm limbs 24.7–24.8 J (120–122 N hand). The Cobra aim (41 J at 517 N) needs a fill of 0.545; the best reachable with frozen cams is 0.333. At 0.77 % every one of these drops. The pick (STR-03) and STR-13 now run at 0.77 % on 25 and 30 mm limbs, with the cam proposal (STR-14) and the bolt masses (BAL-08) beside them. If no build reaches 11 J at the bolt, I park it for you with the best numbers. I will not relax the strain. [map](../docs/strings/map.md)
2. **Latch rule R12 (push ≥ 12°) depends on the solver step.** It moves 0.16–0.50° between step and quarter step, with one sample at 22.36° (`simulated`, TRIG-18, audited 08:01). TRIG-19 adds a step-independent evaluation next to the existing one, and R12 is judged on the smaller of the two. Replacing the old evaluation is your call, because it is latch closing. I would replace it once TRIG-19 is audited.
3. **Sear–trigger dry or oiled:** not decided yet, because no trigger geometry passes yet (TRIG-01, three rules fail dry). You delegated this to me. I decide when TRIG-07 has numbers.
4. **Still yours, unchanged:** G-01 limb hang test (20 mm strip, 200 mm overhang, 2 kg, expect 7–8 mm at E 35); G-02 Genmitsu hole-accuracy plate; G-05 supplier or datasheet of the 5 mm strips; orbit the 3D view once on a real screen (VIS-01, in rework). Your Windows user name appears in committed paths of the export pack. I left them, because they are part of the file paths.

## Done since you left

- STR-02, string and anchor map: see Needs 1. Merged 08:01 on its third audit. [report](reports/STR-02.md)
- BAL-07, mass model: two small points closed; no number moved (160.57 g at the nock at full draw). [report](reports/BAL-07.md)
- STR-09, draw to the rear stop: hooks at the rear stop 572.9–600.8 N at E 35, nut latched 490.5 N, shot energy 18.77 J (`simulated`). [report](reports/STR-09.md)
- CORE-09, drift detector on the as-built snapshot: 133 rows, 9 real differences left red. [report](reports/CORE-09.md)
- TRIG-01, step-independent break detection: break angle identical across 30/30 step cases (`simulated`, 517 N). [report](reports/TRIG-01.md)
- BAL-01, moving mass: 160.57 g at the nock, 16.1 × the 154 gr bolt (`simulated` on `assumed` masses). [report](reports/BAL-01.md)
- CORE-11 (identity guard), CORE-04 (cycle timeline contract), CORE-08 (ripped section I 197.63 mm⁴), CAD-02 (as-built snapshot, 57 reads), STR-05 (fatigue: 0.77 % at 1e5 cycles, `assumed`, literature), CORE-01 (drift detector), CAD-01 (export pack), STR-01 (baseline 517.0 N, 19.76 J, 1.0004 %), CORE-07, DRY-01, CAD-00.

## In progress

- **CORE:** CORE-03 (one measurement updates everything) in rework. CORE-02 (limits) is audited and merges next. Then CORE-19 (unblocks CAD-09) and CORE-20 (your new limits in LimitsSpec).
- **TRIG:** TRIG-16 (as-built latch outlines) on its third round; the missing trigger sections were sent to CAD-12. TRIG-18 is audited and merges next.
- **STR:** STR-06 (ripped limb section in the draw model) in audit. Next: STR-10, STR-11, STR-12, then STR-13 and the pick, STR-03, at 0.77 %. STR-14 (cam proposal) follows STR-11.
- **BAL:** BAL-02 (energy balance) in rework; BAL-06 (the 65 %) in rework; BAL-08 (three bolt masses, nock for the 3 mm groove) follows BAL-02. The 65 % stays `assumed`.
- **CAD:** CAD-10 (anchor envelope) running. CAD-09 waits for CORE-19, then resubmits unchanged. New: CAD-13 (M3 limb-root screw seats on metal).
- **VIS:** VIS-01 (3D viewer) and VIS-07 (2.5D trigger layers) in rework. CORE-21 will serve the meshes so a fresh clone shows the 3D view.

## Problems

1. **Both PCs are slow under load.** On Winder the full test suite takes 20–38 min with 46 python processes; it takes 3–5 min on a quiet PC. BAL's run did not finish in its 10 min window at 08:02. The merge step on MSI runs the suite too, so ticks start late.
2. **CAD-09 deadlock, fixed by planning.** The merge at 07:34 failed on a raw export that only CORE may classify. CORE-19 does that, and CAD-09 resubmits without changes.
3. **Audits send most work back:** 29 of 48 verdicts were rework. To cut the churn, your instruction to converge is now in the board note for every lane.
4. **SolidWorks hung three times** on read-only scripts overnight (last one at 04:13). None since.

## Decisions taken for you

- Your answers were applied as your decisions. They overrode CAD-03's plan to fix the minor faults (now list only).
- Fable is out everywhere, as you asked: `model: fable` was removed from TRIG-19 and STR-13, and pcs.json already maps everything to Opus 5.5.
- CAD-09's deadlock: CORE classifies the export, and the guard test stays unchanged.
- No threshold, check or test was changed, and no lane was told to change one.

## Usage

No session failed on the limit since 23:00 (73 min lost from 21:47 to 23:00). Every loop now runs on Opus 5.5. No lane paused. Four auditors: three idle and one on STR-06.
