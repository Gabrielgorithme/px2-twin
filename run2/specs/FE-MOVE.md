# Spec for FE-MOVE: the FE data for a load that moves (carriage pins sliding in the slotted plates)

Added 2026-12-06 by the coordinator, for Gabriel's request quoted in `run2/specs/GPU-MOVE.md`. **Read the section
"The method" there first**: it is decided and both tasks use it. This is the data half (FE solves, export, backend);
GPU-MOVE is the viewer half. FE line: needs FE-DMESH merged (the display mesh and the exporter after FE-CAM and
FE-TRIG) and FE-LIVE (the per-sample values travel in its block).

### Why
Today the mid plate's field (`data/fe_fields/SliderBody_MidPlateV2/`) is one solve with the pins at one place
(`string_x_B` -130.14), scaled by the front pin's force. During the draw the pins travel about 90 mm along the slot
and their forces go from 1 N to 356 N (front) and 111 N (rear, and its sign changes at the start): the picture
should move with them. The shot answer already has, per sample, where the pins are (`coord_name` `rear_pin_x_B`,
`coord_value`) and their signed forces (`scalars.carriage_N1_N`, `carriage_N2_N`). 79 of 372 samples carry them.

### The code already exists
`docs/fe/twin_gpu/fe_moving_reference.py`: `encode_two_level`, `concat_paths`, `decode`, `live_u`, `pack`, and the
file layout in its header. Run on a prototype plate (`fe_moving_prototype.py`): 3.9 times smaller than every
station, error 0.0085 at the stations; three paths on one axis (two travels and a load that does not move) 0.0085;
the graphics card reproduces `decode` within 3e-7 at every vertex. **Copy it; the files are the textures.**

### Work
1. **List the loads first** (handoff section "Loads on the plate"): every force on the mid plate during draw,
   latch and return, from `carriage_statics` and the existing study (`docs/fe/crosscheck/mid_br.py`): which pin,
   which slot wall for each sign, the friction part and its direction, the string force of the existing case and
   whether it moves with the carriage. Each becomes a **path**: a list of positions with one unit-load solve each.
   A load that does not move is a path with one position. If something on the plate cannot be put this way (a
   contact that opens, a load whose direction turns with position by more than the stations can follow), stop and
   say so (`needs_human`), do not approximate silently.
2. **Size the load patch from a real contact solve, before any station solve** (Gabriel, 12-06: "the FE could be
   done with slow sliding"; a sliding contact run is the truth this method must reproduce, see "Why not one
   sliding run" below). At the reference position, model the front pin as its real cylinder (diameter, material
   and clearance in the slot from the CAD) in contact with the slot wall, friction as in `carriage_statics`, and
   solve at three forces: the smallest, the middle and the largest live front-pin force of the default timeline.
   Report per force: the contact length along the wall, the peak `u` at the contact, and the largest difference of
   `u / force` between the three solves at vertices farther than one pin diameter from the contact (this is how
   far the plate is from "double the force, double the stress"; expected under 0.01 of the peak). The patch length
   of the unit load is the contact length at the largest force, and its pressure shape is the contact pressure's
   (a half-ellipse if that is what comes out), not a guess. If the far-field difference is above 0.03, stop
   (`needs_human`): the plate is not linear enough for this method and the numbers say by how much.
