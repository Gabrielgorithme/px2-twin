# LIMB-CROWN2: more margin under the retainer crown (done: pick drawn, verified, root fields regenerated)

Labels: loads `simulated` (twin p2_sized states, LIMB-ROOT `loads.json`), limb E `measured` (35), other limb properties
and TPU `assumed`, stresses `simulated`, CAD numbers `CAD read` (SolidWorks 33.5, 2026-12-12). Nothing is validated.

## Plain verdict for Gabriel

- **The crown meets the 0.70 % target at full draw, and it is drawn.** The retainer's rocking face is
  wider and flatter: R 300 instead of R 140, on a head 23.3 mm wide instead of 11.2 mm. The limb's compression face
  under it at full draw is **−0.694 %** (simulated), margin 1.11 on the 0.77 % limit (was −0.750 %, 1.03).
- **The cocking (rear-stop) squeeze also drops under 0.77 % for the first time: −0.717 %** (was −0.777 %).
- **It stays symmetric, so one part still serves all four retainers.** A one-sided crown would face backwards on two
  of the four retainers (they are rotated copies, not left-hand copies). Inside today's boss it also fell short: the
  best one-sided option gives −0.703 %. Symmetric means the gentle side faces forward on every retainer; this was
  checked in the assembly.
- **Nothing else in the assembly moved or got closer.** The wider head sits under the limb where nothing else is.
  Interference and clearances are the same as before (3.15 mm to the front holder, 3.66 mm to the cushion). Each part
  gains 1.6 g. Machining: turn the head section to Ø24.2 instead of Ø9.7, then mill the profile as before
  (`docs/cad/LIMB-CROWN.md`).
- **Checked, and it holds.** Finer mesh, softer and stiffer limb material, the preloaded cushion and the E 40 limb all
  stay at or under 0.70 % at full draw (worst −0.695 %, simulated; section 1b). Draw force +2.4 %, stored energy +0.6 %,
  bolt speed +0.3 % against the original crown (simulated, `twin_compare.json`): the wider crown supports the limb a
  little further forward. The twin's root fields now show this crown.
- A first pick (head 19.4 mm, flat face ending at 3.6°) was drawn, then replaced in session 2: with softer material
  its contact slid onto the tighter end arc (−0.723 %) and it made cocking worse (−0.785 %). The drawn crown carries the
  flat face to 4.0° so both contacts stay on it.

## 1. Options (LIMB-ROOT's 2D CalculiX model, LIMB-CROWN's method, nominal material, mu 0.2, base mesh)

Verdict value = bending part (quadratic fit of the face strain 1.5–4 mm either side of the contact) + contact part
(orthotropic half-plane term on the FE pressure), LIMB-ROOT 5d, as LIMB-CROWN. Source: `results.json` (`decomp`),
`tables2.py` → `summary2.json`; profiles in `crowns.py`. Session 2 solves ran on Winder (section 4).

