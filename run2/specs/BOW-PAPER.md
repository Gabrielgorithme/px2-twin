# BOW-PAPER: close the paper items of the 12-14 build-readiness sweep (cam bearing choice, knob torque, PLA spacers)

The sweep (docs/reviews/BUILD_READINESS_2026-12-14.md, an agent's reading of the handoffs) is model output: check each
item against its sources before acting. The coordinator checked item 2: AS-SIZE.md:127-129 asks for a CuSn8 6/10 x 8.4
bore sleeve, TWIN-UI's brief says HK0608 needle bearings, and neither is on the shopping list.

1. **The cam bore bearing (sweep item 2).** The cam bore is Ø10 on a Ø6 axle pin with nothing between them in the CAD.
   Compare the CuSn8 6/10 x 8.4 sleeve (AS-SIZE) with the HK0608 needle bearing (Gabriel's brief; a model exists in
   OneDrive\PX2\Bearings): static load at the worst shot (2298 N at 154 gr, E40, from the sweep's sources) and in a dry
   fire (3.6-4.0 kN), C0 and the static safety factor from the maker's data, the bore and pin fits (the HK needs a
   hardened, ground raceway: is the ISO 8734 m6 pin one?), friction and its effect on efficiency if the twin models it,
   stock and price from his source order. Pick one, with the reason; write the CAD change as steps for BOW-CAD.
2. **CableKnob M6 tightening (sweep item 3):** loose, margin 0.75 on a 154 gr shot (FE-KNOB); at 8 kN preload, 0.92 in
   10.9 (AS-SIZE-FE). Derive the tightening torque range for his M6 x 20 10.9 (with the threadlocker on the list, K
   factor stated) that meets the margins, check whether the 3-5 kN figure holds, and write it on the shopping list's
   screw table and in the bench sheet or an assembly note.
3. **PLA LimbClampSpacers under the M4 clamp preload (sweep item 5):** about 60 MPa against about 50 MPa (both assumed).
   Check it with the real preload range (his kit M4, torque by hand or a stated value) and PLA's compressive strength
   and creep; if it fails, propose the simplest fix he can make (PETG/TPU no, metal washer or aluminium spacer, a
   lower torque if the clamp still holds) and write it up.
List, CSVs and Excel updated via make_xlsx.py where they change. No CAD change here. Hand in docs/handoffs/BOW-PAPER.md,
plain summary first, then ## Decisions.
