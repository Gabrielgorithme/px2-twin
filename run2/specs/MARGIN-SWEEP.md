# MARGIN-SWEEP: every part near its limit, with a geometry fix that gives it margin

Added 2026-12-19 by the coordinator. Tier 2, `needs_sw` (read-back only), after CAD-STALE (so it works on fresh
geometry).

**Gabriel, 12-19:** "I don't see a point in having a part barely shave it's limit when there could be a fillet added or
whatever that give us margin." Asked whether to queue a sweep listing every part near its limit with a proposed fix:
"Yes. Cheap fixes will be queued instantly, more involved ones will have to be checked by me."

## Goal
List every structural or functional check on the crossbow's parts whose **utilisation is >= 0.90** of its limit, and
for each one propose a geometry fix that brings it comfortably under: a fillet, a corner radius, a chamfer, a small
local thickness, a larger contact area. Classify each fix CHEAP or INVOLVED (below). CHEAP fixes are pre-approved by
Gabriel's quote above and become queue tasks; INVOLVED fixes go to him on one card.

Keep it hobby-proportionate (Gabriel 12-18: "keep in mind this is a *hobby* project not a nasa spacecraft"). No
re-analysis of parts whose margins are comfortable; the work is the rows already near the line.

## How utilisation is counted here
The project reports a check in two ways. Use one number, `u`, in the report, and keep the source's own number next to it.
- `u = demand / limit` (stress / allowable, force / hard limit, strain / limit). `px2_twin/effort/rows.json` reports this
  directly (`u = stress / allowable`).
- Tables that report a **margin** = limit / demand (or a safety factor) give `u = 1 / margin`. Examples:
  `docs/e37_switch/verdicts.md`, `docs/bolt/bolt_190/rows.md` (classes PASS / TIGHT / FAIL), the shopping-list bearing
  and screw rows. A margin of 1.111 or less is `u >= 0.90`.
- A check with a required factor (e.g. "static SF target >= 1.5", a supplier's "static safety >= 3") counts against that
  requirement: `u = required / actual`.
- Use the **design case**: the 190 gr design bolt (BOLT-190, Gabriel 12-17) and the build settings in DESIGN_LOCK. A row
  for a setting the build does not use (e.g. Tensioner knob position (c), Gabriel 12-17 "fine as is") is listed with
  "not the build setting" and gets no fix.
- **Never lower a limit, redefine a check or change a test** (DESIGN_LOCK section 1). The fix moves the geometry, never
  the line.

## Where to look (state the method in the report)
Search, at least: `px2_twin/effort/rows.json` (the twin's effort rows), `docs/bolt/bolt_190/rows.md` (the BOLT-190 row
table, including its failing rows), `docs/e37_switch/verdicts.md`, `docs/procurement/SHOPPING_LIST.md`, the FE results
under `docs/fe/` and the handoffs under `docs/handoffs/` (grep for `margin`, `utilisation`, `u =`, `SF`, `TIGHT`,
`FAIL`, `fatigue`, `wall`, `strain`, `contact`, `clearance`), and the twin's own checks (`px2_twin/core/`, the sims'
reports). The report says which files and patterns were searched, how many rows were read and how many reached
`u >= 0.90`. Where two sources give the same check, take the newest at the design case and name the older one.

Kinds of check in scope: stress, fatigue, wall thickness, strain, contact pressure, bearing/static load, and
clearance-type margins (a gap against its minimum).

**Skip the sear rows:** SEAR-CAD owns the sear, its cheeks and the trigger halves it re-draws. List them in one line
("owned by SEAR-CAD") and propose nothing.

## CAD read-back first
DESIGN_LOCK "CAD read-back first" (Gabriel 12-18): before judging a row, confirm the geometry it used against Gabriel's
**current** CAD. Use CAD-STALE's stale command (and its manifest): a row whose source is stale is re-read from the CAD
by a read-only `needs_sw` read-back (the usual route, `docs/cad/CAD_SYNC.md`), and the report says which rows were
re-read and what changed. **His CAD is read-only in this task**: no file is saved; the inventory of his CAD folder is
the same before and after. A row whose number no longer matches the geometry is marked "stale, re-derived" (with the
re-derived number) or "stale, not re-derived" (with why); it is never reported as a current result.

## The fix and its class
For each row, propose the smallest geometry change that brings `u` to **0.85 or below** (about 15 % margin). Where no
small local change gets there, say what would, and how far the small change gets.

**CHEAP** = all of these hold:
1. One local feature added or enlarged on **one part**: a fillet, a radius, a chamfer, or a local thickness increase
   of 1 mm or less.
2. No change to any mating or interface dimension, hole position, purchased part or assembly.
3. No visible change to the part's look (Gabriel's "looks like I want it to"; DESIGN_LOCK and the twin-look rules). An
   internal fillet or an edge break is fine; a change to an outer styling surface or a silhouette is not. When in doubt,
   INVOLVED.
4. Millable with his tools (DESIGN_LOCK section 6): home-machined 7075 is fine; his end mills and corner radii (R1.1
   default, R0.6 strict minimum); `flat_mill_check` still passes. It stays within the set-ups the part already has: one
   set-up for his aluminium parts, two for LimbClamp, multi-setup for the sear route only (section 7). A fix that adds
   a set-up is INVOLVED.
