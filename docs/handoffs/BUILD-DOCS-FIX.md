# BUILD-DOCS-FIX: the bench sheet and the shopping list match his current trigger CAD; pin C stays Ø2

## Result (session 1, 2026-12-22)
Status: ready.
- **Pins:** Ø3 for the nut stop and pin D, no pin at the sear stop, **Ø2 for pin C**. The spec said Ø3 for pin C too; the CAD record says otherwise.
- **Spacers 4.975 / 0.425**, sheet and both list files. **P29 is 8.8 only**; its link was an A2 rod and is gone. **No shop found for M2.5 in 8.8.**
- **Rest -1.00 deg**, never lighter than -0.90, never past -1.10, trimmed halves only. Section 3 rewritten on the new release block.
- **Item 8:** thread round the sear roller, 11.0 mm from the pivot, **375-400 g passes**; a 9.50 mm strip sets the latch position.
- **New way to read the rest:** a strip between the sear pivot pin and the release block, 6.36 mm at -1.00 (the sheet had no method, only "on the trigger").
- **Test 1 was wrong for a good build:** with the trigger spring out, the break is 2.8 deg, not 2.9-3.9. With it in, at 100 N, it is 5.9-8.0 deg.
- Nut check, sear facing and free swing, S1 wire, coil and CA glue lines added. Nothing measured yet; no CAD touched.

Auditor first: `docs/trigger_hw/bench_fix.py` (`geo`, `sets`), the bench rule in section 3, item 8's how-to.

## Old -> new
| Where | Old | New | Source |
|---|---|---|---|
| §2.1, 2.5 nut stop, pin D | Ø2 | Ø3 | `docs/cad/STOPS-CAD.md`; export px2_2026-12-21 (StopDowel3x24 x 2) |
| §2.1, 2.5 pin C | Ø2 | Ø2, kept | same (StopPin2x24-3 kept; "pin C stays"); P11 |
| §2.1 sear stop | Ø2 / Ø3 | no pin, HSS flat in the MidPlateV2 slots | lock 7, 12-19 and 12-20 |
| §2.5, P34 spacers | 6.05 / 1.15; 5.675 / 0.525 | 4.975 / 0.425 mm | SEAR-BACKER, lock 7 12-20 |
| §2.3 sear spring | 0.66-0.80 kg at 7.0 | 0.72-0.76 kg at 9.4 mm | shopping list, P02 acceptance |
| P29 | A2 or 8.8 | 8.8 only | SAFE-GLUE (A2 0.9-1.8) |
| §3 rest / lightest / limit | -0.80 / - / -1.0 | -1.00 / -0.90 / -1.10 deg | TRIG-TOL-REAL |
| §3 hold at latch, 517 N | -4.64 | -6.7 deg | `tol_real.json` |
| §3 hold at half travel, 331 N mu 0.30 | -0.53 | -1.45, worst draw -0.86, all worst -0.21 deg | same |
| §3 break, 517 N / 331-408 N | 2.93-3.38 / 3.44-3.92 | 3.45-3.77 / 3.6-4.25 deg | same |
| §3 pull, 331-408 N | 12.4-23.6 N (groove) | 14.5-19.7 N at r 38 = 18.9-25.7 mid-groove | same, x 38/29.1 |
| §3 per degree of rest: break / latch hold / pull | 1.0 / 2.3 / 5.5 N | 1.0 / 2.5 deg / 4-6 N in the bow, 7 at 517 N | same |
| Test 5 pull | 15-45 N at the groove | 20-45 N mid-groove (= 15 N at r 38) | below |
| Test 7 trigger rest on the roller | 15 | 18.6 deg | TRIG-INSERT |
| Test 9 pull | recorded | at least 13 N mid-groove | ledger #1, 10 N x 38/29.1 |

## Numbers
| Quantity | Value | Limit / target | Margin | Label | Source |
|---|---|---|---|---|---|
| Item 8: 40.5-43.1 N mm / 11.005 mm / 9.807 | 375-399 g | cocking balance 1.5, guideline | - | hand on assumed spring data | `bench_fix.json` |
| Check: jig 65.9-70.1 N mm x lever ratio 0.617 on today's CAD | 40.7-43.2 N mm | 40.5-43.1 | agrees | computed | same |
| 0.05 mm on item 8's strip | 0.27 deg, about 1 N mm, 9 g | band 24 g | - | computed | same |
| Friction in item 8, each way at mu 0.15 | 4.7 N mm, 43 g | cancels in the mean | - | hand, assumed | same |
| Strip pin to block at -0.80 / -0.90 / -1.00 / -1.10 | 6.430 / 6.396 / 6.362 / 6.328 mm | - | 0.034 mm per 0.1 deg | computed | same |
| Break, spring out, 100-517 N: nominal / draws sh14, sh06 | 2.76-2.89 / 2.24, 3.26 deg | - | - | simulated | same |
| Break at 100 N, spring in: nominal / draws | 6.5-7.6 / 5.9, 8.0 deg | - | - | simulated | same |
| 15 N at r 38, 517 N, in the bow at 331 N | 10.5 N | 10 N real (#1) | 5 % | hand, ratio 1.43 simulated | `tol_real.json` |

## Decisions
- 2026-12-22 Decided: pin C stays Ø2; alternative the spec's Ø3; why: CAD log and the 12-21 export both show Ø2, and P11 buys it.
- 2026-12-22 Decided: item 8 pulls the roller by a thread with the trigger out; alternative pressing the lug or nose; why: the roller turns, so the lever is exact, and it is
  the only spot open from below. Two readings, mean, because friction is wider than the band.
- 2026-12-22 Decided: "open S2 a degree" removed; why: 1 deg is 73 g, three times the band.
- 2026-12-22 Decided: test 5 floor 20 N mid-groove; why: it is the old 15 N moved to r 38, where ledger #1 judges.
- 2026-12-22 Decided: a break over 4 deg at 517 N is a guideline miss (ledger #4), allowed up to 4.9 deg (all-long build, estimate: 4.74 at -0.80 plus 0.2).
- 2026-12-22 Decided: tests 2 and 2b ease 0.7 mm with the spring out; why: the old 0.9-1.1 mm is 63-77 % of that travel, R6 is judged at half.
- 2026-12-22 Decided: P29 listed without a link; why: Schraubenluchs' M2.5 is A2, its 8.8 pages start at M5, three searches found none.

## Open
- P29 needs a shop, or a fully threaded M2.5 screw of 8.8 or higher with 32 mm of thread.
- The Excel copy in OneDrive is not rebuilt (outside this task's files): `python docs/procurement/make_xlsx.py`. A trial copy in scratch passed; totals unchanged at 187.24 EUR.
