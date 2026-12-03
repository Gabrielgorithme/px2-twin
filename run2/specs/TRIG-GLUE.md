# Spec for TRIG-GLUE: can an adhesive make the aluminium nut with a steel catch piece work?

Added 2026-12-03 17:10 by the coordinator at Gabriel's request. His words: "study the adhesive option again, I'm sure we can figure something out". This is a study **in parallel** with TRIG-NUT, which finishes the chosen design: a one-piece hardened-steel nut, bought (option a). Nothing waits on this task. If it finds a sound adhesive design, Gabriel will choose between the two.

## Why the adhesive was dropped (read these first)
- `docs/handoffs/TRIG-CHK2.md`, passes 2 and 3: in the TRIG-03/TRIG-FIX layouts, the bond line **opens** under load. The deep-floor bond sees 295–312 MPa in tension at 600 N μ 0.30, and the hook end 119–213 MPa in peel. Both are about ten times what an epoxy holds. So DESIGN_LOCK section 3 counted the glue as zero.
- `docs/handoffs/TRIG-NUT.md` (branch `run2/TRIG-NUT`), section 1: the catch load reaches the pivot pin by a top path (P1, along the nose top to the riser corner) and a lower path (P2, under the insert). A glue-free insert cuts P1, so P2's pocket end acts like a crack tip (2785 MPa). With glue, P1 runs **through the bond**: that is where the peel comes from.
- `docs/handoffs/TRIG-MFG-B.md`: design B (a flat block, with the aluminium holding it wherever a bond would be in tension) failed at the 7075 pocket back corner, 1084 MPa.

So the problem is not "find a stronger glue". It is **a joint geometry in which the glue only sees shear and compression at a stress an epoxy can hold with margin, while the 7075 also passes.**

## What to explore (ideas, not a list to pick from blindly)
1. **The load path, first.** Where must the steel hand the catch load to the aluminium so the bond sees shear or compression? Ideas:
   - a steel piece that wraps over the nose top, so P1 runs in steel and bears on the aluminium;
   - a large-area lap along the flanks, in shear;
   - a scarf or tapered joint that lowers the peel at the ends;
   - steel through to the pivot bore: a bushing or a pin-carried piece that the glue only locates.
   Show for each where P1 and P2 go.
2. **The adhesive:** pick 2–3 real toughened structural adhesives that are easy to buy (for example 3M DP460 or DP420, Loctite EA 9466, Araldite 2015). Give their lap-shear and peel or T-peel values with sources, and the bond-line thickness they need. Derive a **conservative design allowable**, with knockdowns for fatigue (thousands of shots), temperature, home surface preparation and scatter: state each factor.
3. **The FE:** model the bond layer as its own elastic layer (thickness and modulus from the datasheet) in the copy-based TRIG-NUT/TRIG-MFG solver.
   - Give the bond's peel (normal) and shear stress with their sign, and the 7075 and steel stresses, at 600 N μ 0.30 and 517 N.
   - Use the tolerance spread and the 14 sear positions, converged L1 → L2.
   - Reuse TRIG-NUT's exclusions and limits.
4. **Bond lost: the safety case.** If the glue lets go, what happens? It must be **safe**: the string must not release on its own. Metal must still capture the piece so it can't move enough to unlatch. Any damage should show before it can unlatch (visible yield, a stiff trigger). Say plainly whether the design is fail-safe.
5. **Proof and bench tests Gabriel can do at home:**
   - lap-shear coupons of his surface preparation;
   - a proof load on each bonded nut in a simple fixture, at 1.5× the 600 N case, before it's installed;
   - an inspection interval.

## Rules
- `run2/specs/TRIG-MFG.md` applies:
  - machining rule (7075 profile corners ≥ R1.1, R0.6 strict minimum, no side milling, no second set-up);
  - **preserve every existing function**, with a function list and numbers before and after;
  - keep the latch (catch face, R0.1 edge, sear contact, angles, pivots).
- The steel piece is either bought (wire EDM, cheapest source) or, better, ground at home from standard stock. Say which.
- For this study only, the adhesive **may carry shear and compression**, checked against your stated allowable (DESIGN_LOCK section 3's glue-zero rule is what this study questions). A bond line in tension or peel above a small stated value is a fail.
- Copy files. Don't edit TRIG-NUT's, TRIG-MFG's or TRIG-CHK2's files in place. Start with `git merge run2/TRIG-NUT` so its solver and geometry are in your worktree.

## Output
`docs/handoffs/TRIG-GLUE.md`:
1. **A verdict in plain words:** feasible with margin, feasible only with a lower margin (which one, by how much), or not feasible.
2. The options with numbers; the best design.
3. The function list; the checks table; the bond-lost case.
4. The adhesive and its allowable, with sources.
5. The bench test plan.
6. A comparison with the bought steel nut: cost, effort, risk.
7. `## Decisions`.

If no design works, say so: that is a valid result. No needs_human is needed for that, since the steel nut is already chosen.
