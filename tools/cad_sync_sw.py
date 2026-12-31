"""CAD-SYNC, the SolidWorks side: read-only export and per-part read of PX2, over COM from a terminal (pywin32).

Everything here only reads the CAD. Documents are opened from disk, rebuilt in memory (`EditRebuild3`, never
`ForceRebuild3`, which moves mechanisms), exported as a *copy* (`SaveAs3` with the Copy option: the document keeps its
path) and closed without saving (`CloseAllDocuments(True)`). The caller checks the CAD file list before and after.

Same calls as GG-SolidWorks-MCP's helpers (TWIN-13's how-to), written for late-bound pywin32 so the command runs from
PowerShell with SolidWorks open: out-parameters are passed as by-reference VARIANTs.

Units: the SolidWorks API is in metres and kilograms; everything this module returns is in mm, g, mm^3.
"""
from __future__ import annotations

import contextlib
import math
import os
import sys
import time
from pathlib import Path

PX2_DIR = Path(os.environ.get("PX2_ONEDRIVE", r"C:\Users\gabri\OneDrive\PX2"))
PX2_ASM = PX2_DIR / "Assemblies" / "PX2.SLDASM"
CAD_FOLDERS = ("Assemblies", "Components", "Fasteners", "Bearings", "SDSliderTest")  # PX2.SLDASM uses files of all five

SW_DOC_PART, SW_DOC_ASM = 1, 2
OPEN_SILENT, OPEN_READONLY = 1, 2
SAVE_SILENT, SAVE_COPY = 1, 2
SW_STEP_AP = 75  # swUserPreferenceIntegerValue_e.swStepAP


def cad_file_list(root: Path = PX2_DIR) -> dict[str, list]:
    """Every SolidWorks file of the CAD (lock files excluded): relative path -> [size, mtime_ns]. The check that the
    run left the CAD untouched is this listing, identical before and after."""
    out = {}
    for f in CAD_FOLDERS:
        for p in sorted((root / f).rglob("*")):
            if p.is_file() and p.suffix.upper().startswith(".SLD") and not p.name.startswith("~$"):
                st = p.stat()
                out[str(p.relative_to(root)).replace("\\", "/")] = [st.st_size, st.st_mtime_ns]
    return out


LIBID = "{83A33D31-27C5-11CE-BFD4-00400513BB57}"  # the SolidWorks type library; its version is SolidWorks' own (2025: 33)
_MOD = None


def cast(obj, iface: str):
    """The early-bound wrapper `iface` on a COM object (the API returns most objects untyped)."""
    if obj is None:
        return None
    return getattr(_MOD, iface)(getattr(obj, "_oleobj_", obj))


# With 2025 (33) and 2027 (35) side by side the plain name means the newest one only.
SW_NAMES = ("SldWorks.Application.35", "SldWorks.Application.33", "SldWorks.Application")


def connect():
    """The running SolidWorks (never starts one: DESIGN_LOCK 6 says who may start it). Early-bound through the
    SolidWorks type library (gencache): out-parameters are left out of the call and come back in a tuple."""
    global _MOD
    import pythoncom
    import win32com.client
    from win32com.client import gencache
    pythoncom.CoInitialize()
    found, last = {}, None
    for name in SW_NAMES:
        try:
            one = win32com.client.GetActiveObject(name)
            rev = one.RevisionNumber
            found.setdefault(str(rev() if callable(rev) else rev), one)
        except Exception as exc:  # noqa: BLE001
            last = exc
    if len(found) > 1:
        raise RuntimeError(f"two SolidWorks versions are open ({', '.join(sorted(found))}): close one, then rerun.")
    if not found:
        raise RuntimeError("SolidWorks is not running (or not reachable over COM). Open SolidWorks, then rerun.") from last
    # the library of the SolidWorks that runs: 2025 and 2027 can be installed side by side (Gabriel, 12-31)
    (rev, sw), = found.items()
    _MOD = gencache.EnsureModule(LIBID, 0, int(rev.split(".")[0]), 0)
    if _MOD is None:
        raise RuntimeError(f"no type library for the running SolidWorks {rev}: repair its installation, then rerun.")
    return cast(sw, "ISldWorks")


