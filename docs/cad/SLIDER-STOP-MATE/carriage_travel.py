"""Run by sw_run_script on an open COPY of A. Slider: the carriage over its reachable travel in 4 mm steps, both ways, then forced past the end.

Driven by squeezing the limits of RearPin_TravelLimit (0.9 to 165.34 mm) around each value. Never saved. Places are written
relative to SliderBody_OutPlateV2-1 (the subassembly itself floats). `state["travel"]` = the JSON to write.
"""
d = active_doc()
assert "sw_copy" in d.GetPathName() and d.GetTitle().startswith("A. Slider"), d.GetPathName()
limit = [m for m in mates(d) if m["name"] == "RearPin_TravelLimit"][0]["feature"]
parts = [c for c in components(d, top_only=True) if c.GetSuppression2() != 0]
REF = "SliderBody_OutPlateV2-1"


def rel_places():
    p = {c.Name2: list(cast(c.Transform2, "IMathTransform").ArrayData[:12]) for c in parts}
    r = p[REF]
    out = {}
    for k, a in p.items():
        t = [a[9 + i] - r[9 + i] for i in range(3)]
        rows = [a[0:3], a[3:6], a[6:9], t]
        out[k] = [round(sum(v[j] * r[3 * i + j] for j in range(3)), 9) for v in rows for i in range(3)]
    return out


def drive(mm):
    x = cast(limit.GetDefinition(), "IDistanceMateFeatureData")
    x.MaximumDistance, x.MinimumDistance, x.Distance = mm / 1e3 + 1e-7, mm / 1e3 - 1e-7, mm / 1e3
    ok = limit.ModifyDefinition(x, d, None)
    d.EditRebuild3()
    return ok


START = 121.171
down = [125.0] + [125.0 - 4 * i for i in range(1, 31)] + [1.0]          # reachable: the carriage stops at about 125.2
back = [1.0 + 4 * i for i in range(1, 31)] + [START]
forced = [START + 20, START + 40, START, START - 20, START - 40, START]  # the first two are past the end
log, worst = [{"leg": "start", "mm": START, "ok": True, "p": rel_places()}], 0
for leg, seq in (("down", down), ("back", back), ("forced", forced)):
    for v in seq:
        t = time.time()
        ok = drive(v)
        worst = max(worst, time.time() - t)
        s = round(time.time() - t, 1)
        log.append({"leg": leg, "mm": round(v, 3), "ok": bool(ok), "s": s, "p": rel_places()})
        with open(state["travel"], "w", encoding="utf-8", newline="\n") as f:
            json.dump(log, f)
        if s > 60:
            break
    if worst > 60:                          # lock section 6: stop when one solve runs over about 60 s
        break
result = {"steps": len(log), "not_ok": [x["mm"] for x in log if not x["ok"]], "slowest_s": round(worst, 1), "slow": [(x["leg"], x["mm"], x["s"]) for x in log[1:] if x["s"] > 8], "last": log[-1]["mm"], "whats_wrong": str(whats_wrong(d))[:500]}
