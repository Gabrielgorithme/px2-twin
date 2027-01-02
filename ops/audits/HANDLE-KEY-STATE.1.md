# Audit HANDLE-KEY-STATE #1 — PASS-WITH-NOTES
Run 2, 2027-01-02T01:37:01+01:00, branch `run2/HANDLE-KEY-STATE`.

The odd solve was a solver mistake, not a second position for the key. The work passes, with one follow-up and three remarks.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Assembly note for the handle key: say whether its slot and hook stay dry, or try it greased on the finished parts. All solves hold the key along its slot. The branch's own planar model needs friction up to 0.064 to stop it sliding out under the 400 N knock (assumed), against about 0.1 for greased aluminium (handbook, assumed). That is only 1.6 times, before counting the two springs, and it appears only in the handoff."},
    {"severity": "info", "text": "The 95 % odd solve (e9125dae, 223201 nodes) is not on exactly the same mesh as aff6aa75 (223070 nodes): about 93 % of its nodes coincide. handle_halves.json says 'the same mesh'. Only aff6aa75 was solved again in steps. The conclusion is unchanged: same signature, and the load was put on at once in both."},
    {"severity": "info", "text": "The pushed cases use one coarse mesh that reads high (key 0.86, lip 0.83 when not pushed, against 0.74 to 0.77 on the finer meshes). They prove that the key comes back, not the stress with play or slot error. The handoff says so."},
    {"severity": "info", "text": "The accepted finer solve cf792be1 has no 'state' entry in handle_halves.json. I ran the guard on its stored fields and it passes: 0.0030 mm deep, tip +1.19 deg, lip pressed at x -303.97."}
  ],
  "summary": "Checked from the stored fields and decks: the stepped odd solve has the same nodes, contact stiffness and full 400 N as the odd one, and gives lip 0.738, key 0.751, left half 0.713, 0.0031 mm deep; the guard refuses both odd solves and passes both accepted ones; the old solver log shows the 641 mm jump accepted with 2.49 mm still to correct.\nAll 5 pushed cases end under the full knock with the push removed and the key back at +0.93 to +1.47 deg; the 5.2 N.m push holding it near -1.5 deg agrees with the planar model's 5.1 N.m. No CAD, limit or protected file changed, and the 6 new guard tests pass: PASS-WITH-NOTES."
}
```