| Crown | Boss width, mm | State | Compression face, % (bending + contact) | FE grid min, % | Tension face, % | p max FE / flat, MPa | τ max, MPa | Contact s, mm | Limb tangent / smooth end, deg (spare) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| today: b3 drawn (LIMB-CROWN) | 11.2 | full | −0.750 (−0.674 −0.076) | −0.746 | 0.685 | 16.1 / 18.0 | 10.2 | 17.10..18.70 | 3.08 / 5.94 (2.86) | over 0.70 |
| today: b3 drawn | 11.2 | rear stop | −0.777 (−0.701 −0.076) | – | 0.711 | 16.1 / 18.0 | 9.9 | – | 3.24 / 5.94 (2.70) | WARN |
| c_R200 one-sided (apex 1.46 rearward) | 11.2 | full | −0.730 (−0.675 −0.055) | −0.731 | 0.686 | 11.6 / 13.0 | 10.0 | 16.19..18.39 | 3.11 / 5.94 (2.83) | over 0.70 |
| c_R200 | 11.2 | rear stop | −0.754 (−0.700 −0.054) | −0.757 | 0.712 | 11.4 / 12.8 | 10.4 | 16.79..19.09 | 3.31 / 5.94 (2.63) | under 0.77 |
| c_R250 one-sided (2.85) | 11.2 | full | −0.716 (−0.676 −0.040) | −0.721 | 0.686 | 8.7 / 9.7 | 9.8 | 15.24..18.14 | 3.15 / 5.94 (2.79) | over 0.70 |
| c_R250 | 11.2 | rear stop | −0.739 (−0.701 −0.039) | −0.746 | 0.712 | 8.4 / 9.4 | 10.1 | 16.04..19.14 | 3.38 / 5.94 (2.56) | under 0.77 |
| c_R300 one-sided (4.00) | 11.2 | full | **−0.703** (−0.677 −0.026) | −0.710 | – | 5.9 / – | – | 14.30..18.50 | – | over 0.70 |
| f_R300 symmetric wide (drawn first, replaced) | 19.4 | full | −0.692 (−0.666 −0.026) | −0.700 | 0.675 | 5.9 / 6.6 | 9.2 | 20.20..24.20 | 3.58 / 5.94 (2.36) | PASS 0.70 at nominal only |
| f_R300, mesh ×2 | 19.4 | full | −0.692 (−0.665 −0.026) | −0.701 | 0.675 | 5.9 / 6.6 | 11.0 | 20.25..24.20 | 3.58 / 5.94 (2.36) | converged (Δ 0.0006) |
| f_R300 | 19.4 | rear stop | −0.785 (−0.696 −0.089) | −0.761 | 0.701 | 18.7 / 20.9 | 9.2 | 21.70..24.40 | 3.75 / 5.94 (2.19) | WARN (contact on the R 15) |
| f_R450 symmetric wide | 27.5 | full | −0.841 (−0.657 −0.184) | −0.631 | – | 38.5 / – | – | 27.60..28.70 | 4.00 / 5.94 | over 0.77: contact on the R 15 |
| f_R300, soft material | 19.4 | full | −0.723 (−0.670 −0.053) | −0.710 | 0.676 | 9.0 / 10.1 | 8.3 | 20.30..24.30 | 3.66 / 5.94 | over 0.70: contact on the R 15 |
| **f_R300e (R 300 to 4.0°, pick, drawn)** | **23.3** | **full** | **−0.694** (−0.668 −0.026) | −0.700 | 0.675 | 5.9 / 6.6 | 9.2 | 20.20..24.20 | 3.58 / 5.94 (2.36); R 300 runs to 4.0 | **PASS 0.70**, τ ok, slope ok |
| **f_R300e** | **23.3** | **rear stop** | **−0.717** (−0.693 −0.024) | −0.724 | 0.700 | 5.4 / 6.1 | 9.2 | 21.50..25.80 | 3.88 / 5.94 (2.05) | **under 0.77** |
| f_R300e, soft material | 23.3 | full | −0.693 (−0.667 −0.026) | −0.700 | 0.675 | 5.0 / 5.5 | 8.3 | 20.30..24.90 | 3.72 / 5.94; R 300 runs to 4.0 | PASS 0.70: contact stays on the R 300 |

| c_R350 one-sided (4.47) | 11.2 | full | −0.718 (−0.680 −0.038) | −0.714 | 0.681 | 7.9 / 8.9 | 10.3 | 13.58..19.98 | – | over 0.70: contact reaches the R 15 |

The one-sided family inside the boss bottoms out at c_R300 (−0.703 %): the bending part does not move (−0.677..−0.680)
and at R 350 the gentle face is too short (3.4°), so the contact reaches the R 15 again.

