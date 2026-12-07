# Audit FE-LIVE #1 — PASS-WITH-NOTES
Run 2, 2026-12-07T09:33:52+01:00, branch `run2/FE-LIVE`.

Audited branch `run2/FE-LIVE` (`HEAD` at `127c12a3`, full diff vs `main` across 11 files, plus latest delta `57e62f58..127c12a3`).

### What was verified
- **Scope & untouched files:** No protected paths (`run2/`, `CLAUDE.md`, `.gitattributes`, `ops/`) or forbidden frontend files (`looks.js`, `effort.js`, `workstation.js`, `overlays.js`) were modified. [viewer.js](file:///C:/PX2work/wt2/w3/px2_twin/web/3d/viewer.js#L1545) has a single-line diff (`S.feStress.loadScales(p.twin_request, p.fe_scales);`, shifted from line 1332 after `main` merges). All 11 changed files have LF line endings.
- **Latest commit (`127c12a3`):** Moving `fe: true` into the second `Object.assign` argument in [cycle.js](file:///C:/PX2work/wt2/w3/px2_twin/web/3d/cycle.js#L604) produces the identical runtime JSON request body while satisfying `test_viewer_asks_for_effort` in [test_effort.py](file:///C:/PX2work/wt2/w3/px2_twin/web/3d/test_effort.py#L58-L60) (verified passing).
- **Backend & lossless transport:** Checked [fe_fields.py](file:///C:/PX2work/wt2/w3/px2_twin/twin/fe_fields.py#L338-L458), [service.py](file:///C:/PX2work/wt2/w3/px2_twin/twin/service.py#L376-L477), and [server.py](file:///C:/PX2work/wt2/w3/px2_twin/api/server.py#L206-L379) against [FE-LIVE.md](file:///C:/PX2work/wt2/w3/run2/specs/FE-LIVE.md) and [fe_live_reference.py](file:///C:/PX2work/wt2/w3/docs/fe/twin_gpu/fe_live_reference.py). Independent checks confirmed:
  - Adversarial `transpose`/`expand` cases (empty list, `True` vs `1` vs `1.0`, `None` vs missing key, string dict columns with missing entries) round-trip with identical JSON text.
  - Single-parse invariant: `effort=True, fe=True` performs `1` large `json.loads` on first hit and `0` on subsequent hits.
  - Recorded byte counts for `p2_pick` (`300 gr`, `355` samples, `2` real FE fields) in [docs/handoffs/FE-LIVE.md](file:///C:/PX2work/wt2/w3/docs/handoffs/FE-LIVE.md#L38-L42) match live measurements to the exact byte (`126,184 B` old scale JSON, `17,355 B` compact plain, `1,633 B` compact gzip-6, `806,679 B` kept gzip-6 timeline; plain unpacked is `9,548,441 B` at `seconds: 0.0` vs `9,548,443 B` with a 3-decimal `seconds`).
- **Frontend, tests & Decisions:** Checked [fe_stress.js](file:///C:/PX2work/wt2/w3/px2_twin/web/3d/fe_stress.js#L210-L368), [fe_check.js](file:///C:/PX2work/wt2/w3/px2_twin/web/3d/ws_v/a/fe_check.js#L282-L295) / [L666-L826](file:///C:/PX2work/wt2/w3/px2_twin/web/3d/ws_v/a/fe_check.js#L666-L826), [test_fe_tex.py](file:///C:/PX2work/wt2/w3/px2_twin/web/3d/test_fe_tex.py#L247-L296), [test_fe_live.py](file:///C:/PX2work/wt2/w3/tests/test_fe_live.py), and [CALCULIX.md](file:///C:/PX2work/wt2/w3/docs/fe/CALCULIX.md#L65-L72). No existing assertions or thresholds were weakened; all four choices in `## Decisions` are sound and minimally disruptive.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "px2_twin/twin/service.py: timeline_gz calls _timeline_body, which splices effort and fe_scales onto the ~9.5 MB body string before checking self._gz.get(gk); short-circuiting self._gz on warm hits would avoid that string-copy work (follows SERVICE_PATCH as specified, non-blocking).",
    "px2_twin/api/server.py: POST /api/fe_fields/scale with compact=True and include_samples=False would raise KeyError('samples') in compact_scales (defaults to include_samples=True and matches spec, non-blocking).",
    "px2_twin/api/server.py: checking request.query_params.get('k') instead of 'k' in request.query_params would avoid sending an immutable Cache-Control header on an empty ?k= query (non-blocking)."
  ],
  "summary": "Verified full diff vs main (including commit 127c12a3 in cycle.js and test_viewer_asks_for_effort), all frozen acceptance criteria, Decisions, LF endings, adversarial transpose/expand cases, single-parse invariant, and live p2_pick byte counts against docs/handoffs/FE-LIVE.md. No C1 defects found; PASS-WITH-NOTES."
}
```
