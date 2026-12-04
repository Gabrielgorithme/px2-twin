# Spec for TENS-ROOT: the Tensioner wing root, checked properly and redesigned if it fails

Added 2026-12-03 23:45 by the coordinator, deciding TENS-OPT's question (CLAUDE.md decision rule: the option that undoes least; Gabriel can veto in the morning).

## Why
TENS-OPT (`docs/handoffs/TENS-OPT.md`, summary and §13; scripts `docs/tens_opt/wing_fe.py`, `wing_geom.py`, `wing_report.py`) found with a rough 3D FE that the wing's **S-shaped root** fails at a normal 154 gr shot at every knob setting, **and on today's part**: 6061, margin 0.50 at E40. The root is a ~17 mm long, ~4 mm thick step into the Tensioner's central block. AS-SIZE's flat hand check missed it. The FE is rough: confirm or refute it before anything is cut.

## Step 1: check it properly (decide on numbers, not the rough model)
- **Load cases:**
  - the knob at (b) B(−190.5, ±38.5) and (c) B(−197.0, ±40.0), plus today's knob for reference;
  - a 154 gr shot at E40 (the governing after-shot case, BAL-04, AS-SIZE);
  - the rear-stop load;
  - one accidental dry fire (DESIGN_LOCK §21: no yield, no fracture; TENS-OPT's dry-fire EA 271 at (b), 266 at (c)).
- **The model:**
  - the real Tensioner geometry (read the CAD or AS-SIZE's geometry; TENS-OPT's `wing_geom.py`) and the real supports: how the central block is held, screws, contact;
  - converged: halve the mesh at the root until the peak moves < 5 %, and report the singular points separately from the real stresses;
  - a hand check for the root as a curved or stepped beam (bending plus the S-step's stress concentration) next to the FE.
- **Memory:** TENS-OPT's FE took 9.6 GB and starved the PC at 23:00. Keep any run under about 4 GB (sub-model the root, coarser away from it). Check `python -I C:/PX2work/run2_state/mem_guard.py --once` before a big run.
- **Verdict:** does the root pass at today's part, at (b), at (c)? Give the margins in 6061-T6 and in 7075-T6.

## Step 2: if it fails, redesign the root (keep every function, CLAUDE.md 8a)
- **List the Tensioner's functions first**, with numbers before and after:
  - tensioning range;
  - the dog-leg slot from TENS-OPT carrying (b) and (c), and the take-up leg;
  - clearances in every pose;
  - assembly order;
  - mounting to the body;
  - mass.
- **Options to compare** (8b: a simple one next to the best one):
  - a longer, solid joint into the central block (TENS-OPT's suggestion);
  - a thicker root;
  - the material changed to 7075-T6;
  - combinations.
  Say what each changes physically and its mass.
- **Gabriel's machining rule** for aluminium plates (DESIGN_LOCK §6): lying flat, tool along the thickness, internal corners ≥ R1.1 (R0.6 strict minimum), no side milling, no second set-up.
- **Gabriel's own ask for this part:** the wing boss follows the cable force line, not the groove direction ("a lobe of material that serves almost nothing"). Keep TENS-OPT's force-line wing outline and extend the idea to the root.
- If it passes as is: say so plainly; CAD-A3 then draws TENS-OPT's change list unchanged.

## Output
`docs/handoffs/TENS-ROOT.md`:
- the plain verdict;
- the convergence table;
- the hand check;
- the margins table: case × setting × material;
- the function list before and after;
- the options compared;
- the recommended root, as a frame-B CAD change list that adds to or replaces TENS-OPT's list for CAD-A3: the wing and root outline with design-intent dimensions, and the fillets and chamfers to restore;
- `## Decisions`.

Stop with `needs_human` only if every option lowers a margin below what Gabriel set, or changes the look beyond the Tensioner's wings and root.
