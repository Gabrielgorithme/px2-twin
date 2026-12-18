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
