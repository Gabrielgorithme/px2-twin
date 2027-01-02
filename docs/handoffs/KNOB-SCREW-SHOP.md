# KNOB-SCREW-SHOP: the two cable knob screws have a shop page, 4 for 0.32 € in parcel H

## Result (session 1, 2027-01-02)
Status: ready. Nothing ordered, no sign-in, nothing sent to a shop. No CAD change.
- **P59 is now [visseriefixations.fr TFHC06/010A10NOEF](https://www.visseriefixations.fr/vis-a-six-pans-creux/tete-fraisee-hexagonale-creuse/acier-10-9-noir/tfhc-m6x10-acier-10-9-noir-ef-din-7991.html)**: 10.9 black, threaded all the way, sold singly, 0.08 € each. It goes in parcel H, which is ordered anyway.
- **Least likely to jam: the spare, [marleva.net FHC06010B](https://www.marleva.net/2440-13616-vis-fhc-m-6-x-10-classe-10-9.html)**, 10.9 black, 0.10 € each. Its listed head (13.44 x 3.72) is ISO 10642's. In the 2019 edition, Figure 1b, a fully threaded screw has at most 2 threads (2.0 mm) without full thread under the head. The knob takes exactly 2.0 at its worst tolerances, so such a screw just clears: 0.0 to spare.
- **That is likely, not proven.** Marleva also writes DIN 7991, no shop gives the unthreaded length of the M6 x 10, and the standard's tables are not in the free sample. So the hand check stays for every screw.
- The P59 screw has the older DIN 7991 head (12 x 3.3). Its page gives no limit for the unthreaded part. It also sits deeper, so less is left at the blind end: 0.06 mm with a full 3.3 head, against 0.13 at worst. A lower head can touch there (0.14 short at 3.1): the hand check finds it.
- Parcel H 20.86 to 21.18 €, whole list 211.39 to 211.71 € (+ shipping of H, G and F).

Auditor first: the two pages, then the standard's Figure 1b (link below).

## Numbers
Pages read 2027-01-02 (raw page text and drawings). Prices with tax. Length is 10 with the head on all.

| Page | Class, coating | Thread | Head, d x k | Pack | Price | Shipping to France |
|---|---|---|---|---|---|---|
| **visseriefixations.fr (P59)** | 10.9 black | "Filetage Total", DIN 7991 | 12 x 3.3 (its data sheet) | 1 | 0.08, 4 for **0.32** | parcel H, by weight, not read |
| **marleva.net FHC06010B (spare)** | 10.9 "Brut", black | "Filetage total", DIN 7991 / ISO 10642 | 13.44 x 3.72 | 1 or 200 | 0.10, 4 for 0.40 | by weight, not read; free from 100 |
| marleva.net FHC06010Z | 10.9 zinc | same | 13.44 x 3.72 | 1 or 200 | 0.12 | same |
| [bricovis.fr](https://www.bricovis.fr/produit-vis-a-tete-fraisee-hexagonale-creuse-filetage-total-acier-10-9-noir-din-7991-tfhca10noef/) | 10.9 black | "Filetage Total", DIN 7991 | k 3.3 | 1 | 0.32 each up to 20 (0.264 before tax in the page's data) | by weight, not read |

Bricovis uses the same article number as P59, so probably the same screw: no real spare. Left out: motedis.com (only "at least 8.8", zinc, pack of 100), topquincaillerie.fr and chausson.fr (boxes of 200).

| Fit in the knob, worst tolerances | P59, DIN head | Spare, ISO head | Label |
|---|---|---|---|
| Unthreaded length the knob takes | 2.0 mm | 2.0 mm | computed (`thread.py`) |
| Unthreaded length the standard allows | not found | 2.0 mm (2019); 3.0 in KNOB-B-CHECK | read |
| Head's face inside the bar | 0.45 to 0.55 mm | 0.03 to 0.48 mm | computed |
| Spare at the blind end | 0.06 mm at k 3.3, -0.14 at k 3.1 | 0.13 mm | computed |
| Thread holding, least | 1.96 mm | 1.54 mm | computed |

The DIN column is `docs/dryfire/knob_b/thread.py` `stack()` with HEAD_D 12.6 (6 + 2 x 3.3) and FLUSH 0, same length tolerance (assumed). 3.3 is the DIN head's greatest height: at 3.1 the blind end would be 0.14 short at worst, and the hand check catches that too.
Both shops' photos show a longer screw of the family, with about one thread or less plain under the head. They are not proof for the M6 x 10.
Standard: [ISO 10642:2019, free sample](https://cdn.standards.iteh.ai/samples/72578/605af3981ef24d9fb6f7219b02304303/ISO-10642-2019.pdf), page 2, note f: a ≤ 2P, measured from the end of the head height k.

Tests: `tests/test_line_endings.py` run. `make_xlsx.py` run to a scratch file: every price matches the CSVs, order H 21.18, grand total 211.71. His Excel copy in OneDrive was not rewritten.

## Decisions
- 2027-01-02 Decided: P59 from parcel H, Marleva as the spare; alternative: Marleva first; why: four screws for 0.40 € would need their own paid parcel, and the hand check finds a bad screw before it does harm.
- 2027-01-02 Decided: black, not zinc; why: a little cheaper, and no coating thickness added in the thread.
- 2027-01-02 Decided: still buy 4 (two fitted, two for after a dry fire), as the spec says.
- 2027-01-02 Decided: KNOB-B-CHECK's 3.0 mm is left as it is; why: the 2019 tables were not readable, and the hand check covers both values.

## Next steps
None.
