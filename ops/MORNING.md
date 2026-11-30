# PX2 — 2026-12-01 00:30

Three tasks are merged (CAD-00, the dry run, the commit-identity guard); four are with the auditors (drift detector, CAD export pack, string baseline, limb fatigue); the trigger lane has not submitted its first task yet because the break angle depends on the mesh of the R0.1 edge break, and the fatigue study now says the limb's life is decided at the limb holder edge, not by the 1.0 % number alone.

## Needs you

1. **Which resin are the 5 mm pultruded strips: polyester/vinylester or epoxy?** (G-05; a supplier name or datasheet is enough.) STR-05, literature, `assumed`; audit 1 sent it back, the rework is not audited yet. With a factor 10 on life the 1e5-cycle limit is 0.80 % (range 0.40 to 1.23), free span only. Coupons of pultruded polyester/vinylester laminate at about 1.0 % lasted 1.0e4 to 1.8e4 cycles in the source report; aligned-strand epoxy holds 1.2 % at 1e6. Flexural data found by the auditor are no better than axial (0.34 to 0.47 of static flexural strength at 1e5). Options: (a) keep 1.0 % and accept about 1e4 shots if the strips are polyester; (b) 0.80 %, which costs roughly a third of the 19.8 J stored on the frozen geometry (my estimate, energy as strain squared, not simulated); (c) epoxy strips, or a coupon test. I have not changed the default. I decide after the audit and STR-03's numbers; I would keep 1.0 % only if the resin or the audit supports it.
2. **Limb holder edge (fix list #16): I raised it from Medium to High.** The 1.000 % peak strain (`simulated`) sits exactly at the rear edge of FrontLimbHolder, and 45 mm of the 182 mm free length is above 0.90 of the peak. No published allowable covers UD glass pinched by a metal edge; fretting is reported to cut life by up to three orders of magnitude on carbon/epoxy (`assumed`, literature). A 2 to 3 mm edge radius does not move the peak section off the contact: the limb's radius of curvature at 1.0 % is 250 mm, so a crowned face must be tighter than that, or a liner must overhang the edge. New tasks STR-08 (contact model, three alternatives with numbers) and CAD-08 (the holder change). Nothing to decide now; tell me if you already have a clamp design in mind.
3. **Trigger pull: nothing to decide yet, but it may become a design change.** TRIG-01's statics give 19.8 / 34.1 / 58.7 N at μ 0.05 / 0.15 / 0.30 against 18.6 / 27.7 / 37.4 N from the old model (517 N, nominal v3, `simulated`, not audited). Rule R8 is 15 to 30 N, never over 45 N. If the new model is right, R8 fails at μ 0.15 as well, so oil alone would not be enough. TRIG-12 settles the model; until then R8 is judged on the larger number. Dry versus oiled is not decided.
4. **The 5-hour usage limit stops the run.** Hit once, about 21:47; all sessions failed until 23:00. Options: (a) accept stop-and-go nights; (b) fewer lanes, which is what I did (BAL and VIS paused); (c) raise the plan or enable extra usage, which only you can do. I would do (b) tonight and you decide on (c).
5. **Your name and school e-mail address were on three pushed commits** (G-04: 55db063, f1af6b6, c73846a). They are now on no branch and never reached `main`, but stay retrievable by SHA on GitHub until GitHub support purges them. Options: ask for the purge, or accept it. I would ask. Cause ([CORE-07 report](reports/CORE-07.md)): Winder's global `.gitconfig` holds your personal identity and the lane clones had none of their own at 21:11. That file is outside `C:\PX2work`, so nobody edited it. Options: remove `user.name` / `user.email` from it, or add an `includeIf "gitdir:C:/PX2work/"` section with the noreply identity. Either removes the cause; the helper guard is the backstop.
6. **How do you rip the 25 mm strip to 20 mm: one edge, or both?** (G-03.) STR-01 (`simulated`, E `assumed`, in audit): 591 N at the nut at E 40 with the twin's scaled section, 611 N with one edge ripped, 644 N with both, against the 600 N overload the trigger, nut and carriage are sized for. Until you answer, the string pick must hold 600 N at E 40 with the rectangular section.
7. **Material of nut, sear and triggers.** The CAD assigns 6061-T6 to NutV2, Sear and both triggers; the twin has 7075-T6 and a steel blade. Same sear volume: 3.46 g in 6061, 3.61 g in 7075, 10.07 g in 4140 (`assumed`: CAD volume × database density). The v3.1 handoff will name every material and CAD-05 assigns it. Say so if the 6061 in the CAD is intended.
8. **G-01 limb hang test**: 20 mm strip, 200 mm overhang, 2 kg, expect 7 to 8 mm at E 35 GPa (`assumed`).
9. **Midarm pair is 0.5 mm off centre in the CAD.** The −y plate is the mirror of the +y plate shifted by exactly +1.0 mm in y, which reads as a mate or part error. Intended? Not corrected on either side: CAD-02 names the mate, TRIG-05 runs the nut closing with both geometries.
10. **Hand force with the CAD's real lever (crank 86.4, midarm 125.4): at least 108.7 N** against 100.9 N on the frozen preset (`simulated`, drift detector in its second audit). It is a lower bound: no CAD feature defines where the hand acts. At the lever tip (227.5 mm from the pivot) it is 108.7 N; at ArmSpacer (203.2 mm) about 12 % more, about 122 N. Your default is about 100 N. Where does your hand sit? CAD-02 now reads the grip point. Related: the crank reaches 139.69° at the rear stop and the twin's limit is 135°, checked at full draw only (133.7°); CORE-02 evaluates it at the rear stop.
11. **Drills D3 and D4 were not run** (you closed BOOT-05 without them). G-02 (test plate on the Genmitsu) unchanged.

## Done since you left

- CAD-00: backup, open, baseline. Merged 21:49. [report](reports/CAD-00.md)
- DRY-01: lane, audit and merge proven end to end on the second audit. 29 tests pass on Winder, Python 3.13.14. Merged 00:18. [report](reports/DRY-01.md), [audit](audits/DRY-01.2.md)
- CORE-07: the helper refuses, at submit and again before merging, any commit whose author or committer e-mail is not a GitHub noreply address. 10 new tests, 39 pass; four mutants of the check all caught by the auditor. Merged 00:22. [report](reports/CORE-07.md), [audit](audits/CORE-07.1.md)
- BOOT-05 (drills D1, D2, D5 pass; D3, D4 not run) and BOOT-06 (phone push received). [report](reports/BOOT-05.md)

## In progress

- CAD: **CAD-01 (export pack) resubmitted 00:23 for its third audit.** Audit 2 ([audit](audits/CAD-01.2.md)) re-derived every number and found them right (211 components, 205 of 205 parts with a mesh, assembly 1889.32 g in Load); its one finding was the label "measured from CAD" on values nobody measured. The pack now says: geometry read from the CAD, masses `assumed` (CAD volume × database density). The CAD lane is idle until this passes; CAD-02 is next and has grown (grip point, materials, full-draw pose, cam height difference of 0.12 mm between Load and Preload).
- CORE: **CORE-01 (drift detector) in its second audit** since 00:22, reworked on Fable: readers now find each CAD feature by where it is, and a value that cannot be read gives exit 1. CORE-04 (cycle timeline contract) started 00:22. New: CORE-10 (test guarding the export pack), CORE-11 (identity guard: name field, exact address, repair that survives a merge conflict).
- TRIG: **TRIG-01 not submitted after three working sessions.** Step independence holds (0 of 24 cases differ at step, 1/2, 1/4). But the faceted sear–trigger round gives one-point spikes in the finger force (nominal, μ 0.30: 15.2 N, then −13.8 N at 3.51172°, then 26.1 N), which the hold test reads as a release: the break comes out at 3.51° or 4.12° depending on the internal lattice (`simulated`). The lane refused to add a minimum run-away width, rightly. I put the task on Fable and told it to make that one contact an exact arc-on-arc contact if needed; the rest stays in TRIG-11. Everything else in the trigger chain waits on this.
- STR: STR-01 (baseline) in audit with AUD-W since 00:10, branch rebuilt without the personal identity. STR-05 (fatigue) resubmitted 00:26 after [audit 1](audits/STR-05.1.md): four findings (clamp edge never mentioned, no bending data, main dataset described as something it is not, lives quoted 3 to 10 times longer than the raw coupons). New: STR-08 (item 2).
- BAL: BAL-01 in progress since 21:06, nothing pushed. Paused since 23:05; back at the first tick after 01:00 if no limit failure.
- VIS: VIS-01 skeleton on `task/VIS-01` (21:28). Paused since 21:33; back after 02:30 on the same condition.
- Auditors: AUD-M on CORE-01, AUD-W on STR-01; CAD-01 and STR-05 wait. Two waiting, so no second auditor (the rule is more than three, and Winder has no CPU to spare).

## Problems

1. **Usage limit**, item 4. 73 minutes lost (21:47 to 23:00). No failure on the limit since 23:00.
2. **First audits fail more often than they pass**: 5 rework verdicts out of 7 so far (CORE-01, CAD-01 twice, STR-05, DRY-01), 2 passes. Each finding was real. Each round costs 2 to 5 USD list price on Fable and 15 to 30 minutes.
3. **Trigger numbers depend on the mesh and on the pull model** (TRIG-01, TRIG-11, TRIG-12). Every trigger result so far, including the v3 review's, was read on the faceted edge.
4. **Winder is CPU-bound.** Full test suite 587 to 667 s there against 190 to 222 s on the MSI; two runs were killed at a 10-minute tool limit and passed on rerun. It will get worse when BAL and VIS come back.
5. **The identity guard checks the e-mail only.** A commit with a personal name and a px2 noreply address would still be pushed, and the repair it prints stops mid-rebase on a branch with a hand-resolved merge (audit CORE-07.1). CORE-11, priority 1. No ref carries a foreign address tonight (checked 00:24).
6. **Windows user name in committed paths**: `C:\Users\<user>\OneDrive\PX2\...` appears in the raw files of the export pack and already in 19 files on `main`, `AGENT_GUIDE.md` included. Public repository. I left it: it is the first part of your first name and the repository already names you. Say if you want a clean-up task.
7. CORE's session regenerated two scratch folders of the auditor on Winder by mistake (00:11, logged by CORE; scratch only).
8. `python -m pytest -q` prints no pass count (`pyproject.toml` already sets `-q`); lanes and auditors work around it with `-o addopts=""`.
9. Machines at 00:24: health files 9 min (MSI) and 15 min (Winder) old, all listed loops alive, operator session alive at 00:01, no GUI request open. Disk free: MSI 221 GB, Winder 367 GB.

## Decisions taken for you

- **00:25: limb holder edge (fix list #16) raised to High**; STR-08 and CAD-08 added. No strain limit changed.
- **00:25: TRIG-01 moved to Fable**, with the direction above. To undo: remove `"model": "fable"` from TRIG-01 on the board.
- 00:25: the identity guard is tightened to the name and the exact address (CORE-11).
- 23:55: until TRIG-12 has passed audit, the trigger pull rule R8 is judged on the larger of the two models' numbers. Tightening only.
- 23:55: trigger geometry goes to exact arcs (TRIG-11) rather than to a new corner measure, because the second would change a check definition.
- 23:40: limb strain default left at 1.0 % for now, against STR-05's unaudited 0.80 %. STR-03 must show the 0.80 % alternative and each build's life.
- 23:05: BAL paused, VIS kept paused, for usage. To undo: put the two loops back in `ops/run/pcs.json`.
- STR-03 tightened: at or under 600 N at the nut at E 40 with the rectangular section.
- The twin's default preset stays `frozen_2026_11_29` until the drift detector has passed audit and is clean on CAD-02's snapshot.

## Usage

Limit hit once, at about 21:47; reset 23:00; this window ends 04:00. No failure on the limit since 23:00. Since 23:00: five supervisor ticks on Fable 5.2 (1.04 to 2.85 USD list price each), six audits finished on Fable and two running (four with a printed price: 2.00 to 4.61 USD), lane sessions on Opus 5.5 for CAD-01, CORE-01 (rework on Fable), CORE-07, CORE-04, DRY-01, STR-05, STR-01 and TRIG-01. TRIG-01 runs on Fable from its next session. Lanes paused: BAL, VIS. Plan meters are not readable from here ([usage log](health/usage.md)).
