# Audit TRIG-MFG #1 — PASS-WITH-NOTES
Run 2, 2026-12-03T16:01:54+01:00, branch `run2/TRIG-MFG`.

I'm passing TRIG-MFG with one note. Both blockers from round 1 are fixed, nothing changed under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`, and every check still passes.

**Blocker 1 (the half's thickness and the wall behind the dowel hole): resolved.**
- **Thickness at the block:** each half is now stated as y 0–5.25 at the block. The handoff's §5.1 and decision D5 give the reason, label it an assumption, and say to stop and re-size if a later CAD task finds the plates can't clear |y| 5.25 there.
- **Check against the CAD snapshot:** I read `2026-12-01_asbuilt.json`. The full-thickness band (y 3.75–5.25) reaches 23.9 mm from the pivot, and the dowel is 19.1 mm away, so it falls inside. The edge nearest the dowel is the same arc in the y 0 and y 5.25 outlines, as the builder says.
- **Hole depth:** it is now 1.20 deep with a flat bottom, measured from the recess floor at |y| 3.50, using a 9.30 dowel. The wall left to the outer face is 0.50–0.55, and the handoff explains why a twist-drill point (0.20 left) is ruled out.

**Blocker 2 (where the hole depth is measured from): resolved.** `drawing_table.py`, `drawing_table.json` and the handoff §5.1 all now say "1.20 +0.05/0 from the recess floor |y| 3.50", with the hole bottom at |y| 4.70–4.75.

**Hand checks:** I ran `dowel_check()` and it reproduces every new results row. I then redid these by hand at the 385.4 N corner maximum:

| Check | Hand result | Limit |
|---|---|---|
| Cheek shear-out | 192.7 / (2 × 1.00 × 0.375) = 256.9 MPa | 290.4 |
| Dowel bending | 32 × (192.7 × 0.625) / π = 1227 MPa | 1500 (assumed) |
| Dowel shear, double | 385.4 / (2 × 0.785) = 245 MPa | 600 |
| End play | 0.09–0.25 | — |
| Engagement per side | 1.00–1.25 | — |

**Note (not blocking):** the dowel's least engagement is worked out from the block width (6.99–7.00) rather than the recess gap (7.00–7.02). The dowel actually sits between the two hole bottoms, so the gap is the right measure. With it, the cavity is 9.40–9.52 instead of 9.39–9.50, and the least engagement is 0.98 instead of 1.00. That raises cheek bearing to about 196.6 MPa (limit 250) and cheek shear-out to about 261.8 MPa (limit 290.4, margin about 10 %). Both still pass.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "block_geom.py dowel_check() computes end play and least engagement from the block width (6.99-7.00); the dowel spans between hole bottoms measured from the recess floors, so the recess gap 2 x (3.50 +0.01/0) = 7.00-7.02 should be used: cavity 9.40-9.52 (handoff says 9.39-9.50), least engagement 0.98 not 1.00. Cheek bearing about 196.6 MPa (250) and shear-out about 261.8 MPa (290.4, margin about 10 %) still pass; worth correcting in the table.",
    "The 5.25 half thickness at the pad is an assumption, labelled as such with a stop condition (D5). It agrees with the snapshot: the lobe band reaches 23.9 mm from the pivot vs the dowel at 19.1 mm, and the nearest edge is the same arc at y 0 and y 5.25. CAD-D1 must confirm it."
  ],
  "summary": "Round 2: both previous blockers are fixed. The half's y-extent is cited and checked against the snapshot bands, and the dowel hole is 1.20 flat-bottom from the recess floor in the handoff, py and json with a 0.50-0.55 wall. dowel_check() rerun and hand-checked (shear-out 256.9 / bending 1227 / shear 245 MPa); only a small engagement-datum note remains, still passing. PASS-WITH-NOTES."
}
```
