# HW-BUY: a shopping list for the crossbow's hardware

Gabriel 12-13, his words (his town left out of this public file): "New task : Hardware procurement
For every spring in the trigger system and specific hardware in the crossbow, find a cost effective source.
I live in [France] and am buying the materials as an indivdual, no VAT
If the agents can't find a source for a hardware part such as spring, dowel, etc on :
1) Amazon
2) Aliexpress
3) French website
4) European website
Then the component has to be replaced with an obtainable alternative.
In the case of a french/european hardware website purchase, group them as much as possible. If a relatively easy
substitution allows for buying higher on my sources list, substitute.
No purchasings by agents of course, just a clearly labeled shopping list which directly says the purpose and mechanism of
all parts."

## Rules
- Research only. No purchases, no carts, no accounts, no sign-ins, no forms, no messages to sellers. Read public product
  pages only.
- Never put personal data (his name, town, address, email) in a search, URL or file. "Shipping to France" is enough.
- Prices are what an individual in France pays: VAT included (he can't recover it) plus shipping to France, in euros,
  with the date seen. Mark each price "seen on <date>"; prices move.
- **Getting to the shops (Gabriel 12-13: "I just remembered Claude can't access Amazon directly I think, don't hesitate
  to use the browser extension or whatever is practical").** Plain web fetches are often blocked by Amazon and
  AliExpress. Use a real browser: the built-in browser pane (`mcp__Claude_Browser__*`) first, or Claude in Chrome
  (`mcp__claude-in-chrome__*`, his real Chrome) if the pane is refused or shows no prices. In either one:
  - read pages only (search results and product pages, with get_page_text / read_page rather than screenshots);
  - never add to cart, never sign in or out, never accept terms, never change his location or account settings;
    decline non-essential cookies;
  - in Chrome, work in a new tab you open and close it when done; don't touch his other tabs;
  - a CAPTCHA or a login wall: stop on that site, note it, and move on to the next source (never solve one);
  - if his browser shows prices for his own delivery address, that's fine to record, but write only "France" in files.
  If no browser tool is available in your session, say so in the handoff and use web search results with the
  listing's own text, marked "from search listing".

## Work
1. **The list of parts to buy.** Every spring in the trigger system, and every specific hardware part in the crossbow
   (dowels, pins, special screws, nuts, washers, bearings, bushings, e-clips, inserts, the 12.9 M4x12 countersunk screws
   HANDLES recommends, the M6x20 knob screw from DRY-FIX). Take them from the CAD exports, the design lock and the
   handoffs. Skip parts he machines or prints himself. For each: the exact spec (size, material, grade, spring rate,
   free and working length, wire diameter, the force it must give, from the sims), quantity, and what it does.
2. **Sources, in his order:** Amazon (amazon.fr) → AliExpress → a French website → a European website. Take the first
   source on that list that sells the exact spec, or a spec the function allows. Give the link, the price, the pack size,
   shipping, and the delivery time.
3. **Substitutions.** If a part can't be found on any of the four, or if an easy change lets it be bought higher on his
   list, propose the substitute. Check that the function still works: spring force at its working length against what
   the trigger sims need (latch_contact, the sear and nut springs; quote the numbers), fit and clearance in the CAD, and
   strength. Mark every substitution clearly, and list the CAD change it needs. Don't apply anything to the CAD, the twin
   or a test. Applying substitutions is a later task once he has seen the list.
4. **Grouping.** Group the French and European website purchases into as few orders as possible (one shop for many
   parts beats the cheapest shop per part when shipping is counted). Show the total per order and the grand total.

5. **Tools, a separate list** (Gabriel 12-13: "separate list if I need to buy a reamer or whatever. I already have the
   string tools."). Every tool the parts need that a hobby machinist may not have: reamers for the press and slip fits
   (dowel holes, bushing bores), taps (including for any threaded inserts), insert installation tools, special drills or
   cutters, spring or e-clip pliers. Take them from the CAD's hole sizes and tolerances and the hardware chosen above.
   Leave out string-making tools (he has them) and the corner-radius end mills and T-cutter he already uses (DESIGN_LOCK).
   For each tool: what it's for (which holes or parts), the size and tolerance class, and the same sources, order and
   price rules. Mark the ones he can skip with a workaround.

## Hand in
- `docs/procurement/SHOPPING_LIST.md`: grouped by order (shop), each line with the part, its purpose and mechanism in one
  plain sentence ("compression spring that pushes the sear back under the nut after the shot"), the spec, quantity, link,
  price and pack size. Substitutions flagged at the top. A `shopping_list.csv` with the same rows.
- `docs/procurement/TOOLS_LIST.md` + `tools_list.csv`: the tools, kept apart from the parts.
- `docs/handoffs/HW-BUY.md`: a plain summary first, then `## Decisions`.
