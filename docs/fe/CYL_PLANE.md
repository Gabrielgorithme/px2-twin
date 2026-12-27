# Holds in two sets of axes on one node: what was wrong, and which studies had it (FE-CYL-PLANE, 2026-12-27)

**The fault.** CalculiX keeps one set of axes per node. A bore held as a pin (`fix(..., cyl=...)`) turns its nodes' axes into radial, tangential, axial. If a plain fix shared some of them, its "y" was read as the bore's tangent there. For a bore about y on the mirror plane y = 0, that clamps the part against turning on its pin, and leaves y free on that edge.

**The check.** A lever on a free pin, 100 N at 30 mm, a stop at 20 mm. By hand the stop takes 150 N and the pin 250 N. The old tool gave the stop 79 N and a peak stress of 80 MPa; now the stop takes 150.0 N (simulated, `tools/fe/test_fe.py`). The order of the fixes makes no difference.

**The tool now.**
- Each shared node whose directions would come out wrong gets axes of its own, along the directions really asked for. Every other deck is byte for byte the same (checked on 9 cached cases against the old writer), and so is its cache key.
- A cached result that had the fault is not replayed: the case gets a second key and is solved again. `fe.load(old key)` still returns the record, with a warning.
- A tie on nodes whose axes are turned is refused. A load on a `rect=` hold gives a warning (its direction is still not converted, see the guide row).

**How the table was made.** All 832 decks in the cache with turned axes (`C:/PX2work/fe_cache`, every solve kept since the tool exists) were read back: 273 share nodes, 86 of them were held in a wrong direction, 58 of those have a result. No cached case with `cyl=` or `rect=` lacks its deck. "Same direction" means the plane's normal is the bore's own axis: a bore about z on a plane z, or a plane held with the bore's `cyl=`.

| Study (decks) | Shared nodes | Affected | Does a current part or margin rest on it |
|---|---|---|---|
| `docs/fe/fields_today/solve.py` sear, SEAR-EDGE's model (3) | 2 | **yes, 3** | **Yes: today's sear, latched. Solved again: 271 MPa, u 0.59, unchanged (below)** |
| `docs/fe/sear_edge/latched.py` (3) | 2 | yes, 3 | No, sear of 12-21; same model and same two nodes as the row above |
| `docs/fe/sear_1219/latched.py` (7) | 2 | yes, 7 | No, sear of 12-20 |
| `docs/fe/sear_stop/` stop, rounds, proposal (14) | 0 (first two runs 39, 49) | no; first two runs yes, dropped by that task | Yes: sear stop u 0.76 and 0.79 (`rounds.json`) stand |
| `docs/sear_cad/flatface_fe_s17.py`, s18, s19 (16) | 25 | yes, 16 | No, replaced by `sear_stop` on 12-22 |
| `docs/sear_cad/tooth3d_s10.py`, `tooth3d_rb.py` (11) | 25 to 41 | yes, 11 | No, the tooth was dropped for the flat stop |
| `docs/sear_chk/tooth_fe.py` (4) | up to 345 | yes, 2 (one node, the turn left free) | No, same dropped tooth |
| `docs/sear_cad/hook_fe.py` (13) | up to 172 | no: bore and plane both along z | Stands |
| `docs/sear_7075d/hook_fe.py` (17) | up to 280 | no: both along z | Stands |
| `docs/sear_7075c/cheek_fe.py` (9) | up to 378 | no: both along z | Stands |
| `docs/fe/cam/`, FE-1212, cam dry-fire and floor studies through `cam_loads.py` (324) | 0 with another direction | no: every hold is in the axle's own axes | Yes: all cam margins stand |
| `docs/fe/crosscheck/fe_bow.py` (2), `limb_clamp.py` (1) | 0 | no; the pin and its z stop are both along z | Stands |
| `docs/dryfire/`, `docs/tens_resolve/slot_contact/` (41: clamps, tensioner slot, screens, cam cycles) | 0 | no | Stand |
| `docs/cad/GUIDE-LUG/`, guide studies (82, `rect=`) | 0 | no. In 13 "even" cases one support node also carries a load, read in turned axes: 1.9 N of 333 N in the shape looked at | Yes: guide u 0.52 stands, 0.3 % on the balance |
| `docs/fe/knob/fe_knob.py` bush (2) | 2 | yes, 2, thrown away by FE-KNOB the same day for a leaking support | No; the bush field in the twin comes from the later run, with no single-node support |
| `docs/handles/fold/grip_a/` (55), the picked grip | up to 38 | 3 first runs of the tongue | Yes: the current runs (tongue u 0.79) have the hold written right and stand |
| `docs/handles/fold/option6/` (33) | up to 46 | yes, 5: `tongue_down`, first side runs | No, replaced by `grip_a`; marked in its `fe.json` and `DESIGN.md` |
| `docs/handles/fold/option5/` (76) | up to 25 | yes, 17, by 1 or 2 nodes: early `lock_down`, `lock_folded`, `arm_folded` | No, not picked; its final `lock_down` runs are clean |
| `docs/handles/fold/option1/` (12), `option2/` (45), `fe_check.py` (21) | up to 112 | yes, 3, 2 and 4, all early runs | No, not picked; the later runs its results quote are clean |
| `docs/handles/fold/option3/` (11), `option4/` (12) | 0 | no | Not picked |
| Auditors' own handle checks (14) | 1 | yes, 6 | No |
| `tools/fe/cases.py` Lame tube (2) | 420 | no: the plane is along the tube's axis | Tool check, stands |
| `tools/fe/twin.py` | - | reads decks, holds nothing | - |

No study writes a `*TRANSFORM` of its own: only `tools/fe/ccx.py` does. FE-LIMB's five solves are no longer in the cache; their script uses no `cyl=` hold.

## The one current margin, old against new
Today's sear (saved 12-24), latched, 600 N, friction 0.30, limit 460 MPa. Two single-node supports sat on the pivot bore. The loads balance about the pivot, so neither carries anything real, and nothing moves:

| | Old key | New key | Old peak | New peak | u |
|---|---|---|---|---|---|
| Mesh A, 168 000 nodes | `3e7c8072b4d783a3` | `12718dd9970c47be` | 270.8 MPa | 270.8 MPa | 0.589 |
| Mesh B, 192 000 nodes, 0.1 mm at the spots | `74f5455de9f03d36` | `5abc9cd6506c7ddc` | 270.5 MPa | 270.5 MPa | 0.588 |

Simulated, two meshes. Largest change anywhere in mesh B: 1.1 MPa, at a support node (37 to 38 MPa). The 22 spots read by the study moved by 0.1 MPa at most. The twin's sear colours are exported from the new mesh B solve: same peak vertex and 270.5 MPa, no vertex moved by more than 0.94 MPa.
