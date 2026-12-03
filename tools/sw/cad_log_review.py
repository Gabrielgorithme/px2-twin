"""Measure SolidWorks friction in CAD builder transcripts (CAD-TOOLS, 12-03).

Reads the Claude session transcripts (.jsonl) of the CAD builder runs, pairs
each tool_use with its tool_result by id and reports, per task:
  - wall time, time inside sw_* calls, slowest calls, timeouts / hung calls,
  - sw_run_script errors (Python exceptions, COM errors) with the exception
    line, and the agent time spent before the next call (recovery time),
  - recurring boilerplate in sw_run_script code (regex families),
  - sw_api_lookup topics (signatures the agent had to look up).

Usage:
  python tools/sw/cad_log_review.py [--logs DIR] [--projects DIR] [--json OUT]

The session list comes from run2_state/logs/*CAD-*_builder.json (session_id);
the transcripts from ~/.claude/projects/*/<session_id>.jsonl. Also reads the
optional per-call timing log written by cad_tools.timed() (--timing).
"""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import glob
import json
import os
import re
import sys

BOILER = {
    "open_doc": r"OpenDoc6|OpenDoc7",
    "activate_doc": r"ActivateDoc3|ActivateDoc2",
    "save": r"\.Save3\(|\.Save\(|save_dirty",
    "rebuild": r"ForceRebuild3|EditRebuild3|\.Rebuild\(",
    "whats_wrong_audit": r"whats_wrong|GetWhatsWrong|GetErrorCode2",
    "mass_volume": r"CreateMassProperty|GetMassProperties|\.Volume",
    "snapshot_compare": r"snapshot_positions|compare_positions|Transform2",
    "feature_walk": r"FirstFeature|GetNextFeature|features\(",
    "select_by_id": r"SelectByID2",
    "select_entity_by_geometry": r"GetFaces|GetEdges|GetBodies2|GetClosestPointOn|IsSame",
    "sketch_edit": r"EditSketch|InsertSketch|sketch_define|sketch_audit|SketchManager",
    "feature_create": r"FeatureExtrusion|FeatureCut|FeatureRevolve|FeatureFillet|InsertFeatureChamfer",
    "fillet_chamfer": r"FeatureFillet|SimpleFillet|InsertFeatureChamfer|Chamfer",
    "dimension_edit": r"Parameter\(|SystemValue|AddDimension|AddDisplayDimension",
    "dim_input_dialog": r"swInputDimValOnCreate|InputDimValOnCreate|SetUserPreferenceToggle\(\s*10",
    "material": r"SetMaterialPropertyName|GetMaterialPropertyName",
    "mates": r"GetMates|MateFeature|AddMate|swMate|GetMateEntity",
    "interference": r"InterferenceDetection|ToolsCheckInterference|interfer",
    "configs": r"GetConfigurationNames|ShowConfiguration|ConfigurationManager",
    "backup_zip": r"zipfile|Compress-Archive|make_archive",
    "export_step": r"\.STEP|\.step|SaveAs",
    "close_doc": r"CloseDoc|QuitDoc",
    "screenshot_view": r"ShowNamedView|ViewZoomtofit|SaveBMP",
    "measure": r"CreateMeasure|IMeasure|GetDistance|ClosestDistance",
}
ERR_PAT = re.compile(
    r"--- ERREUR ---|^ERREUR|Traceback|com_error|pywintypes|timed out|"
    r"not responding|RPC_E|denied", re.I | re.M)
EXC_LINE = re.compile(r"^\s*(\w*(?:Error|Exception|com_error)\b[^\n]{0,200})", re.M)
SLOW_S = 60.0


