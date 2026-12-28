# Audit HANDLE-MILL-PLAN #1 — PASS-WITH-NOTES
Run 2, 2026-12-28T16:14:09+01:00, branch `run2/HANDLE-MILL-PLAN`.

The previous blocker is resolved, and I found no new blocker in the changes made since.

- **Screw reach:** `screws.py` reproduces the reach table with no change to `screws.json`. By hand, a flat-ended screw threaded right to its tip reaches the notch floor, 3.4 to 3.6 mm from the pin's axis. That puts it 0.4 to 0.6 mm into the notch in all six holes, and nothing stands out of the link.
- **Screw sizes:** the flat-end widths and length tolerances match a published ISO 4026 table, and M2.5 x 3 and x 5 are listed sizes. I saw them listed in stainless; I could not confirm black 45H stock in those lengths.
- **Long link stress:** the model cuts the thread groove down to the bore at the hole with the peak. `fe.json` gives 368 and 362 MPa, u 0.80. Scaling the M3 result (433 MPa) by the metal left beside the hole (2.0 against 2.5 mm) gives about 350 MPa, which agrees.
- **Short link stress:** 325 and 328 MPa, u 0.71.
- **Other checks:** no protected file is touched. Both final half meshes are closed.

One practical point stays open. The long link's handle-end hole is 9.1 to 10.9 mm deep. A common M2.5 tap has about 9 mm of thread and a 2.8 mm shank, so it may jam before it cuts through. This can be fixed at the outer end of the hole, so I made it a follow-up.

Sources: [Würth DIN 352 tap M2.5](https://eshop.wuerth.de/Manual-screw-tap-taper-tap-HSS-DIN-352-HNDTAP-TAP-DIN352-HSS-M25/06401%20%2025.sku/en/US/EUR/), [Westfield ISO 4026 table](https://westfieldfasteners.co.uk/Standards/ScrewBolt-GrubFlat-M.pdf), [Westfield M2.5 set screws](https://www.westfieldfasteners.co.uk/A2-ScrewBolt-GrubFlat-M2.5.html)

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "HANDLE-EASY-CAD, long links, handle-end M2.5 hole (9.1 to 10.9 mm deep, tap told to run 2 to 3 mm into the bore, CHANGES.md 6): a common M2.5 hand tap has about 9 mm of thread and a 2.8 mm shank (Wuerth DIN 352), wider than the 2.5 hole, so without a long neck it stops before full thread reaches the bore and the M2.5x5 would not get into the notch. T04's tap length is not checked. Before drawing, either open the outer part of the hole to 2.9-3.0 down to just above the lock screw (its top sits 2.9 to 4.0 below the outside on the axis) and check that spot's stress, or specify a necked tap with at least 14 mm reach. Check the short link's bow-end M3 hole (7.1 to 9.8 deep) the same way."},
    {"severity": "follow_up", "text": "The grip halves' stop edge (R0.5, left u 0.77, right 0.69) still has one density each. Keep the condition in CHANGES.md: HANDLE-EASY-CAD must read both second meshes, and repeat them on the saved parts, before the halves are accepted."},
    {"severity": "info", "text": "The hold estimate (362 N against 234 N) treats the screw end as a square 1.25 wide edge on the notch wall. The real end has a 45 degree chamfer about 0.5 high, so the wall bears on the cone and the pin can shift slightly more than 0.3. The tight bore and threadlocker are not counted, so this does not change the choice."},
    {"severity": "info", "text": "screws.py: the SPOT comment still says 3.2 wide start spot; it is 2.7 for the M2.5."},
    {"severity": "info", "text": "M2.5x3 and M2.5x5 flat set screws were seen listed in stainless; stock of black 45H in those lengths was not confirmed. The hold calculation excludes stainless, so check the grade when buying."}
  ],
  "summary": "Round 2: the dog-point blocker is fixed. screws.py re-run with an identical result, hand check gives 0.4 to 0.6 mm in the notch in all six holes, and screw dimensions match a published ISO 4026 table. Long link re-solved with M2.5 threaded to the bore, 368/362 MPa u 0.80, consistent with a net-section scaling from the M3 case (about 350 MPa); recorded facts match fe.json and screws.json. Pass, with the M2.5 tap's reach in the deep hole as a follow-up."
}
```
