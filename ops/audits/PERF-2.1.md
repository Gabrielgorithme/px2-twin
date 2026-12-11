# Audit PERF-2 #1 — PASS-WITH-NOTES
Run 2, 2026-12-11T02:00:59+01:00, branch `run2/PERF-2`.

I found no blockers on `run2/PERF-2`. My verdict is **PASS-WITH-NOTES**.

**Acceptance lines**
- **200 steps:** `perf2_check.js` runs 200 `setU` steps after 5 warm-up steps, with every force family on. It gates that the overlay groups keep the same 8 geometries throughout (2 in the force group). It also gates that no new arrow materials are created, the `#labels` element count is unchanged, there are zero `childList` mutations, and the frame overlay is never rebuilt. `test_perf.py::_assert_perf2` asserts all of these.
- **Geometry counter deviation:** the builder counts the overlay groups' own geometries instead of `renderer.info.memory.geometries`. Decision 6 explains why: `animate.js` rebuilds the string tubes every step, so the renderer total moves anyway. The renderer total is still reported. I accept this.
- **Parity:** the check compares origin, direction, length, colour, opacity, emissive, mesh count and label text, class and position at the 5 samples. Each sample is checked unpinned, with the first frame arrow pinned and with the first extra arrow pinned. Two references are used:
  - the recorded `perf2_reference.json`, labelled as taken from main `0bb3ec9a`;
  - a same-run legacy path, which keeps the old force `update` unchanged in the diff.

  If the reference file is missing, the test fails with a KeyError. If its timeline no longer matches, the same-run legacy parity still gates.
- **Static overlays:** the frame overlay is rebuilt only when its signature (ground z and look) changes. Those are the only `ctx` values its `update` reads, which I checked. The toggle off/on test confirms the same object uuids come back with their 4 labels. Picking is tested for both a force arrow and the part behind it.
- **Timing:** `setU.overlays` medians went from 4.1/3.8/4.1 ms (PERF-0) to 0.4/0.3/0.3 ms, a drop of 90–93 %. `test_perf.py` gates each one at ≥70 % against the baseline file.
- **Nothing removed:** every object is still drawn. No changes to `fe_stress.js`, the renderer set-up, `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`.
- **Weakened checks:** none. The `perf_baseline.json` allocation ceiling went from 30.5/24/5.5 down to 0.1/0.5/0.5, which is stricter.

**My own check**
- **Same shape:** `CylinderGeometry` and `ConeGeometry` vertices scale linearly with radius and height. So the unit shapes scaled by (0.7, sl, 0.7) and (1.8, hl, 1.8) give exactly the old meshes, and three.js transforms the normals correctly under that scaling. The head-length rule, positions, quaternion and the "no shaft when the shaft is 0" case are identical. The material parameters are identical too.
- **Hand check on the reference:** 105.795 N gives a 2.1159 mm arrow and 32.018 N gives 0.64036 mm. Both are 0.0200 mm/N. With a 2.1159 mm arrow, the head is clamped to 1.5 mm, which matches the rule.
- **Shared materials:** I found no code that changes a force arrow's material on its own, so sharing materials between arrows of the same colour is safe. Picking still reads the arrow group's `forceKey` and `extraKey`. Unused arrows are taken out of the group rather than hidden, so the raycaster cannot hit them.

**Notes (none block)**
1. The recorded fact says the renderer geometry total moves 487..493 "with overlays on or off". The check only measures it with overlays on. The "off" half isn't backed by the file it cites, and the number is information only.
2. The check-badge panel now rebuilds only when its key changes. That key covers the contract object, the number of checks, the audit records and the active sim. A check whose status were edited in place inside the same contract would leave the panel stale. Nothing does that today.
3. The parity record checks arrow length through the y scale but doesn't compare shaft or head radius. The code sets them to 0.7 and 1.8 directly.
4. In the handoff, the builder's own run of `test_perf.py` failed on `ratio_fe_on_vs_off_max` at 1.1557 against a 1.15 limit. They put it down to a busy PC, and the orchestrator's later run passed.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Recorded fact says renderer.info.memory.geometries moves 487..493 'with overlays on or off'; perf2_check.js only measures it with overlays on. The 'off' half has no number behind it in the cited file (information-only figure, not material).",
    "checks-panel signature (contract identity, checks.length, audit JSON, active sim) would miss an in-place status edit of a check within the same contract object; nothing does that today.",
    "Parity record compares length via scale.y and colour/material but not shaft/head radius (scale.x/z); the code sets 0.7/1.8 explicitly, so this is a coverage gap only.",
    "Builder's own test run failed ratio_fe_on_vs_off_max 1.1557 > 1.15 (load noise argued); orchestrator's HEAD run passed. Worth watching on a quiet PC."
  ],
  "summary": "Read the full diff (overlays.js pooling/signature, perf2_check.js gates, test_perf.py asserts, tighter baseline ceiling); confirmed no protected files touched, legacy path kept unchanged, reference/legacy parity and 200-step/toggle/pick gates in place. Hand-checked that the scaled unit cylinder/cone reproduce the old meshes exactly and that reference arrow lengths are 0.0200 mm/N with the right head clamp. PASS-WITH-NOTES."
}
```
