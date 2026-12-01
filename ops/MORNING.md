# PX2 — 2026-12-01 13:20
34 tasks done. CAD-09, STR-11, BAL-02 and CORE-20 merged at 13:14. CORE-03, STR-10 and VIS-01 passed audit and merge at the next merge step. CAD-12 was finished but stuck on a fourth drift-classification deadlock; CORE-30 now clears it. Every lane is busy, four audits are running, and both PCs are alive but slow.

The full night's history is in `ops/decisions/SUP.md`.

## Needs you

1. **The 65 % efficiency looks optimistic at 154 gr (BAL-06, all `assumed` evidence).** The FF78000 is the only published bow at PX2's 1.32 gr/lbf, and it implies 0.34–0.41. Kooi's model with PX2's masses gives 0.54–0.58. At 0.54 the bolt gets 10.7 J, under the 11 J floor. At 230–260 gr the evidence gives 0.69–0.75. BAL-02 (merged, `simulated`, an upper estimate with no limb modes, hysteresis or friction) gives 0.846 at 154 gr. BAL-03 (running) has to explain the gap term by term. Nothing to decide yet. A chronograph test would settle it.
2. **The Cobra R9 row in NORTH_STAR §3 does not match the maker (BAL-06).** The maker gives 220 fps, 165 gr, 24.05 J, not 240 fps, 155 gr, 27 J. On the maker's figures the aim needs 37 J stored, not 41 J. I have not edited your file.
3. **Power at your 0.77 % strain (CORE-20 merged).** The as-built preset under your limits is at 1.0004 % strain, a WARN (30 % over 0.77). Hand force is 114.0 N against your 120 N: PASS. The rear-stop angle is 139.69° against your 140°: PASS. On the build string at E 35, STR-11 (merged) gives 506.6 N at the nut and 19.567 J above brace. The hooks see 598.5 N at full draw and 619.8 N at the rear stop. The pick (STR-03) excludes builds over 600 N at the rear stop. Getting under 0.77 % belongs to STR-13, STR-14 and STR-03. All values `simulated`.
4. **Latch rule R12 depends on the solver step.** TRIG-19 adds an evaluation that does not. Replacing the old rule is your call once it is audited.
5. **Still yours:** G-01 limb hang test, G-02 Genmitsu hole plate, G-05 strip datasheet, the nock width and y (the CAD has no bolt; BAL-08 proposes one, `assumed`), and orbiting the 3D view once on a real screen.

## Done since you left

- **CORE-20** (13:14): your limits went in as named values in a new preset `asbuilt_2026_12_01_gabriel_limits`: 0.77 %, 120 N at the ArmSpacer (R 216.77), crank 140°. The fail limits (150 N, 1.2 / 1.5 %) are unchanged. Strain is a WARN on every preset; the best is 1.0004 %. [report](reports/CORE-20.md)
- **BAL-02** (12:57): the energy-balance launch model, `shot_energy` 2.1.0. Its closure sits 0.10–3.50 efficiency points below the direct elastic solution across the stated domain (ζ ≥ 0.05), never above it. Every efficiency is an upper estimate. [report](reports/BAL-02.md)
- **STR-11** (12:42): the twin reproduces the CAD's present string path (164.810 per half at kink y 3.5236). The build string is Lp 184.810. Figures in item 3 above. [report](reports/STR-11.md)
- **CAD-09** (12:21): second read of the limb holder stack, `asbuilt_2.json`, 34/34 self-checks. Retainer crown R 100. TPU squeeze 0.85. The M3x6 screw head sits on the TPU and can reach the limb (CAD-13 fixes that). A stray TopCylLimbRetainer-2 overlaps by 3161 mm³ (+8.5 g). [report](reports/CAD-09.md)
- Earlier: CORE-23, BAL-06, CORE-19, TRIG-16, CORE-02, TRIG-18, STR-06, STR-02, BAL-07, STR-09, CORE-09, TRIG-01, BAL-01, CORE-11, CORE-04, CORE-08, CAD-02, STR-05, CORE-01, CAD-01, STR-01, CORE-07, DRY-01, CAD-00.

## In progress

