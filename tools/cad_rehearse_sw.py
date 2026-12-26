"""The half of tools/cad_rehearse.py that runs inside SolidWorks, the same on both PCs.

cad_rehearse.py sends `<edit script> + <this file> + result = px2_run({...})` as one script through GG-SolidWorks-MCP's
sw_run_script, so the names used here without an import (swApp, cast, docs, open_doc, features, mass, mates, quiet,
save_verified...) are that server's preloaded helpers, and `edit` is the edit script's function. Not run on its own.
"""
import hashlib
import math
import os
import traceback

# Largest difference that still counts as "the same edit" (rehearsal against replay, and saved file against memory).
# Far below his 0.05 mm (DESIGN_LOCK "Precision"): two PCs with the same SolidWorks should agree to rounding.
PX2_TOL = {"dims": 1e-5, "volume_mm3": 0.01, "mass_g": 0.001, "com_mm": 0.001, "box_mm": 0.002, "positions": 0.001}
PX2_REL = 1e-6      # volume and mass of big parts: this fraction when it is more than the value above


def px2_sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def px2_key(path):
    return os.path.normcase(os.path.realpath(path)) if path else ""


def px2_box(d):
    """Extent in mm: exact extreme points for a part (GetPartBox is loose), SolidWorks' own box for an assembly."""
    if d.GetType() == 2:
        return [round(v * 1e3, 6) for v in cast(d, "IAssemblyDoc").GetBox(0)]
    lo, hi = [math.inf] * 3, [-math.inf] * 3
    for b in bodies(d):
        for i in range(3):
            for s in (-1, 1):
                ok, *p = b.GetExtremePoint(*[s if j == i else 0 for j in range(3)])
                if not ok:
                    raise RuntimeError("GetExtremePoint failed: no bounding box")
                lo[i], hi[i] = min(lo[i], p[i] * 1e3), max(hi[i], p[i] * 1e3)
    return [round(v, 6) for v in lo + hi]


def px2_state(d):
    """What is compared: features, dimensions (mm or deg), errors, mass, volume, box, mates and positions, in the
    active configuration."""
    cfg = cast(cast(d.ConfigurationManager, "IConfigurationManager").ActiveConfiguration, "IConfiguration").Name
    st = {"config": cfg, "features": {}, "dims": {}, "mates": [], "positions": {}}
    for f in features(d, sub=True):
        st["features"][f.Name] = [f.GetTypeName2(), bool(f.IsSuppressed())]
        dd = f.GetFirstDisplayDimension()
        while dd is not None:
            m = cast(cast(dd, "IDisplayDimension").GetDimension2(0), "IDimension")
            if m is not None:
                scale = {0: 1e3, 1: 180 / math.pi}.get(m.GetType(), 1)      # length, angle, else a count
                st["dims"][m.FullName] = round(m.SystemValue * scale, 6)
            dd = f.GetNextDisplayDimension(dd)
    st["errors"] = sorted([str(e["fonction"]), int(e["code"]), bool(e["avertissement"])] for e in whats_wrong(d))
    solid = d.GetType() == 2 or bool(bodies(d))
    m = mass(d) if solid else {"volume_mm3": 0.0, "mass_g": 0.0, "com_mm": [0.0] * 3, "material": None}  # sketches only
    st.update({k: m[k] for k in ("volume_mm3", "mass_g", "com_mm", "material")}, box_mm=px2_box(d) if solid else [0.0] * 6)
    if d.GetType() == 2:
        st["mates"] = sorted([x["name"], str(x["type"]), x["suppressed"], (x["error"] or {}).get("code", 0)] for x in mates(d))
        st["positions"] = {k: [round(v, 8) for v in p[:9]] + [round(v * 1e3, 6) for v in p[9:12]]
                           for k, p in snapshot_positions(d).items()}
    return st


def px2_near(key, a, b):
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        if key == "positions" and len(a) == len(b) == 12:       # rotation (no unit), then millimetres
            return all(abs(x - y) <= 1e-5 for x, y in zip(a[:9], b[:9])) and px2_near("", a[9:], b[9:])
        return len(a) == len(b) and all(px2_near(key, x, y) for x, y in zip(a, b))
    if key == "volume_mm3" or key == "mass_g":
        return abs(a - b) <= max(PX2_TOL[key], PX2_REL * abs(a))
    return abs(a - b) <= PX2_TOL.get(key, 0.001)


def px2_compare(want, got):
    """Every difference beyond the tolerances between two px2_state results ([] = the same)."""
    out = []
    for k in ("config", "material", "errors", "mates", "features"):
        if want[k] != got[k]:
            a, b = want[k], got[k]
            if isinstance(a, dict):
                a, b = [{n: x[n] for n in sorted(x) if x.get(n) != y.get(n)} for x, y in ((a, b), (b, a))]
            elif isinstance(a, list):
                a, b = [v for v in a if v not in b], [v for v in b if v not in a]
            out.append(f"{k}: {a} expected, {b} found")
    for k in ("dims", "positions"):
        for n in sorted(set(want[k]) | set(got[k])):
            a, b = want[k].get(n), got[k].get(n)
            if a is None or b is None or not px2_near(k, a, b):
                out.append(f"{k} {n}: {a} expected, {b} found")
    for k in ("volume_mm3", "mass_g", "com_mm", "box_mm"):
        if not px2_near(k, want[k], got[k]):
            out.append(f"{k}: {want[k]} expected, {got[k]} found")
    return out


