"""One-line run status for the coordinator's 55-min quiet wake (as light as possible)."""
import glob, json, os
S = os.environ.get("PX2_STATE", "C:/PX2work/run2_state")
try:
    live = json.load(open(os.path.join(S, "live.json"), encoding="utf-8"))
    act = live.get("active", {})
    doing = [k for k, v in act.items() if v.get("status") in ("doing", "testing")]
    merging = [k for k, v in act.items() if v.get("status") == "merge_queue"]
    full = json.load(open(os.path.join(S, "state.json"), encoding="utf-8"))
    st = full.get("tasks", {})
    slow = len({f for j in full.get("post_merge") or [] for f in j.get("files") or []}
               | set((full.get("full_bg") or {}).get("todo") or []))
    done = sum(1 for v in st.values() if v.get("status") == "done")
    parked = sum(1 for v in st.values() if v.get("status") == "needs_human")
    red = os.path.exists(os.path.join(S, "MAIN_RED.md"))
    qd = os.path.join(S, "questions")
    q_open = 0
    for p in glob.glob(os.path.join(qd, "*.json")):
        if not p.endswith(".answer.json") and not os.path.exists(p[:-5] + ".answer.json"):
            q_open += json.load(open(p, encoding="utf-8")).get("status", "open") == "open"
    fu = 0
    if os.path.exists(os.path.join(S, "FOLLOW_UPS.md")):
        fu = sum(1 for x in open(os.path.join(S, "FOLLOW_UPS.md"), encoding="utf-8") if x.lstrip().startswith("- [ ]"))
    print(f"doing {','.join(doing) or '-'} | merging {','.join(merging) or '-'} | done {done}/{len(st)} | parked {parked}"
          f" | questions open {q_open} | follow-ups {fu} | main {'RED' if red else 'green' + (f' (quick tests; {slow} slow files pending)' if slow else '')}")
except Exception as e:
    print(f"status unavailable: {e}")