5. Re-checked: the row itself and every other row on that part still pass after the change (next section).

**INVOLVED** = anything else (a second part, an interface, a bought part, a look change, a new set-up, more than 1 mm,
a material or load change).

Rows with no geometry fix: bought parts (bearings: a different stock part is INVOLVED) and **screws** (Gabriel 12-14:
"just list the screws and I'll take care of it"; list the row and its number, propose no grade or length).

## The re-check
- Re-run the row's own method on a **modified copy** of the geometry (a STEP or working copy, never his file): FE rows
  with `tools/fe` (CalculiX, `docs/fe/CALCULIX.md`), hand rows with the same formula. Label it `simulated` (or the
  label of the source method).
- Where that costs more than about 15 minutes for one row, a stress-concentration estimate (e.g. Peterson Kt for the new
  radius) is allowed as a screening number, labelled `estimate`. The fix task (below) must then confirm it with the
  row's own method before it saves the CAD.
- Check the other rows on the same part with the changed geometry (a fillet that lowers one peak can raise another, or
  cut a wall); a CHEAP fix that breaks another row is INVOLVED.

## CHEAP fixes: proposed tasks (pre-approved)
CHEAP fixes are pre-approved by Gabriel's quote above. This task does **not** edit `run2/QUEUE.json` (run2/ is
read-only for builders): it writes `docs/margin_sweep/proposed_tasks.json`, a list of entries in the shape of
`run2/QUEUE.json` tasks, which the coordinator adds through the normal route. One task per fix, or one per part when
several fixes sit on one part. Each proposed task:
- `needs_sw: true`, tier 2, `mode: "auto"`, `tests` naming `tests/test_line_endings.py` plus the 1 to 3 test files that
  pin the row's number (if any), no folders;
- a spec text (in the JSON or as `docs/margin_sweep/fix_<part>.md`) that says: back up his CAD first
  (`backup_zip`, path in the result block), edit the original sketch or feature (DESIGN_LOCK section 6 and the CAD
  toolbox recipe), confirm the re-check with the row's own method before saving, restore the backup and stop if it
  does not pass, record the before/after `u` and margin in its handoff, and update the source table the row came from;
- acceptance lines with the target (`u <= 0.85` or the number the sweep reached), zero rebuild errors, `inventory_diff`
  explained, `flat_mill_check` passing.

## INVOLVED fixes: one card for Gabriel
One decision card for all INVOLVED fixes, written for a smart non-specialist (`"plain"` first: what is near its limit
and what each fix physically changes on the crossbow). One picture per fix, **before and after**, with both margins
written on it (e.g. "cam H1 root: u 0.98 now, 0.82 with an R2 fillet"), under `docs/margin_sweep/`; the card's
`"picture"` is one PNG (`docs/cards/MARGIN-SWEEP_involved.png`) that puts them side by side. Use the CAD screenshot of
the spot or an outline overlay; no new render for it.

If there are INVOLVED fixes, commit every deliverable first, then end with `"status": "needs_human"` and that card; the
coordinator queues the CHEAP tasks from the committed `proposed_tasks.json` without waiting for his answer. If there
are none, end `"ready"`.

## Deliverables
- `docs/margin_sweep/REPORT.md`: a plain summary first (how many rows near the line, how many CHEAP, how many
  INVOLVED), the search method, then one table: **part | check | u now | proposed fix | u after | CHEAP / INVOLVED |
  source of the number** (file and row id), with the rows skipped and why (sear, not the build setting, screws).
- `docs/margin_sweep/proposed_tasks.json` (may be an empty list).
- One picture of the summary (`docs/margin_sweep/summary.png`): each row's `u` now and after against the 0.90 and 1.00
  lines, light background, plain labels.
- `docs/handoffs/MARGIN-SWEEP.md` with a plain summary first and `## Decisions`.
- Every number labelled `simulated`, `measured`, `estimate` or `assumption`. Never present an estimate as a result.
  Never lower a limit.

## Acceptance
- The report covers every check found at `u >= 0.90` at the design case, with the search method stated (files,
  patterns, rows read, rows kept); the sear rows are skipped and named.
- The geometry behind each row is confirmed against his current CAD (CAD-STALE's stale command or a read-back); his CAD
  folder inventory is unchanged.
- Each CHEAP item has a re-check (the row's own method, or a labelled estimate that its fix task must confirm) and a
  proposed task in `docs/margin_sweep/proposed_tasks.json`; each INVOLVED item has a before/after picture on the card.
- `tests/test_line_endings.py` passes.

## Coordinator note (12-19, the sear stop is settled)
SEAR-CAD's edits are applied (Gabriel 12-19 ~20:55). The line "Skip the sear rows" above no longer covers the new
sear-stop rows: **include** the stop lug (lug root, foot), the BackerBar7075 (bending; hand u 0.84, FE from
FE-PLATES-1219 when merged), the StopBlock98A (strain, energy ratio), the MidPlateV2 backer slot and the SearSpring
(cocking balance, wire stress), from SEAR-CAD's Part C table and the later FE. Rows SEAR-MARGIN is already working on
(cocking margin at the worst corner, stop ratio at soft 98A) are listed with "SEAR-MARGIN" and get no second fix.
