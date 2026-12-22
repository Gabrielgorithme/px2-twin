# TENSIONER-CORNER: change log of Gabriel's CAD (2026-12-22, 04:03-04:05)

Backup: `C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2026-12-22_TENSIONER-CORNER_run2.zip` (the three parts inside it
have the "before" hashes below, checked). Scripts: `edit.py`, `nose.py`. Read-back: `readback.json`. Part frame, mm.

| File (`Components/`) | Edit | Volume mm3 (CAD) | SHA-256 before | after |
|---|---|---|---|---|
| Tensioner.SLDPRT | `Sketch6` D12 (rear corner radius) 2.0 -> 3.0; new last feature `Fillet_RearCornerEdge`, R1.5, 12 edges (6 per side), no tangent propagation | 19 773.596 -> 19 766.036 | 05578259ecd9... | b286aa92291e... |
| HandleLeft.SLDPRT | new last feature `Cut_TensionerCornerRelief`: 1.0 mm x 45 deg break of the nose's inner edge, sketch `Sk_TensionerCornerRelief` fully defined | 62 601.163 -> 62 599.521 | 24df2a2373f2... | 7f49be328a89... |
| HandleRight.SLDPRT | the same, mirrored | 60 572.442 -> 60 570.769 | d326046cd2b4... | d9c9ab02bbbf... |

- 307 SolidWorks and STEP files hashed before and after (outside `_archive*`, `_backups`, `Handoff*`): only these three
  changed. No assembly was saved.
- Reopened from disk: one body each, 0 rebuild errors. `inventory_diff`: Tensioner "concave R2.000 faces 2 -> 0" (they are
  R3 now), handles nothing. `Fillet25` (R3.5), the knob slot and the wing's features keep their dimensions. The new edge
  round trims the rear end of Fillet25's face, whose lower border it rounds.
- `part_check`: no under-defined sketch in Tensioner or HandleLeft; HandleRight's `Sketch19` was already under-defined.
- `flat_mill_check` (Tensioner copy, axis y): no FAIL at the edited corner. The 9 FAILs are the old R12 scoop and R1.5 root
  fillets, which need a ball or corner-radius cutter as before.
- Interference in PX2, Load and Preload, Tensioner and both handles against everything, before and after: no new overlap
  with a real part. `HandleStock-1` (hidden reference body the handles are derived from, not a made part) now shows
  0.036 mm3 with the Tensioner because it has no nose break. In Preload `M4x30-5` / the MidPlate2 pair reads 0.0003 mm3
  after and nothing above 0.0001 before; neither part was edited, so it is read as detection noise.
- **SolidWorks crashed once (04:01)** while creating the fillet on the Tensioner with `A. Handles` open. Nothing had been
  saved (307 hashes identical). The watchdog restarted it; the Tensioner was then edited alone and it worked.
- `docs/fe/inputs/Tensioner_2026-12-22.step`: exported after the save; 210 faces, all equal to the solved copy's (difference 0.0).
