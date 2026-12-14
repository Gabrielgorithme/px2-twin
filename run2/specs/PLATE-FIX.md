# PLATE-FIX: every plate to 7075-T6 in the CAD, plate verdicts re-judged, sharp corners at the real tool radius

Rewritten 12-14 17:45. Gabriel 12-14: "all plates were always 7075 in my mind, and they have the darker shade
corresponding in CAD too." (DESIGN_LOCK: all plates 7075-T6.) The old plan (OutPlateV2 to 7075 because it failed at
6061: 278 MPa against 276 at E37, docs/handoffs/FE-MOVE3.md) becomes part of this.

1. **Materials.** List every plate part in A. Slider and the frame (names with Plate, and their mirrors) with its CAD
   material today. Set each to 7075-T6 (the project's card), keep his appearance (the darker shade). Backup zip checked
   before the first save; mem_guard before saves; zero rebuild errors. Twin re-read (masses: 2810 vs 2700 kg/m³).
2. **Re-judge every plate verdict at 7075** (Sy 503, fatigue at 25 000 cycles, design case E37): FE-MOVE3's outer and
   mid plates, FE-COCK, FE-HANDLE, and any other handoff that judged a plate at 6061. One table: part, spot, stress,
   old allowable and margin, new allowable and margin, source. No re-solve unless a result was only ever computed for
   6061-specific behaviour.
3. **Sharp corners at the real tool radius** (Gabriel 12-14, "Yeah" to the corner re-check). Three spots where the FE
   kept rising with mesh refinement because the CAD corner is sharp: the PlateSliderV3_M window corner (FE-COCK, 440 →
   517 MPa), OutPlateV2's sharp inner corner (IDEAS.md), and the riser's rear end under the RearLimbHolder butt lip
   (FE-RISER, 369 → 984 MPa). On a scratch copy under C:\PX2work, give each corner the radius his tools will really
   leave (his end mills: 0.2 / 0.5 / 0.75 corner radius; the biggest that fits the feature, said which) and re-solve
   (Winder until 12-15 17:00). For the riser, first check whether the holder really bears on that corner in the
   assembly. Report the converged stress and margin at 7075. If a radius should go into his CAD, say which and where;
   apply it only if it's a plain fillet on an inside corner his tool leaves anyway.
Hand in docs/handoffs/PLATE-FIX.md, plain summary first, then ## Decisions.
