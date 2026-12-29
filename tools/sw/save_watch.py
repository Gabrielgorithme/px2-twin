"""Saving PX2 without losing a cam: both cams' places are read in every configuration before and after the save, and a difference stops the script (HANDLE-LOOK-CAD's first save had the right cam 85.5 degrees off in Load, seen only later).
Meant for GG-SolidWorks-MCP's cad_tools.py, beside save_verified; until then, in sw_run_script:
    import sys, types; sys.path.insert(0, r"C:/PX2work/wt2/<worktree>/tools/sw"); import save_watch
    H = types.SimpleNamespace(components=components, cast=cast, save_verified=save_verified)
    ref = save_watch.places(d, H)            # BEFORE the first edit; read again after a move that is meant
    ... edit ...
    save_watch.save(d, H, ref)               # raises CamMoved before writing if a cam left ref, after writing if the save moved one
"""
import math

CAMS = ("A. Cam-1/LeftCam-1", "MirrorA. Cam-3/MirrorLeftCam-1")
TOL = 1e-3                                                           # mm and degrees


class CamMoved(RuntimeError):
    pass


def far(a, b):
    """distance (mm) and turn (deg) between two places: 9 rotation numbers, then x y z in metres"""
    s = math.sqrt(sum((p - q) ** 2 for p, q in zip(a[:9], b[:9])) / 2)
    return math.dist(a[9:12], b[9:12]) * 1e3, math.degrees(2 * math.asin(min(1.0, s / 2)))


def places(doc, H, watch=CAMS):
    """{configuration: {component: 12 numbers}} of the watched components; the configuration that was active is active again at the end"""
    cm = H.cast(doc.ConfigurationManager, "IConfigurationManager")
    active = lambda: H.cast(cm.ActiveConfiguration, "IConfiguration").Name
    first, out = active(), {}
    others = [c for c in doc.GetConfigurationNames() if c != first]
    try:
        for c in [first, *others]:
            if active() != c:
                doc.ShowConfiguration2(c)
                doc.EditRebuild3()
            got = {q.Name2: [float(v) for v in H.cast(q.Transform2, "IMathTransform").ArrayData][:12] for q in H.components(doc) if q.Name2 in watch and q.GetSuppression2() != 0}
            missing = [n for n in watch if n not in got]
            if missing:
                raise CamMoved("%s: not found or suppressed: %s" % (c, missing))
            out[c] = got
    finally:
        if active() != first:
            doc.ShowConfiguration2(first)
            doc.EditRebuild3()
    return out


def moved(ref, now, tol=TOL):
    """what stands elsewhere than in ref, one line each; a configuration missing on either side counts"""
    out = ["configuration %s: only in one of the two readings" % c for c in sorted(set(ref) ^ set(now))]
    for c in sorted(set(ref) & set(now)):
        for n in sorted(set(ref[c]) | set(now[c])):
            if n not in ref[c] or n not in now[c]:
                out.append("%s, %s: only in one of the two readings" % (c, n))
                continue
            mm, deg = far(ref[c][n], now[c][n])
            if not (mm <= tol and deg <= tol):                       # written so that a NaN counts as moved
                out.append("%s, %s: %.4f mm, %.4f deg" % (c, n, mm, deg))
    return out


def save(doc, H, ref=None, watch=CAMS, tol=TOL):
    """save_verified with the watched places compared before and after. ref: places() read before the edit; without it only the save itself is watched"""
    before = places(doc, H, watch)
    bad = moved(ref, before, tol) if ref is not None else []
    if bad:
        raise CamMoved("NOT SAVED, a cam is not where it was: " + "; ".join(bad))
    r = H.save_verified(doc)
    if not r.get("ok"):
        raise RuntimeError("save failed: %s" % r)
    bad = moved(before, places(doc, H, watch), tol)
    if bad:
        raise CamMoved("SAVED, and a cam moved: put the file back from the backup: " + "; ".join(bad))
    return r | {"cams": "in place in " + ", ".join(sorted(before))}