def _set_draw(sw, on: bool) -> list[str]:
    """Drawing on or off for every document that has a window: its views (EnableGraphicsUpdate) and its feature tree
    (EnableFeatureTree). Fresh pointers each time, each flag on its own; returns what could not be set, never raises."""
    errs = []

    def put(get, iface, name):
        try:
            obj = cast(get(), iface)
            if obj is not None:
                setattr(obj, name, on)
        except Exception as exc:  # noqa: BLE001
            errs.append(f"{name}: {type(exc).__name__}: {str(exc)[:120]}")

    try:
        docs = [cast(d, "IModelDoc2") for d in sw.GetDocuments() or ()]
    except Exception as exc:  # noqa: BLE001
        return [f"GetDocuments: {type(exc).__name__}: {str(exc)[:120]}"]
    for doc in docs:
        try:
            if not doc.Visible:
                continue
            views = list(cast(doc.Extension, "IModelDocExtension").GetModelViews() or ())
        except Exception as exc:  # noqa: BLE001
            errs.append(f"views: {type(exc).__name__}: {str(exc)[:120]}")
            views = []
        for v in views:
            put(lambda v=v: v, "IModelView", "EnableGraphicsUpdate")
        put(lambda doc=doc: doc.FeatureManager, "IFeatureManager", "EnableFeatureTree")
    return errs


def _record_fault(sw, exc) -> None:
    """An internal fault (-2147417851) behind the read's error: restart_needed.json for the MCP and the watchdog. Never raises."""
    try:
        sys.path.append(os.environ.get("GG_SW_MCP", "C:/Users/gabri/Documents/GitHub/GG-SolidWorks-MCP/sw2025"))
        import sw_fault
        while exc is not None and not sw_fault.is_fault(exc):
            exc = exc.__context__       # an error while closing hides the fault that came first
        if exc is not None and sw_fault.enabled():
            sw_fault.record(sw.GetProcessID(), str(exc)[:200], tool="cad_sync")
    except Exception as err:  # noqa: BLE001 - an MCP without sw_fault: as before
        print(f"  (internal faults not recorded: {str(err)[:120]})")


_QUIET = False      # inside no_redraw(): an opened or activated document is frozen too


@contextlib.contextmanager
def no_redraw(sw):
    """No viewport and no feature-tree redraw during a read (SolidWorks has crashed while repainting: 12-22 11:22; the
    logic of GG-SolidWorks-MCP sw2025/sw_nodraw.py, which this module's direct COM calls do not go through). The first
    paint inside OpenDoc6 is not covered by these flags: files open with no window at all (`_no_window`). Restoring never
    raises, so it never hides the error of the read."""
    global _QUIET

    def command(flag):
        try:
            sw.CommandInProgress = flag
        except Exception as exc:  # noqa: BLE001
            print(f"  (CommandInProgress = {flag} failed: {str(exc)[:120]})")

    command(True)
    _QUIET = True
    try:
        _set_draw(sw, False)
        yield
    except Exception as exc:
        _record_fault(sw, exc)
        raise
    finally:
        _QUIET = False
        errs = _set_draw(sw, True)
        command(False)
        if errs:
            print(f"  (drawing not switched back on everywhere: {errs[:3]})")


def _opened(sw):
    if _QUIET:
        _set_draw(sw, False)


