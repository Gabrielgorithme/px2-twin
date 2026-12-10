"""Not in the merge suite (run by hand). Replay test_perf._assert_report on the all-breaks run: record each failure message, restore ONLY the fields of the
counter it names from the clean run, replay, until the gate passes. Prints the ordered list of counters caught."""
import copy
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / "px2_twin" / "web" / "3d"))
import test_perf  # noqa: E402

clean = json.loads((REPO / "scratch" / "desk_merged.json").read_text())
broken = json.loads((REPO / "scratch" / "brk_combined.json").read_text())
SC = list(clean["scenarios"])

def per_sc(*keys):
    return [("scenarios", s, *keys) for s in SC]

FIELDS = [  # (pattern in the gate message, field paths restored from the clean run)
    (r"hook_frame_per_step", per_sc("counts_per_step") + [("perf1_checks", "selected_60_steps"), ("perf1_checks", "input_burst_coalescing")]),
    (r"looks_apply_per_step", per_sc("counts_per_step") + per_sc("stages") + [("perf1_checks", "selected_60_steps")]),
    (r"hidden_panel_mutations|contour_legend_mutations", per_sc("dom_mutations_per_step") + [("perf1_checks", "selected_60_steps")]),
    (r"compile_shader_after_warmup|fe_uploads_per_step_vs_off|scale15", per_sc("gl_uploads_per_step") + [("fe_uploads_delta",), ("fe_scale15",)]),
    (r"overlay_allocations_per_step", per_sc("overlay_allocations_per_step")),
    (r"draw_calls", per_sc("renderer_info") + [("draw_call_split",), ("perf3_checks",)]),
    (r"orbit_shadow_renders", [("perf3_checks",)]),
    (r"max_fe_shader_programs", [("fe_shader_programs",)]),
    (r"ratio_", [("same_run_ratios",)]),
    (r"paired_refresh_effort", [("perf1_checks", "paired_targeted")]),
    (r"new_materials_selected", [("perf1_checks", "selected_60_steps")]),
    (r"console_errors", [("console_errors",)]),
    (r"harness pass=False", [("pass",)]),
]

def get(d, path):
    for k in path:
        d = d[k]
    return d

def put(d, path, v):
    for k in path[:-1]:
        d = d[k]
    d[path[-1]] = copy.deepcopy(v)

cur = copy.deepcopy(broken)
caught = []
for _ in range(40):
    try:
        test_perf._assert_report(cur, test_perf._load_limits(), "ALL-BREAKS")
        print("GATE PASSES after restoring:", [c[0] for c in caught])
        break
    except AssertionError as e:
        msg = str(e).splitlines()[0][:300]
        hit = next(((pat, paths) for pat, paths in FIELDS if re.search(pat, msg)), None)
        caught.append((hit[0] if hit else "UNMAPPED", msg))
        print("CAUGHT:", msg)
        if not hit:
            print("unmapped message, stop")
            break
        for p in hit[1]:
            put(cur, p, get(clean, p))
json.dump(caught, open(REPO / "scratch" / "replay_caught.json", "w"), indent=1)
