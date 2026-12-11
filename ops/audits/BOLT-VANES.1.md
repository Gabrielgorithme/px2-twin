# Audit BOLT-VANES #1 — PASS-WITH-NOTES
Run 2, 2026-12-11T18:21:03+01:00, branch `run2/BOLT-VANES`.

I'm passing BOLT-VANES with notes. Nothing I found would produce a wrong part, a wrong number or an unsafe mechanism.

**Twin**
- **Masses and lengths:** I recomputed them from `design.py` for the three bolts. Complete masses come out at 154.0 / 250.1 / 399.9 gr with rods of 180.7 / 191.9 / 178.1 mm, and the fletch is 0.871 g. A hand count (three 192 mm² trapezoids × 0.8 × 1.24 g/cm³ + CA, plus a 180° saddle) also gives 0.871 g.
- **Barrowman margin, done by hand for B154:** centre of mass at FOC −1.82 %, centre of pressure about 119.7 mm from the tip, centre of mass 93.6 mm from the tip, so about 5.2 cal / 14.4 % L. The code gives 5.15 / 14.3, and BOLT-WING's table is 5.13 / 14.2. The 3-fin factor of 1.5 per plane, the fin sweep terms and the body-interference factor are all right.
- **Tests:** the new `bolt_static_margin` check is WARN-only, and its test shows it does WARN when the vanes are cut to 2 mm. No existing threshold or assertion was changed. `rail.py` was changed but its tests aren't in the targeted list, so I ran `test_rail.py` myself: all passed.
- **Protected files:** nothing changed under `run2/`, `ops/`, `CLAUDE.md`, `.gitattributes` or `docs/established/`.

**CAD (read-only in SolidWorks, nothing saved)**
- **State:** PX2 is open in Load, unmodified since its last save, with no What's Wrong. `BoltFletch` and `Bolt_B250` show no feature errors, no under-defined sketches, and the three configurations are there.
- **Mass properties:** `BoltFletch` is 556.1 mm³ / 0.690 g PLA. `Bolt_B250` in its B250 configuration is 15.328 g Ti.
- **Placement:** both parts are fixed at B(−181.635, 0, 25.5546), pitched 0.003043 (0.1743°).
- **Static gaps:** I re-measured all four with `ClosestDistance` and they match the log exactly: BoltHoldArm 2.133, BoltGuide 3.236, NutV2 26.773, string 7.127.
- **Swept BoltGuide gap:** I didn't re-run the sweep. A hand check agrees with the claimed 1.716: the saddle flat sits 3.553 above the trough line, the wall top 1.84, so the gap is 1.713.
- **NutV2 swept circle:** gives 21.54, which supports the "≥ 21.5" claim.
- **Files:** both backup zips, both STEP files, the change log and the snapshot are present.

**Notes (none block)**
1. **D8 departs from the spec.** The spec said a failed gap stops the task with `needs_human`; instead the builder trimmed the saddle flat 1.0 above the axis. That raises the BoltGuide gap from 0.663 to 1.716 and moves no vane. Section 0 allows this because it adds margin, so I accept it, but Gabriel should know it was decided without him.
2. **Twin and CAD saddles now differ (D9).** The twin keeps BOLT-WING's half-shell saddle at 0.871 g, while the CAD fletch is about 0.75 g with CA. A bolt built to the twin's rod lengths comes out about 0.12 g light: 1.2 % for B154, inside the 2 % mass check. The twin also still draws the saddle down to axis height. A follow-up could align them.
3. **The assembly instruction is over-restrictive.** The trimmed saddle is less than half a shell: the rod is only 4.58 wide at the cut, under the 4.69 opening. So it can simply be set onto the shaft from above. "Slide on over the tip" in the change log and on the print sheet still works.
4. **One recorded fact is half-labelled.** "+0.06 g CA" sits under "measured, CAD", but the CA figure is assumed. Only the 0.690 g PLA is a CAD reading.
5. **The drawn bolt sits in the wrong place in the twin.** It is 1.5 mm behind and 0.55 mm below the design pose, so the drawn vane trailing edge is 0.665 ahead of the BoltHoldArm instead of 2.17. This was there before the branch; the builder reported it, and it needs a follow-up.
6. **`docs/cad/BOLT-WING/options.py` now counts the vanes twice if re-run.** `Bolt.mass_g()` and `com_from_rear()` now include the fletch. It's an archival script, so nothing live is affected.
7. **The BoltGuide gap is closest to its minimum** (0.216 above 1.5). It's a vertical gap measured without the guide's edge break, so it's fine as built, but it's the gap to watch if the bolt's rest height changes.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "D8 departs from the spec's 'failed gap -> needs_human': the saddle was trimmed flat 1.0 above the axis (BoltGuide 0.663 -> 1.716) instead. Accepted under section 0 because it adds margin and moves no vane; flag it to Gabriel.",
    "D9: the twin keeps BOLT-WING's half-shell saddle (0.871 g fletch) while the CAD fletch is ~0.75 g with CA, so a bolt built to the twin's rod lengths is ~0.12 g light (1.2 % of B154, inside the 2 % mass check), and the twin still draws the saddle to axis height. Follow-up idea: align the twin to the CAD saddle.",
    "The trimmed saddle is less than half a shell (rod chord 4.58 at the cut < 4.69 opening), so it can be set onto the shaft from above; 'slide on over the tip' in the change log and print sheet is over-restrictive but still works.",
    "Recorded fact 'BoltFletch 556.1 mm3 / 0.690 g, plus about 0.06 g CA (measured, CAD)': the CA figure is assumed, not a CAD reading; label it so.",
    "Pre-existing, reported by the builder: the twin draws the bolt 1.5 mm behind and 0.55 mm below the design pose, so the drawn vane TE sits 0.665 ahead of the BoltHoldArm instead of 2.17. Needs a follow-up on the display pose.",
    "docs/cad/BOLT-WING/options.py now counts the vanes twice if re-run (Bolt.mass_g/com_from_rear include the fletch); archival script, nothing live is affected.",
    "BoltGuide swept gap 1.716 has the least margin (0.216 over 1.5) and is measured without the guide's edge break; fine as built, watch it if the bolt's rest height changes."
  ],
  "summary": "Hand-checked fletch mass (0.871 g), complete-bolt masses and the B154 Barrowman margin (~5.2 cal / 14.4 % L vs code 5.15 / 14.3); confirmed the WARN-only check and no weakened tests (ran test_rail.py, which the targeted list leaves out: passed). In SolidWorks: zero rebuild errors, fully defined sketches, parts fixed at the stated pose, the four static gaps re-measured identical, swept BoltGuide gap hand-checked (1.713); backups, STEP and snapshot present. PASS-WITH-NOTES."
}
```
