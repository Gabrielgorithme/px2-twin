# BOW-PAPER: close the paper items of the 12-14 build-readiness sweep (cam bearing check, knob torque, PLA spacers)

The sweep (docs/reviews/BUILD_READINESS_2026-12-14.md, an agent's reading of the handoffs) is model output: check each
item against its sources before acting. 
1. **The cam bearing is HK0608 (INA), and it is in the real cams.** Gabriel 12-14: "The cams do have bearings,
   HK0608-INA". The sweep's "no bearing" was wrong: the CAD's Ø10 bore on the Ø6 pin is the HK0608's envelope, and only
   the bearing part is missing from A. Cam (a model is in OneDrive\PX2\Bearings\HK0608.SLDPRT). The CuSn8 sleeve from
   AS-SIZE is not used. Still check, from INA's own data: C0 and the static safety at the worst shot (2298 N at 154 gr,
   E40) and in a dry fire (3.6-4.0 kN), whether the hardened ISO 8734 m6 pin is a fit raceway (hardness, finish,
   tolerance as INA states for HK on a shaft), and the bore fit in 7075. If the dry-fire load exceeds C0, say what that
   means (brinelling, not a break) and whether anything should change. Add a list line "HK0608 INA, 2 (you have
   them)" at no cost unless he needs spares. Write the CAD insertion as steps for BOW-CAD.
2. **CableKnob M6 tightening (sweep item 3):** loose, margin 0.75 on a 154 gr shot (FE-KNOB); at 8 kN preload, 0.92 in
   10.9 (AS-SIZE-FE). Derive the tightening torque range for his M6 x 20 10.9 (with the threadlocker on the list, K
   factor stated) that meets the margins, check whether the 3-5 kN figure holds, and write it on the shopping list's
   screw table and in the bench sheet or an assembly note.
3. **PLA LimbClampSpacers under the M4 clamp preload (sweep item 5):** about 60 MPa against about 50 MPa (both assumed).
   Check it with the real preload range (his kit M4, torque by hand or a stated value) and PLA's compressive strength
   and creep; Gabriel 12-14: "I can do them in black POM if needed". If PLA fails, check black POM (compressive
   strength and creep under the same preload, his kit torque); if POM passes, that's the fix (shopping list: POM stock if
   he needs it, CAD material note for BOW-CAD). If POM fails too, say what would pass.
List, CSVs and Excel updated via make_xlsx.py where they change. No CAD change here. Hand in docs/handoffs/BOW-PAPER.md,
plain summary first, then ## Decisions.

## Added 12-14 14:05: the cam axles, and a better bearing (Gabriel)
- **The cam axles are NRB 6 x 25 needle rollers, not ISO 8734 dowels** (Gabriel 12-14: "The cam axles are NRB-6X25
  needles, not a random dowel"). So the raceway is a hardened, ground needle: the 0.48-0.68 "on the dowel raceway"
  figures don't apply; use the full-hardness ratings (0.72-0.93 at 154 gr, about 1.40 at 250 gr, about 0.45 in a dry
  fire, if those were computed right). Correct the handoff and the list.
- **Find a better bearing if there's an easy swap.** Gabriel: "it doesn't feel great knowing the margin is supposed to
  be 3 and We're barely at 1, unless we have a reason to know it's fine. If there are alternatives bearings that make the
  margin better and are an easy swap i'll take it." Compare, from the makers' data (INA/Schaeffler, SKF, IKO, and what's
  sold on his source order), with C0, static safety at 154 gr / 250 gr / dry fire, price and the cam change each needs:
  - a full-complement drawn cup (HN0608 or equivalent) in the same Ø10 x 8 bore;
  - a wider drawn cup (HK/HN 0610, 0612...) or two HK0608 side by side, if the cam hub is wide enough (read the hub
    width from the CAD exports or cad_sync, not SolidWorks);
  - a needle bearing with a machined ring or another type that needs a slightly bigger bore, only if the cam's hub wall
    and FE-1212's cam margins (1.43 at E35) still hold (say what the bore change does to them; a new solve belongs to
    BOW-CAD);
  - and give a straight reason if the current HK0608 is in fact fine (for example, what the static rating means for a
    bearing that rotates under the load during the shot, with a cited source), so Gabriel can judge it.
  Pick the easiest swap that clearly improves the margin, or say none is worth it and why. Write the CAD change as steps
  for BOW-CAD.