def ts(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def text_of(content):
    if isinstance(content, str):
        raw = content
    else:
        raw = "\n".join(c.get("text", "") for c in content or []
                        if isinstance(c, dict) and c.get("type") == "text")
    try:  # the MCP server wraps its output as {"result": "..."}
        j = json.loads(raw)
        if isinstance(j, dict) and isinstance(j.get("result"), str):
            return j["result"]
    except (json.JSONDecodeError, TypeError):
        pass
    return raw


def last_exc(txt):
    m = EXC_LINE.findall(txt)
    if m:
        return m[-1].strip()
    lines = txt.strip().splitlines()
    return lines[-1][:200] if lines else ""


def load_sessions(logs_dir):
    rows = []
    for f in sorted(glob.glob(os.path.join(logs_dir, "*CAD-*_builder.json"))):
        d = json.load(open(f, encoding="utf8"))
        task = re.search(r"_(CAD-[A-Z0-9]+)_builder", f).group(1)
        rows.append({"task": task, "file": os.path.basename(f),
                     "session": d["session_id"],
                     "duration_min": d.get("duration_ms", 0) / 60000,
                     "turns": d.get("num_turns"), "cost": d.get("total_cost_usd")})
    return rows


def find_transcript(projects_dir, sid):
    hits = glob.glob(os.path.join(projects_dir, "*", sid + ".jsonl"))
    return hits[0] if hits else None


def analyse(path):
    uses, results = {}, {}
    first = last = None
    for line in open(path, encoding="utf8"):
        try:
            d = json.loads(line)
        except json.JSONDecodeError:
            continue
        if d.get("type") not in ("assistant", "user") or "timestamp" not in d:
            continue
        t = ts(d["timestamp"])
        first = first or t
        last = t
        content = d.get("message", {}).get("content")
        if not isinstance(content, list):
            continue
        for x in content:
            if x.get("type") == "tool_use" and x["id"] not in uses:
                uses[x["id"]] = {"name": x["name"], "input": x.get("input", {}), "t0": t}
            elif x.get("type") == "tool_result" and x["tool_use_id"] not in results:
                results[x["tool_use_id"]] = {"t1": t, "is_error": bool(x.get("is_error")),
                                             "text": text_of(x.get("content"))}
    calls = []
    for i, u in uses.items():
        r = results.get(i)
        dur = (r["t1"] - u["t0"]).total_seconds() if r else None
        calls.append({**u, "dur": dur, "res": r, "gap_after": None})
    calls.sort(key=lambda c: c["t0"])
    for a, b in zip(calls, calls[1:]):  # agent time between a result and the next call
        if a["res"]:
            a["gap_after"] = max(0.0, (b["t0"] - a["res"]["t1"]).total_seconds())
    return calls, ((last - first).total_seconds() if first else 0)


def short(name):
    return name.replace("mcp__solidworks__", "")


def code_of(c):
    return c["input"].get("code", "") if isinstance(c["input"], dict) else ""


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--logs", default=r"C:\PX2work\run2_state\logs")
    ap.add_argument("--projects", default=os.path.expanduser(r"~\.claude\projects"))
    ap.add_argument("--json", default=None)
    a = ap.parse_args(argv)
    report = {"tasks": {}, "slow": [], "errors": [], "boiler": collections.Counter(),
              "boiler_gap_min": collections.Counter(),
              "boiler_tasks": collections.defaultdict(set), "lookups": []}
    for s in load_sessions(a.logs):
        p = find_transcript(a.projects, s["session"])
        if not p:
            print("missing transcript", s, file=sys.stderr)
            continue
        calls, wall = analyse(p)
        sw = [c for c in calls if c["name"].startswith("mcp__solidworks")]
        errs = []
        prev_gap = 0.0
        for i, c in enumerate(calls):
            if not c["name"].startswith("mcp__solidworks"):
                continue
            nm = short(c["name"])
            code = code_of(c)
            txt = (c["res"] or {}).get("text", "")
            # agent time spent writing this call = gap after the previous call
            gap_before = calls[i - 1]["gap_after"] if i and calls[i - 1]["gap_after"] else 0.0
            if nm == "sw_run_script":
                for k, pat in BOILER.items():
                    if re.search(pat, code):
                        report["boiler"][k] += 1
                        report["boiler_gap_min"][k] += gap_before / 60
                        report["boiler_tasks"][k].add(s["task"])
            if nm == "sw_api_lookup":
                report["lookups"].append((s["task"], json.dumps(c["input"])[:160]))
            if c["res"] is None or c["res"]["is_error"] or ERR_PAT.search(txt):
                errs.append({"task": s["task"], "tool": nm, "dur": c["dur"],
                             "gap_after": c["gap_after"], "exc": last_exc(txt),
                             "code": code, "out": txt[-1500:]})
            if c["dur"] is not None and c["dur"] >= SLOW_S:
                report["slow"].append({"task": s["task"], "tool": nm, "dur": round(c["dur"], 1),
                                       "code_head": code[:300], "res_head": txt[:300]})
        report["errors"].extend(errs)
        sw_t = sum(c["dur"] or 0 for c in sw)
        durs = sorted(c["dur"] for c in sw if c["dur"] is not None)
        key = s["task"] + "@" + s["file"][:15]
        report["tasks"][key] = {
            "wall_min": round(wall / 60, 1), "turns": s["turns"],
            "n_sw": len(sw), "sw_min": round(sw_t / 60, 1),
            "sw_share": round(sw_t / wall, 3) if wall else 0,
            "n_sw_err": len(errs),
            "err_recovery_min": round(sum(e["gap_after"] or 0 for e in errs) / 60, 1),
            "sw_code_kchar": round(sum(len(code_of(c)) for c in sw) / 1000, 1),
            "by_tool": dict(collections.Counter(short(c["name"]) for c in sw)),
            "sw_median_s": durs[len(durs) // 2] if durs else 0,
        }
    report["boiler_tasks"] = {k: sorted(v) for k, v in report["boiler_tasks"].items()}
    out = json.dumps(report, indent=1, default=str)
    if a.json:
        with open(a.json, "w", encoding="utf8", newline="\n") as fh:
            fh.write(out)
    t = report["tasks"]
    print(f"{'task':28s} wall  sw_min share n_sw err rec_min code_kch median_s")
    for k, v in t.items():
        print(f"{k:28s} {v['wall_min']:5.1f} {v['sw_min']:6.1f} {v['sw_share']:5.2f} "
              f"{v['n_sw']:4d} {v['n_sw_err']:3d} {v['err_recovery_min']:7.1f} "
              f"{v['sw_code_kchar']:8.1f} {v['sw_median_s']:.1f}")

    def tot(f):
        return sum(v[f] for v in t.values())
    print(f"TOTAL wall {tot('wall_min'):.0f} min, sw {tot('sw_min'):.0f} min, "
          f"{tot('n_sw')} sw calls, {tot('n_sw_err')} errors, "
          f"error recovery {tot('err_recovery_min'):.0f} min, code {tot('sw_code_kchar'):.0f} kchar")
    print("boilerplate family: scripts, tasks, agent minutes before those calls")
    for k, n in report["boiler"].most_common():
        print(f"  {k:26s} {n:4d} {len(report['boiler_tasks'][k]):2d} "
              f"{report['boiler_gap_min'][k]:6.1f}")
    print("slow calls >= %ds: %d" % (SLOW_S, len(report["slow"])))
    exc = collections.Counter(re.sub(r"'[^']*'|\d+", "_", e["exc"])[:90] for e in report["errors"])
    print("exception kinds:")
    for k, n in exc.most_common(25):
        print(f"  {n:3d} {k}")


if __name__ == "__main__":
    main()
