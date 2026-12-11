# LIMB-ROOT-TWIN: LIMB-ROOT's solved root and tip on the twin's limbs; limbs in the mesh view

Branch `run2/LIMB-ROOT-TWIN`. Spec `run2/specs/LIMB-ROOT-TWIN.md`. No CAD, no solve. Labels: the fields are LIMB-ROOT's
(`simulated` loads on p2_sized, `assumed` nominal material, CAD geometry); every distance, count and time below is
`measured` in the twin page.

## Plain summary
- In FE stress, the four limbs now show LIMB-ROOT's solved strain at the root (inside the holder and over the
  retainer crown, s −58 to +30 mm from the clamp point) and at the tip (inside the LimbClamp, from the exit zone to the
  limb end), in place of the dark-grey mask (it was magenta before 12-09). The free length between keeps FE-LIMB's beam
  field. The patches move with the limb at every frame.
- The colours use TWIN-GAB4's limb scale (|strain| / 0.78 %, display only; every check still judges 0.77 %). Under the
  crown at full draw the compression face is 0.843 % on LIMB-ROOT's base mesh (converged −0.99 %): over the scale,
  dark red either way. The FE panel of a selected limb says what the root and tip are: a 2D section result, the same
  across the width, its loads, its material range and its peaks, including the converged crown value and its flag.
- In the mesh view, the limbs now show LIMB-ROOT's real 2D element edges at the root and tip (column lines across the
  flats and round the rounded edges, layer lines along the edges) and FE-LIMB's beam element stations along the free
  length as section rings, with the same toggle and line colours as the other parts.

## What is drawn, and from where
- `tools/fe/limb_root_twin.py` (`python -m tools.fe.limb_root_twin`, a few seconds, no solve) packs
  `data/fe_fields/limb_root/<root|tip>_<state>.json` (LIMB-ROOT, px2.fe_field2d) into
  `data/fe_fields/limb_root/twin_limb_root.json` (px2.limb_root_twin v1, 267 kB): per state the fibre strain on
  LIMB-ROOT's 0.25 mm × 11-level grid, the limb element columns of LIMB-ROOT's base 2D decks (read from the deck
  builders `root2d.root_case` / `tip2d.tip_case`, never solved), FE-LIMB's 61 beam stations, and the source files'
  hashes (a test refuses a stale pack).
- `px2_twin/web/3d/fe_limb_root.js` (`LimbRootView`): per limb rig of the animator, one root patch and one tip patch
  round the 30 × 5 stadium (25 mm flats + R 2.5 rounds, 18 points per ring, 0.012 mm outside the face, polygon offset)
  at every grid column; each vertex has a station on the CAD limb centreline and an offset, and goes through the limb's
  own rule (`Animator.poseLimbPoints`, the code `deformLimb` now uses for the limb mesh itself), re-posed whenever the
  limb is. The 2D value at the vertex's n is used on the flats and the rounds (constant across the width).
- Which state: the one beside the FE-LIMB case the FE view picks for that limb at the sample (`case_map`):
  latched_E35 → full, latched_E40 → full_E40, shot_peak_154gr_E35 → shot, brace_E35 → brace. Dry fire has no LIMB-ROOT
  state: the root and tip stay masked (dark grey) and the panel says why. rear_stop / rear_stop_E40 are in the pack
  (and in the panel numbers via the case selector if a rear-stop limb case is ever added) but no FE-LIMB case maps to
  them today.
- Viewer: `viewer.js` builds `S.limbRoot`, syncs it in `drawNow` only while FE stress or the mesh is on (nothing at all
  otherwise), adds its lines to the limb's FE panel, and exposes `PX2V.limbRoot()` (state, drawn peaks, positions).

## Numbers

### Drawn peak vs LIMB-ROOT's tables (fibre strain, %)
Root: tension face max / compression face min over s −58..30 (LIMB-ROOT table 2b). Tip: exit-zone tension max /
compression min (table "Tip in the LimbClamp", a ≥ −3). The drawn field is LIMB-ROOT's grid plus the tables' two face
extrema inserted at their own s (FE node values; the grid columns fall up to 0.125 mm beside them and read up to
0.010 points less, e.g. rear stop −0.8662 on the grid against −0.8766 at the node).