What the numbers say (rule 2, sensitivity): the bending part is set by where the contact sits, not by the crown's
radius: −0.674..−0.677 % for contacts at s 15–18, −0.666 % at s 20–24 (f_R300, the contact moves forward onto the
wider face where the limb's bending moment is lower). The contact part falls with the radius as long as the contact
stays on the gentle face (R 140 −0.076, R 200 −0.055, R 250 −0.040, R 300 −0.026) and jumps as soon as the limb's
tangent passes the end of the gentle face and the contact rides onto the R 15 (f_R450 full −0.184, f_R300 rear stop
−0.089). That edge is the governing sensitivity: f_R300's full-draw tangent is 3.58° against its 3.6° junction.
Hence f_R300e. Mesh ×2: Δ 0.0006 points (negligible, checked). The material range, E 40 and the preloaded cushion
moved LIMB-CROWN's verdict by −0.004/+0.005 points; for f_R300 they were run because they could move the contact
across the 3.6° edge; the soft run did (−0.723 %), which is why the pick is f_R300e: same nominal full draw
(−0.694 %, the extra face is not touched there) with 0.42° of R 300 beyond the full-draw tangent and the rear stop
on the R 300 too. Mesh ×2 on f_R300 (same full-draw contact, same mesh) stands for f_R300e's nominal full draw; its own
mesh ×2, material range and cushion runs are the `f300e_ver` batch (next steps).

## 1b. Verification of the drawn pick f_R300e (session 3, Winder, `f300e_ver` + `f300e_fields`)

Same method and columns as section 1, from `tables2.py` → `summary2.json` (every row re-read from a finished solve).
The full-draw target is ≤ −0.70 %; the rear stop is WARN-only against 0.77 % (DESIGN_LOCK 2).

| Case | State | Compression face, % (bending + contact) | FE grid min, % | p max FE / flat, MPa | τ max, MPa | Contact s, mm | Tangent / smooth end, deg (spare) | Verdict |
|---|---|---|---|---|---|---|---|---|
| nominal (section 1) | full | −0.694 (−0.668 −0.026) | −0.700 | 5.9 / 6.6 | 9.2 | 20.20..24.20 | 3.58 / 5.94 (2.36) | PASS 0.70 |
| mesh ×2 | full | −0.694 (−0.667 −0.026) | −0.701 | 5.9 / 6.6 | 11.0 | 20.25..24.20 | 3.58 / 5.94 (2.36) | PASS; converged, Δ 0.0004 pt |
| soft material | full | −0.693 (−0.667 −0.026) | −0.700 | 5.0 / 5.5 | 8.3 | 20.30..24.90 | 3.72 / 5.94 (2.22) | PASS |
| stiff material | full | −0.695 (−0.669 −0.026) | −0.701 | 6.8 / 7.6 | 10.4 | 20.10..23.50 | 3.45 / 5.94 (2.49) | PASS |
| preloaded cushion (TPU E 30) | full | −0.695 (−0.667 −0.028) | −0.703 | 6.5 / 7.3 | 9.6 | 18.70..23.10 | 3.37 / 5.94 (2.57) | PASS |
| limb E 40 | full_E40 | −0.694 (−0.667 −0.026) | −0.700 | 6.2 / 7.0 | 10.0 | 20.20..24.50 | 3.64 / 5.94 (2.30) | PASS |
| nominal (section 1) | rear stop | −0.717 (−0.693 −0.024) | −0.724 | 5.4 / 6.1 | 9.2 | 21.50..25.80 | 3.88 / 5.94 (2.05) | under 0.77 |
| soft material | rear stop | −0.718 (−0.697 −0.021) | −0.722 | 4.5 / 5.1 | 8.6 | 21.50..26.40 | 4.02 / 5.94 (1.92) | under 0.77; slope 0.08° short (decision 6) |
| limb E 40 | rear_stop_E40 | −0.716 (−0.692 −0.023) | −0.723 | 5.7 / 6.4 | 10.0 | 21.50..26.10 | 3.94 / 5.94 (2.00) | under 0.77 |
| nominal | brace | −0.341 (−0.178 −0.164) | −0.236 | 34.3 / 38.3 | 11.8 | 15.30..15.50 | 0.47 / 5.94 (5.47) | low strain; τ 11.8 (b3_drawn 11.6) |
| nominal | shot | −0.314 (−0.156 −0.158) | −0.210 | 33.1 / 37.0 | 11.2 | 15.30..15.50 | 0.39 / 5.94 (5.55) | low strain; τ 11.2 (b3_drawn 11.1) |

Worst full-draw case −0.695 % (stiff, cushion): margin 0.77 / 0.695 = 1.108, so the ≥ 1.10 target holds in every
checked case. Every input moved the verdict by ≤ 0.002 points (negligible, checked): the contact stays on the R 300 in
every case. Shear ≤ 11.8 MPa against 15 (margin 1.27). Brace and shot load the crown's rear nose (R 10, s 15.3–15.5)
exactly as on b3_drawn: same nose, same pressure, so those states did not change.

Draw force, energy and speed (`twin_compare.py cad b3_drawn f_R300e` → `twin_compare.json`, simulated, two-support
root option on p2_sized, change against today's CAD crown applied to the twin; rigid and b3_R140 rows of LIMB-CROWN
kept): b3_drawn peak hook +0.76 %, energy −0.01 %, speed −0.01 %; **f_R300e peak hook +2.36 % (320.0 N), stored
energy +0.61 % (14.72 J), bolt speed +0.30 %**. The wider crown carries the limb about 2.5 mm further forward
(contact s 20–24 instead of 17–19), which stiffens the root slightly. Crown reaction at full draw 533 N per limb
(b3_drawn 556 N).

Root fields: `data/fe_fields/limb_root/root_<state>.json` (six states) regenerated on f_R300e (`ROOT_GEO` in
`docs/fe/limb_root/export_fields.py`); their `contact_strain` block reads −0.694 % full, −0.717 % rear stop,
−0.694 % full E 40, −0.716 % rear stop E 40. The tip files do not depend on the crown and were not rewritten.

## 2. Orientation (read from A. Riser, 2026-12-12)

Session 1 found the four retainers are one Top and one Bottom part placed by SolidWorks mirror-component instances
that rotate the part: the part's +y faces forward on two and backward on two (table below), so a one-sided crown would
need left-hand copies of both parts and the A. Riser mirror features changed in the UI.

| Instance | Limb | Part +y · limb +s (session 1) |
|---|---|---|
| TopCylLimbRetainer-1 | left upper | −1 |
| BottomCylLimbRetainer-1 / TopCylLimbRetainer-2 (duplicate) | left lower | +1 |
| TopCylLimbRetainer-3 | right upper | +1 |
| BottomCylLimbRetainer-2 | right lower | −1 |

With the symmetric pick, every instance (all five) shows **two R 300 cylindrical faces whose axes lie 294.97 mm from
the post axis, 20.24 mm apart along the limb's 15° line, symmetric about the post axis** (read from the rebuilt
assembly): the gentle face is on the forward side of all four retainers whatever their mirror sense. No part file,
configuration or mirror feature was added.

