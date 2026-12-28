# Audit MILL-REACH #1 — PASS-WITH-NOTES
Run 2, 2026-12-27T22:26:12+01:00, branch `run2/MILL-REACH`.

I'm passing this with notes: both round 1 blockers are fixed, and every recorded depth stays under 800 MPa on my finer re-solve. One slim-neck cell goes slightly over the limit, but that cutter isn't his and no recorded fact uses the cell.

- **What I re-ran:** about 12 000 depth and stick-out combinations with the builder's own model. I used 0.1 to 0.5 mm stick-out steps, 11 cutter frequencies from 10 % low to 10 % high, and depths and flute lengths the builder hadn't tried.
- **Independence:** this checks the coverage between his calculated points, not the model or its assumed inputs.

| Checked | Highest stress |
|---|---|
| His 8 to 12 mm flutes, side cuts from 15 to 36 mm out | 658 MPa |
| His flutes, 0.1 mm finishing | 667 MPa |
| Flutes 13 to 16, side / finishing | 733 / 746 MPa |
| Flutes 17 to 20, side | 750 MPa |
| Flutes 21 to 26, side | 711 MPa |
| Test cut side steps in 6061, his flutes / 13 to 16 / 17 to 26 | 562 / 753 / 777 MPa |
| Slot roughing loops at 30.7 to 31.5 mm out, slim neck / his flutes | 714 / 728 MPa |

- **Test cut:** the 30 mm out test is now dropped for flutes over 16 mm.
- **Slot times:** they match `slot.json`.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "The coordinator's card for his cutters (scratch/ahead/MY-CUTTERS) still says 0.5 deep at 35 mm out, according to the handoff (I did not open the card). Change it to the new row: 0.3 deep from 31 to 36 mm out, don't use beyond 36, so that he does not cut from two different tables."},
    {"severity": "info", "text": "REACH.md 'Other 4 mm cutters', slim neck, 25 to 31 out, 0.2 wide, 4 deep says 754 MPa at most. Between the builder's grid points, from 30.6 to 31.0 out with the cutter's frequency 8 to 10 % low, I get up to 839 MPa at 2.5 deep and 820 at 4 deep. To 30 out the most is 546. This is at most 5 % over an assumed 800 MPa limit (breaking is about 2500), on a cutter he does not own, and no recorded fact uses the cell. The slot's roughing loops hold for the slim neck at 30.7 to 31.5 out (714 MPa). If he buys one, end that row at 30 mm out."},
    {"severity": "info", "text": "The re-solve used the builder's own model, so it checks coverage between the calculated points, not the model or its inputs. The mill's stiffness (1500 N/mm) and the 800 MPa working stress are still assumed, and labelled so. The test cut is what confirms them."}
  ],
  "summary": "Re-solved the long-flute, own-cutter, test-cut and slot depths on a finer grid (about 12 000 cases, 0.1 to 0.5 mm stick-out steps, 11 frequencies within 10 %, in-between depths and flute lengths). All the depths in the recorded facts stay under 800 MPa (his cutters 667 at most, long flutes 750, test-cut side steps 777, slot roughing 728).\nBoth round 1 blockers are fixed and the slot times match slot.json; one slim-neck cell outside the facts goes up to 5 % over near 31 mm out. No files changed by me. PASS-WITH-NOTES."
}
```
