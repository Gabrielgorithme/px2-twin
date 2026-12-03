# Spec for TRIG-MFG-B: design B, the simplest catch insert Gabriel can make at home

Added 2026-12-03 12:20 by the coordinator. Gabriel asked for **two designs in parallel**, and will pick one (task GAB-PICK):
- **Design A = TRIG-MFG** (`run2/specs/TRIG-MFG.md`, running): the insert held by metal in every in-plane direction, wire-EDM cut and bought from PCBWay.
- **Design B = this task:** the simplest, cheapest option.

Read `run2/specs/TRIG-MFG.md` first: its machining rule, "Preserve every existing function", "Keep" and "Checks" sections apply here in full, except where this spec says otherwise.

## Gabriel's brief for design B (12-03)
- **The insert is as simple as possible: preferably just a flat block** (a rectangular bar, plus the catch edge radius and any chamfers it needs), at a **standard thickness**, so that he can **grind it at home from simple stock**.
- **The aluminium constrains it only in the critical direction(s):** the force that pushed us to a geometric hold-down in the first place. That is TRIG-CHK2 pass 2–3's finding: under load the 7075 under the insert bends away and pulls the heel bond apart (tension/peel of 295–312 MPa on the deep floor, several times epoxy strength). So **metal must take every load that would put a bond line in tension or peel**; the other directions may be held by the pocket walls in compression and by the adhesive in **shear and compression only**.
- Sideways (along y) is adhesive, as in design A.

## Rules for B
- **Exception to DESIGN_LOCK section 3 for design B only (Gabriel's instruction):** the adhesive may carry load, but **only in shear and compression**, checked against a stated epoxy allowable with margin (tag it `assumed` with its source, e.g. a structural epoxy datasheet, and use a conservative value). No bond line may end up in tension or peel in any load case (600 N μ 0.30, 517 N, tolerance spread, bond-lost case): show the bond stresses with signs. If a direction can't be held without the bond in tension, metal holds it.
- **Stock and making:** find standard hardened or hardenable stock whose thickness and width are close to what the nut needs, so only the length, the catch edge and chamfers are ground: e.g. HSS tool bit or parting-blade blanks, ground flat stock (gauge plate, O1/1.2510, sold annealed: hardened at home, then the faces touched up), carbide strips. Keep **≥ 58 HRC on the catch face** (DESIGN_LOCK section 3: R9a's 3000 MPa allowable assumes it), or show the contact check passes with the chosen material's own allowable. Give 2–3 stock options with standard sizes, where to buy them (generic sources, no ordering), and the home-making steps (cutting, hardening if needed, grinding, how to make the R0.05–0.20 catch edge).
- **The nut adapts to the block**, not the reverse: pocket sized to the block's standard dimensions, machinable flat on Gabriel's machine (internal corners ≥ R1.1, R0.6 strict minimum; corner reliefs or chamfers so a square block seats; no side milling, no second set-up).
- The latch (catch face position and angle, sear contact, pivots) stays exactly where it is. The block may sit deeper or longer in the nut only if the nut's walls and thin sections still pass.
- **Release block:** apply the same idea (a simple ground block held by aluminium only where a bond would be in tension) if it works; otherwise say so and design B uses design A's release block.

## Working next to TRIG-MFG
Both tasks run at the same time on their own branches. **Don't edit existing shared modules or data files in place** (e.g. `trigfix_parts.py`, TRIG-CHK2's checkers): copy what you need into your own files (`docs/trigger_mfg_b/` or a new module named for this task), so the two branches never conflict.

## Output
`docs/handoffs/TRIG-MFG-B.md`:
- a one-paragraph summary for Gabriel in plain words, then the design (picture-level description and dimensions), the stock options and home-making steps, rough cost and time;
- the function list (TRIG-MFG's "Preserve every existing function") with numbers before and after;
- the checks table (part, check, value, limit, pass/fail, tag), including every bond line's stress with its sign;
- the corner list for the aluminium parts;
- a drawing table in the CAD-D format (frame B, lines and arcs with dimensions) for CAD-D1/CAD-D3, in case Gabriel picks B;
- a `## Decisions` section.
