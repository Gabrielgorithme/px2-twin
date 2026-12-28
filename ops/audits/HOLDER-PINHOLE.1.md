# Audit HOLDER-PINHOLE #1 — PASS
Run 2, 2026-12-27T14:26:13+01:00, branch `run2/HOLDER-PINHOLE`.

The branch passes: the merges since the passed tip are clean, and the governing numbers hold up.

- **Merges:** both merges after `c756fcf4` were checked. `classification.json` equals the exact union of both sides, with no duplicate keys and no conflict markers. The branch's own patch is line for line the one already passed, and it touches nothing under `run2/`, `ops/` or `tests/`.
- **CAD files:** SolidWorks was not opened, as the spec asks. The holder, the dowel and `A. Riser` on disk still have the SHA-256 values in the change log.
- **Pin holes in a dry fire:** the `p10fin` cases give 266.6 and 238.2 MPa in the holder, and 221.4 and 199.1 MPa in the riser. Against 460 MPa that is u 0.58 / 0.52 and 0.48 / 0.43, with no yield. The two meshes at the deciding spot read 256 and 267 MPa, 4 % apart.
- **Force balance:** friction, pin and screws add up to about 3 920 N at both ends of the tightening. That is right, because the dry-fire load is the same and only the share carried by friction changes.
- **25 000 shots:** my Goodman hand sum at the rear rim is 96.35/248.4 + 117.75/529 = 0.611, which matches `shots.json`.

```run2_audit
{
  "verdict": "PASS",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "This round covered the merges since the passed tip c756fcf4 plus a re-check of the recorded numbers. SolidWorks was not opened, as the spec asks: the CAD state rests on the two earlier audits and on the three saved files of the 12-27 edit still having the SHA-256 in CHANGE_LOG.md."},
    {"severity": "info", "text": "The earlier audit's follow-up on the Tensioner arm's lower hole edge (306 to 377 MPa, not converged) still stands. The handoff labels it as not converged, and it is not among the facts to record."}
  ],
  "summary": "Merges f374fe91 and 24442edd: classification.json is the exact union of both sides, the branch's own patch is unchanged since the passed tip, no protected file is touched, and the CAD file hashes match the record.\nRe-read results.json and hand-checked: pin holes u 0.58 / 0.52 (holder) and 0.48 / 0.43 (riser), forces sum to about 3 920 N at both ends of the tightening, 25 000-shot u 0.611 by hand. Acceptance met, PASS."
}
```
