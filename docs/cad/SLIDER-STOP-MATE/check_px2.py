"""Run by sw_run_script on an open PX2: three rebuilds in each configuration and the switches between them. Saves nothing.

Prints, per step, how far the sear's stop block and its backer are from their approved place in frame B, and which other
components moved more than 0.01 mm. Others are compared inside a configuration with the first state seen there.
Run it from sw_run_script with `state["px2_check"] = {"out": <json file>}` set in an earlier call.
"""
RIGHT = {"A. Slider-1/StopBlock98A-1": (-195.4324, 2.6, 9.5901),
         "A. Slider-1/BackerFlatHSS2x4-1": (-195.4324, 7.4, 9.5901)}
TURN = (0.0, -1.0, 0.0, -0.642781, 0.0, 0.76605, -0.76605, 0.0, -0.642781)   # both parts, as saved


def places(doc):
    r = {}
    for c in components(doc):
        if c.GetSuppression2() != 0 and c.Transform2 is not None:
            r[c.Name2] = list(cast(c.Transform2, "IMathTransform").ArrayData[:12])
    return r


def moved_mm(a, b):
    return 1e3 * max(abs(a[i] - b[i]) for i in (9, 10, 11))


def turn(a, b):
    return max(abs(a[i] - b[i]) for i in range(9))


px2 = active_doc()
assert px2.GetTitle().startswith("PX2"), px2.GetTitle()
steps, first, snaps = [], {}, {}


def step(name):
    cfg = px2.ConfigurationManager.ActiveConfiguration.Name
    p = places(px2)
    snaps[name] = p
    ref = first.setdefault(cfg, p)
    row = {"step": name, "config": cfg,
           "from_right_mm": {k.split("/")[1]: round(max(abs(p[k][9 + i] * 1e3 - v[i]) for i in range(3)), 5)
                             for k, v in RIGHT.items()},
           "turn": round(max(turn(p[k], list(TURN) + [0, 0, 0]) for k in RIGHT), 7)}
    oth = {k: (round(moved_mm(p[k], ref[k]), 4), round(turn(p[k], ref[k]), 6)) for k in p if k in ref and k not in RIGHT}
    row["others_moved"] = {k: v for k, v in sorted(oth.items(), key=lambda x: -x[1][0]) if v[0] > 0.01}
    row["others_max_mm"] = max(v[0] for v in oth.values())
    row["others_turned"] = {k: v[1] for k, v in oth.items() if v[1] > 1e-4}
    row["constraint_status"] = {n: comp(px2, n).GetConstrainedStatus() for n in ("A. Slider-1", "A. Arm-1")}
    steps.append(row)


step("as opened")
start = px2.ConfigurationManager.ActiveConfiguration.Name
for cfg in (start, "Load" if start == "Preload" else "Preload", start):
    if px2.ConfigurationManager.ActiveConfiguration.Name != cfg:
        assert px2.ShowConfiguration2(cfg)
        step("switched to " + cfg)
    for n in (1, 2, 3):
        px2.EditRebuild3()
        step(f"{cfg} rebuild {n}")
    steps[-1]["whats_wrong"] = str(whats_wrong(px2))[:800]
out = state["px2_check"]["out"]
with open(out, "w", encoding="utf-8", newline="\n") as f:
    json.dump({"steps": steps}, f, indent=1, ensure_ascii=False)
with open(out.replace(".json", "_places.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(snaps, f)
result = steps
