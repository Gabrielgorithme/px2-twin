"""PX2, nothing saved: is the lever and the carriage as free as before the cam mates changed? Two readings, in both configurations, on the file in state["px2_root"] -> state["px2_push_out"] (json):
  every part's constraint status, and how far parts go when one is pushed (SetTransformAndSolve2, 1 mm along the bow or 1 degree about its own cross axis).
SolidWorks' drag operator (what the hand does) moves nothing from a script, before or after: CAD-GND found that too."""
R_ = state["px2_root"]
assert not docs()
d = activate(open_doc(R_ + r"\Assemblies\PX2.SLDASM", readonly=True))
mu = cast(swApp.GetMathUtility(), "IMathUtility")
CAMS = ("A. Cam-1/LeftCam-1", "MirrorA. Cam-3/MirrorLeftCam-1")
places = lambda: {c.Name2: [float(q) for q in cast(c.Transform2, "IMathTransform").ArrayData][:12] for c in components(d) if c.GetSuppression2() != 0}
far = lambda a, b: round(max(math.dist(a[9:12], b[9:12]) * 1e3, math.degrees(math.sqrt(sum((p - q) ** 2 for p, q in zip(a[:9], b[:9])) / 2))), 3)
put = lambda c, v: c.SetTransformAndSolve2(mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [float(x) for x in v] + [1.0, 0, 0, 0])))
out = {}
with quiet():
    for cfg in ("Preload", "Load"):
        d.ShowConfiguration2(cfg)
        d.EditRebuild3()
        o = out[cfg] = {"status": {c.Name2: c.GetConstrainedStatus() for c in components(d) if c.GetSuppression2() != 0}, "push": {}}
        print(cfg, "free parts:", sum(v == 2 for v in o["status"].values()), "cams", [o["status"][k] for k in CAMS], flush=True)
        for n in ("A. Arm-1", "A. Slider-1"):
            for what in ("1 mm", "1 deg"):
                was = places()
                v = list(was[n])
                if what == "1 mm":
                    v[9] += 1e-3
                else:
                    c_, s_ = math.cos(math.radians(1)), math.sin(math.radians(1))      # turn about the part's own place, axis z of the assembly's cross direction y
                    for r in range(3):
                        x, z = v[3 * r], v[3 * r + 2]
                        v[3 * r], v[3 * r + 2] = c_ * x + s_ * z, -s_ * x + c_ * z
                ok = put(comp(n), v)
                now_ = places()
                go = {k: far(was[k], now_[k]) for k in was if far(was[k], now_[k]) > .002}
                o["push"][n + ", " + what] = go
                print(cfg, n, what, ok, "itself", go.get(n, 0), "cams", [go.get(k, 0) for k in CAMS], "parts that moved", len(go), "most", max(go.values(), default=0), flush=True)
                for k in (n, *CAMS):
                    put(comp(k), was[k])
json.dump(out, open(state["px2_push_out"], "w"))
swApp.CloseAllDocuments(True)
