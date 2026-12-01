# Audit BAL-06 #3 — PASS
Branch `task/BAL-06`, commit 00498e2 (base 5d2c43a; content commit 9d26442), 2026-12-01, auditor AUD-M2 on MSI.

Scratch: `C:\PX2work\run\AUD-M2.scratch\bal06r3\` (`efficiency_evidence_build.py` copy, `gen_out.txt`, `chk.py`, `ffimg\`). Source texts from my round-1 fetch: `C:\PX2work\run\AUD-M2.scratch\txt\` and `dl\`. PY = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`.

## What it has to do (A.1, my words)

Every bolt-energy figure given to Gabriel is a simulated stored energy times an `assumed` 65 %. This document has to say what that 65 % rests on, for PX2 specifically. PX2: 517 N peak, 145.6 mm stroke, fill 0.263, a 154 gr bolt (1.32 gr/lbf), about 298 g of bow moving, 90 % of the referred mass in the tip assembly, cams whose referred mass falls to 0.49 g at brace. η = bolt KE at separation over the energy stored from brace to the shot draw. Bolt mass against the bow's moving mass drives η, then string stretch, hysteresis and friction. So evidence counts only where the bolt-to-bow ratio resembles PX2's. Deliverables:
- a sourced table;
- the range, and where 65 % sits for a bow of this size;
- the loss terms, with each source's own magnitude;
- a low/mid/high band, independent of BAL-02, for BAL-02 to carry.

Documents only. No `px2_twin/sims` change, pytest green.

## Assumptions: mine vs the builder's

| Item | Mine, from primary sources | Builder | Difference |
|---|---|---|---|
| PX2 reference | 517.01 N, 19.762 J (STR-01 full draw), 145.6 mm, 9.979 g bolt `assumed`, 1.32 gr/lbf | same | none for η. The shot starts from the latched position (SUP 00:46). STR-09 (merged) gives 18.708 J there; SUP 06:55 range 18.708–19.562 J. The document's energies and floor are stated "at 19.762 J". Observation 2 |
| Per-side split for Kooi | main `masses.md` §2: limbs free 132.3 g + 50 mm tip straights 36.4 g, tip rest 87.8 g, cams 38.3 g (both sides) → limb 84.35, tip 63.05 g per side | same (`PX2_LIMB_G`, `PX2_TIP_G`) | none. The real clamp grips only the last 20 of the 50 mm. Moving that 7.3 g per side to the tip gives 0.52–0.57 at 154 gr against 0.54–0.58: observation 3 |
| Kooi Tables 3.10 / 3.11 | `txt/kooi.txt` l. 2478–2510: m_a 0.0192…0.3077 → 0.48/0.69/0.89/0.98/0.98; m_t 0…0.2307 → 0.89/0.87/0.84/0.82, at m_a 0.0769, q 0.407 | same (`KOOI_T310`, `KOOI_T311`, `KOOI_T311_MA`) | none. Kooi's own remark that K_h depends on m_a (0.017/0.010/0.003) makes the virtual-mass extrapolation rough. The document says the two extrapolations are "not evidence beyond Kooi's range" |
| Hysteresis cycle | linear viscoelastic, quadratic damping (`txt/jamal.txt` l. 65–76); 0 → max → 0 is a cycle of amplitude max/2, so the loop is (π/2)·η_l of W_max. The draw area includes the loop, so the whole loop is a launch loss under the draw-curve definition of η | same | none |
| FF78000 limb form | product image on the spec sheet (extracted, `ffimg\p0_1_Im1.png`): one-piece prod with curled tips, a recurve | "recurve, fibreglass composite limbs" | none (not checked in audits 1 and 2; now checked) |
| BAL-02 figures quoted | `origin/task/BAL-02` cb0a705 (09:34): 0.846, 2-DOF 0.870, EA band **0.808\*–0.903**, 981 N rigid path, 1.96 J; state **parked** after 3 audits (10:03:09) | 0.846, 0.870, EA band **0.747–0.903**, "not audited" | observation 1 |

## Findings

None that require rework.

## Earlier audits: each finding re-checked

