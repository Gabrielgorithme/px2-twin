# Audit TOY-ACC #1 — PASS-WITH-NOTES
Run 2, 2026-12-20T19:42:41+01:00, branch `run2/TOY-ACC`.

I'm passing this branch with notes. Nothing here would produce a wrong part, a wrong number or an unsafe mechanism.

**What I checked**
- **Protected files:** the branch (`main...HEAD`) doesn't touch `run2/`, `ops/`, `CLAUDE.md`, `.gitattributes` or `docs/established/`.
- **Latest changes:** apart from the merge of main, the four builder files changed since `47944116` are the handoff, `HOWTO.md`, `toy/mode.js` and `viewer.js`. `test_toy_accuracy.py` is unchanged. It reads the exception table from the handoff, so changing the table doesn't change the test's matching or its T-state rule.
- **Exception sizes:** the new sizes are just above the values the walk measured (5.45 MPa for 5.441, 0.0156 % for 0.01555, 1.33 mm for 1.322, 0.364° / 0.165 mm for 0.3636° / 0.1645 mm). Rounding them up, where the first table rounded down, makes the table agree with the test. It doesn't loosen any check.
- **Extending E9 to one ring-down sample (0.184 m/s):** the cause is plausible. The shot pack records every 10 µs, the timeline's ring-down every 5 µs, and the nock speed falls about 2.3 m/s per record there, so 0.184 m/s is about 8 % of one record's change. It is a display replay after the bolt has left; no margin or built part depends on it. I didn't rebuild the pack or re-run the walk to confirm the number.
- **Sear display driver:**
  - The part-map numbers in the recorded fact match `partmap_px2_2026-12-20.json`: `animated: false`, `cad_pose.angle_deg` 0.2183, residual 0.7288 mm, rms 0.2617 mm.
  - It uses the same `driveBySimAngle` path the trigger has used since TWIN-UI4-C, and it is still marked "sim angle".
  - No test expects the sear to stay static.
- **Lever after a shot:** it can be grabbed again only once the replay passes `end_bal03` (or is settling). The grab calls the same `finishShot` as the natural end, so the bow goes back to rest, uncocked, through the same path.
- **Real-time toggle:** it is display timing only and doesn't change what the chips show. `stime=1` was added to the accepted values without changing the chip's cycle that `test_toy_shot.py` pins.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Exception matching is still per unit, not per quantity: E1's 21.5 N bound also covers force.hand_on_lever (actual 3.06 N), so a hand-force regression up to 21.5 N would pass. Give each quantity its own size.",
    "E9 now also covers Tp/Ts up to 2.54 N in the ring-down segment, though only v_nock needed widening there. A per-quantity, per-segment size would keep the ring-down tighter.",
    "E1 cause wording: at the same lever angle the hooks table and the timeline give the same draw_mm. The force differs because of the seat geometry, not 'a slightly different draw' (that holds only at the hook-to-nut hand-over).",
    "E5 (cushions frozen at rest in Play, up to 172 mm / 104 deg) is a display bug tolerated as an exception. Queue the fix.",
    "The lever can now be grabbed in the ring-down, which ends the replay early. restDone then records the cut-short t_end_ms, so the HUD or end marker may show a run end earlier than the pack's real end. Check how that end is labelled.",
    "The 9 release samples are still skipped; the BAL-03 marker may never be exercised by the listed states, and the trigger's invariance text has no pack-change test (only its scheme does)."
  ],
  "summary": "Checked the full diff for protected files, the latest changes, the new exception sizes (rounded up, test unchanged), the E9 ring-down cause against the pack and timeline record rates, the sear driver's numbers against partmap_px2_2026-12-20.json, and the lever re-grab gate at end_bal03. No C1 defect: PASS-WITH-NOTES."
}
```
