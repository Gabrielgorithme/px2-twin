Removed from the queue by Gabriel 12-20 ~11:30 ('Remove cut-ready from the queue'); kept for reference.

# CUT-READY: which parts are final and safe to cut (paper, no SolidWorks)

Gabriel starts cutting next week at the earliest. Once the CAD tasks queued on 12-14 are merged, give him one page:
- every machined or printed part of the bow, one row each: final (no merged or queued task changes it any more) or
  "waits for <task>", with the date of its last CAD change and the merged task that made it;
- whether the shopping list and Excel on main match the CAD (part numbers, quantities);
- anything a merged handoff left open that affects cutting a part (a failing spot, a card, a "check before cutting").
Read the handoffs, QUEUE.json, state.json and the CAD exports; no SolidWorks, no FE. Copy the page to
C:\Users\gabri\OneDrive\PX2\CUT_READY.md. Hand in docs/handoffs/CUT-READY.md.

## Coordinator note (12-18, stale geometry)
- Depends on CAD-STALE and CAD-RESYNC-AUTO (`docs/incident_stale_geom/REPORT.md`). Run CAD-STALE's stale command on
  the day: the page is ready only when its list is empty, or each entry is explained (why it does not affect a part
  to be cut). Put the list, or "empty" with the command's date, on the page.

## Coordinator note (12-19, the approved sear stop)
- Its 12-14 scope must now cover the **printed parts** too, the new StopBlock98A (Flexfill 98A) with the NutStopSleeve
  and the PETG spacers, and the new BackerBar7075 (2.5 mm 7075) and the stock SearSpring (Gabriel 12-19 ~20:55,
  `run2/lock/7_order_and_later.md`).
- The before-cutting checklist carries SEAR-CAD's **Part D items 7-10** (handoff session 21: 98A reel coupon E_c
  40.3-200 MPa, kitchen-scale spring check, block/backer fit, first 20 shots), each with its status, and SEAR-MARGIN's
  outcome (whether a geometry change removes the need for items 7 and 8).
- Now also waits for MARGIN-SWEEP, FE-SEAR-1219, FE-PLATES-1219, TWIN-SEAR-1219, HW-LIST5, SEAR-ASM and SEAR-MARGIN.