@contextlib.contextmanager
def _no_window(sw):
    """Files opened in the block get no window (SW-CRASH-2; the logic of GG-SolidWorks-MCP sw2025/sw_hidden.py): the last
    crashes were inside OpenDoc6 of an assembly while its window came up. Parts too: PX2 opens a master part in its own
    window. Only inside no_redraw(); PX2_SW_HIDDEN_OPEN=0 turns it off."""
    on = _QUIET and os.environ.get("PX2_SW_HIDDEN_OPEN", "1") != "0"

    def visible(flag):
        for kind in (SW_DOC_PART, SW_DOC_ASM):
            try:
                sw.DocumentVisible(flag, kind)
            except Exception as exc:  # noqa: BLE001 - it then opens in a window, as before
                print(f"  (DocumentVisible({flag}, {kind}) failed: {str(exc)[:120]})")

    if on:
        visible(False)
    try:
        yield
    finally:
        if on:
            visible(True)


def _docs(sw) -> dict:
    """title -> document, for everything in the session, windows or not."""
    return {d.GetTitle(): d for d in (cast(x, "IModelDoc2") for x in sw.GetDocuments() or ())}


# assembly title -> {title: had a window} of what its own OpenDoc6 brought in, itself included: all close_doc may close
_BROUGHT: dict[str, dict[str, bool]] = {}


def open_documents(sw) -> list[dict]:
    """The documents open in the session, with their unsaved flag."""
    out = []
    for d in sw.GetDocuments() or ():
        d = cast(d, "IModelDoc2")
        out.append(dict(path=d.GetPathName(), title=d.GetTitle(), dirty=bool(d.GetSaveFlag())))
    return out


def open_px2(sw, config: str = "Load", path: Path = PX2_ASM):
    """PX2 from disk in `config`, rebuilt (EditRebuild3). Returns (doc, open_errors, open_warnings, rebuild_ok)."""
    before = set(_docs(sw))
    with _no_window(sw):
        doc, err, warn = sw.OpenDoc6(str(path), SW_DOC_ASM, OPEN_SILENT, config, 0, 0)
    if doc is None:
        raise RuntimeError(f"SolidWorks could not open {path} (error code {err})")
    doc = cast(doc, "IModelDoc2")
    _BROUGHT[doc.GetTitle()] = {t: bool(d.Visible) for t, d in _docs(sw).items() if t not in before}
    _opened(sw)
    if doc.Visible:                 # activating a document gives it a window; nothing here needs it active
        sw.ActivateDoc3(doc.GetTitle(), False, 0, 0)
        _opened(sw)
    cm = cast(doc.ConfigurationManager, "IConfigurationManager")
    if cast(cm.ActiveConfiguration, "IConfiguration").Name != config:
        doc.ShowConfiguration2(config)
        _opened(sw)
    ok = bool(doc.EditRebuild3())
    return doc, int(err), int(warn), ok


def open_part(sw, path: Path):
    with _no_window(sw):
        doc, err, warn = sw.OpenDoc6(str(path), SW_DOC_PART, OPEN_SILENT | OPEN_READONLY, "", 0, 0)
    if doc is None:
        raise RuntimeError(f"SolidWorks could not open {path} (error code {err})")
    _opened(sw)
    return cast(doc, "IModelDoc2")


def import_step(sw, path: Path):
    """A STEP file opened as a new, unsaved part in memory (to read an older export with the same reader)."""
    with _no_window(sw):
        doc, err = sw.LoadFile4(str(Path(path).resolve()), "r", None, 0)
    if doc is None:
        raise RuntimeError(f"SolidWorks could not import {path} (error code {err})")
    _opened(sw)
    return cast(doc, "IModelDoc2")


def read_part_doc(doc, cfg: str = "Default", deep: bool = True) -> dict:
    """One part document read like read_parts reads each part of the assembly."""
    rec = dict(material=_material(doc, cfg))
    rec.update(_mass_props(doc))
    rec["box_mm"] = _box(doc)
    if deep:
        rec["cylinders"] = _cylinders(doc)
    return rec


