# Audit CAD-10 #3 — REWORK
Branch `task/CAD-10`, commit 4820796 (base 82b25c2), 2026-12-01, AUD-M on MSI. SolidWorks not opened (pack, CAD-02 snapshot and the builder's chain were enough); the lock was not taken.

Both findings of audit #2 are fixed, and I reproduced each fix with my own code. The CORE-23 merge changed nothing outside CAD-10's files. The chain reruns byte-identical, and pytest is green (365 passed).

The rework is for one defect, and its effects reach what STR-03 is told. The post band starts at z 18.01, 0.01 mm above the **Tensioner ear top face (z 18.000)**. As a result the envelope never sees the ears, at any z.
- The point that revision 3 suggests to STR in place of B(−165, −15), **B(−176.5, ±21.0)**, has its flange 0.53 mm over the forward corner of the Tensioner ear. The two are coplanar at z 18.00, and the ear fills z 12.9–18.0 under 1.5 mm of the flange.
- The doc's rule for that pocket, "the post has to be held from z 9 upward", cannot be met there.
- About 600 mm² per side of the "body plates, new bracket" region lies over the ears, 156 / 164 mm² of it with the post centre on the ear itself.

The suggested point has already gone to STR in request STR-1796109602.

I missed this in audits #1 and #2: both checked the band step, never the band start against the ear. It is reported now in full.

Scripts are in `C:\PX2work\run\AUD-M.scratch\cad10\`. New this round: `r3_band.py`, `r3_posts.py`, `r3_static.py`, `r3_ear_overlap2.py`, `r3_ear_overlap3.py`, `r3_builder_pkl.py`; the chain rerun is in `rerun3\`. Below, `PY` is `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`, `S` is the scratch folder, `TOOLS` is `data/cad_exports/tools/cad10` in the clone, and `SNAP` is `data/cad_snapshots/2026-12-01_anchor_envelope.json`.

## What it has to do (A.1, my words)
Unchanged from audits #1 and #2. Say, from the CAD and without touching it:
- where a cable post can stand: air at post height through the whole motion, and something to hold it;
- between which heights the cable can run;
- whether STR-02's three anchors and their straight cables are clear, and the nearest clear point if not;
- what a 30 mm limb needs.

STR-03 picks from this file, so a wrong "feasible" becomes a design. The flange of today's knob occupies z 18.00–22.00, so a post's band begins **at** 18.00. Whatever has a face at 18.00 under the flange is either the post's carrier, if it is meant to be, or an obstacle with zero clearance.

This round also has to confirm that the merge of origin/main (CORE-23) changed nothing in the task's content. The supervisor's line in the task asks for that.

## Assumptions: mine vs the builder's
The tables of audits #1 and #2 stand. New or changed rows:

| Item | Mine | Builder | Verdict |
|---|---|---|---|
| Rear stop | rear pin −183.5197, front −163.5197, Δx −2.7253; own closure gives crank 139.70° (lengths 86.40 / 125.40 = CAD-02 linkage) | same, 139.7° | agree |
| Post band | z 18.00–22.00 (flange), up to 23.0 (plate top) | z 18.01–23.0; z 18.0 is sectioned and then discarded (`Z_BAND_LO = 18.005`) | **differs: finding 1** |
| What has a face at z 18.00 in the zone | Tensioner-1 only: ear top flat. At x > −186 it spans z 12.90–18.00 out to x −180.70, y ≈ ±23.75–±24.6 | not an obstacle anywhere outside the ear carrier | **finding 1** |
| Below the pocket points | rear-pin dowel z 3–9 **and the Tensioner ear z 12.9–18.0** | rear-pin dowel only ("nothing may hang below z 9") | **finding 1** |
| Ear-region area drop 27.7 → 18.1 mm² | real: the ear-root blend reaches y 18.2–18.5 at z 18.0–18.25 and is gone by 18.25–18.5 (`PY S\r3_band.py`) | "missed what is wider between 18.0 and 18.25" | agree |

## Findings
| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| 1 | **The post band skips the Tensioner ear top face (z 18.000), so the ears are not obstacles for any carrier.** In revision 3 the band moved from z 18.25 to z 18.01, "the flange bottom". The flange bottom is 18.00, though, and so is the ear top. The ear is sectioned at z 18.0 in `static_slices.pkl` and then dropped by `STAT_BAND = … z >= Z_LO − 0.005`. Below z 18 the ear is never looked at. The fault is the same family as finding 4 of audit #1 and finding 2 of audit #2: a band end that misses the face it names. Standards B and E (contact on a corner, zero clearance). Consequences: **(a)** The suggested point **B(−176.5, ±21.0)**, which the report, doc §1 and request STR-1796109602 hand to STR-03, has its flange over the forward corner of the ear on both sides. The flange is coplanar with the ear top, and the ear fills z 12.9–18.0 under it. "The pocket is 3 mm long, closed rearward by the nut-pivot screw head" is wrong. At the 0.5 mm rule, the ear closes the pocket rearward first, at about x −175.4, so x −174.5 … −175.4 is about 0.9 mm long, and at its front end the moving dowel leaves 0.90 mm. The "Alternatives considered" table, which picks −176.5 over −174.5, is built on the wrong rearward limit. **(b)** "Nothing may hang below z 9 there. The post has to be held from z 9 upward" (doc §1, report, STR-1796109602) cannot be done inside the flange footprint at −175.5 … −177.5. The ear is there from z 12.9 to 18.0. At −174.5 the gap to the ear below the flange is 0.28 mm. **(c)** The "Body plates ±Y (new bracket on the OutPlateV2 outer face)" regions include post centres over the ears. In 156 / 164 mm² the centre is on the ear itself, so the "bracket" post would stand on today's Tensioner, which doc §3 says is a new-Tensioner case. Only the ear rows of §3 treat the ear as what it is. | Flange R 7.5 gap to Tensioner-1, +Y / −Y. At the ear top z 18.00: B(−174.5) 1.27 / 1.31; B(−175.5) **0.36 / 0.40**; B(−176.5) **−0.53 / −0.49**; B(−177.5) −1.40 / −1.34. In the builder's band (z ≥ 18.01): 11.1–13.4 everywhere. Ear below the flange, z 12.9–17.5: B(−174.5) 0.28 / 0.32; B(−176.5) −1.53 / −1.48. Body-plate post-centre regions (json `carriers.*.post_centre_region`): flange over the ear top 585.6 mm² (+Y), 607.9 (−Y); within 0.5 mm of it 620.6 / 643.2; centre on the ear 156.2 / 164.3; worst centres B(−196.75, 27.0) and B(−188.5, −24.5). Only Tensioner-1 has a face at 17.9–18.01 in the zone. | Builder's own sections: `cd S\rerun3 && set PYTHONPATH=TOOLS && PY ..\r3_builder_pkl.py`. Independent of the builder's tools: `cd S && PY r3_static.py` (ear at z 18.000 and below) and `PY r3_posts.py` (last column; mechanism columns as in the doc). Regions: `cd S && PY r3_ear_overlap3.py SNAP`. Which parts have a face near 18.0: `cd S && PY r3_band.py` |

What I would change, for the lane. No SolidWorks is needed; about one chain run.
- Make the Tensioner ear an obstacle at z 18.00 for every carrier except the ear itself (for example section static parts at 18.00 − ε, or 17.99, and exclude Tensioner-1 only where the region is "on the ear"). Rerun.
- Redo the pocket for B(−165, −15): its true rearward limit, the point to hand to STR, and the gap table in doc §1 and §2b.
- Restate what the post there can be held by, given the ear at z 12.9–18.0 under the rear of the flange as well as the rear-pin dowel at z 3–9.
- Cut the ear area out of the body-plate regions, or label it.
- File a third correction to STR for STR-1796109602.
- The B(−115, 45), B(−102.5, 60.2) and B(−100.5, 75.4) answers are far from the ears (> 60 mm) and should not move. Say so after the rerun.

## Checked and fine
- **Audit #2, finding 1 (keep-out to the rear stop): fixed.** My own placement (CAD-02 transforms plus the −2.7253 mm translation, `lib.py` only) reproduces the builder's mechanism gaps at every pocket point to 0.02 mm. Examples: B(−174.5, −21.0) at the rear stop is 0.91 (front-pin dowel; builder 0.90); B(−176.5, −21.0) is 2.86 (2.86); the z 6.4–22 column at B(−176.5, −21.0) is −5.08 / −2.96 (−5.08 / −2.94). Today's hardware is 1.40 / 4.06 / 4.27 / 7.18, as in audit #2. B(−171.5, ±21.0) is withdrawn everywhere, and the request correction STR-1796109602 exists on main. The lever closure is independently 139.70°. `cd S && PY r3_posts.py`, plus the closure one-liner in this session's log.
- **Audit #2, finding 2 (top of the z band): fixed.** `footprint()` now includes both ends. Today's knob at full draw is 11.47 / 11.56, under my vertex upper bound of 11.49 / 11.58, as it should be.
- **Merge (supervisor's line).** `git diff --name-only 82b25c2 HEAD` lists exactly the 30 CAD-10 files (tools, snapshot, doc, figure, report, three archived reports), all added. Every other path at HEAD equals the merged main (82b25c2, an ancestor of origin/main). `git diff bfb1f58 HEAD -- TOOLS SNAP docs/cad/anchor_envelope.*` is empty: the merge and the last commit touched no content, only `ops/reports/CAD-10.md` and the archived wip note. `px2_twin/core/drift.py` came from main (CORE-23) unchanged.
- **Reproduction (C).** `bash TOOLS/run_chain.sh TOOLS PY` in the empty folder `S\rerun3` (20 min): `snap.json` and `anchor_envelope_top.png` are byte-identical to the committed files (`cmp`). `pocket.py` there prints 3.63 / 2.78 / 1.96 / 1.17 / 0.43, as reported.
- **pytest.** `PY -m pytest -q -p no:cacheprovider` in the clone: 365 dots, no F or E, exit 0, 18 min 55 s (`S\pytest_r3.txt`). The clone is clean afterwards.
- **Ear area 27.7 → 18.1 mm².** This is physical, the ear-root blend; it is not an artefact.
- **Gaming (F).** Additions only. No test, threshold, check, preset or frozen file was touched. The band move is in the direction of more coverage, and the 0.5 mm and 3.0 mm values are unchanged and labelled `assumed`.
- **Read-only.** No `.SLDPRT/.SLDASM/.SLDDRW` under OneDrive PX2 is newer than 2026-11-30 07:05 (`~$` files excluded); `PX2.SLDASM` is 07:04:33.
- **Provenance (H).** Rear stop "derived from CAD geometry, not a SolidWorks solve"; stroke `simulated`; margins `assumed`; nothing `measured`; no "validated".

## Not checked, and why
- **SolidWorks itself.** Pack 2026-11-30_v1 and CAD-02's snapshot only. No interference check exists at full draw or at the rear stop.
- **Convergence of revision 3.** Not rerun at `CAD10_DZ=0.125`. The builder's run says 0.02 % on areas and 0.08 mm on points; mine for revision 2 agreed. Finding 1 is a band-end defect, not a step defect, so halving the step does not touch it.
- **Lever and midarm between full draw and the rear stop.** They turn 6.1° and are not swept by either of us. They are below z 15.1 and rear of x −225, about 48 mm from the pocket.
- **Cable at the rearward pocket points, every state.** The builder checked every fourth state. Not redone, because the pocket has to be redone anyway (finding 1).
- **Whether a post could rest on the ear corner by design** (a post carried by both a bracket and the ear). That is a design choice for STR-03 and CAD, not something this file can claim as "free".
- **Limb width (§4), the B(−95, …) and B(−115, 45) rows.** Byte-identical rerun. Re-derived in audits #1 and #2, not this round.
- **The −Y side through the stroke.** Mirrored from +Y, as before.

## Outside the task's scope (does not change the verdict)
- **This is the third rework, so the task parks.** The fix is small and mechanical (band start plus a rerun, about 20 minutes of chain). Everything else in the file has now been checked in three rounds. Whoever unparks it should not reopen the rest.
- **The recommended groove height for a moved post (z 21.18)** puts the flange at 19.18–23.18 and a screw head like today's at about 23.68, against the primary string at 23.89 (0.21 mm). This may matter more to STR-03 than the ear does, because a raised post clears the ear top but crowds the string. It is worth a line in the doc when it is next edited.
- **Today's −Y knob nut is 1.40 mm from the rear-pin dowel at the rear stop.** As in audit #2: for the interference check, when one can be run.
