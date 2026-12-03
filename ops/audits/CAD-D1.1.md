# Audit CAD-D1 #1 — PASS
Run 2, 2026-12-03T21:13:11+01:00, branch `run2/CAD-D1`.

**Verdict: PASS.** Last round's one blocker is fixed: the size of the steel standing beyond the drawing table is now computed over the whole nut face and quoted correctly everywhere.

- **The fix:** the check script `check_face_outline.py` now measures over the whole face (`extra_steel_max_face`) as well as in the head zone. Last round's fix offered two options: restate the number by hand, or extend the script and quote its value. The builder extended the script.
- **Re-run on the branch:** I ran the script against `nut_face_readback.json` myself. It gives **0.0085 mm** over the whole face and **0.0059 mm** in the head zone. The change log `docs/cad/CAD-D1.md`, the handoff `docs/handoffs/CAD-D1.md`, the snapshot and the recorded facts all say exactly that.
- **0.0085 vs last round's 0.0082:** the script finds a slightly larger value than the 0.0082 mm quoted last round. That figure probably came from a different way of sampling the outline. The difference is far below what the shop can make or measure, and both values are under the 0.01 mm limit.
- **Leftover "0.006 mm":** the one remaining "0.006 mm" in the handoff (line 36) is a different claim, about table rows 14–18. The script measures those rows at 0.0035–0.0058 mm, so it is still true.

The latest commit only touches the four doc and script files. Nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` changed. As round 2 rules require, I checked only last round's blocker and the latest change.

```run2_audit
{
  "verdict": "PASS",
  "c1_blockers": [],
  "notes": ["Whole-face figure is 0.0085 mm (script) rather than the 0.0082 mm quoted last round; the difference is far below what the shop can make or measure and both are under the 0.01 mm limit. handoff line 36 'rows 14-18 within 0.006 mm' is a separate, correct claim (0.0035-0.0058)."],
  "summary": "Round 2: re-ran check_face_outline.py on nut_face_readback.json; whole-face steel beyond the table 0.0085 mm and head zone 0.0059 mm match the change log, handoff, snapshot and recorded facts. Previous blocker resolved, delta touches only docs/script; PASS."
}
```
