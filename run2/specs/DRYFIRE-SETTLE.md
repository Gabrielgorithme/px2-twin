# DRYFIRE-SETTLE: is the cable's dry-fire load 3585 N or 4900 N

## Why
Gabriel's rule 28: one accidental dry fire, no yield, no fracture. DRYFIRE-SIGN (12-24) put the design load at 3585 N with limb tip and cam tied together, and found about 4900 N (4640-5150) with the two free to move. Nothing backs either model with a measurement. At 4900 N both cams, the knob lip and the Tensioner yield, the knob screw bends through, and the cable passes its assumed eye strength (4777 N, u 1.03): it could break. "By calculation nothing breaks", which he was told on 12-22, would no longer hold. Nothing is cut before January; the new cam is drawn right after this, so the load comes first.

## Inputs to use, not re-derive
- `docs/handoffs/DRYFIRE-SIGN.md`, `docs/dryfire/sign/` (`free_check.py`, `free_check.json`, `sign.json`, `parts.md`), `docs/handoffs/SHOT-FREE-TIP.md`, `docs/handoffs/DRYFIRE-REJUDGE.md`.
- His case: limb E 37, cord EA 313 kN, damping 0.05, no bolt. Rule 24, 28 and `run2/lock/2_build.md`, dry fire.

## Steps
1. **An independent model, written from the drawings and not from `free_check.py`:** limb with its own spread mass and bending (beam elements or a reduced model of the 3D limb), tip clamp, axle and cam with their real masses and the cam's turning inertia, string and cables as stretchy cords with mass, wrap and lift-off on the real grooves, one-sided cords (no push), the other side of the bow by symmetry and once without it. Two time steps, two mesh sizes, energy balance within 1 %.
2. Check it where the answer is known: statics (draw curve, brace), the free ringing of limb and cam, energy, and a shot against the 190 gr record. Then the dry fire: peak and TIME of cable, string, axle, tip; what makes the two older models differ, shown by tying and freeing one motion at a time.
3. Damping and stiffness: what real cords and limbs lose per cycle at this speed (sources, labelled), Dyneema's stiffness at a millisecond. Say which of 0.025 / 0.05 / 0.10 is defensible for a peak in the first few milliseconds, and how much it matters.
4. Published measurements of a compound bow's or crossbow's string or cable force in a dry fire or shot, as a ratio to the static force: search well (journals, theses, patents, makers' tests). Compare ratios, not newtons.
5. One subagent attacks the model (signs, inertia, contact, missing motion) before you believe it.
6. The answer: one design load with its band, and how sure. Then each part of `parts.md` at that load, with what the loads do at the same instant instead of each at its own peak. Which parts then yield or break, and for each the smallest change; first question: does the cable's eye strength (4777 N, assumed) deserve better data? Limb clamp at the settled load on a second mesh: the 0.5 % spot 0.15 mm under the dent's rim, beside the dent Gabriel accepted at 4534.5 N.
7. If the load goes up: a cheap way to lower it (cord length or number of strands, a softer stop, cam mass, brace height) judged in the same model, with its cost in bolt energy. Nothing applied.
8. A measurement he could do on the finished bow that tells the two apart without a dry fire (for example string travel past the rest line after a normal shot, filmed): what number to expect from each model.

## Done when
One load with a band replaces the pair, or the pair stays with a stated reason and the parts are judged at the upper one. A plain paragraph for Gabriel: what holds, what does not, what we propose. The twin's typed loads are listed for CAD-RESYNC-LAST, not changed here.

## Size and budget
- Size: 5 agent-hours. Test budget: 10 min. Memory class: light (part solves on Winder, at most 250,000 nodes). needs_sw: none. Audit tier hint: full

## Out of scope; stop and park if
His CAD; changing a limit; resizing parts (own tasks afterwards).
