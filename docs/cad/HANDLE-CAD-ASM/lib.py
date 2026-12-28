"""HANDLE-CAD-ASM: what the scripts here share. Runs inside SolidWorks (sw_run_script), executed at the top of each.
state["asm_root"]: the CAD folder to work in (a copy by default, his own for the replay). Saving only when state["asm_save"]."""
ROOT = state.get("asm_root") or r"C:\PX2work\sw_jobs\HANDLE-CAD-ASM\r1"
SAVE = bool(state.get("asm_save"))
PARTS, ASMS, FAST = ROOT + r"\Components", ROOT + r"\Assemblies", ROOT + r"\Fasteners"
D_ARR = lambda a: VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_DISPATCH, a)
wrong = lambda d: [(w["fonction"], w["nom"]) for w in whats_wrong(d)]


def drop(d, names):
    for n in names:
        d.ClearSelection2(True)
        assert feature(d, n).Select2(False, 0), n
        assert cast(d.Extension, "IModelDocExtension").DeleteSelection2(0), ("not deleted", n)
    d.ClearSelection2(True)


def places(d):
    return {c.Name2: [round(v, 8) for v in cast(c.Transform2, "IMathTransform").ArrayData[:12]] for c in components(d) if c.GetSuppression2() != 0}


def moved(d, a, lim=1e-3, reach=150.0):
    """mm: the shift of a component's origin plus what its rotation moves at `reach` mm from it; over `lim`, then the gone and the new ones"""
    now = places(d)
    def far(x, y):
        turn = math.sqrt(sum((p - q) ** 2 for p, q in zip(x[:9], y[:9])) / 2)
        return math.dist(x[9:], y[9:]) * 1e3 + turn * reach
    f = {k: round(far(v, now[k]), 5) for k, v in a.items() if k in now}
    return {k: v for k, v in f.items() if v > lim}, sorted(set(a) - set(now)), sorted(set(now) - set(a))
