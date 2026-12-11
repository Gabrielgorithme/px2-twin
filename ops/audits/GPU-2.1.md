# Audit GPU-2 #1 — PASS-WITH-NOTES
Run 2, 2026-12-11T06:28:29+01:00, branch `run2/GPU-2`.

**Verdict: PASS-WITH-NOTES.** I found nothing that would give a wrong part, a wrong number or an unsafe mechanism.

- **Live peak:** I ran my own brute-force numpy peak on 3 load sets ("bases"), 4,000 vertices with shear terms and held vertices masked out, over 30 random signed load sets. It matches the backend's `u_peak_live` to 2.4e-5 relative. That gap comes from rounding `u_peak_live` to 4 decimals, not from the method. The von Mises weighting matrix (1 on the diagonal, −0.5 off it, 3 for shear) is correct, and so is the shader's `0.5·|d|² + 3·|s|²` form. The old `u_ref × max(weight)` shortcut is gone.
- **Signs and reversed loads:** only bases marked `signed` keep the sign of their weight. A reversed load on an unsigned basis gives `ratio_drift`, `u_peak_live: null` and a plain reason, as the acceptance asks.
- **Exporter:** it writes the tensor order and units. Mirrored parts now flip the right shear terms (y mirror: xy and yz; z mirror: yz and zx) on both the twin-vertex and display-mesh tensors, and basis nodes get the same shift as the main solve.
- **Protected files:** the branch changes nothing under `run2/`, `ops/`, `CLAUDE.md`, `.gitattributes` or `docs/established/`. The `ops/` and GPU-3 files in the latest delta come from merging `main`.
- **Tests:** the existing test file `tests/test_fe_live.py` only gains a test; none was weakened. I didn't re-run the targeted tests, which the orchestrator already ran and passed on HEAD.

Notes for the coordinator:
- No multi-load field exists in `data/fe_fields` yet, so this changes no number on Gabriel's parts today. A field without basis tensors now answers `not_scalable` instead of the old shortcut.
- The export self-check is looser than the acceptance wording (decision 5). It's a new check, not a weakened one, and float16 precision justifies it.
- "At most 4 FE shader programs" is read per part (decision 10). The page total is 6 because of FE-DMESH's flat/smooth split. This affects performance only.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "No superposition field exists in data/fe_fields yet, so nothing on Gabriel's parts changes today; a field without basis tensors (v1.1) now answers not_scalable instead of the old u_ref x max-weight shortcut (decision 1). Reasonable.",
    "Export self-check tolerance is relative to max(vm, 1 % of the field max), and twin vertices are compared against vM of interpolated main-solve tensors (decision 5). Looser than the acceptance wording, but it is a new check (nothing existing weakened) and float16 precision justifies it.",
    "'At most 4 FE shader programs' is read per part (decision 10); the page total is 6 because of FE-DMESH's flat/smooth split. Performance only; the coordinator may restate the limit.",
    "In a ratio_drift sample the server still sends the magnitude weights, so mode 2 draws a picture while u_peak_live is null; the status and reason explain it. compute_fe_scales ranks the peak only among samples with a live peak.",
    "u_peak_live is rounded to 4 decimals, so at u around 1 the API answer is within about 5e-5 relative of the exact peak, not 1e-5. The acceptance tolerance applies to peak_u itself (tested); immaterial."
  ],
  "summary": "Brute-force numpy vM over 3 bases x 4,000 vertices (shear, signed weights, masked held vertices, 30 load sets) matched evaluate_field_scale's u_peak_live to 2.4e-5 (4-decimal rounding); checked the vM quadratic form in Python and the shader, signed/unsigned weights and the reversed-load flag, mirror shear-sign flips and the export self-check; no protected path changed and no test weakened. No C1 defect: PASS-WITH-NOTES."
}
```
