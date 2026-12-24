"""CLOSER-CLEAR-CAD: the pinch in SolidWorks' own solids, on copies (run with sw_run_script; saves nothing).

The nut is turned closed about its pivot until it touches the midarm (shared volume over 0.001 mm3); there its shared
volume with the bushing is the pinch. Then the angle the bushing would push it to. One side of the bow; the other mirrors it."""
ROOT = "C:/PX2work/wt2/w4/"
S = ROOT + "scratch/closer/"
P = json.load(open(ROOT + "docs/cad/CLOSER-CLEAR-CAD/poses.json"))
mu = cast(swApp.GetMathUtility(), "IMathUtility")


def xf(T):
    return mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [*T[:9], *[v / 1e3 for v in T[9:12]], 1, 0, 0, 0]))


def body(path, T):
    with opened(path, readonly=True) as d:
        b = cast(cast(cast(d, "IPartDoc").GetBodies2(0, True)[0], "IBody2").Copy(), "IBody2")
    assert b.ApplyTransform(xf(T))
    return b


def turn(T, deg):           # closing = positive here: the nut's tail goes down and back
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    M = [[c, 0, s], [0, 1, 0], [-s, 0, c]]
    px, pz = P["nut_pivot_B"]
    R = [T[0:3], T[3:6], T[6:9]]
    q = [sum(R[i][k] * M[k][j] for k in range(3)) for i in range(3) for j in range(3)]
    t = [T[9] - px, T[10], T[11] - pz]
    t = [sum(t[k] * M[k][j] for k in range(3)) for j in range(3)]
    return [*q, t[0] + px, t[1], t[2] + pz]


def shared(a, b):
    r = cast(a.Copy(), "IBody2").Operations2(C.SWBODYINTERSECT, cast(b.Copy(), "IBody2"), 0)
    bs = r[0] if isinstance(r, tuple) else r
    return sum(cast(x, "IBody2").GetMassProperties(1.0)[3] * 1e9 for x in (bs or []))


nut0 = body(S + "Components/NutV2.SLDPRT", [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0])
mid = body(S + "Components/PlateMidarmV2.SLDPRT", P["midarm"])


def nut(deg):
    b = cast(nut0.Copy(), "IBody2")
    assert b.ApplyTransform(xf(turn(P["nut"], deg)))
    return b


def edge(other, lo, hi):    # lo clear, hi touching (or the other way round), to 0.05 deg
    t_lo = shared(nut(lo), other) > 1e-3
    assert t_lo != (shared(nut(hi), other) > 1e-3), (lo, hi, t_lo)
    while abs(hi - lo) > 0.05:
        m = (lo + hi) / 2
        lo, hi = (m, hi) if (shared(nut(m), other) > 1e-3) == t_lo else (lo, m)
    return (lo + hi) / 2


stop = edge(mid, 0, 20)            # the midarm lets the nut close this far
result = {"nut_closes_to_the_midarm_at_deg": stop, "midarm_nut_shared_mm3_there": shared(nut(stop), mid)}
for name, f in (("old", S + "Bushing_drawn.SLDPRT"), ("new", S + "Bearings/2x1 Oblong Slider Trimmed.SLDPRT")):
    for way in ("bush", "bush_other_way_round"):
        b = body(f, P[way])
        asks = edge(b, 0, 28)      # the bushing pushes the nut this far
        result[f"{name}, {way}"] = {"volume_mm3": round(b.GetMassProperties(1.0)[3] * 1e9, 3), "pushes_nut_to_deg": asks,
                                    "spare_deg": stop - asks, "nut_bushing_shared_mm3": shared(nut(stop), b),
                                    "midarm_bushing_shared_mm3": shared(mid, b)}
result["open_documents"] = [x.GetTitle() for x in docs()]