3. **Stations.** The unit load is spread over that patch along the wall (at least two element edges long; refine
   the wall's mesh if it is not), with the direction `carriage_statics` gives the pin force (normal plus friction). Stations are a
   third of the patch length apart or closer (prototype: error 0.02 at a third, 0.08 at two thirds), cover the
   pin's whole travel in the build plus one patch length at each end, and their count per path is `8 m + 1`.
4. **Solves.** Same mesh, materials and supports as the existing study, one unit-load solve per station. Time one
   solve on Winder first. If all of them would take more than about 3 hours, factorise once and solve all
   right-hand sides (the in-house tet10 solver `px2_twin/sims/carriage_statics/fe_tet10.py`, or CalculiX's matrix
   export), and cross-check three stations against a plain CalculiX solve within 1 % of the peak. Keep the raw
   station tensors in the FE cache, not in git.
5. **Validation solves.** At five positions halfway between stations (two near the ends, three spread), solve
   directly. The blended field must equal them within 0.02 of the family's peak `u` at every vertex outside the
   load patch; report the worst vertex and where it is. If it fails, halve the station spacing.
6. **Three frames of a real slow slide.** For three samples of the default timeline (early draw, mid draw, the
   sample with the largest pin force), solve the plate with both pins as real cylinders in contact at that
   sample's positions and forces, plus the loads that do not move. Compare with `live_u` for the same samples:
   within 0.03 at every vertex farther than one pin diameter from a contact, the governing peak within 5 %, and
   the difference inside the contact zones reported (not a pass condition). A failure is a `needs_human` with the
   table, not a retune.
7. **Export** (`tools/fe/twin.py`, `export-all`, incremental as today): on the display vertices of FE-DMESH's mesh
   (same order, so `lite` is a prefix), `concat_paths`, then `encode_two_level` with ratio 8 and
   `eps = 0.005 x allowable / (1.5 x the largest live force in the build's timeline)`, then `pack`. File names by
   content like the mesh (`mv_<key>.coarse.rgba16f`, `mv_<key>.fine.rgba16f`, `mv_<key>.row.f32`), so the mirrored
   plate, whose von Mises is the same, names the same files and the page shares them. The field keeps its `.json`,
   `.u.f16` and `.vm.f16` (the reference state shown when no pin load is live) and gains, all additive:
   ```json
   "scaling": {"mode": "moving", "valid_u_max": 1.0,
     "axis": {"ratio": 8, "n_fine": 185, "n_coarse": 24, "window": 27, "n_rows": 3248, "n_rows_lite": 812},
     "files": {"coarse": "mv_<key>.coarse.rgba16f", "fine": "mv_<key>.fine.rgba16f", "row": "mv_<key>.row.f32"},
     "loads": [
       {"id": "front_pin_upper_wall", "force": {"scalar": "carriage_N1_N", "sign": "positive"},
        "position": {"coord": "rear_pin_x_B", "offset_mm": 20.0},
        "path": {"station0": 0, "n": 81, "p0_mm": -20.0, "step_mm": -1.25}}
     ]}
   ```
   (the numbers are examples). Export self-checks, failing the export with a plain message: decoded field against
   the station tensors within `2 x eps`; the decoded field at the reference position and loads against the
   existing `.vm.f16` within 2 % at the governing peak.
8. **Backend** (`px2_twin/twin/fe_fields.py`): `evaluate_field_scale` for `mode: "moving"`. For each load: the
   force is the sample's scalar when its sign matches (magnitude taken), else the load is absent; the position is
   the sample's coordinate plus the offset, turned into `q = station0 + (p - p0) / step`, absent when outside
   `[station0, station0 + n - 1]` by more than half a station (clamp inside that). The entry returns
   `"pins": [[q, force], ...]` (present loads only), `"scale": 1.0` for old readers, `u_peak_live` = the largest
   `live_u` over the vertices that are not flagged, and the usual `status` and `reason`: `no_load` when no load is
   present ("no live pin load in this phase: showing the reference position"), `past_yield` above `valid_u_max`,
   else `scaled` with "moving load: pins at the live positions". The decoded arrays are kept per field file hash;
   `compute_fe_scales` runs once per setting (FE-LIVE's cache), so nothing here is on the per-frame path.
9. **For GPU-MOVE's check:** `live_u` for five named samples of the default setting written by a small check
   script (`px2_twin/twin/checks/` or next to the tests) as a `.f32` file under the field folder's `_check/`
   (the file endpoint refuses `_` folders, so serve it through the check flag of the page or read it in the test).
10. `docs/fe/CALCULIX.md`: how to add a moving-load field for another part (the cam groove under the string is
   the next candidate): the manifest entry, the contact solve that sizes the patch, paths, stations, the two
   self-checks.

### Why not one sliding run saved frame by frame
A slow sliding contact run of one shot gives the same stresses (the plate is linear; step 2 measures how nearly)
but its frames belong to that shot's forces: every change of a setting in the twin would need a new contact run
of many minutes, and the picture could not follow a slider. Unit loads per position are solved once and serve any
force history, and the page gets two numbers per pin per step. The contact run stays as the judge: step 2 takes
the patch from it and step 6 compares three of its frames.

### Do not
- Put a force, a position or a status into page code, or change `fe_stress.js` (GPU-MOVE does).
- Change the existing field's reference files or its governing peak.
- Interpolate values onto the display vertices: they are FE nodes.
- Commit the station tensors.

### Checks (numbers only), new `tests/test_fe_move.py`
- Encoder: decode equals the station tensors within `2 x eps` on a generated family (two travelling paths and a
  fixed load); the first `n_lite` vertices decode the same from cut files.
- Backend: for a generated field and hand-made samples: a force of the wrong sign makes the load absent; a
  position outside the path makes it absent; `q` is right at both ends; `u_peak_live` equals a brute-force numpy
  peak; an entry with no load has status `no_load`.
- The `fe_scales` block of the shot answer carries `pins` for the plate at the draw samples and expands to the
  same numbers as the old endpoint (extend `tests/test_fe_live.py`).
- Real plate: the contact solves at three forces (step 2), the five validation solves (step 5), the three
  slow-slide frames (step 6) and the two export self-checks, numbers in the handoff.
- `export-all` twice: the second run writes nothing.
- A v1.1 field without `mode: "moving"` answers exactly as before.

### Output
`docs/handoffs/FE-MOVE.md`: "Loads on the plate"; the contact table (step 2); patch length, station spacing and
count per path; solve time and the method used; the validation table; the slow-slide table (step 6); file sizes at `full` and `lite`; what GPU-MOVE must read; `## Decisions`.

### Run 3 (coordinator 12-08)
- Every commit of the Gemini sessions is on this branch (5 commits, handoff written): continue from it, redo nothing.
- `git merge main` first. Register the moving-load study in `data/fe_fields/manifest.d/FE-MOVE.json`, not `manifest.json` (move the entry this branch added there; `docs/fe/CALCULIX.md` step 5).
- The audit blocker is the slow-slide truth check (step 6). Re-run its three frames against the final exported field. If they still fail, write the failure plainly at the top of the handoff with the table and end with `needs_human`. Never retune the thresholds.