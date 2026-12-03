# Run INSIDE sw_run_script (GG-SolidWorks-MCP, cad_tools loaded), on COPIES only:
#   exec(open(r"C:\PX2work\wt2\w2\tools\sw\toolbox_scan.py", encoding="utf8").read())
# Reads C:\PX2work\cad_scratch\scan\manifest.json ([{part, now, pre}] paths of scratch
# copies), and for each part: inventory now and before Run 2, inventory_diff, What's
# Wrong (no rebuild), flat_mill_check on the three part axes. Appends one JSON line per
# part to scan\results.jsonl (resumable: parts already there are skipped). Every copy is
# closed without saving. CAD-TOOLS, 2026-12-03.
import json as _json
import os as _os

_SCAN = r"C:\PX2work\cad_scratch\scan"
_man = _json.load(open(_os.path.join(_SCAN, "manifest.json"), encoding="utf8"))
_out = _os.path.join(_SCAN, "results.jsonl")
_done = set()
if _os.path.exists(_out):
    _done = {_json.loads(x)["part"] for x in open(_out, encoding="utf8") if x.strip()}
_limit = state.get("scan_limit", 6)  # parts per call (keeps each call under ~2 min)
_n = 0
for _m in _man:
    if _m["part"] in _done or _n >= _limit:
        continue
    _n += 1
    _row = {"part": _m["part"]}
    try:
        with quiet(), opened(_m["now"]) as _d:  # one copy open at a time, closed after
            _row["whats_wrong"] = whats_wrong(_d)
            _row["inv_now"] = inventory(_d)
            _fm = flat_mill_check(_d, "all")
            _row["flat"] = {"best_axis": _fm["best_axis"], "fails_per_axis": _fm["fails_per_axis"],
                            "items": [i for i in _fm["per_axis"][_fm["best_axis"]]["items"]
                                      if i["level"] in ("FAIL", "WARN")]}
        if _m["pre"]:
            with quiet(), opened(_m["pre"]) as _p:
                _row["inv_pre"] = inventory(_p)
            _row["diff"] = inventory_diff(_row["inv_pre"], _row["inv_now"])
    except Exception as _e:
        _row["error"] = repr(_e)
    with open(_out, "a", encoding="utf8", newline="\n") as _fh:
        _fh.write(_json.dumps(_row, default=str) + "\n")
    print(_m["part"], _row.get("error") or (_row.get("flat", {}).get("fails_per_axis"),
                                            (_row.get("diff") or {}).get("items", [])[:4]))
print("remaining", len([m for m in _man if m["part"] not in _done]) - _n)
