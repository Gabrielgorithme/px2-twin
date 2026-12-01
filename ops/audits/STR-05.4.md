# Audit STR-05 #4 — PASS

Branch `task/STR-05`, commit `fbed710`, base `dd60d5d`, audited 2026-12-01 by AUD-M on MSI.
Scratch: `C:\PX2work\run\AUD-M.scratch\str05d\` (`indep.py`, `indep.txt`, `b17.py`, `zone.txt`, `calc.txt`, `fresh.png`, `pytest.log`).

The four "Required" clauses of audit 3 are done, each checked below against my own read of the export, and nothing else was added. The limit (0.77 %, range 0.40 to 1.23 %, upper bound at the root) is unchanged and was passed by audit 3. I would build on this study.

## What it has to do (A.1, my words)

Tell the string and limb optimisation what surface strain the real limb can take for 10⁵ shots, and how sure that is. The limb is a 5 mm pultruded E-glass strip of unknown resin and architecture, ripped to 20 mm, bent about its thin axis. Each shot takes the surface from brace strain to full-draw strain and back, tension on one face and compression on the other, with a hold while cocked and a transient after release. The peak is at the root, where the strip sits in the RearLimbHolder pocket and, about 60 to 78 mm further out, between a retainer on the compression face and a TPU cushion on the tension face. The description of what touches the limb there has to be what the CAD has, because it defines the open unknown and the coupon test that closes it. Everything from reading is `assumed`; CAD readings are nominal geometry; nothing is measured.

## Assumptions: mine vs the builder's

Mine are from `indep.py`: frame fixed beforehand at 15° through the twin clamp point B(−286.43, 72.74), limb faces taken from the four large flat triangles of the limb mesh (not from a slice), parts sliced at z −5.0, 4.3 and 14.5.

| Item | Mine, from the export | Builder (doc, script) | Difference |
|---|---|---|---|
| Strain demand | 0.135 → 1.000 %, R 0.135, peak at s = 0 (simulated, rerun through `--twin`) | same | none |
| CAD limb, straight part | faces at n −2.498 and +2.502 in the 15° frame, normals within 0.00003° of that frame, thickness 5.000 mm, mid-plane 0.002 mm from the clamp point | 15.000°, 5.000 mm, 0.002 mm | none |
| Retainer face toward the limb | convex crown, R 99 / 102 / 104 mm at z −5.0 / 4.3 / 14.5, apex at s 15.33 to 15.35, crown ends 0.10 mm below the apex, s 10.7 to 20.0; front blend R 1.01 to 1.02 mm (14 to 16 points, residual ≤ 0.005) | about R 100 (fits 102 to 103), apex s 15.3, 0.10 over ±4.6, blends about R 1.0 | none |
| Crown half-angle at the blend start | 2.57° for R 103 and half-length 4.61 | 2.6° | none |
| Retainer apex overlap with the straight limb | 0.35 / 0.35 / 0.36 mm at the three slices | 0.34 to 0.35 | none that matters (0.01, inside the stated mesh caveat) |
| Cushion | on the +n face, lowest point n +2.002, overlap 0.50 mm | 0.50 | none |
| M3x6 screw | lowest point n +3.002, 0.50 mm from the tension face, s 9.18 to 14.68, z 2.65 to 8.15 | same | none |
| Opening and squeeze | 2.002 + 2.154 = 4.156 mm; squeeze 0.84 to 0.85 mm on 5.000 | 4.15 to 4.16; 0.84 to 0.85 | none |
| RearLimbHolder flat | on the +n face, s −56.30 to −43.00 | −56.3 to about −43 | none |
| Material B | 17 coupons; own least-squares fit: ε(10⁵) 1.24 %, ε(10⁶) 0.98 %, N at 1.0 % 8.5·10⁵, N at 1.2 % 1.4·10⁵, sd ×4.7 | identical | none |
| Median of the rows | 9 rows 0.77; 11 rows with A 0.86 and B 0.98: 0.79 | same | none |
| Hand statics | 26 780 / 60 and / 78 = 446 and 343 N; 15.2 to 22.3 N/mm; M·a/(3EI) = 4.21 to 5.47° | 343 to 446 N; 15 to 22 N/mm; 4.2 to 5.5° | none |

## Findings

None.

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| – | none | – | – |

## Earlier findings (audit 3), each rechecked

- **1, retainer face.** Fixed. The doc gives the face as a cylindrical crown of about R 100 mm, apex at s 15.3, convex 0.10 mm over ±4.6 mm, R 1.0 end blends, with the tessellation caveat (three facets, ±20 mm on the radius). The "land within 0.15 mm" logic is gone from the script. The old lines 89 to 91 and 108 now say the contact position is "not determined here; STR-10 computes it against root rotation"; the 15 to 22 N/mm is given per mm of width "wherever the contact sits"; the crown criterion has both conditions (radius below 250 mm, and long enough to span the root rotation) and quotes R ≤ 60 mm as the auditor's estimate. Test-plan step 4 defines the modified variant as a retainer on which the limb cannot reach an end blend, or the as-drawn retainer with a liner, and says in words that "crowned below R 250 mm" is not a modification. `grep -n "a flat\|0\.4 mm\|corner" docs/strings/fatigue.md` returns two lines, 188 ("not a flat strip", the Barcikowski bar) and 238 (the corners of the ripped strip edge); the old description of the retainer is gone.
- **2, limb frame.** Fixed. The frame comes from the four flat-face segments; 15.000°, 5.000 mm. Table and figure regenerated: `python docs/strings/fatigue_clamp_zone.py --png <file>` gives a file byte-identical to the committed `fatigue_clamp_zone.png`. 14.90 and 5.10 appear only in the sentence that withdraws them; 0.48, 0.52, 4.14 and "about 1 mm" are gone from the doc and the report body (`grep -n "14\.90\|5\.10\|0\.48\|0\.52\|4\.14\|about 1 mm" docs/strings/fatigue.md ops/reports/STR-05.md`).
- **3, material B.** Fixed by adding 111B, 129B and 133B. The calculator has 17 rows; the table, the scatter sentence (×3.3 to 4.7) and the trend sentence (0.86 to 0.98 %) follow. Headline unchanged.
- **4, fix #16 sentence.** Reworded as audit 3 asked, and the quote matches row 16 of `fix_list_2026-11-29.csv` word for word.
- **Corrected CAD request.** `ops/requests/done/CAD-1796089936.md` on main: withdraws items 3 and 4 of `CAD-1796083096`, restates item 1 with the crown, withdraws the "crown below R 250, larger corner radius" ask, and corrects the numbers of item 2 (0.50, 0.50, 4.15, 0.85).

## Checked and fine

- Both scripts exit 0 and print every number I compared in the doc and the report (`zone.txt`, `calc.txt`).
- The figure, opened: limb, RearLimbHolder pocket, cushion with the screw in its open hole, retainer with a visibly domed top edge under the compression face, twin clamp point marked. To scale, frame labelled.
- Scope of the rework, by word-diff against the archived v3: only the root-geometry passages, the B row with its two dependent sentences, the fix #16 sentence, the jig steps 3 and 4 and the header lines changed. No new section, read or analysis. The literature tables, the limit and the method are untouched apart from B.
- Gaming (F): `git diff dd60d5d HEAD --name-only` lists 14 files, all under `docs/strings/` and `ops/reports/`. No test, threshold, check or tolerance is touched.
- Nothing deleted. The archived v3 doc, script, figure and report are byte-identical to their versions at `6b46e93`.
- Provenance (H): literature `assumed`, twin demand `simulated`, root geometry "nominal CAD geometry" with the display-mesh caveat, statics `assumed`. Nothing called measured or validated.
- Commit identities: all commits `dd60d5d..HEAD` carry `px2-winder@users.noreply.github.com`, author and committer. No personal address in the diff.
- Board tasks the doc hands work to exist: STR-10 (two-support root), STR-08, CAD-09, CAD-08.
- Tests: `python -m pytest -q -p no:cacheprovider` at `fbed710` on MSI: exit 0, 130 pass marks to 100 %, no failure or error mark, one deprecation warning (`str05d/pytest.log`). The log prints no summary count line, so the count is the dots. The branch adds no test; none is needed for a literature study.

## Out of scope, does not change the verdict

- The report's session note gives the test log as `C:\PX2workun\STR.scratch\pytest_r3.log`; a backslash-r was lost. It means `C:\PX2work\run\STR.scratch\`.
- The highest slice point of the retainer face depends on where the slice falls between mesh vertices: n −2.149, −2.154 and −2.140 at z −5.0, 4.3 and 14.5. So the apex overlap is 0.35 to 0.36 mm across the width against the doc's 0.34 to 0.35 at one slice. This is inside the caveat the doc already states, and CAD-09 reads the true dimension.
- Still for the CAD lane (audit 3, already on CAD-09): `TopCylLimbRetainer-2` lies on top of `BottomCylLimbRetainer-1` at the lower left limb. My slices of the two parts are identical at z 4.3 and 14.5.
- The headline still needs Gabriel: the 1.0 % default has no life margin against any pultruded row, and the architecture, resin and flexural failure strain of his strips are worth more than further reading.

## Not checked, and why

- Page images for the three added B coupons: no PDF rasteriser on the MSI and I install nothing. In the text extraction of my own copy of SAND97-3002 (`str05\sand97.txt` lines 4585 to 4630) the material B block shows 111B at 387 MPa with strain 2, 129B at 154 MPa with 0.76, 133B at 152 MPa with 0.70, and the cycle counts 7, 40,000,000 and 37,906,456 in the cycles column, but the columns are misaligned, so the row-to-count pairing rests on audit 3's reading of the page images, which gave the same values.
- True crown and blend dimensions from the SolidWorks sketch: this is not a CAD-lane task, so I did not open SolidWorks. CAD-09 is asked to read them.
- Where the limb bears on the crown under load, and the two-support root: not simulated by anyone; STR-10.
- The upper limbs and the right-hand side: not sliced in this round (audit 3 found the same parts at mirrored positions).
- Literature rows other than B, and the sources themselves: checked in audits 1 to 3, unchanged by this rework (confirmed by the diff), not re-read.
- Convergence of the twin's strain (standard D): the demand comes from `draw_force`, not from this task.
- Ringing and dry-fire amplitude: no ballistics output yet.
- The actual strips: nothing physical available.
