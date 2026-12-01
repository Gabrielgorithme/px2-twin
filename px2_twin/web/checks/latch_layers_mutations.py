"""Mutation runs for the VIS-07 render checks: break one thing in panels/latch_layers.js, run the checks, restore.

Each mutation must make at least one step FAIL; the audit standard asks for tests that fail when the feature is
broken. Results go to scratch/vis07_mutations/ (git-ignored). A mutation is one or more exact substitutions, each of
whose search text must occur exactly once in the file.

    python px2_twin/web/checks/latch_layers_mutations.py [M1 C2 ...]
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
    # audit VIS-07.3: the auditor's C2, C3, C8, C9, C10, which passed (C8: by accident) against 3388fae
    "C2_side_marker_offset_6mm (audit 3 finding 1)": ("const [px, pz] = vc.point;", "const [px, pz] = [vc.point[0] + 6, vc.point[1] + 6];"),
    "C3_thickness_label_doubled (audit 3 finding 3)": ("const t = l.thickness.toFixed(2);", "const t = (l.thickness * 2).toFixed(2);"),
    "C8_thickness_label_not_drawn (audit 3 finding 3)": ('      label(ctx, "stack", t, xx, yy);\n', ""),
    "C9_carrier_line_names_hidden_layers (audit 3 finding 2)": [("compactLayers(carried.map(([a]) => a))", "compactLayers(c.carried_by.map(([a]) => a))"),
                                                                ("compactLayers(carried.map(([, b]) => b))", "compactLayers(c.carried_by.map(([, b]) => b))")],
    "C10_ruler_invented_boundary_7 (audit 3 out of scope 2)": (".sort((a, b) => a - b);", ".concat([7]).sort((a, b) => a - b);"),
    # one per statement added in rework 3, so each new assertion is shown to fail when its statement is wrong
    "N1_pin_cross_3px_right": ("const sx = vp.toX(b.centre_B[0]), sy = vp.toY(b.centre_B[1]);", "const sx = vp.toX(b.centre_B[0]) + 3, sy = vp.toY(b.centre_B[1]);"),
    "N2_pin_cross_for_hidden_layers": ("      if (!visIds.has(b.a) || !visIds.has(b.b)) continue;\n", ""),
    "N3_scale_bar_6mm": ("ctx.lineTo(14 + 5 * vp.scale, h - 12);", "ctx.lineTo(14 + 6 * vp.scale, h - 12);"),
    "N4_side_label_full_y_intervals": ("const ys = vc.iv.map(", "const ys = c.y_intervals.map("),
    "N5_stack_contact_label_10px_high": ('label(ctx, "stack", lab, lx, zc - 6);', 'label(ctx, "stack", lab, lx, zc - 16);'),
    "N6_stack_bar_full_interval": ("for (const [a, b] of vc.iv) {\n      ctx.beginPath(); ctx.moveTo(X(a), zc);",
                                   "for (const [a, b] of c.y_intervals) {\n      ctx.beginPath(); ctx.moveTo(X(a), zc);"),
    "N7_z_labels_off_by_10": ('label(ctx, "stack", `z${z}`, 2, Z(z) + 3);', 'label(ctx, "stack", `z${z + 10}`, 2, Z(z) + 3);'),
    "N8_table_thickness_shows_y_to": ('<td class="num">${l.thickness.toFixed(2)}</td>', '<td class="num">${l.y_to.toFixed(2)}</td>'),
    "N9_contact_list_half_width": ("= <b>${c.y_width_mm.toFixed(2)} mm</b>", "= <b>${(c.y_width_mm / 2).toFixed(2)} mm</b>"),
    "N10_bearing_list_length_plus_1": ("= ${b.y_width_mm.toFixed(2)} mm${cut}", "= ${(b.y_width_mm + 1).toFixed(2)} mm${cut}"),
    "N11_spec_badge_drops_not_validated": ('<span class="ll-badge">spec · NOT BUILT · not validated</span>', '<span class="ll-badge">spec · NOT BUILT</span>'),
    "N12_faces_of_every_part": ("      if (!parts.has(f.part)) continue;\n", ""),
    "N13_ruler_ticks_0_5mm_off": ("ctx.moveTo(X(y), base + 1); ctx.lineTo(X(y), base + 6);", "ctx.moveTo(X(y + 0.5), base + 1); ctx.lineTo(X(y + 0.5), base + 6);"),
    "N14_contact_marker_grey": ("ctx.fillStyle = c.contact ? th.bad : th.muted;", "ctx.fillStyle = th.muted;"),
    "N15_table_swatch_of_next_layer": ('<span class="ll-sw" style="background:${colour(l, 0.8)}">',
                                       '<span class="ll-sw" style="background:${colour(v.layers[(v.layers.indexOf(l) + 1) % v.layers.length], 0.8)}">'),
    "N16_side_pin_drawn_in_next_layer_colour": ('ctx.fillStyle = colour(l, l.kind === "plate" ? 0.22 : 0.55);',
                                                'ctx.fillStyle = colour(l.kind === "pin" ? v.layers[(v.layers.indexOf(l) + 1) % v.layers.length] : l, l.kind === "plate" ? 0.22 : 0.55);'),
    "N17_tooltip_without_provenance": (r"\nprovenance: ${l.provenance}${l.note", "${l.note"),
    "N18_voids_toggle_ignored": ('  if (l.kind === "void" && !st.showVoids) return false;\n', ""),
}
orig = JS.read_text(encoding="utf-8")
summary = {}
try:
    for name, subs in M.items():
        if len(sys.argv) > 1 and not name.startswith(tuple(sys.argv[1:])):
            continue
        subs = subs if isinstance(subs, list) else [subs]
        txt = orig
        for a, b in subs:
            assert txt.count(a) == 1, (name, a)
            txt = txt.replace(a, b)
        JS.write_text(txt, encoding="utf-8")
        out = OUT / name.split(" ")[0]
        out.mkdir(parents=True, exist_ok=True)
        r = subprocess.run([sys.executable, str(REPO / "px2_twin/web/checks/latch_layers_checks.py"), "--quick", "--out", str(out)],
                           cwd=str(REPO), capture_output=True, text=True, timeout=900)
        res = json.loads((out / "vis07_layer_checks.json").read_text(encoding="utf-8"))
        failed = [s["step"][:2] for s in res["steps"] if not s["pass"]]
        why = sorted({k for s in res["steps"] if not s["pass"] for k, v in (s.get("statements") or {}).items() if not v.get("pass")})
        summary[name] = {"exit": r.returncode, "failed_steps": failed, "failed_statement_checks": why, "error": res.get("error")}
        print(name, summary[name], flush=True)
finally:
    JS.write_text(orig, encoding="utf-8")
caught = all(v["exit"] != 0 and v["failed_steps"] for v in summary.values())
print("every mutation caught" if caught else "A MUTATION WAS NOT CAUGHT")
OUT.mkdir(parents=True, exist_ok=True)
(OUT / "summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
sys.exit(0 if caught else 1)
