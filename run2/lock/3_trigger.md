# Decision log, section 3: trigger (nut, sear, release block, pull and hold)
History behind `run2/DESIGN_LOCK.md` (the standing rules, which come first). Moved word for word from the old lock on 2026-12-18; entries are dated and name their parts, so `git grep -n -i "<part or MM-DD>" run2/lock` finds them. Search it by part or date; read in full only the entries your task touches.

## 3. Trigger (TRIG-14, TRIG-23 → TRIG-03 → TRIG-CHK1, TRIG-CHK2 → CAD)
- **Finger groove (12-03 06:05, section 0, TRIG-CHK1 pass 2):** the 15–30 N window is kept. With the finger free over ±4.5 mm, tolerance tails reach 14.1–31.1 N; the groove is narrowed so the finger sits within **±3.0 mm** (arms 26.08–32.16 mm), which passes all 436 tolerance runs. The finger band is `assumed`: Prototype 2 gets a spring-scale pull check on the bench.
- **TRIG-03 outcome (12-03; the full TRIG-03 history is in `run2/lock/_archive/2026-12-19_veto_removed.md`):**
  - The nut is one bought hardened D2 part (58-61 HRC), no insert, frozen as ordered (last line of this section).
  - No rule may rely on glue: the metal carries every load (retention checked at 600 N μ 0.30 and at 517 N with glue counted as zero; R9c retired). Glue is optional filler only.
  - The pivot bore does not move (z 16.0, as built).
  - Safety: the cross-bolt button (TRIG-HW designs it, CAD-D4 draws it).
  - Trigger pull window 15-45 N.
- **Gabriel 12-09, "this is a hobby project":**
  - The nut stays frozen as ordered.
  - No wear or 10⁵-release bench test.
  - The release block, `TriggerReleaseBlock` (O1/D2 58–62 HRC), is "almost impossible to make at home and very expensive to order". Settled by his 12-11 pick: a 7075 block, kept a separate part (line below).
  - Keep it simple: no new test programme.
- **Grease or MoS2 film on the sear's nose dowel and pivot** (Gabriel 12-18: "Let's do this then"). The sear releases by lubricant plus shot momentum, not by geometry: worst of 300 builds +3.7 deg margin with dowel and pivot greased, slow push on dry steel can hang (docs/sear_cad/release_lock/). Procedure: one slow-release bench check per build; de-cock only with the cocking aid.
- [Materials summary of 12-06 retired 12-21 (Gabriel: "Anything from 12-06 is obsolete"); the dated lines of this section and section 4 are the decisions. Text in `run2/lock/_archive/2026-12-21_superseded.md`.]
- **Tensioner mount stays as is (Gabriel 12-14):** "Tensioner mount : let's keep it as is". The two M4 countersunk
  screws into the riser lip and the M4x30 cross screw through the side handles' front tips both stay (HANDLES option B,
  dropping the cross screw, not taken). HANDLES: the riser screws carry the load (2.5 shot, 1.26 dry fire with 8.8,
  2.16 with 12.9); the 2 mm handle tips beside the cross screw would tear out in an unstopped dry fire in 6061 (0.84)
  and in wood even in a normal shot (0.1), so wooden side handles would need that tip changed. No task changes the
  mount; SAFE-SOURCE keeps the cross screw where it is.
  - **No decorative cross screw (Gabriel 12-14):** "Let's just give up on the decorative screw, even with a slotted
    hole I don't want a nut and screw head rubbing". So with metal side handles the mount stays as is; if the side
    handles go wood, the front cross screw is dropped and the two riser screws carry the load alone (HANDLES option B:
    2.5 shot, 2.16 dry fire with 12.9).
- **No bolt-blocked latch (Gabriel 12-14):** DRY-FIX option (a) mentioned one ("small parts, about 3 g"), never designed.
  Gabriel: "Bolt locked latch : I don't see how this system could be simple". Not pursued; dry fires stay rare by
  handling, and DRY-FIX's "nothing breaks" result stands.
- **Trigger hold rule R6 (Gabriel 12-14):** asked about the −5…−2° hold window: "I don't care if the trigger pull force is
  above some abritrary value, as long as it's reasonable for a trigger pull force. If i can get more safety within that I
  want it." So R6 keeps only its safety end: hold ≤ −2° (the string pushes a part-pulled trigger back to rest, with
  margin). The −5° end is dropped. A more negative hold (held more firmly) is preferred, up to the pull cap of 45 N
  ("reasonable"; the 15 N floor stays) and the creep window R7 2-4°. TRIG-HOLD sets the rest stop for the most hold
  within those.
