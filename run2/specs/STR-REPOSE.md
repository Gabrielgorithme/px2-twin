# STR-REPOSE: brace and full-draw poses re-solved on today's bow, before LIMB-PATH (coordinator 12-16, Gabriel's string-length question)

Gabriel 12-16: "I feel like the string lengths optimization was a while ago … see if it's still good … This could impact
limbs shape." Audit (coordinator's subagent, simulated, notes C:\PX2work\scratch\string_audit\STRING_AUDIT.md, scripts
there): STR-03 (12-02) sized the strings (later TENS-OPT knob (b), STR-MODEL real cords 0.749 %, TWIN-FIX4 post at (b)).
Full draw still consistent (twin vs CAD 0.2 mm at the cam axle; 0.6 mm with the crown root). The CAD's Preload pose is
stale (CAD-A2, 12-03): brace axle 2.66 mm off, cam turned 5.2°, brace strain 0.156 % vs 0.196 %. Twin draw_force uses a
rigid clamp: the crown f_R300e and the pre-squeezed TPU pad (12-11/12) are not in it. 12-13 cam edit: string track
unchanged (0.002 mm), cable-layer rim moved ~0.4 mm (median).

## Job (model only, no SolidWorks)
1. Put the crown + TPU root into the pose solve (as LIMB-ROOT / the audit's crown root model did) and re-solve brace
   (Preload) and full draw (Load) at E37 with today's string/cable lengths and Tensioner setting. Limits unchanged
   (0.77 % strain). Old (CAD-A2) vs new pose table: cam angles, axle positions, limb tip, strain, stored energy.
2. Take-up table for the Tensioner at 0.71 (today), 1.2 and 1.64 mm: strain, stored energy, 154 gr bolt energy
   (loss model and best estimate), shot loads at E37, cam H1 root and Tensioner margins. Report only: the setting is
   Gabriel's.
3. Check the cam's cable wrap arc after Gabriel's 12-13 edit (rim moved ~0.4 mm): cable length change and its effect.
4. Write the Preload and Load poses (limb centreline with pad/crown contact, cam angles, string/cable paths) to a data
   file LIMB-PATH reads, at the setting the coordinator names (today's unless Gabriel changes it).
## Handoff
docs/handoffs/STR-REPOSE.md: plain summary first, then the tables. Label simulated / estimate.
