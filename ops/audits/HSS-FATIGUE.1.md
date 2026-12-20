# Audit HSS-FATIGUE #1 — PASS-WITH-NOTES
Run 2, 2026-12-20T21:59:15+01:00, branch `run2/HSS-FATIGUE`.

**Verdict: PASS-WITH-NOTES.** Nothing in the branch would give a wrong part, a wrong number or an unsafe mechanism.

**HSS backer flat**
- **Source figures:** I read page 47 of the cited Kashi 2018 paper myself. The values the builder took from the figures are right:
  - Fig. 5 is plotted in maximum stress. The uncoated SKH51 line starts at about 1300 MPa at 5×10⁴ cycles and runs out at about 1150 MPa; there is a point at about 1310 MPa near 2.5×10⁴.
  - Fig. 4 shows the static bend strength at about 3500 MPa.
  - The text says the high-cycle range is 5×10⁴ to 10⁷ cycles.
- **Allowable:** I recomputed it by hand and got the same numbers.
  - Surface factor 1.58 × 3505^-0.085 = 0.790, so 1300 × 0.79 = 1026 MPa at R 0.1.
  - Goodman to R 0 gives 951.7 MPa and SWT gives 973.6 MPa; the lower one, 951.6, is used.
  - u at 408 N is 702.3 / 951.6 = 0.738, under 0.85.
- **Stresses:** 702.3 MPa (key 29c80034f662362b) and 923.6 MPa (key 82eac70acb655e4d) are in `docs/sear_backer/fe_rows.json` exactly as the effort rows say.

**Slot edge, my own sanity check**
- On the worse side the wall forces are 405 N on the end wall and 577 N on the back wall, a combined 705 N. The other side gives 436 N.
- 705 + 436 = 1141 N, which matches the 1140.9 N block force. The per-wall forces add up, so the average bearing figures built on them hold, whatever the mesh does at the peak.
- The table values match `slot_table.json`.

**Gabriel's slot decision:** his choice ("T-bone slot, judge on average") is recorded in main's `run2/lock/7_order_and_later.md` at line 148. The SLOT-TBONE spec takes over the CAD edit and the 408 N T-bone solve.

**Diff:** no file under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` was changed. The test edits are one added allowable (951.6) and the one Sear look value, which the second audit allowed. I did not re-run the tests.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "T-bone slot, average bearing: in the T-bone case the back wall carries more than the end wall (minus side 129.1 MPa, u 0.28, against 113.0 MPa, u 0.25). The first line and the verdict quote only the end wall's 0.25. Gabriel's measure names the end wall and both pass, but SLOT-TBONE should report both walls.",
    "The slot's 408 N case at the converged density was not run here (s408_h080 queued, T-bone 408 N handed to SLOT-TBONE by the coordinator's spec). The 408 N slot numbers are force-ratio estimates (x0.759), correctly labelled as such.",
    "The slot-edge peak von Mises is not converged within 5 % (minus side -10.8 % from h 0.16 to 0.08). It does not matter for the verdict now that Gabriel judges the row on average bearing from the plate reactions, which do not depend on the mesh. The handoff says so.",
    "Shigley's surface-factor fit (ka = 1.58 Sut^-0.085) is used at Sut 3505 MPa, well beyond the strengths the fit was made from. Even the 90 % reliability case in the sensitivity table still passes (u 0.825), so this is a note.",
    "No buy option with a stated grade and HRC could be verified (listing pages answered 503). M2 is assumed, the weakest plausible grade, and said so. A strip softer than ~63 HRC would lower the allowable by a few percent; that is not quantified.",
    "Checked the figure values in Kashi 2018 p. 47 myself (Fig. 5: SKH51 high-cycle line ~1300 MPa sigma_max at 5e4, ~1310 at ~2.5e4, runout ~1150; Fig. 4: static bend ~3500 MPa). They match the handoff."
  ],
  "summary": "Recomputed the HSS allowable by hand (ka 0.790, Goodman 951.7 / SWT 973.6, u 0.738) and read the source's figures on page 47 myself; checked the FE stresses and keys against SEAR-BACKER's file, the slot wall forces against the block force (705 + 436 = 1141 N), Gabriel's T-bone decision in main's lock, and the diff (no protected files, test edits authorised). PASS-WITH-NOTES: only notes, mainly the T-bone back wall's 0.28 being above the end wall's quoted 0.25 and the 408 N slot values being estimates handed to SLOT-TBONE."
}
```
