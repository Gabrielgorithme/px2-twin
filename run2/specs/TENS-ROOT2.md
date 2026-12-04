# Spec for TENS-ROOT2: the Tensioner redesigned to pass (7075-T6, solid root, wing fixed at the slot end)

Added 2026-12-04 05:45 by the coordinator, from TENS-ROOT's verdict and its section 7.

## Why
TENS-ROOT (`docs/handoffs/TENS-ROOT.md`) found, with converged FE and a hand check, that **today's Tensioner fails at a normal 154 gr shot at E40**: its S root reaches 633 MPa, margin 0.44 in 6061-T6 and 0.80 in 7075-T6. TENS-OPT's new wing fails worse. The direction that passes is a **7075-T6 Tensioner with the N4 solid root and more wing material around the end of the take-up leg**. The coordinator decides that direction (CLAUDE.md decision rule: it's the only one that passes without moving finished parts); Gabriel may veto.

## Work
Do TENS-ROOT §7, items 1 to 6, in full:
1. close N4's convergence at the front corner;
2. fix the wing at the leg end: compare the options, target ≥ 1.0 at a 154 gr shot at E40, and dry fire ≥ the cam's EA 266 kN in 7075;
3. every Tensioner function with numbers before and after;
4. machinable lying flat, with the set-up for each feature;
5. the frame-B CAD change list for CAD-A3, with design-intent dimensions and the fillets and chamfers to restore;
6. AS-SIZE's Tensioner rows restated.

Reuse `docs/tens_root/` (root_fe.py, geom_occ.py, hand_check.py). Every existing function is kept (CLAUDE.md 8a). Gabriel's force-line wing idea stays.

## Time and memory (TENS-ROOT ran out of time three sessions in a row)
- **Write `docs/handoffs/TENS-ROOT2.md` early** (after the first result) and update it as you go. Commit after every FE run.
- **At most 6 FE runs per session**, each under about 3 GB (`mem_guard.py --once` before a big run). Refine locally, not globally.
- If the work won't fit one session, finish items 2, 3 and 5 for the best option first, then stop with `needs_human`, saying exactly what's left.

## Output
`docs/handoffs/TENS-ROOT2.md`: the verdict with margins at (b) and (c), shot / rear stop / dry fire, in 7075-T6; the options table with mass; the functions table; the set-ups; the CAD change list; `## Decisions`.
