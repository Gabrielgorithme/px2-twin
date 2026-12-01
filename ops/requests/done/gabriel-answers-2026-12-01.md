# Gabriel's answers, 2026-12-01

Answers to the "Needs you" section of `ops/MORNING.md` (06:55 edition). Interview on 2026-12-01. Item numbers are MORNING.md's. The supervisor applies these through the helper. The ones that change a limit go in the decisions log.

Wording: **Answer** is Gabriel's. **Reading** is how to apply it where his answer was short or left something open.

## Standing instruction (new)

**"I feel like you/they are getting in loops about numbers and objectives, try to mitigate that."**
Reading: converge, don't re-litigate. When a figure moves by a few percent, re-run what depends on it, but don't reopen a decision recorded here. Report the new number once, in place. Don't add another correction paragraph. A question answered below stays answered unless a result makes the build unsafe or impossible.

## Power and bolt

**Power route (item 15).**
- Answer: "If the cams can be better, then offer me a redesign. Cam CAD is pretty intricate, so first geometry, then try the CAD, but if it's too hard I'll apply geometry to the CAD. Widening limb stack is okay if necessary."
- Reading:
  - A cam redesign proposal is wanted, with numbers.
  - Step 1 is cam geometry in the twin. Step 2 is an attempt at the CAD. If the CAD is too hard, hand Gabriel the geometry and he will apply it himself.
  - The frozen cam stays the baseline until he accepts the proposal (North Star §3).
  - Widening the limb stack (~4.5 mm, LimbClamp ×4, LimbClampSpacer ×4, M4×12 ×8) is allowed if needed.

**Bolt mass (item 16).**
- Answer: run all three, 154, 250 and ~400 gr, side by side. He picks from the results.
- The 65 % efficiency stays an `assumed` placeholder until BAL has numbers.

**Nock width (item 6).**
- Answer: agents design it as part of the bolt work.

## Limbs

**Strain limit (item 3).**
- Answer: **0.77 %** at full draw (10⁵ cycles, factor 10 on life). This replaces the 1.0 % default.

**Strain cap against the 11 J floor.**
- Not answered directly. His reaction was "just keep the limbs stronger instead of stripping them?"
- Reading:
  - Hold 0.77 %. Recover energy with limb width, which raises energy at a fixed strain (see below), with the cam redesign and with bolt mass.
  - If no build reaches 11 J at the bolt at 0.77 %, don't relax the strain. Park it for him with the best numbers.

**Limb width.**
- Answer: agents pick the widest limb that holds 0.77 % strain and 600 N, and show him both 25 mm and 30 mm.
- Rough scaling given in the interview (`assumed`, not simulated), at 0.77 %:
  - 25 mm unripped: ~15–18 J stored, ~500 N.
  - 30 mm: ~18–21 J stored, ~600 N.

**Strip rip (item 11).**
- Answer: "Whatever is advised." 20 mm strip is not for sale, so any width under 25 mm is cut from the 25 mm strip.
- Agents choose one edge or both.
- Cut edges are rounded to match the factory edge.
- Preferred: don't rip if a full-width strip works.

**Limb root squeeze (item 4).**
- Answer: the 0.85 mm (0.35 crown + 0.50 TPU) is **intended preload**.

**Limb root M3x6 screw (item 4).**
- Answer: "It should tighten against metal already and squeeze the TPU in place. Maybe I put in a screw that's too short."
- Reading:
  - Design intent: the screw head seats on metal and the TPU is squeezed in place.
  - The CAD lane finds the screw length that gives that.
  - It checks that the screw tip stays clear of the limb's tension face, with the limb seated on the crown.
  - Correct it, with a backup.

**Limb tip clamp (item 4).**
- Answer: add a fit clearance to the 5.0 mm slot and radius both exit edges. STR-08 sizes them.
- A 20 mm limb's deeper LimbClampSpacer is still needed if a 20 mm width is kept.

## Rear stop and carriage

**Over-travel (item 6).**
- Answer: keep **1.8 mm**.

**Above 600 N.**
- Answer: re-size hooks, pins and sliders **if needed**. The 600 N overload is not a hard wall for the carriage. If the chosen build needs more, size the carriage for it.
- North Star §4 still applies: nut, sear, trigger, latch and safety are never relaxed.

**Between the hook plates.**
- Answer: **nothing**, empty at string height.

## Nut and latch

**Nut pivot (item 1).**
- Answer: doesn't know whether 17.0 was ever intended.
- Reading: the CAD bore at z 16.0 stands as built. TRIG-14 compares the routes and the supervisor picks by the North Star.

**Nut width (item 2).**
- Answer: **6.8 mm (NutV2)**, thinner, decided recently. The string groove in the nut went from 6 mm to **3 mm** to make up for it.
- So the sketch reference did change after 29 November, on purpose.
- Today's CAD string (164.81 mm per half, bend at y 4.90) is the build's.

**Nut stop (item 1).**
- Answer: doesn't remember what the empty Ø3 hole at B(−184.79, 19.82) is for.
- Reading: check whether a Ø3 dowel there works as the nut stop. If it doesn't, design one.

**Materials (item 8).**
- Answer: the **twin's choice**: nut 7075-T6, sear 4140 steel, triggers as advised.
- CAD-05 assigns them in the CAD.

**Pivot holes Ø3.0 (+Y) / Ø2.5 (−Y) (item 13g).**
- Answer: the Ø2.5 is for a **screw that anchors a spring**.

**Sear tail Ø1.6 hole (item 13f).**
- Answer: **screw for a spring**.
- Ø1.6 is the M2 tap drill, so it reads as tapped M2 (inference, not his words).
- TRIG-10's spring design uses these two anchors. The 0.20 mm wall at the hole mouth still needs its check (TRIG-14).

**Pivot screws threaded under the parts (item 13j).**
- Answer: "That's stuff I can fix myself, leave it as is." Gabriel handles it. Agents take no action beyond noting it.

## Hand, crank, handles

**Grip point (item 5).**
- Answer: **ArmSpacer**, ~114 N today (centroid R 216.77, by 1/R scaling).

**Hand force cap.**
- Answer: **up to 120 N** at the grip, replacing the 100 N default.
- CORE-02 reconciles `LimitsSpec` to this.

**Crank (item 5).**
- Answer: **140° replaces 135°**. Agents may change the handles (HandleLeft / HandleRight relief).

## CAD geometry

**Midarm (item 13a and 13h).**
- Answer: centre the pair and fix the stow interference **cleanly from the CAD history**.
- Reading: edit the originating feature or dimension, not a patch cut. Back up first.

**Minor faults (item 13 b, c, d, e).**
- Answer: **list only, don't fix**: HandleMiddle 0.05 mm off centre, the 0.12 mm Load/Preload offset, the duplicate retainer, the string sketch references and the 0.1 mm cable mirror. Gabriel fixes them.
- This overrides the CAD-03 plans to suppress the duplicate and repair the references.

**Old 29 November CAD zips (item 2).**
- Answer: **not needed**. Don't open them.

## Run and housekeeping

- **Usage limit (item 9):** stop-and-go nights are accepted. Keep all lanes.
- **Identity on three commits (item 10):** leave it. No purge request.

## Not discussed (his own to-dos or information only)

These items need no new decision: 7 (trigger v3 geometry, already delegated), 12 (G-01 hang test), 14 (drills D3/D4, G-02), 17 (orbit the 3D view on a real screen), and 13 (i), (k), (l).
