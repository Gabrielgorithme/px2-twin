# STOPS-CAD: put TRIG-STOPS' nut and sear stops into Gabriel's CAD

TRIG-STOPS (docs/handoffs/TRIG-STOPS.md) found that today's hard Ø2 stop pins break on the first full-draw shot (the
release impact gives 1.4-2.5 kN on them) and recommended elastomer stops, as CAD steps, nothing applied:
- **Nut stop, design F:** a Ø3 hardened dowel with a printed TPU 95A sleeve (OD 6.5) in a small boss on the top edge of
  the six frame plates.
- **Sear stop, design S:** the sear's lobe stepped with a 2.0 mm rib, a Ø3 dowel + TPU sleeve stop, pin D Ø2 → Ø3, the
  stock sear spring with leg S1 cut to 7.0 and S2 bent to 194.6°, two printed spacers on pin D.
Apply exactly the steps in the handoff's CAD section, in Gabriel's SolidWorks:
1. Backup zip of every file you touch, checked before the first save; mem_guard before every save.
2. Apply the steps; zero rebuild errors; interference check at rest, cocked and fired (designed contacts only); the
   sear stays millable on his CNC from plate (corner radii ≥ 0.2, his end mills 0.2 / 0.5 / 0.75; DESIGN_LOCK).
3. Re-run the latch twin rows (R1-R12) on the new CAD and compare with TRIG-STOPS' rows.
4. Shopping list: the Ø3 dowels, the TPU sleeves (printed), the spring work; hardened parts garage work only.
5. Twin re-read of the changed parts.
If a step can't be applied as written, stop and report rather than improvise. Hand in docs/handoffs/STOPS-CAD.md, plain
summary first (what changed on which part, what he now does by hand), then ## Decisions.

## Gabriel's approval and the sear material (12-14 18:40)
Gabriel 12-14, asked whether a worker may change the sear's shape (step and rib), pin D Ø2 → Ø3 and add the boss on
the six frame plates for the stops: "Yes I approve." Build the sear in the material SEAR-7075B decides
(docs/handoffs/SEAR-7075B.md): set the CAD material to it, and if it chose 7075 with a small geometry change, apply
that change in the same pass.

## Update 12-14 21:35
SEAR-7075B kept the sear in steel and found design S's sear stop crushes its sleeve on one 1.75 mm cheek. Apply the
nut stop from TRIG-STOPS and the sear stop **as reworked in docs/handoffs/TRIG-STOPS2.md** (its CAD steps replace
design S's where they differ). Sear material: steel (4140 as in the CAD/list), not 7075.
