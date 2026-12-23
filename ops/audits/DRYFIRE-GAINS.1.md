# Audit DRYFIRE-GAINS #1 — PASS-WITH-NOTES
Run 2, 2026-12-23T14:54:08+01:00, branch `run2/DRYFIRE-GAINS`.

I found no blockers. The new shapes are in his CAD as claimed, and the governing clamp number holds. The notes below cover one understated number in the handoff and two shopping-list lines.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Limb clamp, axle bore wall at the pin's end: correct the handoff's '1.8 % at the wall, up to 0.6 mm deep over 0.1 %'. clamp_ep.json's own whole_part line says peeq_max 0.416 with 346 nodes over 1 %. I read the cached field d2489a8451a865a7: the ring at the bore wall is 5-9 % with one node at 42 %, over 1 % down to 0.7 mm and over 0.1 % down to 1.3 mm. The 1.8 % comes from a depth window that stops 2.2 mm under the slot face and misses the worst side of the bore. It does not block: every node over 3.5 % has all three principal stresses negative except for tension up to about 116 MPa in the lower-strain fringe, so it is crushing at a sharp contact edge, not cracking. It is one mesh of session 1's superseded shape, a mark already known from DRY-FIX, and it is not in the recorded facts. But it is above DRY-FIX's assumed 3.5 % break criterion, so no later task should quote 1.8 % as evidence that the clamp cannot break."},
    {"severity": "follow_up", "text": "SHOPPING_LIST.md, 'After any dry fire': add the four limb clamps to the inspection (slot face over the axle bore, and the bore where the axle's end presses: axle still a slide fit, no crack). The list names only knob screws, knob seat and cams, while the slot face is at u 0.98 on a cord stiffness that is sourced, not measured, and the bore wall yields locally in the model."},
    {"severity": "follow_up", "text": "docs/procurement/shopping_list.csv row F07: a later cell still says the knob screws are tightened to 5.0-5.6 N·m (aim 5.3) and quotes 10.9 margins, beside the new 5.4-6.0 N·m, 12.9 only. Remove or mark it superseded before make_xlsx.py makes the Excel copy, so only one torque is on the list."},
    {"severity": "info", "text": "The slot face passes by 2 % only (449 MPa on 460, two meshes) and stays above the 0.85 target. The handoff says so, and Gabriel's 12-23 answer covers this spot. The size of the gain is plausible: metal over the bore 2.18 -> 2.28 mm gives 4.4 % (membrane) to 8.6 % (bending), and the solve gives 4.1 %."},
    {"severity": "info", "text": "The cam groove-end round is outside the branch's older copy of the spec, but main's current spec asks for it (R0.2 if it fits, both cams, margin still >= 1.3). The result file supports u 0.40 at the corner per the handoff and 254.7 MPa at the worst judged spot, margin about 1.32."}
  ],
  "summary": "Opened the eight parts and both cam assemblies in SolidWorks: 0 rebuild errors, no mate errors, volumes and dimensions equal readback.json, both LimbClamp configurations at 3.1 / 8.5 / R8, clamp to axle 7.85 mm, cam to clamp 0.40 mm, only thread and countersink hits. Both backup zips differ from the live CAD in exactly the files expected, and the solved STEP has the saved part's volume (4577.968 mm3).\nThe clamp's u 0.98 and the bow shift match their JSON files and a hand estimate, no test or protected file is touched, and the understated bore-wall strain changes no pass or fail: PASS-WITH-NOTES."
}
```
