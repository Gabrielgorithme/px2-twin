"""Run by sw_run_script on a COPY of A. Slider (new mate): the carriage from stowed to the rear stop and back, squeezed there by RearPin_TravelLimit.

A. Slider's own saved pose has the carriage folded the other way (front pin behind the rear one, never reached on the bow: its travel ends at xs 92),
so it starts from the pose PX2 has in Preload: state["tr"] = {"path": A. Slider copy, "places": places.py's json of the PX2 copy, "step": its key, "out"}.
Per step: seconds, both pins against the slot plate (xs, ys), which way the four pads point, errors. Never saved."""
LONG = {"2x2 Oblong Slider": -1, "4.3x0 Oblong Slider": 1}
REAR = ("2x2 Oblong Slider-2", "2x2 Oblong Slider-4", "4.3x0 Oblong Slider-2", "4.3x0 Oblong Slider-3")
PLATE, FRONT = "SliderBody_OutPlateV2-1", "2x2 Oblong Slider-1"
assert "cad_scratch" in state["tr"]["path"] and not docs()
d = open_doc(state["tr"]["path"])
activate(d)
top = {c.Name2: c for c in components(d, top_only=True)}
mu = cast(swApp.GetMathUtility(), "IMathUtility")
limit = [m for m in mates(d) if m["name"] == "RearPin_TravelLimit"][0]["feature"]
saved = {k.split("/", 1)[1]: v for k, v in json.load(open(state["tr"]["places"]))[state["tr"]["step"]].items() if k.startswith("A. Slider-1/")}


def mul(a, b):
    """row-vector transforms: a, then b"""
    R = [sum(a[3 * i + k] * b[3 * k + j] for k in range(3)) for i in range(3) for j in range(3)]
    return R + [sum(a[9 + k] * b[3 * k + j] for k in range(3)) + b[9 + j] for j in range(3)]


def inv(a):
    R = [a[3 * j + i] for i in range(3) for j in range(3)]
    return R + [-sum(a[9 + k] * R[3 * k + j] for k in range(3)) for j in range(3)]


to_here = mul(inv(saved[PLATE]), list(top[PLATE].Transform2.ArrayData)[:12])
for n, a in saved.items():
    if n in top:
        top[n].Transform2 = cast(mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, mul(a, to_here) + [1.0, 0.0, 0.0, 0.0])), "IMathTransform")
rows = []


def note(leg, xs, s):
    P = inv(list(top[PLATE].Transform2.ArrayData)[:12])
    rel = {n: mul(list(top[n].Transform2.ArrayData)[:12], P) for n in (*REAR, FRONT)}     # plate frame: y = xs, x = -ys
    r = {"leg": leg, "asked_xs": round(xs, 3), "s": round(s, 1), "rear": [round(rel[REAR[0]][10] * 1e3, 3), round(-rel[REAR[0]][9] * 1e3, 3)],
         "front": [round(rel[FRONT][10] * 1e3, 3), round(-rel[FRONT][9] * 1e3, 3)],
         "long_forward": [round(rel[n][4] * LONG[n.rsplit("-", 1)[0]], 5) for n in REAR], "wrong": len(whats_wrong(d))}
    rows.append(r)
    print(r)


note("placed", 216.707, 0)
t = time.time()
d.EditRebuild3()
note("rebuilt", 216.707, time.time() - t)
down = [216.707, 215, 212, 208, 204, 200, 195, 190] + [190 - 10 * i for i in range(1, 14)] + [55.0, 52.367]
for leg, seq in (("to the rear stop", down), ("back to stowed", down[-2::-1])):
    for xs in seq:
        x = cast(limit.GetDefinition(), "IDistanceMateFeatureData")
        x.MaximumDistance, x.MinimumDistance, x.Distance = xs / 1e3 + 1e-7, xs / 1e3 - 1e-7, xs / 1e3
        t = time.time()
        ok = limit.ModifyDefinition(x, d, None)
        d.EditRebuild3()
        s = time.time() - t
        note(leg, xs, s)
        assert ok and s < 60, (ok, s)
with open(state["tr"]["out"], "w", encoding="utf-8", newline="\n") as f:
    f.write("[\n" + ",\n".join(json.dumps(r) for r in rows) + "\n]\n")
result = {"steps": len(rows), "slowest_s": max(r["s"] for r in rows), "least_forward": min(min(r["long_forward"]) for r in rows), "errors": sum(r["wrong"] for r in rows)}
d = None
swApp.CloseAllDocuments(True)
