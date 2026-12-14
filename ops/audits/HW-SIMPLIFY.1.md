# Audit HW-SIMPLIFY #1 — PASS-WITH-NOTES
Run 2, 2026-12-14T09:00:49+01:00, branch `run2/HW-SIMPLIFY`.

I'd pass HW-SIMPLIFY with notes: nothing I checked would produce a wrong part, a wrong number or an unsafe mechanism.

**What I checked**
- **Acceptance lines:** all three are met. The handoff, the three CSVs, the generator script and the Excel file (with an empty "Gabriel's pick" column) are all there. Nothing was changed under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`.
- **Main result (stop bolt, I1):** the source numbers are in TRIG-HW line 55: 667 N on the bolt, 690 MPa at the groove root in the Fire position, 301 MPa on the full section. DESIGN_LOCK line 134 gives Rm about 1300 for an ISO 8734 dowel. That makes 1300 / 301 = 4.32 against 2000 / 690 = 2.90 today, as the builder wrote. CAD-D5 confirms the Safe position is gone and that the detent wire is what really holds the bolt in place along its axis. The builder replaces that with Loctite 648 in one eccentric bush, with the lever covering the ends as a backup. The bolt carries no load along its axis, so that holds.
- **Other ideas:**
  - Release-block dowel (I2): TRIG-NOBLOCK says it carries 0 N, with 51.8 MPa hole bearing.
  - K14 screw grade (I7): 2.16 × 940/1100 = 1.85, from the 2.16 in HANDLES. This lowers a margin, so it is left as Gabriel's pick, which is correct under DESIGN_LOCK section 0.
  - Eccentric bushes (I8): ±1.585° × (0.17 to 0.23)/0.20 gives ±1.35° to ±1.82°.
  - The total saving of about 108 € adds up from the ten ideas.
- **Limits:** none of the ideas touches the 600 N latch, the 0.77 % limb strain or the 120 N hand force.

**Notes (none of them block)**
1. One of the facts to record goes slightly too far. It says the Ø2.6 neck "has no function". CAD-D5 says that with the trigger pulled, TriggerRight's band sits in the neck and helps hold the bolt, though the detent wire is the real retention. Better wording: "no load-bearing function; its partial retention role and the detent wire are replaced by 648 in one bush". The 4.3 vs 2.9 figures stand.
2. That same fact calls the 667 N "simulated". TRIG-HW gets it from a hand calculation of the 150 N yank. The fact is already labelled assumed, so this doesn't change anything.
3. The AliExpress saving (I4, 30–55 €) was never read from real listings. It is clearly labelled, and task T4 has to confirm it. It makes up about a third of the 108 €.
4. The new stop-bolt retention (648 plus the lever cover) and the 1.5 mm ring wall with the wider TriggerRight slot are hand claims. T1 should check them in CAD: axial float with the lever open, and wall thickness. Its draft acceptance only asks for interference and stop angles.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Recorded fact I1 says the Ø2.6 neck 'has no function': CAD-D5 notes TriggerRight's band sits in the neck when the trigger is pulled (partial axial retention; the detent wire is the real retention). Reword as 'no load-bearing function; its retention role and the detent wire are replaced by 648 in one bush'. The 4.3 vs 2.9 numbers check (301/1300, 690/2000 from TRIG-HW l.55, DESIGN_LOCK l.134).",
    "The 667 N in fact I1 comes from TRIG-HW's hand mechanics of the 150 N yank, not a simulation; the fact is already labelled assumed, so this changes nothing.",
    "I4's 30-55 € AliExpress saving is unread (labelled assumed); it is about a third of the ~108 € total. T4 must confirm it before the total is quoted again.",
    "T1's draft acceptance should also ask for a CAD check of the bolt's axial float with the lever open past 10° (CAD-D5: boss catches only after about 1 mm) and of the ring wall next to the widened TriggerRight 4.4 slot, since retention moves from the detent wire to 648 plus the lever cover."
  ],
  "summary": "Checked the acceptance lines, the diff (study only, no protected paths), the Excel pick column, and hand-checked the I1 margin (1300/301=4.32 vs 2000/690=2.90 from TRIG-HW), I7 (2.16x940/1100=1.85, left to Gabriel), I8 (±1.35-1.82°), I2 (0 N per TRIG-NOBLOCK) and the ~108 € total. No idea goes below a DESIGN_LOCK limit. PASS-WITH-NOTES: one recorded fact slightly overstates that the neck has no function."
}
```
