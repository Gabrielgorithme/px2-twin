# Audit TWIN-12 #1 — PASS-WITH-NOTES
Run 2, 2026-12-04T06:28:24+01:00, branch `run2/TWIN-12`.

I'm passing TWIN-12 with notes: nothing found would change a pass/fail, a margin by more than 5 %, or what gets built. The worst number is real: the 3x27 crank pin sits at 0.937 of the CAD library steel's yield at E 40, and the handoff correctly flags it for the coordinator.

**What I checked myself**
- **Loads:** I re-ran the `p2_pick` build. The rows use the right peak cases:
  - midarm force at the rear stop: 564.53 N, the highest over the whole stroke;
  - midarm force at full draw on the hooks: 548.87 N;
  - hand peak: 92.36 N;
  - largest slot normal force: 419.1 N (gives 14.6 MPa at E 40, matching the row);
  - uneven-load factor: 1.1.
- **Crank pin geometry from the snapshot:**
  - the bore sits in the lever plates' faces at y 7.5 and 14.5, so the supports are ±8 mm;
  - the midarm stack runs from −5.95 to 6.95 (12.9 mm wide);
  - for a load spread over the midarm width, M = C/2·(a − w/4) gives 0.9007 MPa/N.
- **Off-centre check:** the midarm stack is offset 0.5 mm from the middle of the span. Solving that load case directly gives 0.897 MPa/N, within 0.4 % of the row.
- **E 40 numbers:** the sizing (581 vs 620.4, u 0.937), the clamped-end sensitivity (0.591 MPa/N) and the E 40 = ×40/35 scaling (same as AS-SIZE, and 600 N at E 40 is the hard limit) are all right.
- **Convergence:** I halved the scan steps.
  - Midarm (0.05 → 0.025 mm): the governing value moved 0.03 %.
  - Lever (0.1 → 0.05 mm): identical.
- **Other rows:** spot checks of the midarm shank (c ≈ 5.0 mm), the lever-arm section (c 3.84 mm, moment arm 120 mm) and the lever pivot pin (2.75 mm arm × the 0.9745 pivot reaction ratio) all reproduce.
- **Recorded facts and grey list:** every fact the builder wants recorded matches `hand_rows.json`. The grey list with `include_hand_rows=True` behaves as described.
- **Rules:** no file under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` is touched. TWIN-4's `rows.json` and its tests are unchanged.

**Notes (none blocking)**
1. The product name `^3x27 Dowel$` now belongs to two parts: the carriage row (`carriage_pin_bending`, limit 500) and the crank pin rows (part `lever`, limit 620.4/1300). Anything that colours CAD by product name will merge the two pins, and the two rows use different steel limits for the same dowel.
2. With `include_hand_rows=True`, the "Trigger plates and pivot pins" group still gives TWIN-4's old reason ("not sized until TRIG-HW / CAD…"), although TWIN-12 now has trigger pin rows. TWIN-12's `no_model` list should replace that reason.
3. The handoff says MidPlate2 shows up as its own grey entry, but `covers` lists the MidPlate2 pattern. One of the two statements needs correcting.
4. `body_plate_pivot_bore_bearing` puts the whole pin load on the 2 mm OutPlateV2 as uniform bearing and ignores the pressure the cantilever moment adds at the edge. With u 0.24 there is plenty of room, but it is not a bound.
5. The crank pin's 0.94 depends on two things: buying through-hardened dowels (the BOM should name ISO 8734), and the supports being taken 0.5 mm into the lever bores. The handoff already says both.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "'^3x27 Dowel$' is now matched by the carriage row (carriage_pin_bending, allowable 500) and the crank pin rows (part lever, allowable 620.4/1300): colouring by product name merges two pins, and the two rows use different steel allowables for the same dowel.",
    "parts_without_model(include_hand_rows=True): the 'Trigger plates and pivot pins' group keeps TWIN-4's stale reason ('not sized until TRIG-HW / CAD'); TWIN-12 has trigger pin rows now, so its no_model reason should replace it.",
    "The handoff says MidPlate2 appears as its own grey entry, while rows_hand.json 'covers' lists the MidPlate2 pattern; one of the two should be corrected.",
    "body_plate_pivot_bore_bearing treats the cantilevered pivot pin as uniform bearing on the 2 mm OutPlateV2 alone; the edge pressure from the moment is not included (u 0.24, margin is large, but it is not a bound).",
    "The crank pin's 0.937 (E 40, CAD library steel, supports 0.5 mm into the lever bores) is correctly flagged; the coordinator should get ISO 8734 through-hardened dowels named on the BOM (u 0.447)."
  ],
  "summary": "Re-ran p2_pick: C 564.53 N (worst over the stroke), hand 92.36 N and K_uneven 1.1 match; crank pin k 0.9007 re-derived from the TZE faces (±8 span, 12.9 stack; the 0.5 mm offset gives 0.897) with u 0.937 at E 40; spot checks of the midarm, lever and pivot pin rows, the grey list and the recorded facts all agree; midarm/lever scans unchanged when the step is halved; no protected files or tests touched. PASS-WITH-NOTES: the crank pin above 0.77 is a real result, correctly flagged; the notes are bookkeeping."
}
```
