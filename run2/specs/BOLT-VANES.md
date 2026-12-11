# Spec for BOLT-VANES: put BOLT-WING's option A on the bolt, in the twin and the CAD (Gabriel 12-11, "Yes, queue it")

Added 2026-12-11 by the coordinator. Work from BOLT-WING's study (`docs/handoffs/BOLT-WING.md`, section 4, items 1–8)
and its scripts (`docs/cad/BOLT-WING/`):
- three printed PLA vanes at 0° and ±60°;
- 8 high, 36 root chord, 12 tip chord, 0.8 thick;
- on a half-shell saddle, trailing edge at ξ 29.

**Mass target (DESIGN_LOCK section 2, "Bolts", coordinator 12-11 under section 0):** 154 / 250 / 400 gr is the
**complete bolt including the vanes**. `length_for_mass` gives the rod net of the vanes (BOLT-WING: 180.7 / 191.9 / 178.1),
so the twin's speed rows do not change.

## Twin (items 1–6)
- `px2_twin/sims/bolt/bolts_v1.json`: a `vanes` block, `assumed`, citing BOLT-WING.
- `px2_twin/sims/bolt/design.py`:
  - mass, volumes and centre of mass include the vanes and saddle;
  - `length_for_mass` nets them out;
  - FOC is reported with the vanes;
  - a Barrowman static-margin output, as `options.py`, labelled `assumed`.
- `px2_twin/sims/bolt/sim.py` rows: the vane mass and the margin, plus a WARN-only check `bolt_static_margin ≥ 2 cal
  and ≥ 10 % L`. The criterion is `assumed`; it is a new WARN, not a changed threshold.
  - The pinned masses and lengths in `test_sim.py` change deliberately because of the mass-target decision above.
  - Quote that decision in the commit message.
  - No other test assertion changes.
- `run_info`: pass the vanes through. `shot.js` `buildBolt`: three thin trapezoids and the saddle in the bolt's local
  frame. Check vane tip positions in frame B at the latch and at exit, with numbers.
- `cycle_smooth.py`: widen the bolt's swept envelope in the upper half if it is used as one.
- Look lock (DESIGN_LOCK section 1): the vanes are part of the design now, so drawing them is a correction. Nothing else
  changes.

## CAD (items 7–8, `needs_sw`, DESIGN_LOCK section 6 in full)
- New parts, with no other part edited:
  - `BoltFletch.SLDPRT`: saddle and three vanes, PLA;
  - `Bolt_B250.SLDPRT`: the BAL-08 rod in Ti-6Al-4V, with the length from the twin item and configurations for
    B154 / B400.
- Insert both in `PX2` Load at the seated pose: rear face at the latch, tang vertical, saddle at ξ 29.
- Interference against every part in Load. Confirm these gaps:
  - BoltHoldArm ≥ 2.0;
  - NutV2 ≥ 20;
  - string ≥ 4.0 at the latch;
  - BoltGuide ≥ 1.5.
  A gap that fails stops the task with `needs_human` and the numbers. Do not move the vane on your own.
- Fully defined design-intent sketches, zero rebuild errors, backup first.
- A one-page print-and-glue sheet for the saddle: bore Ø5.1, a stop gauge at ξ 29, top vane on the tang flats.
- New snapshot; `docs/cad/BOLT-VANES.md`.

## Acceptance
- Twin: bolt masses, margins and vane geometry match BOLT-WING's tables (state any difference), the WARN check works,
  and the vane tip positions are checked with numbers.
- CAD: the two parts are drawn and inserted, the four gaps are confirmed, and the print sheet is done.
- `docs/handoffs/BOLT-VANES.md` with `## Decisions`.
- Item 9 (Gabriel's paper-tune or 10 m group) stays his, and is listed in the handoff.