| Audit.# | Status | How checked |
|---|---|---|
| 1.1 FF78000 | Fixed (confirmed in audit 2). Row usable, 0.340–0.408 / 0.313–0.376; sets the low. | regenerated CSV row `FF78000` |
| 1.2 Adam 31 in | Fixed. Generator printout: area to 32 in +0.17 to +0.88 % over printed; η 0.697–0.754 / 0.610–0.633. | `gen_out.txt` lines 1–16 |
| 1.3 SCA prod styles | Fixed. Styles and medians reproduce. | `gen_out.txt` "SCA … prods" |
| 1.4 Size-specific answer | Fixed. The pistol class is separated, and the bounds are now argued from it and from Kooi with PX2's masses. | §3, §6 |
| 1.5 Hysteresis strain range | Fixed. 120 to ±420 µε against 10 000 µε, and the factor-10 inter-lab spread, both stated. | §4 |
| 1.6 BAL-01 label | Fixed. Quoted from main, "audited, merged"; 160.57 / 74.13 / 14.41 / 0.49 g match `masses.md` §3. | `grep -n "bow total" C:\PX2work\main\docs\ballistics\masses.md` |
| 1.7 Small errors | Fixed. | — |
| 2.1 Hysteresis 2π → π/2 | **Fixed.** (π/2)·η_l: 0.76 / 1.15 / 1.30 / 3.24 % at 0 / 50 / 70 / 320 Hz, reproduced independently. Nominal 1.2 %, band 0.75–3.3 %. Assumed-term sum 1–8 %, nominal 3.45 % (1.2 + 0.75 + 1.5); the stated +1.8 points against the old 5.25 % checks. | `PY -I bal06r3\chk.py` |
| 2.2 Mid 0.60 | **Fixed.** The mid is now 0.54, from Kooi with PX2's limb and concentrated tip (0.542 linear in η, 0.575 linear in virtual mass), reproduced to 0.001. The selection rule is stated and applied the same way at 230–260 gr (0.70 = Kooi 0.699 at 232 gr). The mid is now 0.3 J *under* the floor, the opposite of a tuned-to-pass value. §1, §6 and the report all say the evidence cannot show 11 J at 154 gr. | `PY -I bal06r3\chk.py`; generator block "Kooi placement of PX2" |
| 2.3 High cites BAL-02 | **Fixed.** High 0.86 from the compound ceiling only. `0.846` appears only in result sentences (§1, §3 finding 2, §6 last paragraph), never in a reason. | `grep -n 0.846 docs/ballistics/efficiency_evidence.md` |
| 2.4 Rail lube arithmetic | **Fixed.** 0.31 % speed, 0.62 % energy; band 0–1.5 % with its reason. | §4 |

## Checked and fine