## 3. CAD (done)

CylLimbRetainerStock Sketch4 edited in place, three dimensions: D3 R 140 → 300, D7 176.3 → 176.0° (junction 4.0°),
D2 20 → 101.885° (side lines still tangent to the post circle; the R 15 then ends at 5.938° as modelled). Read back:
matches the model to 0.1 µm; fully defined; 0 rebuild errors on the stock, Top and Bottom; Fillet1 and CrownEndBreak
unchanged (error 0). Saved (backup `PX2_backup_2026-12-12_LIMB-CROWN2_run2_round2.zip`), STEP re-exported, snapshot
`data/cad_snapshots/2026-12-12_LIMB-CROWN2_retainer_crown.json`, classified in `classification.json`. Interference
and clearances: `docs/cad/LIMB-CROWN.md` (LIMB-CROWN2 section) and the snapshot; no new partner, clearances unchanged.
A. Riser and PX2 not saved (no mate or position change). Masses +1.628 g per part. (f_R300, D7 176.4 / D2 85.276, was
drawn and saved first in this session and replaced; its numbers are in the table.)

## 4. How the solves run now

The PC is saturated (three agents and the merge suite), so `root2d.run_deck` now sends each deck to Winder through
`tools/fe`'s queue (`ccx.run_ccx(where="winder")`): the deck is copied to `C:\PX2work\fe_cache\limb_crown2_<hash>\`
(the runner only takes decks under the cache), solved, and `.frd/.dat/.sta/.log/.cvg` copied back next to the local
deck. Local only if Winder fails (`PX2_ROOT2D_LOCAL=1` forces it). A cached `.frd` counts only if its `.log` shows
CalculiX finished (`solve_finished`), so the part-written decks from session 1 are re-solved, never read. Same deck,
same method. About 5 min per solve on Winder. Nothing in `fe_cache` was deleted (the coordinator cleans it).
Caveat: several `run_options.py` batches running at once each rewrite `results.json` with what they read at start, so
some entries got lost (c_R300 full lost its non-decomposition fields, f_R450 its entry): `tables2.py` re-reads every
finished solve from the cache and is the source for the table.