- **Sear: all-7075, home-machined, no steel fallback (Gabriel 12-17, section 7).** The 12-14 steel-plate sear line is outdated and is in `run2/lock/_archive/2026-12-19_veto_removed.md`.
- **Release block in 7075 (Gabriel 12-11, "Trigger release block : Fix the material in CAD, I'll keep it a separate block for now so I can swap it out if needed"):**
  - TRIG-NOBLOCK option 1: `TriggerReleaseBlock` becomes 7075-T6, milled by Gabriel. The geometry and the Ø1 dowel are unchanged; the dowel hole becomes Ø1.10 drilled; push the block onto its pocket end wall before fitting the dowel. Peak contact pressure is 906 MPa at 600 N against the 1162 MPa shakedown limit (`assumed`, docs/handoffs/TRIG-NOBLOCK.md).
  - It **stays a separate part**, so a hardened block can be swapped in later. The halves keep their recess.
  - CAD-GAB3 makes the CAD edit (TRIG-NOBLOCK §6). TWIN-GAB4 moves the block allowables in `docs/fe/trig/loads.py` to 7075.
- **Trigger nut FROZEN (Gabriel ordered it from PCBWay, 12-04 ~09:45):** `NutV2.SLDPRT` as of 2026-12-03 20:25 (SHA-256 9614f194...), quote pack `OneDrive\PX2\Quotes\TriggerNut\` (STEP 26183262..., drawing rev B), D2 at 58-61 HRC, bore Ø3.02 ±0.01. It is the fixed reference: **no task changes the nut's geometry, material or bore.** If anything later doesn't fit or fails at the nut (latch, sear, midarm, trigger halves, safety, pins), the fix goes on the other parts; a nut change needs Gabriel (it means a new paid order). Agents that touch the latch area check against this nut and say so in their handoff.
- **Trigger nut's lock moved to the 2027 file (Gabriel 12-31, on "Trigger nut: same shape, re-saved in 2027. Update its lock?"):** "Yes, update it".
  `NutV2.SLDPRT` is SHA-256 902ab505... as SolidWorks 2027 saved it on 12-31 09:45; the ordered file was 9614f194.... Volume, area, box, bore and 53 of 53 faces
  are equal, measured old against new (CAD-HASH-2027, `docs/cad/CAD-HASH-2027/NUT.md`). The nut stays frozen: geometry, material and bore as ordered.
- **A re-saved nut file with the same shape is the coordinator's to take (Gabriel 2027-01-01, on "May I accept the nut's new file myself whenever its shape is unchanged?"):** "Yes".
  How: old and new file compared in SolidWorks with `run2/coord/nut_same_shape.py` (volume, area, box, material, every face); all equal, then the new SHA-256 goes into `run2/frozen_cad.json` and a line here. Any difference: stop and ask him.
  2027-01-01: 902ab505... -> ec32d7f4... (his own save of the whole bow, 10:21). 53 of 53 faces, volume 745.037 mm3, box and material equal, 0.0 apart (simulated, geometry read from both files).
- **Trigger pull minimum (Gabriel 12-21, after TRIG-REAL-LOAD):** asked whether a 10 N hard minimum with 15 N as the
  target is acceptable: "Yes if 10N is reasonable, I have no idea what a normal trigger pull force is". 10 N is 2.25 lb,
  at the light end of published crossbow triggers (about 2.4 to 5.7 lb). So: **10 N hard minimum, 15 N target**, judged
  at the bow's real latched band (331 N, mu 0.05), not at 517 N. This replaces "the 15 N floor stays" above and the
  15 N end of the older windows. Simulated today: 11.2 N at the groove's far end, 10.3 N at r 38 mm, and 10.0 N there
  with the rest 0.1 deg light: the worst case sits on the minimum, with no margin. No allowed rest-bush setting
  reaches 15 N. The trigger is unchanged; PULL-CHECK-ALIGN moves the check and names the rest setting.
- **Trigger over-travel trim approved (Gabriel 12-21 21:10, px2-asker):** asked about trimming about 0.13 mm off the
  over-travel side of the stop-bolt window in TriggerLeft and TriggerRight so the sear never jams on the trigger after a
  shot, he picked "Yes, trim both halves". TRIG-STOP-TRIM applies it, after TRIG-SELFHOLD.
- **Trigger shape for the self-hold, delegated (Gabriel 12-21 21:10, px2-asker):** asked whether an agent may change the
  shape of TriggerLeft, TriggerRight and the release block in his CAD by itself, only if the right model shows the
  half-pulled margin is really short, within his shop rules and with the nut frozen: "Yes, apply it and show me after".
