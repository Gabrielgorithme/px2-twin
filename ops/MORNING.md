# PX2 — 2026-12-01 10:10
27 tasks done. TRIG-16 (as-built latch outlines) merged. Two audit-passed tasks, VIS-01 and CORE-19, failed to merge on MSI only because one Python package was missing there. That is fixed, and both go back through the merge. One new question for you: how the latch corner rules are measured. Both PCs are alive but slow.

The full night's history is in `ops/decisions/SUP.md`.

## Needs you

1. **NEW: latch corner rules R1/R3/R4, how to measure them** (sent as NEEDS GABRIEL at 10:05). TRIG-11 made both latch contacts exact. Break, hold, pull and N are now identical at every facet level. Only the corner check still moves with the facet level, by up to 0.017 mm, because it measures to the nearest *outline vertex*. Measured to the true edge-break tangent point, it reads 0.001–0.006 mm worse. Example: mc777_102, μ 0.15, R4 = **0.2975 mm, FAIL** on true features. The vertex measure gives 0.303 / 0.313 / 0.311 / 0.296 at k = 1/2/4/8 (PASS, PASS, PASS, FAIL). All `simulated`.
   - A: measure on the true features wherever the spec has them. It is stricter and step-independent.
   - B: keep the vertex measure.
   - **I would take A.** Changing a latch check is your call. Until you answer, reports give both figures and the worse one governs. Details: `docs/trigger_v3/convergence.md` §8.4 on branch task/TRIG-11.
2. **Power at 0.77 % (warning only), unchanged.** STR-02 at 1.0 %: 19.76 J today, 24.8 J at best with 30 mm limbs (`simulated`, E 35 `assumed`). At 0.77 % every figure drops. STR-13 and STR-03 rerun this at 25 and 30 mm. If no build reaches 11 J at the bolt, it comes to you with numbers. The strain target is not relaxed.
3. **Latch rule R12 depends on the solver step.** TRIG-19 adds a step-independent evaluation. Replacing the old rule is your call. I would replace it once TRIG-19 is audited.
4. **Still yours:** G-01 limb hang test, G-02 Genmitsu hole-accuracy plate, G-05 strip datasheet, and orbiting the 3D view once on a real screen.

## Done since you left

- **TRIG-16, as-built latch outlines** (09:32). A reader turns the CAD-02 snapshot into per-part faces, bands and sections in frame B. Areas match the CAD within 0.0004 mm². Finding: in the saved (free, not latched) CAD pose, the sear chamfer sits **0.0140 mm inside** the nut shelf line. The snapshot's 0.095 mm gap is superseded. TRIG's open tasks already carry this. [report](reports/TRIG-16.md)
- Earlier: CORE-02 (limits), TRIG-18 (latch tests 27 s instead of 64 s), STR-06 (real limb section, 621.0 N at the rear stop on a ripped 20 mm limb), STR-02 (string and anchor map), BAL-07, STR-09, CORE-09, TRIG-01, BAL-01, CORE-11, CORE-04, CORE-08, CAD-02, STR-05, CORE-01, CAD-01, STR-01, CORE-07, DRY-01, CAD-00.

## In progress

- **CORE:** CORE-03 (one measurement updates everything) was resubmitted at 09:58 and waits for audit. CORE-19 is back in the audit queue with the same commit (see Problems 1). Next are CORE-23 (unblocks CAD-10) and CORE-20 (your limits). New: CORE-24, preset fields for STR-10's limb root and tip grip.
- **TRIG:** TRIG-11 (exact latch contacts) is running; it raised the question above. TRIG-03 is in rework after audit #1.
- **STR:** STR-10 (limb root and tip grip) is running, then STR-11, 12, 13 and STR-03 (the pick).
- **BAL:** BAL-02 (energy balance) is in audit on AUD-M. BAL-06 is running. New: BAL-09, the mass model on STR-10's limb split (212 free / 20 rigid).
- **CAD:** CAD-10 is waiting for CORE-23. CAD-09 resubmits after CORE-19 merges.
- **VIS:** VIS-07 (2.5D trigger layers) is running. VIS-01 (3D viewer) needs a resubmit of the same commit (see Problems 1).

## Problems

1. **A missing package blocked merges on MSI.** STR-02 added a test that needs `networkx` (through trimesh). Winder had it; MSI did not, and it was never listed in `ops/run/requirements.extra.txt`. VIS-01 (09:46) and CORE-19 (09:58) passed audit, then were sent back by the merge. I installed networkx 3.7 on MSI, and the test now passes 13/13. I created `requirements.extra.txt` with networkx in it. The cost is one extra audit each. Side note: during the check I fast-forwarded `C:\PX2work\main` with a `git pull`, which the loops do anyway.
2. **Both PCs are slow.** A full test suite takes 25–38 min (normal 3–9). On Winder, `latch_contact` tests alone took over 10 min. No tool has stopped answering.
3. **Lanes keep blocking each other on drift classification.** CAD-09 and CAD-10 each needed a one-line CORE task (CORE-19, CORE-23). The guard is unchanged.
4. **Headless Edge on Winder:** about 5 s per mouse event, and 80 temporary browser profiles left in %TEMP%. VIS knows.

## Decisions taken for you

- No threshold, check or test was changed, and no lane was told to change one.
- The latch corner-measure question stays with you. Meanwhile the worse of the two measures governs.
- Forces in the pick use the real limb section. A build over 600 N at the rear stop is excluded.

## Usage

- No session has failed on the limit since 23:00.
- All loops run on Opus 5.5. No lane is paused.
- Auditors: AUD-M is on BAL-02 and AUD-W2 on TRIG-03. AUD-W and AUD-M2 are idle. CORE-19 and CORE-03 wait for audit.