def close_doc(sw, doc) -> list[str]:
    """Close one document without saving and, for the assembly of open_px2, the documents its own OpenDoc6 brought in
    (PX2 leaves the master part SliderBody_SlotMaster open by itself). A document that came later is not the run's: it
    stays. So does one that got a window since (Gabriel opened it, his edits would be lost), and a brought-in one that has
    a window and unsaved changes, whoever made them. Returns the titles left open for that reason, and prints them."""
    title = doc.GetTitle()
    brought = _BROUGHT.pop(title, {})
    if title in brought and doc.Visible and not brought[title]:
        left = [title]                  # his now, and it needs what it loaded
    else:
        sw.CloseDoc(title)
        left = []
        for t in sorted(set(brought) - {title}):
            d = _docs(sw).get(t)        # fresh each time: closing one can unload others
            if d is None:
                continue
            if d.Visible and (not brought[t] or d.GetSaveFlag()):
                left.append(t)
            else:
                sw.CloseDoc(t)
    if left:
        print(f"  (left open, in use in a window: {left}; nothing was saved)")
    return left


def whats_wrong(doc) -> list[dict]:
    """What's Wrong after the rebuild: [{feature, code, kind}] (kind error / warning)."""
    ext = cast(doc.Extension, "IModelDocExtension")
    if not ext.GetWhatsWrongCount():
        return []
    _, feats, codes, warns = ext.GetWhatsWrong()
    out = []
    for i, ft in enumerate(feats or ()):
        ft = cast(ft, "IFeature")
        out.append(dict(feature=str(ft.Name) if ft is not None else "?",
                        code=int(codes[i]) if codes and i < len(codes) else None,
                        kind="warning" if (warns and i < len(warns) and warns[i]) else "error"))
    return out


