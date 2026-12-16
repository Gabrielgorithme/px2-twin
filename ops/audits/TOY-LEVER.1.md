# Audit TOY-LEVER #1 — PASS-WITH-NOTES
Run 2, 2026-12-16T10:02:43+01:00, branch `run2/TOY-LEVER`.

**Verdict: PASS-WITH-NOTES.** Nothing I checked would give a wrong part, a wrong number or an unsafe mechanism. As the rules say, I did not re-run the targeted tests.

**Diff and protected paths**
- No file changed under `run2/`, `ops/`, `CLAUDE.md`, `.gitattributes` or `docs/established/`.
- With the Play flag off, `computeExtraForces` behaves exactly as before. Only `applyLive`, which runs in Play, passes it the live frame and sample.
- The `test_toy_shell.py` rewrites (Decision 6) only replace step-2 checks that this task's acceptance makes false: the lever staying where the hand leaves it, and the bow not moving. They do not weaken anything. The bow-doesn't-move check is kept for the stow range, and the default-page, linkage, schema and replay checks are untouched.
- `test_toy_lever.py` is not weakened. It builds its references from the same pack the page loads and compares every step with `T_PORT = 1e-9`. The ledger limit is 1e-6 J and the timing target is 0.2 ms, as the acceptance says.

**My own sanity check: energy at the stow stop after a release from half draw**
I worked this out from the lever pack's tables without running the step. Starting at 73.085° and going down to the catch at 32.02°:
- The bow's stored torque gives back 1.773 J.
- Friction takes 0.424 J.
- The inertia ratio at the catch is 0.9989, and below the catch the pack has no friction.
- So the lever should reach the stow stop with about **1.347 J**. The simulation gives **1.344 J**.

As a separate check, the TOY-TAB cocking table, integrated over the same span, gives 1.755 J stored and 0.420 J of friction, within about 1 % of the lever table. Its peak quasi-static hand force is 88.4 N at 102.7°, under the 120 N hard limit.

**The recorded facts**
- **Arrival energies:** 1.343 J and 5.698 J (60 Hz and 30 Hz identical) match `audit_out/toy_lever_report.json`, and toy time to rest is 0.0583 s.
- **The 20 angles:** the worst value is 0.33 of the T-grid bound (limb centreline). The test also asserts the bit-identical port.
- **Timing:** labelled measured, which is correct, but see note 2.

**Notes (none blocking)**
1. **The gauge's "limit 150 N" conflicts with the design lock.** The gauge labels it "requirement (LimitsSpec.hand_force_limit_N)", but the lock's hard limit is 120 N at the grip (hook-held). The frozen acceptance asks for 150 N, so this is not a blocker. Gabriel could still read 150 N as his hand limit. A later task should relabel it as the virtual hand's force cap, or add the 120 N line.
2. **The timing fact (0.082 ms) is one run on a busy PC.** The latest report shows 0.104 ms (runs 0.104 / 0.123 / 0.106), and the handoff mentions 0.264 ms under heavier load. The target holds in the runs that count, so I'd record it as "0.08–0.12 ms under load".
3. **Three of the pose checks are circular.** The lever, midarm and carriage poses agree to about 1e-12 because the test gets the rear-pin x by inverting the same closure the page uses. What they really prove is that the page's closure matches the sims' closure, and that is worth knowing in its own right.
4. A comment in `test_toy_lever.py` says one 60 Hz frame is 334 substeps; it is 333 (round(1/60 / 50 µs)).

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Gauge shows 'limit 150 N — requirement (LimitsSpec.hand_force_limit_N)' while DESIGN_LOCK's hard hand limit is 120 N at the grip; frozen acceptance asks for 150 N so not blocking, but a later task should relabel it as the virtual hand's cap or add the 120 N line so Gabriel does not read 150 N as his limit.",
    "Physics-time fact 0.082 ms is one run under load; the latest run's report shows 0.104 ms (0.104/0.123/0.106) and the handoff mentions 0.264 ms under heavier load. Target holds in the runs that count; better recorded as a range (~0.08-0.12 ms).",
    "In the 20-angle check, lever/midarm/carriage poses agree to 1e-12 because the rear-pin x comes from inverting the same closure; this proves the page's closure matches the sims' closure rather than an independent pose source.",
    "test_toy_lever.py comment says 334 substeps per 60 Hz frame; it is 333 (round(1/60/50us))."
  ],
  "summary": "Read the diff (no protected paths touched, default path unchanged, test_toy_shell edits only replace step-2 checks that the acceptance makes false), the tests (T-port 1e-9, ledger 1e-6 J, timing 0.2 ms, all as accepted) and the report JSON, which matches the recorded facts. My hand energy estimate from the pack tables gives 1.347 J at the stow stop against 1.344 J simulated; the cocking table cross-checks within 1 %; peak quasi-static hand force 88.4 N is under 120 N. Verdict PASS-WITH-NOTES."
}
```
