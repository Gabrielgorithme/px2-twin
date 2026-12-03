# Spec for NUT-QUOTE: how to quote the steel trigger nut on PCBWay, and whether it needs a drawing

Added 2026-12-03 21:40 by the coordinator. Gabriel's words: "look at the PCBWay quoting page and the previous drawing [...] and figure out: which material, tolerances and options to pick; if a drawing is necessary at all; [...] the current one is insane, they're going to quote me 10x what their normal tolerances are after manual review."

Built by a coordinator agent through `run2.py hand NUT-QUOTE` (research, no SolidWorks).

## Inputs
- The quote pack from CAD-D1: `C:\Users\gabri\OneDrive\PX2\Quotes\TriggerNut\` (PX2_TriggerNut_D2-steel.pdf, .step, _profile.dxf).
- The nut design: `docs/handoffs/TRIG-NUT.md` (one-piece hardened steel, C-open, A2/D2 or O1, 58–61 HRC, wire-EDM friendly), `docs/handoffs/CAD-D1.md`, DESIGN_LOCK section 3.
- What the nut does (so you know which dimensions really matter): the sear face and its angle, the pivot bore, the string seat. Real nut load 331–408 N; proof case 600 N.

## The questions
1. **Material and options on PCBWay's CNC / wire-EDM quote form:** which material entry, heat treatment and hardness, surface finish, process (CNC milling, wire EDM), quantity (2–5 for a hobby prototype, say which is cheapest per part), inspection, and any other option. For each pick, why, and what it costs or risks.
2. **Tolerances:** PCBWay's default (standard) tolerance class. Which features of the nut really need better than that, with the number they need and why (from the TRIG-NUT and TRIG-CHK handoffs: what fails if the dimension is off by the standard tolerance). The goal is the fewest tight callouts that still give a working nut. Gabriel can lap or stone a sear face himself: say where that is the cheaper answer.
3. **Is a drawing needed at all?** If STEP plus the form options (material, hardness, standard tolerance) is enough, say so. If something can only be said on a drawing (hardness, a tight bore, the sear face finish, a thread), say what, and whether a note in the order comment box would do instead.
4. **The current drawing:** list what on it would trigger manual review or a high price (tight general tolerances, GD&T, many callouts, finishes), and what to drop.

## Output
`docs/handoffs/NUT-QUOTE.md`: a short how-to-order sheet (each form field and the value to pick), the tolerance table (feature, needs, standard gives, keep or drop), the drawing verdict, and `## Decisions`. If a drawing is needed: a list of exactly what the simple drawing must show (views, the few dimensions with tolerances, notes such as material and hardness), for a SolidWorks task the coordinator adds.

## Rules
- Read-only on the web: no account, no login, no upload of any file, no form submission, no quote request, no chat with PCBWay. Don't put Gabriel's name, email or project name in any search or field. Prices only as published or shown without upload; if a price needs an upload, say so.
- Don't change the CAD or the quote pack.