def px2_changes(a, b):
    """Features and dimensions the edit added, removed or changed ([before, after]), and components that moved."""
    out = {}
    for k in ("features", "dims", "positions"):
        d = {n: [a[k].get(n), b[k].get(n)] for n in sorted(set(a[k]) | set(b[k]))
             if a[k].get(n) is None or b[k].get(n) is None
             or (a[k][n] != b[k][n] if k == "features" else not px2_near(k, a[k][n], b[k][n]))}
        if d:
            out["moved" if k == "positions" else k] = d
    for k in ("volume_mm3", "mass_g", "box_mm", "material", "errors", "mates"):
        if a[k] != b[k]:
            out[k] = [a[k], b[k]]
    return out


def px2_order(rel):
    return (rel.lower().endswith(".sldasm"), rel.lower())       # parts first, then assemblies


def px2_run(spec):
    """Open, check, edit, rebuild, measure, compare with spec["expect"] (a replay), save only if all of it holds, read
    the saved files back. Returns a dict; `why` lists every reason it did not go through."""
    root, files, edits = spec["root"], spec["files"], sorted(spec["edits"], key=px2_order)
    path = {r: root + "/" + r for r in files}
    out = {"ok": False, "why": [], "saved": [], "revision": str(swApp.RevisionNumber()), "files": {}}
    why = out["why"]
    ours = {px2_key(p) for p in path.values()}
    names = {os.path.basename(p).lower() for p in path.values()}
    at_start = {px2_key(d.GetPathName()) for d in docs()}
    for d in docs():
        if d.GetSaveFlag():
            why.append(f"{d.GetTitle()} is open with unsaved changes, it may be his: nothing was opened")
        elif os.path.basename(d.GetPathName()).lower() in names:
            why.append(f"{d.GetTitle()} is already open (no unsaved change): close it first")
    if dialogs(modal_only=True):
        why.append("a SolidWorks dialog is open")
    for r in files:
        if not os.path.isfile(path[r]) or px2_sha(path[r]) != spec["start"][r]:
            why.append(f"{r}: not the starting file (SHA-256 differs)")
    if why:
        return out

    def new_docs():
        return [d for d in docs() if d.GetPathName() and px2_key(d.GetPathName()) not in at_start]

    def close_all():
        """Close what this run loaded, unsaved changes dropped; never a document it did not load."""
        for _ in range(5):
            left = [(d.GetType() != 2, d.GetTitle()) for d in new_docs()
                    if px2_key(d.GetPathName()) in ours or not d.GetSaveFlag()]
            for _part, title in sorted(left):
                swApp.CloseDoc(title)
            if not left:
                break
        return [d.GetTitle() for d in new_docs()]

    try:
        with quiet(check_dialogs=False):
            opened_docs = {r: open_doc(path[r]) for r in edits}
            before = {r: px2_state(d) for r, d in opened_docs.items()}
            out["edit_returned"] = edit(root)
            for d in opened_docs.values():      # ForceRebuild3 moves flexible subassemblies: parts only
                d.EditRebuild3() if d.GetType() == 2 else d.ForceRebuild3(False)
            after = {r: px2_state(d) for r, d in opened_docs.items()}
        for r in edits:
            ch = px2_changes(before[r], after[r])
            out["files"][r] = {"changes": ch, "state": after[r]}
            if not ch:
                why.append(f"{r}: the edit changed nothing that is measured here")
            new = [e for e in after[r]["errors"] if e not in before[r]["errors"]]
            if new:
                why.append(f"{r}: new rebuild errors {new}")
            if spec["expect"]:
                why += [f"{r}: {x}" for x in px2_compare(spec["expect"][r], after[r])]
        listed = {px2_key(path[r]) for r in edits}
        for d in new_docs():
            k = px2_key(d.GetPathName())
            if k not in ours:
                why.append(f"{d.GetTitle()} was loaded from outside the listed files: add it to NEEDS")
            elif d.GetSaveFlag() and k not in listed and any(r.lower().endswith(".sldasm") for r in edits):
                why.append(f"{d.GetTitle()} would be saved along with the assembly: add it to EDITS or find out why it changed")
        if not why:
            for r in edits:
                s = save_verified(opened_docs[r])
                if not s["ok"]:
                    why.append(f"{r}: the save failed {s}")
                    break
                out["saved"].append(r)
            opened_docs = None
            close_all()
            for r in out["saved"]:      # what is on the disk now, not what was in memory
                d = open_doc(path[r], readonly=True)
                back = px2_state(d)
                if d.GetType() != 2 and back["errors"] and back["errors"] == before[r]["errors"]:
                    # a warning his file also shows on opening (12-26: equations "not evaluated yet"): it has to go with a rebuild
                    d.EditRebuild3()
                    back["errors"] = px2_state(d)["errors"]
                why += [f"{r}: saved file differs from the edit: {x}" for x in px2_compare(after[r], back)]
    except Exception as e:  # noqa: BLE001 - reported, and everything is closed below
        why.append(f"{type(e).__name__}: {e}")
        out["traceback"] = traceback.format_exc()[-2500:]
    finally:
        left = close_all()
        if left:
            why.append(f"still open: {left}")
    out["end"] = {r: px2_sha(path[r]) for r in files}
    for r in files:
        if (out["end"][r] != spec["start"][r]) != (r in out["saved"]):
            why.append(f"{r}: the file on disk " + ("did not change" if r in out["saved"] else "changed without being saved here"))
    out["ok"] = not why
    return out