| State | Root drawn max / table | Root drawn min / table | Tip drawn max / table | Tip drawn min / table |
|---|---|---|---|---|
| brace | 0.1811 / 0.1811 | −0.2245 / −0.2245 | 0.0317 / 0.0317 | −0.0459 / −0.0459 |
| full | 0.6880 / 0.6880 | −0.8427 / −0.8427 | 0.1253 / 0.1253 | −0.1767 / −0.1767 |
| rear_stop | 0.7150 / 0.7150 | −0.8766 / −0.8766 | 0.1314 / 0.1314 | −0.1851 / −0.1851 |
| shot | 0.1591 / 0.1591 | −0.1969 / −0.1969 | 0.0278 / 0.0278 | −0.0403 / −0.0403 |
| full_E40 | 0.6890 / 0.6890 | −0.8462 / −0.8462 | 0.1253 / 0.1253 | −0.1756 / −0.1756 |
| rear_stop_E40 | 0.7161 / 0.7161 | −0.8803 / −0.8803 | 0.1454 / 0.1454 | −0.2111 / −0.2111 |

Equal to 1e-6 points in the pack (`test_twin_file_is_current_and_peaks_equal_tables`) and to 1e-9 in the page
(the browser check reads the peaks the page computed from the vertices it coloured). The compression face under the
crown converges to −0.9919 % (full) / −1.0218 % (rear stop) on LIMB-ROOT's third mesh: the panel quotes it beside the
base-mesh value and its flag against 0.77 %. The colour is the same either way (u 1.08 or 1.27 on the 0.78 % scale:
the over-limit colour).

BROWSER_TABLES

## Decisions
1. **Overlay patches posed by the limb's own rule, not a colour change on the GLB limb.** The limb GLB has a vertex
   station only every ~12 mm along the limb (FE-LIMB), so its vertex colours cannot show a 0.5 mm crown contact or
   reach the tables' peaks. Alternatives: a per-fragment shader on the limb mesh keyed by (s, n) (one more FE material
   mode in fe_stress.js, more code in a shared shader for the same picture); a FE display mesh for the limb (fe_stress
   refuses display meshes on bending parts). The patches reuse `poseLimbPoints`, so they cannot drift from the limb.
2. **Hand-over to FE-LIMB's beam at root s 30 mm and tip a −2.663 mm.** Root: s 30 is LIMB-ROOT's beam check station
   (−0.5 to −2.2 % against the twin beam), clear of the crown contact (s 15–19) and of the 2D model's loaded cut
   (s > 39). Tip: −2.663 is the first node column of LIMB-ROOT's exit zone (a ≥ −3, tip2d.py); starting there makes
   the drawn tip peak the table's exit-zone peak exactly (starting at −3.0 put an interpolated column 0.0003 points
   above it at brace). The 2D root field replaces the beam over s 0..30 too, because it is the better model there
   (real crown instead of the rigid clamp) and holds the root's peak (s 16–17.4). Alternative: replace only the masked
   s < 0: rejected, the root's tabled peaks sit at s > 0 and would not be drawn. The seam steps by the two models'
   difference (≈ 2 % at s 30; FE-LIMB is p2_pick, LIMB-ROOT p2_sized).
3. **Tables' face extrema inserted at their own s** (FE node values) rather than showing only the 0.25 mm grid, which
   misses the rear-stop compression peak by 0.010 points. Alternative: re-export a finer grid from the cached decks:
   rejected, the decks are in another worktree's scratch and re-solving 12 cases is out of proportion.
4. **Base-mesh field drawn, converged crown value quoted, not painted.** The tables (and the field files) are base mesh;
   the converged −0.99 / −1.02 % exists only as a point value from the third mesh. Painting it would invent a field
   shape; quoting it (with "over 0.77 % if the rule applies") keeps LIMB-ROOT's open question visible. The colour is the
   over-limit colour in both cases.
5. **State follows the FE-LIMB case of the limb (case_map); dry fire keeps the mask.** No LIMB-ROOT dry-fire state;
   scaling the shot state would not be "drawn from LIMB-ROOT's data".
6. **FE-LIMB's manifest and fields untouched.** Its root and tip vertices stay `not_converged` in the beam field (the
   beam has nothing there), so FE-LIMB's numbers, keys and `export-all` stay as they are; the patches cover them. The
   FE panel still lists FE-LIMB's masked regions, with LIMB-ROOT's line below saying what is drawn over them.
7. **No budget touched.** The perf budgets (`test_perf.py`) and every threshold are unchanged; the patches are synced
   only while FE stress or the mesh view is on, and re-posed only when the limb is.

## Tests
TESTS_LINE

## Reproduce
```
PYTHONPATH=. python -m tools.fe.limb_root_twin         # data/fe_fields/limb_root/twin_limb_root.json (no solve)
python -m pytest px2_twin/web/3d/test_limb_root_twin.py  # data checks + browser check (audit_out/limb_root_twin_browser.json)
```