## Decisions

1. **Symmetric wide boss (f_R300e) over a one-sided rocker.** One-sided inside the boss levels off at −0.703 %
   (c_R300) and would need left-hand copies of Top and Bottom plus mirror-feature changes in A. Riser. The wide
   symmetric crown reaches −0.694 % with one part and no assembly change (DESIGN_LOCK 0: the option that works and
   disturbs the least). Gabriel's "slowly get further apart" intent is kept: the R 300 face falls away from the limb
   gently on both sides.
2. **R 300, not R 450.** R 450's face is so flat that the full-draw contact runs past its end onto the R 15
   (−0.841 %). Bigger is not better beyond the point where the limb's tangent leaves the gentle face.
3. **Widened head drawn by changing the side-line angle (D2), keeping the side lines tangent to the post circle.**
   Alternatives: vertical walls (would break the tangency relation to the post and need new relations), a separate
   boss feature (a patch, against the spec). Changing three existing dimensions keeps the sketch, the fillets and the
   relations as they were.
4. **R 300 carried to 4.0° (f_R300e) rather than stopping at 3.6° (f_R300).** f_R300 passed at nominal but its
   full-draw tangent (3.58°) sat on the 3.6° junction: soft material put the contact on the R 15 (−0.723 %) and the
   rear stop too (−0.785 %). Carrying the face to 4.0° costs 3.8 mm more head width (23.3 mm, envelope R 12.06 under
   the R 12.5 counterbore) and gives −0.694 % / −0.717 %. A smaller radius carried further was not taken: the contact
   part grows as R falls (section 1). Drawn before the material runs because the drawing is three dimensions and Winder
   time is the bottleneck.
5. **Solves moved to Winder** (coordinator 12-12) with the deck staged under `fe_cache`; nothing else in the method
   changed.
6. **Slope spare at the rear stop: 2.05° nominal accepted, although soft material gives 1.92° (E 40: 2.00°).** The
   ≥ 2° spare is a LIMB-CROWN criterion judged at nominal material; at full draw every case keeps ≥ 2.22°. The soft rear
   stop is a WARN-only state, its contact stays on the R 300 (contact part −0.021 %, the smallest of all cases) and its
   compression is −0.718 %, under 0.77 %. Alternatives: carry the R 300 further (head wider than the 23.3 mm that fits
   under the R 12.5 counterbore with 0.44 mm to spare, so a counterbore change too), or a smaller radius carried
   further (contact part grows, full draw over −0.70 %). Neither is worth a change for 0.08° on a WARN-only state.
7. **`twin_compare.json` merged, not overwritten.** The script writes only the crowns it was asked for; the rigid and
   b3_R140 rows that LIMB-CROWN's handoff quotes were put back next to the new b3_drawn and f_R300e rows.

## Next steps

None: options, pick drawn and verified, fields regenerated, draw/energy/speed compared. The f_R300 stiff/cushion requests
mentioned in session 2 were never needed.

