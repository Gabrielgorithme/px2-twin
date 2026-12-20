# HSS-FATIGUE: a sourced fatigue strength for the bought HSS backer flat (Gabriel 12-20 ~09:05)

Added 2026-12-20 by the coordinator. Tier 2, `needs_sw: false`, after TWIN-SEAR-1219 (SEAR-BACKER's saved geometry is read from its branch, below). No CAD
change, no threshold change.

## Why
Gabriel picked "Steel bar + new slot (Recommended)" (`run2/lock/7_order_and_later.md`, 12-20 ~09:05). That option said:
"a follow-up finds a sourced steel fatigue value (>= 825 MPa clears 0.85)". SEAR-MARGIN judged the HSS 2 x 4 flat at the
normal 408 N shot against the project's hardened ISO 8734 dowel line, borrowed as the most conservative hardened-steel
number already in use: 743 MPa sigma_max at R 0 (Goodman, Se 520 / Rm 1300, `docs/sear_margin/fe/hss_fe.py`), giving
u ~0.94 (estimate, the 600 N solve scaled by force). HSS strips are harder (assumed ~62 HRC). This task replaces the
borrowed allowable with one sourced for what is actually bought.

## Job
1. **What is bought**: the HSS flat listing(s) HW-LIST6 or SEAR-MARGIN name (2 x 4 mm, "HSS flat bar / lame HSS",
   lathe-tool blank family). Read the listing for grade and hardness (read-only browsing, no sign-in, no cart). If the
   grade is not stated, take the weakest HSS grade those blanks are commonly made of (e.g. M2 / 1.3343, or a lower one if
   the listing suggests it) and say so; if the listing suggests it is not hardened, say so plainly.
2. **A sourced fatigue strength** for that grade and hardness, each number with its citation (supplier datasheet,
   standard, handbook or peer-reviewed paper: title, publisher/author, year, page or table, URL if public). Prefer
   bending or axial fatigue data on hardened HSS / tool steel at about 10^5 to 10^7 cycles. Then derive the allowable
   **the same way as the 743 MPa line** (find its derivation in the repo, Se 520 / Rm 1300 / Goodman at R 0, design life
   25 000 cycles per `run2/lock/2_build.md`), replacing only the material data; every knock-down factor (surface: a
   ground strip with abrasive-cut ends and stoned edges, size, reliability, notch at the seat) shown with its source.
   Brittle behaviour of hardened HSS matters: if the source says Goodman is unconservative for it, use the method the
   source gives and say so.
3. **The backer u at the 408 N shot** with the sourced allowable, from the solved stress (below). If the sourced
   allowable is >= 825 MPa sigma_max at R 0, the backer clears 0.85 at the normal shot: say so with the number. If it is
   lower, report u plainly first, and end `needs_human` with one picture: the threshold 0.85 is not touched here, and
   no limit is lowered or check redefined.
4. **The 408 N solve**: SEAR-MARGIN's `secant200_408` case (key `29c80034f662362b`) finished its third mesh pass on Winder
   at 08:44 on 12-20 but was never collected (its `progress.json` still says running). Use SEAR-BACKER's 408 N result if
   it solved the saved geometry; otherwise re-ask the cached solve, never relaunch it:
   `python docs/sear_margin/fe/hss_fe.py secant200_408` (checkpoint `docs/sear_margin/fe/hss_fe_ckpt.json`), with the
   two-density check. If SEAR-BACKER's saved
   geometry differs from SEAR-MARGIN's chunk, the saved geometry wins.
5. Also report the 600 N one-off shot against the sourced static strength of the same grade (u 0.71 against 1300 MPa
   today), with its citation.
6. **The 7075 plate slot edge where the HSS flat bears (added 12-20 by the coordinator, from SEAR-BACKER's finding).**
   SEAR-BACKER (`docs/handoffs/SEAR-BACKER.md`, on its branch `run2/SEAR-BACKER` until it merges) solved the new
   rectangular slot (4.05 x 2.05 mm, four Ø1.5 reliefs) in SliderBody_MidPlateV2 with a SHARP contact edge, NOT converged:
   600 N shot 1186 (+y) / 1378 (-y) MPa, 408 N 896 / 1042 MPa (the old 8-sided slot read 912 / 1210 at 600 N in
   FE-PLATES-1219). These are probably contact-edge singularities, but nobody has shown it, and they are far above the
   7075 lines. Give a converged number:
   - **Geometry first** (DESIGN_LOCK "CAD read-back first"): the slot as SEAR-BACKER saved it in Gabriel's CAD (its
     read-back), not the card's numbers.
   - **Model the real edge** where the flat bears on the slot face: the edge break the slot actually gets. Either the
     deburr / edge break a shop or Gabriel puts on a milled edge (e.g. 0.2-0.3 x 45 deg, the size used elsewhere in the
     project, `docs/cad/CAD-A3.md` F1), or the geometry his r 0.75 corner-radius end mill leaves there (his cutters:
     r 0.2 / 0.5 / 0.75, `run2/lock/2_build.md`). State which one and why; if they differ much, give both. Model the
     flat's stoned edges as bought (state the assumed break). Frictionless or the friction the project uses, said so.
   - **Two-density convergence** at the edge (the project's rule, refining at the peak), at 600 N and 408 N with the
     governing block case (secant 200 MPa stiff end, as SEAR-MARGIN / SEAR-BACKER).
   - **Report** for each plate side (+y / -y): the converged peak (vM and max principal, with location B(...)), and the
     average bearing stress on the slot face (contact force / contact area, area stated). u against the right 7075-T6
     line: **static 460 MPa at the 600 N shot** (Rp0.2 min, EN 485-2 T651, `docs/handoffs/SEAR-7075B.md` row "Static
     allowable") and **fatigue 369.8 MPa at R 0, 25 000 cycles at the 408 N shot** (`docs/handoffs/SEAR-7075B.md` row
     "Fatigue life", design life per `run2/lock/2_build.md`), the lines SEAR-CAD and FE-PLATES-1219 judge 7075 by.
     Each number labelled simulated / estimate.
   - **If a converged number is still over its line:** do not narrow a material window, add a bench test or move a
     limit (Gabriel 12-19, geometry over acceptance windows). Find the smallest geometry fix that fits the room and his
     machining (his cutters, 3-axis, same setup as the slot; every new face names its tool, setup and direction; the
     bar's 2 x 4 x 14.8 mm and the block/lug/sear/spring as approved), solve it the same way, and end `needs_human`
     with one cheap picture (the slot edge, the stress spot, before -> after) and the question in Gabriel's template
     ("Are you okay for changing part X ..., for purpose Z?"). His CAD is not edited by this task.

## Rules
No threshold, limit or check changed; the 0.85 target and the 1300 MPa one-off line are not lowered. A sourced value that
cannot be cited is an assumption and is labelled so; it does not replace the borrowed line. Numbers labelled simulated /
sourced / assumed / estimate. Browsing read-only (HW-BUY rules). Handoff `docs/handoffs/HSS-FATIGUE.md`: plain line first
(u at 408 N with the sourced value, pass or not; then the plate slot edge's converged u at 600 / 408 N), the sources
table, the derivation, the slot-edge table (edge assumed, densities, converged peak, average bearing, u, label), and
`## Decisions`.

## Coordinator note (12-20 ~11:30, queue audit)
- **No longer waits for SEAR-BACKER to merge.** Its slot was saved and read back at c2f8cb04 on `run2/SEAR-BACKER`, and its
  FE rows are at 55d44c4a there (`docs/handoffs/SEAR-BACKER.md` on that branch): read the geometry and results from the
  branch (`git show run2/SEAR-BACKER:<path>`), or from main if it has merged by then. The 408 N solve is collected there
  (702.3 MPa, key `29c80034f662362b`, u 0.945 against the borrowed 743): cite it, do not re-ask or relaunch it.
- **Scope cut, so it ends tonight.** Converge the slot edge at 600 N only (two densities, refining at the peak). Run
  408 N once, at the converged density: SEAR-BACKER found the 408 / 600 stress ratio 0.760 equal to the force ratio
  0.759 (its handoff, "Backer 3D contact FE"), so one pass is enough; say so, and give the ratio you get. A slot edge
  still over 460 MPa (600 N) after convergence: `needs_human` with the smallest geometry fix named (tool, setup,
  direction, size) and one picture; no CAD edit tonight and no full solve of the fix required (an estimate, labelled so,
  is enough for the card).
- **Effort-row update (after TWIN-SEAR-1219, now a dependency).** TWIN-SEAR-1219's handoff (`wt2/w2` branch
  `run2/TWIN-SEAR-1219`, `docs/handoffs/TWIN-SEAR-1219.md` line 78) carries `sear_stop_backer_408` / `_600` for
  BackerBar7075 at hand u 0.79 / 0.84. That part is replaced (FE-PLATES-1219 found u 1.50). In
  `px2_twin/effort/rows.json` (or wherever it merged):
  - add the HSS flat rows (BackerFlatHSS2x4): 600 N 923.6 MPa against the sourced static strength (u 0.71 against
    1300 today, SEAR-BACKER, simulated) and 408 N 702.3 MPa against your sourced allowable (your final u), each with
    source and label, re-read by `test_effort.py` from their source file like the other `cases_json` rows;
  - mark the two BackerBar7075 rows superseded with the reason ("part replaced by BackerFlatHSS2x4, SEAR-BACKER
    12-20; FE u 1.50, FE-PLATES-1219"), nothing deleted.
- **Steel look for BackerFlatHSS2x4.** The part takes the twin's existing `steel` material (`px2_twin/web/3d/looks.js`,
  as other steel parts). This is not a visual option under the twin-look lock (DESIGN_LOCK, tag
  `twin-look-2026-12-09`): no new colour, panel or element, only a changed part shown in the material it is made of
  (the lock's "corrections where the twin shows something wrong"). If the part is not in the current mesh set yet
  (it arrives with CAD-RESYNC-1220), map the material by part name so it applies when it arrives, and say so.
  `px2_twin/web/3d/test_perf.py` counters unchanged.
- **A buy option for the card.** Find, read-only (HW-BUY rules: no sign-in, no cart), one 2 x 4 mm HSS flat on sale whose
  listing states a grade (e.g. M2 / 1.3343, M35, M42) and a hardness in HRC, with price, seller, URL and the quoted
  grade / HRC text. HW-LIST6's P42 (Amazon.fr B0H2GGGVBK) and its fallback (B0H29HLHPZ) state neither. Use it as the
  sourced grade if it changes the allowable, and put it on any `needs_human` card as the buy option ("buy this strip
  instead of P42"), with the u it would give.
- Tests: add `px2_twin/effort/test_effort.py` to what you run (queue entry updated).

## Coordinator note (12-20 ~11:45, second audit)
- **No new backer solve at all.** The 408 N stress is SEAR-BACKER's collected 702.3 MPa (key `29c80034f662362b`, finest
  pass, nothing relaunched); its convergence is the 600 N case on the same mesh recipe (923.2 / 924.5 / 923.6 MPa,
  -0.1 %, key `82eac70acb655e4d`) with the 408 / 600 stress ratio 0.760 = force ratio 0.759. Cite both; Job item 4's
  "re-ask ... with the two-density check" is replaced by this. Winder time goes to the slot edge only (600 N two
  densities, 408 N once).
- **Effort rows:** if TWIN-SEAR-1219 merged the two BackerBar7075 rows already `"active": false` with the reason, keep
  them as they are and only add the HSS flat rows.
- **Sear look correction** (same file as the steel look, `px2_twin/web/3d/looks.js`): the Sear is 7075-T6 since 12-17
  (Gabriel, all-7075; `run2/specs/FE-SEAR-1219.md`) but `^Sear(Roller)?$` shows it in `steel4140`. Split the rule: `Sear`
  takes the existing `al7075` look, `SearRoller` keeps `steel4140`. A correction where the twin shows something wrong
  (DESIGN_LOCK, twin-look lock exceptions), no new colour or element. `px2_twin/web/3d/ws_v/a/test_va_look.py` pins
  `"Sear": "steel4140"`: update that one expected value to `"al7075"` (housekeeping, Gabriel 12-12 "You can change stuff
  like that if it doesn't change the safety/intent of the project", quoted in a comment beside it and in the commit;
  the reference follows the CAD's material), old -> new in the handoff. Nothing else in that test changes. The latch
  sim's `sear_material_name` "4140 steel" (drift KNOWN_RED) is not yours: listed for the next phase.
- Tests: add `px2_twin/web/3d/ws_v/a/test_va_look.py` and `px2_twin/web/3d/test_perf.py` to what you run (queue entry
  updated).