def export_step(sw, doc, path: Path) -> bool:
    """A STEP AP214 copy of `doc` (never overwrites). The document keeps its own path."""
    path = Path(path).resolve()  # SolidWorks resolves a relative name against its own folder
    if path.exists():
        raise FileExistsError(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    old = sw.GetUserPreferenceIntegerValue(SW_STEP_AP)
    sw.SetUserPreferenceIntegerValue(SW_STEP_AP, 214)
    try:
        ext = cast(doc.Extension, "IModelDocExtension")
        ok, err, warn = ext.SaveAs3(str(path), 0, SAVE_SILENT | SAVE_COPY, None, None, 0, 0)
    finally:
        sw.SetUserPreferenceIntegerValue(SW_STEP_AP, old)
    return bool(ok) and path.exists()


def _mass_props(doc) -> dict:
    mp = cast(cast(doc.Extension, "IModelDocExtension").CreateMassProperty2(), "IMassProperty2")
    mp.UseSystemUnits = True
    mp.Recalculate()
    com = mp.CenterOfMass
    return dict(mass_g=round(mp.Mass * 1e3, 6), volume_mm3=round(mp.Volume * 1e9, 4),
                density_g_cm3=round(mp.Density / 1e3, 6) if mp.Density else None,
                com_mm=[round(v * 1e3, 5) for v in com])


def _material(doc, cfg: str):
    try:
        r = cast(doc, "IPartDoc").GetMaterialPropertyName2(cfg)
    except Exception:  # noqa: BLE001
        return None
    name = r[0] if isinstance(r, tuple) else r
    return name or None


def _bodies(doc):
    try:
        return [cast(b, "IBody2") for b in (cast(doc, "IPartDoc").GetBodies2(0, True) or ())]
    except Exception:  # noqa: BLE001
        return []


def _cylinders(doc, r_min_mm: float = 0.9, span_min_deg: float = 170.0) -> list[list[float]]:
    """Bores, slot ends and pivots: cylindrical faces of radius >= r_min spanning >= span_min_deg about their axis
    (fillets, which span less, are left out: rounding a corner is not a moved bore). Part frame,
    [r, ox, oy, oz, ax, ay, az] in mm, the origin projected to the point of the axis closest to the part origin, axis
    sign normalised. A bore split in two half faces counts as its halves (each spans 180 deg)."""
    import math
    out = []
    for b in _bodies(doc):
        for f in b.GetFaces() or ():
            f = cast(f, "IFace2")
            s = cast(f.GetSurface(), "ISurface")
            if not s.IsCylinder():
                continue
            try:
                uv = f.GetUVBounds()
                span = math.degrees(abs(uv[1] - uv[0]))
            except Exception:  # noqa: BLE001
                span = 360.0
            if span < span_min_deg - 1e-6:
                continue
            p = s.CylinderParams  # origin xyz, axis xyz, radius (m)
            r = p[6] * 1e3
            if r < r_min_mm:
                continue
            o = [v * 1e3 for v in p[0:3]]
            a = list(p[3:6])
            n = sum(v * v for v in a) ** 0.5
            a = [v / n for v in a]
            k = max(range(3), key=lambda i: abs(a[i]))
            if a[k] < 0:
                a = [-v for v in a]
            t = sum(o[i] * a[i] for i in range(3))
            o = [o[i] - t * a[i] for i in range(3)]
            out.append([round(r, 4)] + [round(v, 4) for v in o] + [round(v, 5) for v in a])
    uniq = []  # one row per distinct cylinder (a bore split in two faces counts once)
    for c in sorted(out):
        if not uniq or any(abs(c[i] - uniq[-1][i]) > 1e-3 for i in range(7)):
            uniq.append(c)
    return uniq


def _box(doc) -> list[list[float]] | None:
    """Union of the solid bodies' extents, part frame, mm, from IBody2.GetExtremePoint along +-x, +-y, +-z (exact).
    IBody2.GetBodyBox is not: on 2026-12-05 it read SliderBody_MidPlateV2 inside PX2 as x -60..60, y from -92.6
    (the part is x -23..10.6, y -29.8..249.9, volume unchanged), and IPartDoc.GetPartBox is loose on imported B-spline
    faces. GetBodyBox stays the fallback when GetExtremePoint fails."""
    lo, hi = [math.inf] * 3, [-math.inf] * 3
    for b in _bodies(doc):
        for i in range(3):
            for s in (-1, 1):
                d = [0, 0, 0]
                d[i] = s
                try:
                    ok, *pt = b.GetExtremePoint(*d)
                except Exception:  # noqa: BLE001
                    ok = False
                if not ok:
                    try:
                        bb = b.GetBodyBox()
                        pt = bb[0:3] if s < 0 else bb[3:6]
                    except Exception:  # noqa: BLE001
                        continue
                v = pt[i] * 1e3
                lo[i], hi[i] = min(lo[i], v), max(hi[i], v)
    if lo[0] == math.inf:
        return None
    return [[round(v, 4) for v in lo], [round(v, 4) for v in hi]]


def _dims(doc, names: list[str]) -> dict:
    out = {}
    for n in names:
        try:
            d = cast(doc.Parameter(n), "IDimension")
            out[n] = None if d is None else round(d.SystemValue * (57.29577951308232 if d.GetType() == 1 else 1e3), 6)
        except Exception:  # noqa: BLE001
            out[n] = None
    return out


def _transform(comp) -> list[float] | None:
    """Component placement in the assembly (frame B in Load): 3x3 rotation row-major then the origin in mm."""
    try:
        a = list(cast(comp.Transform2, "IMathTransform").ArrayData)
    except Exception:  # noqa: BLE001
        return None
    return [round(v, 8) for v in a[0:9]] + [round(v * 1e3, 5) for v in a[9:12]]


def read_parts(asm_doc, deep: dict[str, dict] | None = None, log=print) -> dict:
    """Every part of the assembly (resolved, not suppressed), once per file and configuration:
    material, mass, volume, density, centre of mass and box (part frame); and the Load-pose placement of each
    instance. For the parts named in `deep` ({product: {"dims": [...]}}), also the cylinders (bores, slot ends,
    pivots) and the named sketch dimensions, which is what the cosmetic guard compares for drift-read values."""
    deep = deep or {}
    comps = cast(asm_doc, "IAssemblyDoc").GetComponents(False) or ()
    parts, instances = {}, {}
    t0 = time.time()
    for c in comps:
        c = cast(c, "IComponent2")
        try:
            if c.IsSuppressed():
                continue
            md = cast(c.GetModelDoc2(), "IModelDoc2")
        except Exception:  # noqa: BLE001
            continue
        if md is None or md.GetType() != SW_DOC_PART:
            continue
        path = md.GetPathName()
        product = Path(path).stem
        cfg = c.ReferencedConfiguration
        key = product if cfg in ("Default", "", None) else f"{product}@{cfg}"
        instances.setdefault(key, []).append(dict(name=c.Name2, transform=_transform(c)))
        if key in parts:
            continue
        rel = str(path)
        if rel.lower().startswith(str(PX2_DIR).lower()):
            rel = str(Path(path).relative_to(PX2_DIR)).replace("\\", "/")
        rec = dict(file=rel, config=cfg, material=_material(md, cfg))
        try:
            cm = cast(md.ConfigurationManager, "IConfigurationManager")
            if cfg and cast(cm.ActiveConfiguration, "IConfiguration").Name != cfg:
                md.ShowConfiguration2(cfg)
        except Exception:  # noqa: BLE001
            pass
        t1 = time.time()
        rec.update(_mass_props(md))
        rec["box_mm"] = _box(md)
        spec = deep.get(key) or deep.get(product)
        if spec is not None:
            rec["cylinders"] = _cylinders(md)
            if spec.get("dims"):
                rec["dims"] = _dims(md, spec["dims"])
        rec["read_s"] = round(time.time() - t1, 2)
        parts[key] = rec
    for k, v in instances.items():
        parts[k]["instances"] = sorted(v, key=lambda r: r["name"])
    log(f"  read {len(parts)} parts ({sum(len(v) for v in instances.values())} instances) in {time.time() - t0:.0f} s")
    return parts


def preload_places(asm_doc, names) -> dict:
    """{component: placement} in Preload, the pose read_parts does not see (PAD-TURN: PX2 keeps one carriage pose per configuration, and the pads
    stood turned in Preload alone for two weeks). Leaves the assembly in Preload: call it last."""
    names = set(names)
    asm_doc.ShowConfiguration2("Preload")
    now = cast(cast(asm_doc.ConfigurationManager, "IConfigurationManager").ActiveConfiguration, "IConfiguration").Name
    if now != "Preload":
        raise RuntimeError(f"PX2 did not switch to Preload (it is in {now})")
    comps = [cast(c, "IComponent2") for c in cast(asm_doc, "IAssemblyDoc").GetComponents(False) or ()]
    return {c.Name2: _transform(c) for c in comps if c.Name2 in names}


def axle_reference(asm_doc) -> dict | None:
    """The cam axle dowel's axis in the Load pose (TWIN-13 step 3): A. Cam-1/6X25-1, its r 3.0 cylinder, in mm."""
    for c in cast(asm_doc, "IAssemblyDoc").GetComponents(False) or ():
        c = cast(c, "IComponent2")
        if not c.Name2.endswith("6X25-1") or "Mirror" in c.Name2 or c.IsSuppressed():
            continue
        md = cast(c.GetModelDoc2(), "IModelDoc2")
        R = list(cast(c.Transform2, "IMathTransform").ArrayData)
        for b in _bodies(md):
            for f in b.GetFaces() or ():
                s = cast(cast(f, "IFace2").GetSurface(), "ISurface")
                if not (s.IsCylinder() and abs(s.CylinderParams[6] - 0.003) < 1e-5):
                    continue
                p = s.CylinderParams  # SolidWorks transforms act on row vectors: p' = p R + t
                o = [sum(p[j] * R[3 * j + i] for j in range(3)) + R[9 + i] for i in range(3)]
                a = [sum(p[3 + j] * R[3 * j + i] for j in range(3)) for i in range(3)]
                return dict(component=c.Name2, origin_B_mm=[round(v * 1e3, 4) for v in o],
                            axis=[round(v, 6) for v in a], axle_B=[round(o[0] * 1e3, 4), round(o[1] * 1e3, 4)])
    return None
