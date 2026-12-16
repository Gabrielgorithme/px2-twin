"""One-line run status for the coordinator's 55-min quiet wake (as light as possible)."""
import json, os
S = "C:/PX2work/run2_state"
try:
    live = json.load(open(os.path.join(S, "live.json"), encoding="utf-8"))
    act = live.get("active", {})
    doing = [k for k, v in act.items() if v.get("status") == "doing"]
    merging = [k for k, v in act.items() if v.get("status") == "merge_queue"]
    st = json.load(open(os.path.join(S, "state.json"), encoding="utf-8")).get("tasks", {})
    done = sum(1 for v in st.values() if v.get("status") == "done")
    red = os.path.exists(os.path.join(S, "MAIN_RED.md"))
    ng = open(os.path.join(S, "NEEDS_GABRIEL.md"), encoding="utf-8").read().count("## ") if os.path.exists(os.path.join(S, "NEEDS_GABRIEL.md")) else 0
    print(f"doing {','.join(doing) or '-'} | merging {','.join(merging) or '-'} | done {done}/{len(st)} | main {'RED' if red else 'green'} | cards {ng}")
except Exception as e:
    print(f"status unavailable: {e}")