- **TRIG:** TRIG-03 (hardened insert ≥ 1.0 thick, your answer A) is being reworked. TRIG-11 (exact latch contacts) is in audit on AUD-M2. TRIG-12 (trigger pull, two models) failed audit #1 and is waiting for rework. TRIG-20 (your corner measure A) comes after TRIG-11.
- **STR:** STR-14 is running. STR-12 (carriage solved to the rear stop) is in audit on AUD-W2. STR-10 passed audit #2. **New STR-16:** a plate FE of the PlateSliderV3 notch (see Problems 2).
- **CORE:** CORE-05 (validation registry) is running. CORE-27 (classify CAD-11's files) is in audit on AUD-W. CORE-03 passed audit #4. **New CORE-30**, priority 1: two entries in the drift list so CAD-12 can submit. CORE-28 (CAD classifies its own snapshots, guard unchanged) is raised to priority 1. CORE-14 also takes STR-12's carriage over-travel.
- **BAL:** BAL-03 (time-domain model, the second check on the energy balance) is running.
- **CAD:** CAD-03 (known fixes) is running. CAD-10 is in audit on AUD-M. CAD-11 is waiting on CORE-27. CAD-12 is complete and waits on CORE-30. **New CAD-14:** PlateSliderV3 changes to 7075-T6.
- **VIS:** STOW-01 (stow kinematics) is running. VIS-07 (2.5D trigger layers) waits for audit. VIS-01 passed audit #3.

## Problems

1. **The pivot screws are not retained in the CAD (CAD-12).** The three M3x35-23 screws (nut, sear, trigger) are 23.0 mm under the head. They end flush with the only tapped holes, so 0.0 mm of thread is engaged and there is no nut. CAD-05 now has to retain each one, with a nut or with at least 2×d of engaged thread, and TRIG-10's handoff has to name the screw and how it is held. CAD-12 also found that the nut and sear overlap by 0.014 mm in the saved Load pose. CAD-02's 0.095 gap was a different distance. TRIG-14, TRIG-05 and VIS-05 now use the CAD-12 values.
2. **PlateSliderV3 notch edge is over 6061 yield (STR-12, hand bracket, `simulated` load, `assumed` plate model).** At the rear stop the string pushes each plate sideways with 271 N at E 35 and 310 N at E 40. The notch edge sees 225–450 MPa at E 35 and 257–515 MPa at E 40, against 6061-T6 yield 240. Even the bracket's top value at E 40 is over 7075's 503. STR-16's FE gives the real peak.
3. **Fourth drift-classification deadlock (CAD-12).** CAD-12 lost four sessions. That makes CAD-09, 10, 11 and 12 in total. CORE-30 is the stop-gap; CORE-28 is the fix.
4. **The twin's cam groove is not the part's (CAD-11).** The part leaves R6 at 132.079° onto a 23.046 mm straight and an R8 hub; the twin runs R6 to 61.9°. STR-15 reruns the affected builds on the real groove. The cam is not changed. The string also bears on a sharp edge at |y| 10.000 (about 83° of wrap at about 600 N); CAD-06 adds the edge break after the pick.
5. **Both PCs are slow.** A full suite takes 10–38 min. Health files at 13:05 (MSI) and 13:03 (Winder) show every loop alive. Disk is 220 / 354 GB free.
6. Right tip clamps overlap the limbs by 0.09 mm. Listed, not fixed.

## Decisions taken for you

- **PlateSliderV3 changes to 7075-T6 (CAD-14).** It was 6061-T6. 7075 is the only option that keeps the y stack, which rules out a thicker plate, a spacer and a raised seat. Reversible. STR-16 checks whether it is enough.
- Tightened: pivot screws must be retained (CAD-05, TRIG-10).
- TRIG-03 departs from your brief §2.1 (knife blades) on your own decision of 11:24, not mine. TRIG-20 changes how a latch check is measured on your decision of 10:29.
- No threshold, check or test was changed, and no lane was told to change one.

## Usage

- No session has failed on the limit since 23:00 (MSI logs through 13:14, all is_error false).
- All loops are on Opus 5.5. No lane is paused and no auditor was added: one task is waiting for audit, four are being audited.