- **Reproduction (C).** I copied the generator alone into scratch and ran it with `PY -I`. Exit 0. The CSV is byte-identical to the committed one (`cmp`). All 44 rows and every statistic in §1–§3 match the printout: pistol 0.374/0.630/0.752 (median 0.630, f-recurve 0.580); heavy n 36, 0.530–0.823, median 0.714, 12 below 0.65; one row per bow n 28, median 0.704, p10 0.615, p90 0.773; Adam groups; SCA by style.
- **Independent recompute** (`chk.py`, own code, not the generator's):
  - Kooi placements at 154 / 232 / 260 gr: distributed 0.611 / 0.726 / 0.758; linear-in-η 0.542 / 0.648 / 0.661; virtual mass 0.574 / 0.699 / 0.723.
  - Bound energies at 19.762 J: 6.92 / 10.67 / 17.00 and 10.87 / 13.83 J.
  - Floor η 0.557. Every margin the document quotes: mid 0.33 J under the floor; 2.83 J over at 230–260 gr; low there 0.13 J under; BAL-02 0.846 − 0.54 = 0.31, 0.86 − 0.846 = 0.014, 0.846 − 0.035 = 0.811.
- **Sources re-read today.**
  - Kooi Tables 3.10 and 3.11, with their m_a, q and m_t headers.
  - Jamaludin's damping definition (quadratic damping, loss per cycle).
  - BAL-01 masses on main.
  - FF78000 product image: recurve.
- **Physics of the new content.**
  - The (π/2)·η_l conversion is right for a 0 → max → 0 cycle of a linear viscoelastic material. The full loop is charged as a launch loss, consistent with η over the draw-curve area (ASTM F1832 hysteresis = draw minus let-down area).
  - The Kooi placement uses Kooi's own normalisation (half the arrow over one limb) with the BAL-01 per-side split.
  - The tip-mass extrapolation is 3.2× beyond Table 3.11 and is labelled rough and `assumed`. Both extrapolations are shown, and the lower one is taken for the mid, the direction that cannot flatter PX2.
- **Acceptance, as written.**
  1. Table: sources, read vs computed, all `assumed`, test-report rows marked as the source's measurement.
  2. Range, pistol-class vs heavy, mass ratios, where 65 % sits; three unusable rows listed and not estimated.
  3. Loss terms, each with a source magnitude and a BAL-02/BAL-03 computed-or-assumed column.
  4. Low/mid/high at two bolt masses, each with a reason; NORTH_STAR, presets, limits and checks untouched. "65 % is optimistic for PX2 at 154 gr" is given as a finding with numbers.
  5. BAL-01 quoted from main. `git diff origin/main...HEAD -- px2_twin` is empty.
- **Gaming (F).**
  - `git diff 5d2c43a HEAD --name-status` and `git diff origin/main...HEAD --name-status` list 10 files, all added, under `docs/ballistics/` (BAL lane) and `ops/reports/`. No test, threshold, check, preset, limit or NORTH_STAR touched.
  - No bound sits just inside a limit in the passing direction. The mid is below the 11 J floor and the document says so.
- **Provenance (H).**
  - Every evidence row is `assumed`.
  - PX2 E is `simulated` and its masses `assumed`.
  - Kooi results are "`simulated` by the source".
  - "validated" is not used. "measured" is used only of third-party sources and of the Adam fill. The Adam fill is the source's measured curve, so that use is correct.
- **Repository rules.**
  - All branch commits are authored and committed as px2-winder noreply.
  - The diff contains no personal address, user path, OneDrive path or credential (grep).
  - Largest file 36.9 kB.
  - Old versions sit in `_archive/`; nothing deleted.

## Observations (do not change the verdict; for the supervisor at merge)

1. **BAL-02 quotes are stale (H, labels).**
   - §3 finding 2 gives BAL-02's "EA band 0.747–0.903". BAL-02's report at cb0a705 (09:34, before this rework started at 09:39) gives 0.808\*–0.903. The 150 kN cell is now taken from its reference solution; 0.747 survives only in BAL-02's `_archive/shot_energy.audit2.md`.
   - "Not audited" (§1, §3, §6, S11, report) has been untrue since 10:03:09, when BAL-02 was parked after its third rework (`ops/state/BAL-02.json`), 54 s before this submission's last commit. BAL-02's audit #3 finds its closure 4.88 points below to 0.71 points above its reference inside the stated domain; 0.846 is a closure value.
   - None of these numbers feeds a bound or the supervisor findings 1 and 3. Finding 2 ("a factor of two", 0.35 / 0.54 against 0.846) still holds.
   - Fix at merge or in BAL-02's next pass: "0.808–0.903" and "parked after three audits, not passed".
   - Reproduce: `git show origin/task/BAL-02:docs/ballistics/shot_energy.md | grep -n -E "^\| (150|600) \|"`; `git grep -n 0.747 origin/task/BAL-02 -- docs`.
2. **Stored-energy reference.** The supervisor decided the shot starts from the latched string (SUP 00:46). STR-09 gives 18.708 J there on the frozen nut, and SUP 06:55 sets 18.708–19.562 J for BAL-02. The document gives energies and the floor "at 19.762 J", which is labelled and so not false, and the bounds are ratios. At 18.708 J:
   - the floor needs η 0.588;
   - the 154 gr bounds give 6.5 / 10.1 / 16.1 J;
   - at 230–260 gr the low gives 10.3 J (0.7 J under the floor) and the mid 13.1 J.

   This strengthens the document's own conclusion. BAL-02 should apply the bounds to its own E. Reproduce: `PY -I bal06r3\chk.py` (last two lines).
3. **Mass split for the Kooi placement.** The generator counts the whole 50 mm rigid limb straight as limb. BAL-01 §2 shows the clamp grips only its last 20 mm, so 7.3 g per side moves with the tip. On that split (limb 77.1, tip 70.3 g) the placement is 0.52–0.57 at 154 gr and 0.61–0.69 at 232 gr. Under the document's own rule the mid would be 0.52 / 0.69, against 0.54 / 0.70 as submitted. This is within the stated roughness, and the direction is the one the document already argues. Reproduce: `PY -I bal06r3\chk.py` (block "grip 20 of 50 mm").
4. Small wording.
   - The report's alternatives table calls the low 0.35 "middle of the FF78000 range across both fills". The middle of 0.313–0.408 is 0.36.
   - §4 says the hysteresis band "runs over the source's own frequency range (0 to 320 Hz)". The tested range is 70–330 Hz, and 0 Hz is the extrapolation the same cell already flags.
   - At 230–260 gr the low 0.55 is reasoned from "R9 at the measured recurve fill, 0.58, at the lighter ratio 1.83", but the 0.03 between reason and number is not explained (unchanged since round 2).
   - None of these changes a conclusion.

## Not checked, and why

- **A, D, E, G in their CAD and solver sense** (load paths, convergence, part sanity, CAD cross-check): no geometry and no solver in this task. A was done on the PX2 inputs, BAL-01 masses and the sources.
- **Source rows unchanged since round 2** (Adam 280 values, Prescott 11 bows, Ek R9/RX, Pyramyd BAT pages, Field & Stream, bowhunting.com): not re-read. The CSV is byte-identical to the round-2 CSV, which audit 2 checked against sources, and audit 1 read the web pages.
- **Kooi Tables 4.2, 4.4–4.6** (0.836 / 0.807; 7.3 / 8.4 / 3.6 %): not re-read in this round; audit 1 checked them. The −0.029 elastic correction is applied as a constant across m_a. Kooi gives it at one arrow mass only; not tested.
- **Whether Kooi's tip-mass penalty at m_a 0.0769 transfers to m_a 0.059.** No source gives it. Both extrapolations are rough by the document's own statement.
- **The patents, Outside, the rail-lube page, ASTM full text**: unread by the builder and by me.
- **Arrow drag** between bow and chronograph: not estimated by anyone.
- **BAL-02's internals**: only the quoted figures and its state were checked, not its model.
- **pytest on Winder**: run on MSI only (result below).

pytest: `PY -m pytest -q -p no:cacheprovider` on 00498e2, full suite, MSI, 10:09:02–10:20:05: **exit 0, 365 passed, no F or E**. Warnings only: fastapi testclient deprecation, scipy IntegrationWarning in `draw_force/test_sections_ripped.py`. Log: `C:\PX2work\run\AUD-M2.scratch\bal06_r3_pytest.log`.
