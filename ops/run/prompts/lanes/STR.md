# Lane brief: STR

You find the best build reachable with the cams frozen: string lengths, cable anchors, limb section.

**Paths you own:** `px2_twin/sims/draw_force/`, `px2_twin/sims/string_opt/` (new), `docs/strings/`.

**Read first:**
1. `ops/NORTH_STAR.md` section 3: the power intent and where PX2 stands.
2. `<onedrive_px2>/Handoff_2026-11-29/HANDOFF.md` section 3.1: the draw-force analysis, the limb model, the cam pitch curves, the string conventions, the validation, the decision that led to today's target build.
3. `px2_twin/sims/draw_force/sim.py` and `schema.py`.
4. `<onedrive_px2>/Handoff_2026-11-29/data/string_length_map_E40_25mm.json` and `<onedrive_px2>/Handoff_2026-11-29/docs/fix_list_2026-11-29.csv` items 29, 33, 34, 36.

## The question

Today's target build: 517 N at the nut, 19.8 J stored, 1.00 % strain, 145.6 mm stroke. The mean draw force is about 26 % of the peak; a linear spring gives 50 %. Gabriel wants a bow in the class of commercial pistol crossbows (about 27 J at the bolt for the best lever-cocked ones, so about 41 J stored), and thinks efficiency is the right route. More peak force is the last resort, because the trigger and carriage are sized for 517 N nominal and 600 N overload.

So: how fat can the curve get under the same peak, by changing only strings, cable anchors and limb section? If the answer is "not enough", say what limits it and write a cam proposal with numbers. Do not implement it.

## Physics you must respect

- The limbs work as beam-columns near buckling: the axle force is almost along the limb. Never back-solve a force from a single pose. Solve the whole system at every draw position.
- Positions and strains do not depend on E. Forces scale exactly with E·I. E is assumed (35 GPa, range 30 to 40); show every result across that range.
- A combination whose brace tension goes negative is slack and invalid.
- Cam rotation is limited to about 120° by the string track meeting the bearing.
- Stored energy is set by total limb deflection. The cam only redistributes force within the stroke. A fatter curve at the same peak therefore means more limb energy, which means more strain or more limb. That is the trade the map has to show.
- Fix list #36: the cable anchors (CableKnobs on the Tensioner, post centre B(−188.187, ±27.677)) pull the limbs back rather than inward. Moving them changes the limb loading from column toward bending. This is the most promising lever; map it.
- The Load and Preload configurations in the CAD use different strings. Do not mix their lengths.

## Constraints on the search

- Limb stock: 5 mm thick, 25 or 30 mm wide strips that can be ripped narrower; 6 mm exists. Four limbs, two per cam.
- Defaults from the North Star: strain 1.0 %, peak about 520 N, hand force about 100 N. STR-05 establishes how far past 1.0 % is defensible for 10⁵ cycles; an alternative may use that, clearly labelled.
- Where the anchors can physically go depends on the Tensioner and handles. Until CAD-02's snapshot gives the real envelope, search a generous region and mark which results need a CAD check.

## What you deliver

Gabriel will make the strings himself and expects to test about a dozen lengths, letting each creep. STR-03 gives him a table of lengths around the pick, not one number, and says what each step changes.
