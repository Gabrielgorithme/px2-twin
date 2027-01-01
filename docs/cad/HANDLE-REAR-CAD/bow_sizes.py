"""HandleBowPiece: every driving size between 0.2 and 60 mm, +/-0.1 and back, on a copy; nothing is saved. state["sizes_file"]: the copy."""
P = state["sizes_file"]
assert "sw_jobs" in P
ok, bad, driven = [], [], []
with opened(P) as d, quiet():
    vol = lambda: mass(d)["volume_mm3"]
    v0, names = vol(), []
    for f in features(d):
        dd = f.GetFirstDisplayDimension()
        while dd is not None:
            q = cast(cast(dd, "IDisplayDimension").GetDimension2(0), "IDimension")
            n = "@".join(q.FullName.split("@")[:2])
            if n not in names and cast(dd, "IDisplayDimension").Type2 != 3 and 0.2 <= q.SystemValue * 1e3 <= 60:      # 3: angle
                names.append(n)
            dd = f.GetNextDisplayDimension(dd)
    eq = cast(d.GetEquationMgr(), "IEquationMgr")
    left = {eq.Equation(i).split("=")[0].strip().strip('"') for i in range(eq.GetCount())}
    for n in names:
        if n in left:
            driven.append(n)
            continue
        q = cast(d.Parameter(n), "IDimension")
        v, res = q.SystemValue, []
        for s in (-1e-4, 1e-4):
            r = q.SetSystemValue3(v + s, 1, None)
            d.EditRebuild3()
            res.append((r, len(whats_wrong(d)), round(vol() - v0, 2)))
            q.SetSystemValue3(v, 1, None)
            d.EditRebuild3()
            res.append((len(whats_wrong(d)), round(vol() - v0, 3)))
        good = not (res[0][1] or res[2][1] or res[1][0] or res[3][0]) and max(abs(res[1][1]), abs(res[3][1])) < 0.05
        (ok if good else bad).append((n, res))
print(len(names), "sizes:", len(ok), "pass,", len(bad), "fail,", len(driven), "follow an equation")
print("FAIL", *bad, sep="\n  ")
print("driven", driven)
print("pass", [n for n, _ in ok])
result = {"pass": len(ok), "fail": [n for n, _ in bad], "driven": driven}
