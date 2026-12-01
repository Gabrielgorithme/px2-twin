"""Mutation runs for the VIS-07 render checks: break one thing in panels/latch_layers.js, run the checks, restore.

Each mutation must make at least one step FAIL; the audit standard asks for tests that fail when the feature is
broken. Results go to scratch/vis07_mutations/ (git-ignored).

    python px2_twin/web/checks/latch_layers_mutations.py [M1 M4 ...]
"""
import json, subprocess, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
JS = REPO / "px2_twin/web/panels/latch_layers.js"
OUT = REPO / "scratch" / "vis07_mutations"
M = {
    "M1_side_draws_every_layer (audit finding 2)": ("const order = [...vis].sort((a, b) => b.y_from", "const order = [...v.layers].sort((a, b) => b.y_from"),
    "M2_solo_ignored (audit control)": ("  if (st.solo) return l.id === st.solo;\n", ""),
    "M3_plus_y_on_top (finding 3)": ("b.y_from + b.y_to - (a.y_from + a.y_to)", "a.y_from + a.y_to - (b.y_from + b.y_to)"),
    "M4_contact_full_width (finding 4)": ("  const iv = pairs.length ? mergeIntervals(pairs.flatMap((p) => p.y_intervals)) : [];",
                                          "  const iv = c.y_intervals;"),
    "M5_stack_draws_every_layer": ("const order = [...vis].sort((a, b) => (b.extent", "const order = [...v.layers].sort((a, b) => (b.extent"),
    "M6_ruler_two_fixed_rows (finding 5)": ("  const tw = ys.map((y) => ctx.measureText(y.toFixed(2)).width);\n",
                                            "  return { rows: 2, pos: ys.map((y, i) => [X(y), i % 2]) };\n"),
    "M8_side_label_past_left_edge (seen in rework)": ("const tx = sx + 9 + tw1 <= w - 4 ? sx + 9 : sx - 9 - tw1 >= 4 ? sx - 9 - tw1 : Math.max(4, w - 4 - tw1);",
                                                      "const tx = sx + 9 + tw1 > w ? sx - 9 - tw1 : sx + 9;"),
    "M7_thickness_labels_ignore_others (finding 5)": ("bx[3] > h - padB - 1 || overlaps(bx, boxes)) continue;", "bx[3] > h - padB - 1) continue;"),
    # audit VIS-07.2: the auditor's A1, A5 and A4, which passed 11/11 against 7fc8a24
    "M9_side_x_mirrored (audit 2 finding 1, A1)": ("  st.sideXf = { toX: vp.toX, toY: vp.toY, scale: vp.scale };",
                                                   "  { const t = vp.toX; vp.toX = (x) => w - t(x); }\n  st.sideXf = { toX: vp.toX, toY: vp.toY, scale: vp.scale };"),
    "M10_side_z_flipped (audit 2 finding 1, A5)": ("  st.sideXf = { toX: vp.toX, toY: vp.toY, scale: vp.scale };",
                                                   "  { const t = vp.toY; vp.toY = (z) => h - t(z); }\n  st.sideXf = { toX: vp.toX, toY: vp.toY, scale: vp.scale };"),
    "M11_ruler_drops_a_boundary (audit 2 finding 2, A4)": (".sort((a, b) => a - b);", ".sort((a, b) => a - b).slice(1);"),
}
orig = JS.read_text(encoding="utf-8")
summary = {}
try:
    for name, (a, b) in M.items():
        if len(sys.argv) > 1 and not name.startswith(tuple(sys.argv[1:])):
            continue
        assert orig.count(a) == 1, name
        JS.write_text(orig.replace(a, b), encoding="utf-8")
        out = OUT / name.split(" ")[0]
        out.mkdir(parents=True, exist_ok=True)
        r = subprocess.run([sys.executable, str(REPO / "px2_twin/web/checks/latch_layers_checks.py"), "--quick", "--out", str(out)],
                           cwd=str(REPO), capture_output=True, text=True, timeout=900)
        res = json.loads((out / "vis07_layer_checks.json").read_text(encoding="utf-8"))
        failed = [s["step"][:2] for s in res["steps"] if not s["pass"]]
        summary[name] = {"exit": r.returncode, "failed_steps": failed, "error": res.get("error")}
        print(name, summary[name], flush=True)
finally:
    JS.write_text(orig, encoding="utf-8")
caught = all(v["exit"] != 0 and v["failed_steps"] for v in summary.values())
print("every mutation caught" if caught else "A MUTATION WAS NOT CAUGHT")
(OUT / "summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
sys.exit(0 if caught else 1)
