# HSS-FATIGUE: a sourced fatigue strength for the bought HSS backer flat (Gabriel 12-20 ~09:05)

Added 2026-12-20 by the coordinator. Tier 2, `needs_sw: false`, after SEAR-BACKER. No CAD change, no threshold change.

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

## Rules
No threshold, limit or check changed; the 0.85 target and the 1300 MPa one-off line are not lowered. A sourced value that
cannot be cited is an assumption and is labelled so; it does not replace the borrowed line. Numbers labelled simulated /
sourced / assumed / estimate. Browsing read-only (HW-BUY rules). Handoff `docs/handoffs/HSS-FATIGUE.md`: plain line first
(u at 408 N with the sourced value, pass or not), the sources table, the derivation, and `## Decisions`.
