# Spec for CAD-B: what Run 1's board said

Frozen copy made on 2026-12-02 from `ops/BOARD.json` (commit f3cedb7d), so that nobody has to open that 477 kB file.
These lines are background and constraints learned in Run 1. Your acceptance lines are the ones in your prompt; where the two differ, your prompt and `run2/DESIGN_LOCK.md` win.
Mentions of lanes, requests, the helper, `ops/reports/<ID>.md` as an output, or the supervisor describe Run 1's process: ignore the process, keep the engineering.

## Board task CAD-08: Limb holder edge from the clamp study (fix list #16)

Outputs named by the board: FrontLimbHolder (and the tip clamp if STR-08 asks) changed; CAD change log entry

- built from the CAD requirement of docs/strings/clamp_edge.md; every dimension it lists is in the CAD within the stated tolerance
- new backup zip before the first edit; CAD audit checklist passes; no rebuild error, no missing mate
- limb free length, limb angle and string anchor positions unchanged unless the requirement says otherwise; the drift detector is run afterwards and its output quoted
- part sanity (E) on every touched part; fix list #16 closed or what remains is stated
- SUP 2026-12-01 01:20 (request CAD-1796083096): the part changed is the one docs/strings/clamp_edge.md names; by STR-05's reading of the export that is the CylLimbRetainer flat on the limb's compression face rather than FrontLimbHolder. The cushion screw M3x6-2 cannot touch the limb (fix list #17 considered with it), and the squeeze of the limb between retainer and cushion is the value the requirement states, with the mate or dimension that sets it named in the change log
- SUP 2026-12-01 02:05 (audit STR-05.3): the CylLimbRetainer face is already a crown of about R 100 mm with R 1 end blends in the CAD (auditor's read of the export mesh; CAD-09 reads the dimension). The change log gives the crown radius, its length along the limb, the apex position and the blend radius before and after, each with its dimension name; squeeze before the change 0.85 mm (opening 4.15 for a 5.000 mm limb), screw M3x6 0.50 mm from the tension face. The '4.14 / 5.10 / 0.52' figures of the line above are superseded
- SUP 2026-12-01 06:55 (request SUP-1796101152; STR-08 line of 06:55): the limb tip clamp is in scope if STR-08 picks a change there (two sharp 6061 edges where the limb leaves LimbClamp, 5.0 slot with no clearance, 2.0 mm walls)
- Gabriel 2026-12-01 (ops/requests/done/gabriel-answers-2026-12-01.md): tip clamp: apply STR-08's fit clearance on the 5.0 mm slot and the radius on both exit edges; a 20 mm limb still needs the deeper LimbClampSpacer if a 20 mm width is kept
- SUP 2026-12-02 03:35 (request CAD-1796178218 from STR-08, not yet audited): the requirement STR-08 proposes is CylLimbRetainer crown R 100 -> R 40 (apex s 15.3429, lowered 0.08 for a polyimide tape so the 0.35 squeeze stays), end blends stay R 1.0; LimbClamp slot exit edges R 1.0 on both walls, slot = strip thickness + 2 x tape + 0.05..0.10 (5.21 +0.05/0 for a 5.00 strip). Reason (simulated): as drawn the limb bears on the retainer's R 1.0 front blend from about 110 mm of draw at 317-329 MPa; R 40 keeps it on the crown to the rear stop at 49 MPa. Build from `docs/handoffs/STR-08.md` as merged after STR-08's audit; if they differ from this line, the merged document wins.
