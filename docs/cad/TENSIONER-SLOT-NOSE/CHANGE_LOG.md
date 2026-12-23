# TENSIONER-SLOT-NOSE: change log of Gabriel's CAD (2026-12-22, 12:07)

Backup: `C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2026-12-22_BOLTGUIDE-WALLS_run2.zip` (its `Components/Tensioner.SLDPRT`
has the "before" hash below, checked). Scripts: `edit.py` (the edit), `copies.py` (study copies), `assembly_check.py`.
Read-back: `readback.json`. Part frame, mm.

| File (`Components/`) | Edit | Volume mm3 (CAD) | Mass g | SHA-256 before | after |
|---|---|---|---|---|---|
| Tensioner.SLDPRT | `Sketch10` D2 (outer radius round the knob slot's end) 7.45 -> 10.0; no new feature | 19 766.036 -> 21 310.371 | 55.54 -> 59.88 | b286aa92291e... | 02bd291f2461... |

- What follows by his own sketch relations: the wall round the slot's end 4.40 -> 6.95 mm, the outer side wall by the same 2.55 mm
  (the second arc is tied equal to D2), and the leg's forward edge, which turns about its fixed lower end (x 51.987, y 17.08).
  `Sketch6` is tied to that edge, so the plate's forward edge between y 13.8 and 17 moves back by at most 0.3 mm.
- Unchanged: the knob slot (its 18 wall faces are identical, difference 0.0), the rear corner R3 + R1.5, `Fillet25` R3.5, root fillets R1.5.
- 303 SolidWorks and STEP files hashed before and after (outside `_archive*`, `_backups`, `Handoff*`): only this one changed.
- Reopened from disk: one body, 0 rebuild errors, no under-defined sketch. `inventory_diff`: "convex R7.450 faces 4 -> 0" (R10 now).
- `flat_mill_check` (axis y): the same FAILs as before the edit (R12 scoop, R1.5 root fillets: ball or corner-radius cutter), none new.
  The nose is the same outside contour with a larger radius: same set-up, same cutters.
- PX2, Load and Preload (`assembly_check.py`, before and after): no overlap changed, cable to Tensioner 0.52 mm as before.
  PX2 was closed without saving.
- `docs/fe/inputs/Tensioner_2026-12-22_nose.step`: exported after the save; 210 faces, equal to the solved copy's (difference 0.0).
- **SolidWorks crashed once (11:22)**, on a scratch copy: `fillet_reapply`'s edge-by-edge repair of `Chamfer1`. His file was not open
  (hash checked); the watchdog restarted SolidWorks. Setting the value once on a freshly opened file needs no repair at all, and that is
  what `edit.py` does.
