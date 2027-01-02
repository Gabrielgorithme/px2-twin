# Audit KNOB-SCREW-SHOP #1 — PASS-WITH-NOTES
Run 2, 2027-01-02T02:29:26+01:00, branch `run2/KNOB-SCREW-SHOP`.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Bring the hand check's text in line with the DIN 7991 screw now on the list: docs/strings/BUILD_STRINGS.md section 6 (line 109) and docs/dryfire/knob_b/README.md step 1 still say r is 0 to 0.5, and the README says the blind end is safe by its dimensions. With this head r is 0.45 to 0.55 at k 3.3 and 0.65 to 0.75 at k 3.1, where the blind end can be 0.14 short (computed with thread.py). The rule gap <= 4.5 - r still catches it, but Gabriel would read a normal screw as out of range. The string sheet should also say what to do when the point has reached the end of the thread: tap closer to the floor, as the README says, not change the screw. SHOPPING_LIST.md sends him straight to the Marleva spare if the first four fail, whichever end stopped them, so it should say the same."},
    {"severity": "info", "text": "Third fact to record is too strong as worded: the 0.06 mm of blind-end spare is not the worst case, it holds only for a full 3.3 mm head. Record it as: 'A DIN 7991 head of k 3.3 sits 0.45 to 0.55 mm inside the knob's bar and leaves 0.06 mm of spare at the blind end at the other worst tolerances; at k 3.1 it is 0.14 short, which the hand check catches'. The handoff already had the 3.1 case further down; its Result line and table now say it too (audit fix df588f714)."},
    {"severity": "info", "text": "Not re-read in this audit: the bricovis page, the zinc Marleva page and the pages left out. None of them feeds P59 or the spare."}
  ],
  "summary": "Opened both shop pages, the P59 data sheet and ISO 10642:2019 Figure 1b: class, full thread, length, head sizes, prices and a <= 2P match the handoff. Re-ran thread.py's stack for both heads, re-added order H from the CSV (21.18), and confirmed the diff touches only the handoff and three procurement files.\nPASS-WITH-NOTES: the page, the spare and the least-likely-to-jam answer are all there, and nothing in the files shows an order. One text-only audit fix committed (df588f714, 2 lines of the handoff): the 0.06 mm blind-end spare holds only for a full 3.3 head."
}
```
