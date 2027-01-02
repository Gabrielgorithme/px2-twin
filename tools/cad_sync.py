"""CAD-SYNC: one command to bring a SolidWorks change into the twin, in two modes.

    python -m tools.cad_sync cosmetic            # export, guard, mesh set, part map, viewer check, commit list
    python -m tools.cad_sync sim Tensioner       # the same, plus the re-validation of the parts named
    python -m tools.cad_sync guard --record <r>  # the guard alone, on a record already read (no SolidWorks)
    python -m tools.cad_sync registry            # coverage of data/cad_sim_deps.json against the last record
    python -m tools.cad_sync accept <part> --by <task>   # a task re-validated a part: its new values become the reference

Mode `cosmetic` (Gabriel touched up the CAD: fillets, chamfers, a nicer outline):
 1. SolidWorks, read-only (tools/cad_sync_sw.py): the CAD file list is taken, PX2 is opened from disk in Load,
    rebuilt (EditRebuild3), What's Wrong compared with the list known at the reference (a new error stops it), a dated
    STEP copy exported to data/cad_exports/<date>_CAD-SYNC_raw/ (never his folder), the cam axle measured, every
    part read (material, mass, volume, centre of mass, box; bores / slot ends / positions / named dimensions for the parts the registry probes), everything
    closed without saving, and the file list compared: identical or it stops.
 2. The guard: every part against data/cad_sync/reference.json (the CAD the twin's sims were validated on). It
    refuses, in plain words, when a part's mass moves by more than 1 % (or its material changes), when a value drift
    reads from a part (a bore, a slot end, a plate level, a dimension, a position) leaves drift's tolerance, or when a
    part is new to the registry. It says which sims and checks read that part and what re-validates it.
 3. Only if the guard passes: the mesh set (tools/mesh_pipeline.py, frame check), the part map
    (tools/twin_partmap.py), the viewer's headless self-test (mesh drawn, badge, pose check), and the list of files to
    commit with the tests to run.

Mode `sim <part> ...`: the same export and guard; the parts named (or every part the guard flagged, with `sim all`)
are re-validated by the recipe in data/cad_sim_deps.json (e.g. Tensioner -> TENS-ROOT2's FE on the part's own STEP).
A verdict table is printed: part, check, before, after, margin, PASS / FAIL. A part whose recipe passes becomes the
reference; a FAIL is said plainly and nothing is marked validated. A part with no automatic recipe gets a to-do line
("needs a task"). When every flagged part is re-validated, the run carries on as in cosmetic mode.

Nothing here edits the CAD. Exit codes: 0 done (PASS), 1 refused / FAIL, 2 usage or a stop (SolidWorks, rebuild
error, CAD file list changed).
"""
from __future__ import annotations

import argparse
import datetime as _dt
import hashlib
import json
import math
import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
REGISTRY = REPO / "data" / "cad_sim_deps.json"
SYNC_DIR = REPO / "data" / "cad_sync"
REFERENCE = SYNC_DIR / "reference.json"
RECORDS = SYNC_DIR / "records"
PENDING = SYNC_DIR / "pending"  # CAD-STALE: committed refusals (a queued resync), never parked in audit_out/
SNAP_DIR = REPO / "data" / "cad_snapshots"
EXPORTS_DIR = REPO / "data" / "cad_exports"
CLASSIFICATION = SNAP_DIR / "classification.json"
PY = sys.executable

# TWIN-13's known What's Wrong list (2026-12-04): the reference for the first run, before a record holds one
KNOWN_ISSUES_TWIN13 = [dict(feature="LoadPrimaryString^PX2-1", kind="error"),
                       dict(feature="LoadSecondaryString^PX2-1", kind="warning"),
                       dict(feature="MirrorA. Cam-3", kind="warning")]
TESTS = ("tests/test_line_endings.py tests/test_twin_partmap.py tests/test_twin_cushions.py "
         "tests/test_drift.py tests/test_cad_sync.py px2_twin/web/3d")


# ----------------------------------------------------------------------------------------------- small helpers
def _dump(obj) -> str:
    return json.dumps(obj, indent=1, ensure_ascii=False) + "\n"


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(_dump(obj))


def read_json(path: Path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def rel(p: Path) -> str:
    p = Path(p)
    try:
        return str(p.resolve().relative_to(REPO)).replace("\\", "/")
    except ValueError:
        return str(p)


# --------------------------------------------------------------------------------------------------- registry
def load_registry(path: Path = REGISTRY) -> dict:
    return read_json(path)


def registry_entry(reg: dict, product: str) -> tuple[str | None, dict | None]:
    """(registry name, entry) for a CAD part key ('Product' or 'Product@Config'), or (None, None)."""
    base = product.split("@")[0]
    for name, e in reg["parts"].items():
        if base == name or base in e.get("also", ()):
            return name, e
    return None, None


def is_no_sim_use(reg: dict, product: str) -> bool:
    return product.split("@")[0] in set(reg.get("no_sim_use", {}).get("parts", []))


def coverage(reg: dict, parts: dict) -> dict:
    """Which parts of a record are in neither list of the registry (they must be classified)."""
    missing = sorted({k.split("@")[0] for k in parts if registry_entry(reg, k)[0] is None and not is_no_sim_use(reg, k)})
    return dict(n_parts=len(parts), missing=missing)


# ------------------------------------------------------------------------------------------------------ guard
def _tols(reg: dict) -> tuple[float, float, float]:
    t = reg.get("thresholds", {})
    try:  # drift's own tolerances, so the guard and drift agree
        from px2_twin.core.drift import LEN_TOL, SIZE_TOL
    except Exception:  # noqa: BLE001
        LEN_TOL, SIZE_TOL = t.get("len_tol_mm", 0.01), t.get("size_tol_mm", 0.001)
    return t.get("mass_rel", 0.01), LEN_TOL, SIZE_TOL


def _cyl_match(a: list[float], b: list[float], len_tol: float, size_tol: float) -> bool:
    """Same cylinder: radius within size_tol, axis parallel, axis lines within len_tol of each other."""
    if abs(a[0] - b[0]) > max(size_tol, 1e-3):
        return False
    # LIMB-TWIN: the record rounds the axis to 5 decimals, so normalise it (a tilted axis such as the limb's tip pin,
    # (-0.35461, 0.93501, 0), has |d|^2 = 0.999992 and did not match itself before)
    na = math.sqrt(sum(x * x for x in a[4:7])) or 1.0
    nb = math.sqrt(sum(x * x for x in b[4:7])) or 1.0
    da, db = [x / na for x in a[4:7]], [x / nb for x in b[4:7]]
    dot = abs(sum(x * y for x, y in zip(da, db)))
    if dot < 1 - 1e-6:
        return False
    d = [b[1 + i] - a[1 + i] for i in range(3)]
    t = sum(d[i] * da[i] for i in range(3))
    perp = math.sqrt(max(sum((d[i] - t * da[i]) ** 2 for i in range(3)), 0.0))
    return perp <= len_tol


def _world_box(box, T) -> list[list[float]] | None:
    """The part box placed by an instance transform (SolidWorks row-vector convention), exact when the rotation is a
    permutation of the axes (PX2's parts are placed square), else None."""
    if box is None or T is None:
        return None
    R, t = T[0:9], T[9:12]
    if any(min(abs(v), abs(abs(v) - 1)) > 1e-6 for v in R):
        return None
    pts = [[x, y, z] for x in (box[0][0], box[1][0]) for y in (box[0][1], box[1][1]) for z in (box[0][2], box[1][2])]
    w = [[sum(p[j] * R[3 * j + i] for j in range(3)) + t[i] for i in range(3)] for p in pts]
    return [[min(q[i] for q in w) for i in range(3)], [max(q[i] for q in w) for i in range(3)]]


def guard(parts: dict, ref: dict, reg: dict, accept: tuple[str, ...] = ()) -> dict:
    """Compare a record's parts with the reference. Returns {"verdict": PASS|REFUSE, "findings": [...]} where each
    finding is {part, kind, what, before, after, refuse, sims, recipe, message}."""
    mass_rel, len_tol, size_tol = _tols(reg)
    out = []
    accept = {a.split("@")[0] for a in accept}

    def add(part, kind, what, before, after, refuse, extra=""):
        name, e = registry_entry(reg, part)
        sims = e["used_by"] if e else []
        rk = (e or {}).get("recipe", {}).get("kind", "none" if is_no_sim_use(reg, part) else "unregistered")
        base = part.split("@")[0]
        if refuse and base in accept:
            if rk in ("none",) or (e is None and is_no_sim_use(reg, part)):
                refuse = False
                extra += " Accepted as cosmetic (--accept): no sim reads it."
            else:
                extra += " Not accepted: a sim reads it (--accept only takes parts no sim reads)."
        msg = f"{part}: {what} {before} -> {after}{extra}"
        if refuse:
            if rk == "auto":
                msg += f" Re-validate: python -m tools.cad_sync sim {name}."
            elif rk == "needs a task":
                msg += f" No automatic re-validation: needs a task ({e['recipe']['todo']})."
            elif rk == "none":
                msg += " No sim reads it: if the change is meant, accept it with --accept " + base + "."
            elif rk == "unregistered":
                msg += " Not in data/cad_sim_deps.json: add it there (sims it feeds, or 'no_sim_use')."
        out.append(dict(part=part, registry=name, kind=kind, what=what, before=before, after=after, refuse=refuse,
                        recipe=rk, sims=sims, message=msg))

    rparts = ref.get("parts", {})
    for k in sorted(set(parts) | set(rparts)):
        new, old = parts.get(k), rparts.get(k)
        name, e = registry_entry(reg, k)
        if new is None:
            add(k, "removed", "part no longer in the CAD", "present", "absent", refuse=e is not None)
            continue
        if old is None:
            known = e is not None or is_no_sim_use(reg, k)
            add(k, "new", "part new since the reference", "absent", f"{new.get('mass_g', 0):.3f} g",
                refuse=not known,
                extra="" if known else "")
            continue
        m0, m1 = old.get("mass_g"), new.get("mass_g")
        if old.get("material") != new.get("material"):
            add(k, "material", "material", old.get("material"), new.get("material"), refuse=True,
                extra=f" (mass {m0:.3f} -> {m1:.3f} g).")
        elif m0 and m1 is not None:
            d = (m1 - m0) / m0
            if abs(d) > mass_rel:
                add(k, "mass", "mass", f"{m0:.3f} g", f"{m1:.3f} g", refuse=True, extra=f" ({100 * d:+.2f} %, over 1 %).")
            elif abs(m1 - m0) > 1e-6:
                add(k, "mass_small", "mass", f"{m0:.3f} g", f"{m1:.3f} g", refuse=False,
                    extra=f" ({100 * d:+.3f} %, within 1 %).")
        c0, c1 = old.get("com_mm"), new.get("com_mm")
        if c0 and c1:
            dc = math.dist(c0, c1)
            if dc > reg.get("thresholds", {}).get("com_report_mm", 0.05):
                add(k, "com", "centre of mass moved", "", f"{dc:.3f} mm", refuse=False, extra=" (reported, not a threshold).")
        if e is None:
            continue
        probes = e.get("probes", [])
        dk = e.get("drift_keys", [])
        why = f" Drift reads from this part: {', '.join(dk)}." if dk else ""
        if "cylinders" in probes and old.get("cylinders") is not None and new.get("cylinders") is not None:
            lost = [c for c in old["cylinders"] if not any(_cyl_match(c, n, len_tol, size_tol) for n in new["cylinders"])]
            if lost:
                add(k, "cylinders", f"{len(lost)} bore / slot end / pivot moved or gone, e.g. r {lost[0][0]} at "
                    f"({lost[0][1]}, {lost[0][2]}, {lost[0][3]}) part frame", f"{len(old['cylinders'])} cylinders",
                    f"{len(old['cylinders']) - len(lost)} still in place", refuse=True, extra="." + why)
        if "box" in probes:
            axes = e.get("box_axes", "xyz")
            oi = {i["name"]: i for i in old.get("instances", [])}
            for ino in new.get("instances", []):
                io = oi.get(ino["name"])
                if io is None:
                    continue
                b0, b1 = _world_box(old.get("box_mm"), io.get("transform")), _world_box(new.get("box_mm"), ino.get("transform"))
                if b0 is None or b1 is None:
                    continue
                bad = [f"{'xyz'[i]}{('min', 'max')[s]} {b0[s][i]:.3f} -> {b1[s][i]:.3f}" for i in range(3) if 'xyz'[i] in axes
                       for s in (0, 1) if abs(b0[s][i] - b1[s][i]) > len_tol]
                if bad:
                    add(k, "box", f"extent in frame B ({ino['name']})", "", "; ".join(bad), refuse=True, extra="." + why)
                    break
        if "position" in probes:
            oi = {i["name"]: i for i in old.get("instances", [])}
            for ino in new.get("instances", []):
                io = oi.get(ino["name"])
                if io is None or io.get("transform") is None or ino.get("transform") is None:
                    continue
                dp = math.dist(io["transform"][9:12], ino["transform"][9:12])
                dr = max(abs(a - b) for a, b in zip(io["transform"][0:9], ino["transform"][0:9]))
                if dp > len_tol or dr > 1e-6:
                    add(k, "position", f"placement of {ino['name']} in Load", "", f"moved {dp:.4f} mm, rotation "
                        f"{dr:.2e}", refuse=True, extra="." + why)
        if "dims" in probes:
            for dn, v0 in (old.get("dims") or {}).items():
                v1 = (new.get("dims") or {}).get(dn)
                if v0 is None:  # the dimension is not in this part (a mirror part): nothing to compare
                    continue
                if v1 is None or abs(v1 - v0) > len_tol:
                    add(k, "dim", f"dimension {dn}", v0, v1, refuse=True, extra="." + why)
    refuse = [f for f in out if f["refuse"]]
    return dict(verdict="REFUSE" if refuse else "PASS", findings=out,
                n_parts=len(parts), n_reference=len(rparts))


def print_guard(g: dict) -> None:
    ref = [f for f in g["findings"] if f["refuse"]]
    info = [f for f in g["findings"] if not f["refuse"]]
    print(f"\nCOSMETIC GUARD: {g['verdict']} ({g['n_parts']} parts read, {g['n_reference']} in the reference)")
    if ref:
        print("Refused, because a simulation input changed:")
        for f in ref:
            print("  - " + f["message"])
            if f["sims"]:
                print("      read by: " + " | ".join(f["sims"]))
    if info:
        print("Changes that do not touch a sim input (for the record):")
        for f in info:
            print("  - " + f["message"])


# --------------------------------------------------------------------------------------------- SolidWorks read
def deep_parts(reg: dict) -> dict:
    """{product: {"dims": [...]}} for every registry part (main name and 'also')."""
    out = {}
    for name, e in reg["parts"].items():
        spec = {"dims": e.get("dims", [])}
        for p in [name] + e.get("also", []):
            out[p] = spec
    return out


def sw_export_and_read(date: str, tag: str, reg: dict, export_assembly: bool = True, part_steps: tuple = (),
                       discard_open: bool = False, step_dir: Path | None = None) -> dict:
    """SolidWorks read-only pass. Returns the record (also written to data/cad_sync/records/)."""
    from tools import cad_sync_sw as S
    rec = dict(date=date, tag=tag, label="measured from CAD (SolidWorks API, read-only)", px2=str(S.PX2_ASM))
    before = S.cad_file_list()
    rec["cad_files"] = dict(n=len(before), sha256=hashlib.sha256(_dump(before).encode()).hexdigest())
    # CAD-STALE: each CAD file's SHA-256 at this read, so a derived file made from it can name its source's hash
    rec["cad_files"]["files"] = {k: dict(size=v[0], mtime_ns=v[1], sha256=sha256(S.PX2_DIR / k))
                                 for k, v in sorted(before.items())}
    sw = S.connect()
    opened = S.open_documents(sw)
    dirty = [d for d in opened if d["dirty"]]
    if dirty and not discard_open:
        raise SystemExit(f"STOP: SolidWorks has unsaved changes in {[d['title'] for d in dirty]}. Save or close them "
                         "yourself first (this tool never saves), or rerun with --discard-open to drop them.")
    if opened:
        sw.CloseAllDocuments(True)  # nothing unsaved (checked above, or the user said to discard): open from disk
    with S.no_redraw(sw):
        asm = None
        try:
            print("SolidWorks: opening PX2 (Load) from disk and rebuilding ...", flush=True)
            asm, oerr, owarn, ok = S.open_px2(sw, "Load")
            rec["open"] = dict(errors=oerr, warnings=owarn, rebuild_ok=ok)
            rec["whats_wrong"] = S.whats_wrong(asm)
            print(f"  rebuild {'OK' if ok else 'reported a failure'}; What's Wrong: {rec['whats_wrong'] or 'nothing'}")
            rec["axle"] = S.axle_reference(asm)
            print(f"  cam axle (A. Cam-1/6X25-1) at B {rec['axle'] and rec['axle']['axle_B']} mm")
            print("SolidWorks: reading every part (mass, material, box; bores and positions of the registry parts) ...",
                  flush=True)
            t_read = _dt.datetime.now()
            rec["parts"] = S.read_parts(asm, deep_parts(reg))
            rec["read_minutes"] = round((_dt.datetime.now() - t_read).total_seconds() / 60, 1)
            # never OneDrive\\PX2\\STEP (Gabriel 12-22): the twin's STEP stays with the repo's other exports
            sdir = Path(step_dir) if step_dir else EXPORTS_DIR / f"{date}_CAD-SYNC_raw"
            if export_assembly:
                sdir.mkdir(parents=True, exist_ok=True)
                p = sdir / f"PX2_{date}.STEP"
                for suf in "bcdefgh":
                    if not p.exists():
                        break
                    p = sdir / f"PX2_{date}_{suf}.STEP"
                print(f"SolidWorks: exporting {p} (STEP AP214 copy) ...", flush=True)
                if not S.export_step(sw, asm, p):
                    raise SystemExit(f"STOP: the STEP export to {p} failed")
                rec["step"] = dict(path=str(p), bytes=p.stat().st_size, sha256=sha256(p))
                if p.parent.parent == EXPORTS_DIR:
                    classify(p.parent.name, "exports", "not read by drift: cad_sync's whole-assembly STEP copy, the source of "
                             "the twin's mesh set (tools/mesh_pipeline.py); holds no mass_properties.json")
            rec["part_steps"] = {}
            for prod in part_steps:
                ppath = S.PX2_DIR / rec["parts"][prod]["file"] if prod in rec["parts"] else None
                if ppath is None:
                    raise SystemExit(f"STOP: {prod} is not a part of PX2 in this CAD")
                out = EXPORTS_DIR / f"{date}_CAD-SYNC_raw" / f"{prod}_{date}{'_' + tag if tag != 'sync' else ''}.step"
                if out.exists():
                    out = out.with_name(out.stem + f"_{_dt.datetime.now():%H%M%S}.step")
                d = S.open_part(sw, ppath)  # already loaded by PX2: the same document, read-only
                print(f"SolidWorks: exporting {prod} to {rel(out)} ...", flush=True)
                if not S.export_step(sw, d, out):
                    raise SystemExit(f"STOP: the STEP export of {prod} failed")
                rec["part_steps"][prod] = dict(path=rel(out), sha256=sha256(out))
                classify(out.parent.name, "exports", "not read by drift: CAD-SYNC STEP copies of single parts for their "
                         "re-validation (tools/cad_sync.py sim; docs/tens_root/sync_fe.py); holds no mass_properties.json")
            pads = [i["name"] for k in REAR_PADS for i in (rec["parts"].get(k) or {}).get("instances", [])]
            rec["preload_pads"] = S.preload_places(asm, pads)       # last: it leaves PX2 in Preload
        finally:
            if asm is not None:
                S.close_doc(sw, asm)  # PX2 and what it loaded, without saving (the rebuild flags them modified)
    after = S.cad_file_list()
    changed = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))
    rec["cad_files"]["identical_after"] = not changed
    if changed:
        raise SystemExit(f"STOP: CAD files changed during the read-only pass: {changed[:10]}")
    print(f"CAD read-only: {len(before)} SolidWorks files, size and time identical before and after.")
    return rec


REAR_PADS = ("2x2 Oblong Slider@RearPin_D5", "4.3x0 Oblong Slider")


def turned_pads(rec: dict) -> list[str]:
    """The carriage's four rear-pin pads that stand end for end (PAD-TURN), in Load and, if the record has it, in Preload. The long end is the far
    end of the part's own box from the pin (its origin); it has to point to the front (+x), or it meets the slot's end 2 mm before the rear stop."""
    out, n = [], 0
    for key in REAR_PADS:
        p = rec["parts"].get(key) or {}
        for i in p.get("instances", []):
            n += 1
            lo, hi = p["box_mm"][0][1], p["box_mm"][1][1]
            for cfg, T in (("Load", i["transform"]), ("Preload", rec.get("preload_pads", {}).get(i["name"]))):
                if T is None:
                    if cfg == "Load" or "preload_pads" in rec:
                        out.append(f"{i['name']}: no placement read in {cfg}")
                elif (hi + lo) * T[3] < 1.0:        # hi + lo: how much longer the +y end is (2.0 as drawn); T[3]: x part of the part's y axis
                    out.append(f"{i['name']} in {cfg}: long end to the rear")
    return out + ([] if n == 4 else [f"{n} pads read on the rear pin, 4 expected"])


def new_issues(ww: list[dict], known: list[dict]) -> list[dict]:
    k = {(x["feature"], x["kind"]) for x in known}
    return [x for x in ww if x["kind"] == "error" and (x["feature"], "error") not in k]


# ---------------------------------------------------------------------------------------------------- recipes
MIN_FE_LEVELS = 3  # L0, L1, L2: the two-halving convergence check (CAD-SYNC Decision 4)


def tensioner_row(r: dict, levels: int) -> dict:
    """One verdict-table row from a sync_fe row. With fewer than MIN_FE_LEVELS levels the margin has no convergence
    check behind it: the row is NOT CONVERGED (or FAIL), never PASS, so a short run can never update the reference."""
    conv = bool(r.get("converged")) and levels >= MIN_FE_LEVELS
    verdict = "FAIL" if not r["pass"] else ("PASS" if conv else "NOT CONVERGED")
    note = f"{r['MPa']:.0f} MPa at {r['at']}, last halving {r['change_pct']} %"
    if levels < MIN_FE_LEVELS:
        note += f" ({levels} level(s): no convergence check, run --levels {MIN_FE_LEVELS})"
    return dict(part="Tensioner", check=f"{r['case']}, {r['part']}", before=r["tens_root2"], after=r["margin_7075"],
                margin=min(r["margin_7075"], r.get("dry_fire_margin_7075", 99)), verdict=verdict, note=note)


def recipe_tensioner_fe(rec: dict, ref: dict, args) -> list[dict]:
    """TENS-ROOT2's FE on the part's STEP (docs/tens_root/sync_fe.py); rows of the verdict table."""
    sys.path.insert(0, str(REPO / "docs" / "tens_root"))
    import sync_fe
    step = rec.get("part_steps", {}).get("Tensioner", {}).get("path") or args.step_part
    if not step:
        return [dict(part="Tensioner", check="FE", before="-", after="no STEP of the part", margin=None,
                     verdict="FAIL", note="the part STEP was not exported")]
    tag = Path(step).stem
    recs = sync_fe.run_series(REPO / step, tag, args.levels)
    v = sync_fe.verdict(recs)
    sync_fe.print_table(v, f"Tensioner FE on {Path(step).name}")
    rows = [tensioner_row(r, args.levels) for r in v["rows"]]
    rec.setdefault("recipes", {})["Tensioner"] = dict(fe=v, step=step)
    return rows


def recipe_cam_mass(rec: dict, ref: dict, args) -> list[dict]:
    # the cam record the design build's shot reads (p2_sized since CAD-RESYNC-LAST; p2_pick keeps the 12-13 cam to compare)
    pick = read_json(REPO / "data" / "twin" / "builds" / "p2_sized.json").get("cam_mass_properties") or {}
    cm = read_json(REPO / pick["file"]) if pick.get("file") else read_json(
        EXPORTS_DIR / "2026-12-04_TWIN-1C_cam" / "cam_mass_properties.json")
    rows = []
    for prod in ("LeftCam", "MirrorLeftCam"):
        p = rec["parts"].get(prod)
        q = next((v for k, v in cm["components"].items() if k.split("/")[-1].startswith(prod + "-")), None)
        if p is None or q is None:
            rows.append(dict(part=prod, check="mass vs the builds' cam record", before="-", after="-", margin=None, verdict="FAIL",
                             note="part or cam record not found"))
            continue
        m0 = q["mass_g"]
        d = (p["mass_g"] - m0) / m0
        rows.append(dict(part=prod, check="mass vs the builds' cam record (shot_dynamics input)", before=round(m0, 4),
                         after=round(p["mass_g"], 4), margin=None, verdict="PASS" if abs(d) <= 0.01 else "FAIL",
                         note=f"{100 * d:+.2f} %"))
    return rows


def tip_assembly_mass(parts: dict, asm: str = "A. Cam-1/") -> tuple[float, list[str]]:
    tot, names = 0.0, []
    for k, p in parts.items():
        for i in p.get("instances", []):
            if i["name"].startswith(asm) and not i["name"][len(asm):].count("/") > 1:
                tot += p["mass_g"]
                names.append(i["name"])
    return tot, names


def recipe_tip_mass(rec: dict, ref: dict, args) -> list[dict]:
    """The moving mass at each limb tip (the A. Cam subassembly: cam, clamps, spacers, axle, pins, screws) from the
    CAD, against the band the twin's shot model assumes (moving_masses_v1.json tip_assembly_total, 63 g per side,
    range 55-70 g, assumed): PASS while the CAD value stays inside the twin's band."""
    item = read_json(REPO / "px2_twin" / "sims" / "shot_energy" / "moving_masses_v1.json")["items"]["tip_assembly_total"]
    twin, lo, hi = float(item["value"]), *map(float, item.get("range", [item["value"], item["value"]]))
    rows = []
    sides = sorted({i["name"].split("/")[0] + "/" for p in rec["parts"].values() for i in p.get("instances", [])
                    if i["name"].split("/")[0].replace("Mirror", "").startswith("A. Cam-")})
    for asm in sides:
        now, names = tip_assembly_mass(rec["parts"], asm)
        was, _ = tip_assembly_mass(ref.get("parts", {}), asm)
        ok = lo <= now <= hi
        rows.append(dict(part=f"tip assembly {asm.rstrip('/')} ({len(names)} parts)", check="moving mass per side, g",
                         before=round(was, 2), after=round(now, 2), margin=None, verdict="PASS" if ok else "FAIL",
                         note=f"the shot model assumes {twin:g} g (band {lo:g}-{hi:g}, assumed): CAD "
                              f"{100 * (now - twin) / twin:+.1f} % from it, {'inside' if ok else 'outside'} the band"))
    return rows


def material_changed(rec: dict, ref: dict, reg: dict, name: str) -> bool:
    """True when any CAD part of registry entry `name` has another material than in the reference."""
    for k, p in rec["parts"].items():
        q = ref.get("parts", {}).get(k)
        if q is not None and registry_entry(reg, k)[0] == name and q.get("material") != p.get("material"):
            return True
    return False


RECIPES = {"tensioner_fe":recipe_tensioner_fe, "cam_mass": recipe_cam_mass, "tip_mass": recipe_tip_mass}


def print_verdict(rows: list[dict]) -> None:
    print("\nVERDICT")
    print("| part | check | before | after | margin | verdict | note |")
    print("|---|---|---|---|---|---|---|")
    for r in rows:
        print(f"| {r['part']} | {r['check']} | {r['before']} | {r['after']} | {r['margin'] if r['margin'] is not None else '-'}"
              f" | {r['verdict']} | {r.get('note', '')} |")


# ---------------------------------------------------------------------------------------- mesh, map, viewer
def write_export_snapshot(rec: dict, date: str) -> Path:
    """The frame-check reference for mesh_pipeline (TWIN-13 step 3) and its drift classification."""
    p = SNAP_DIR / f"{date}_CAD-SYNC_export.json"
    write_json(p, {"task": "CAD-SYNC", "date": date, "label": "measured from CAD (SolidWorks API, Load)",
                   "source": f"tools/cad_sync.py, {rec.get('step', {}).get('path')}",
                   "load_pose": {"axle_B": rec["axle"]["axle_B"], "axle_component": rec["axle"]["component"],
                                 "axle_origin_B_mm": rec["axle"]["origin_B_mm"]}})
    classify(p.name, "snapshots", "not a CAD reading of twin parameters: CAD-SYNC frame-check reference for "
             "tools/mesh_pipeline.py --snapshot (Load-pose cam axle measured in SolidWorks for the export of the "
             "same date); drift reads nothing from it")
    return p


def classify(name: str, section: str, text: str) -> None:
    c = read_json(CLASSIFICATION)
    if name not in c[section]:
        c[section][name] = text
        write_json(CLASSIFICATION, c)


# LIMB-TWIN: the build a new mesh set is drawn for and checked with: p2_sized, the design build and the twin's default,
# the one on the CAD's limb (crown + TPU root, CAD tip grip). p2_pick / p2_pick_strbal keep the rigid snapshot limb
# (free 182, axle 40 mm) and stay on the mesh set whose limb that is (px2_2026-12-14).
TWIN_BUILD = "p2_sized"


def mesh_and_map(rec: dict, date: str, mesh_id: str, cam_faces: str) -> dict:
    from tools import mesh_pipeline, twin_cushions, twin_partmap
    snap = write_export_snapshot(rec, date)
    rc = mesh_pipeline.main(["--step", rec["step"]["path"], "--id", mesh_id, "--snapshot", str(snap),
                             "--build", TWIN_BUILD])
    man = read_json(REPO / "data" / "meshes" / mesh_id / "parts.json")
    out = dict(mesh_id=mesh_id, frame_check=man["frame_check"], n_parts=man["n_parts"],
               unassigned_material=[p["node"] for p in man["parts"] if p["material_class"] == "unassigned"])
    if rc != 0:
        out["stop"] = f"frame check {man['frame_check']['status']} ({man['frame_check'].get('distance_mm')} mm)"
        return out
    out["mirror_in_sync"] = mesh_pipeline.main(["--check-mirror"]) == 0
    if twin_partmap.main(["--mesh", mesh_id, "--build", TWIN_BUILD, "--cam-faces", cam_faces]) != 0:
        out["stop"] = "part map not written: a part that must move would stand still (named above)"  # TWIN-CAM-STILL
        return out
    pm = read_json(twin_partmap.out_path(mesh_id, Path(twin_partmap.OUT_DIR)))
    out["partmap"] = {p: dict(residual_mm=pm["parts"][p]["residual_mm"], animated=pm["parts"][p]["animated"])
                      for p in twin_partmap.RIGID_PARTS}
    out["unassigned_nodes"] = pm["unassigned"]["n_nodes"]
    out["slider_faults"] = twin_cushions.faults(pm, [p["node"] for p in man["parts"]])  # CUSHIONS-BACK
    return out


def viewer_check(mesh_id: str, timeout: float = 600.0) -> dict:
    """The viewer's anim self-test in build mode (headless Edge): which mesh set it draws, the badge, the pose
    check (simulated full-draw axle vs the CAD axle, <= 1.0 mm). Browser and server are killed in a finally."""
    import re
    import socket
    import tempfile
    sys.path.insert(0, str(REPO / "px2_twin" / "web" / "3d" / "checks"))
    from headless_dump import dump_dom, kill_tree, wait_build
    from browser_life import remove_profile  # PROF-CLEAN: guarded removal of the profile this check made
    browsers = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
                r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
                r"C:\Program Files\Google\Chrome\Application\chrome.exe"]
    browser = next((b for b in browsers if Path(b).exists()), None)
    if browser is None:
        return dict(skipped="no Edge or Chrome")
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    base = f"http://127.0.0.1:{port}"
    srv = subprocess.Popen([PY, "-m", "uvicorn", "px2_twin.api.server:app", "--host", "127.0.0.1", "--port", str(port)],
                           cwd=str(REPO), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        wait_build(base, TWIN_BUILD, timeout, srv)
        (REPO / "scratch").mkdir(exist_ok=True)
        prof = tempfile.mkdtemp(prefix="px2sync_", dir=str(REPO / "scratch"))
        try:
            html = dump_dom([browser, "--headless=new", "--use-angle=swiftshader", "--enable-unsafe-swiftshader",
                             "--disable-sync", "--disable-extensions", f"--user-data-dir={prof}",
                             "--window-size=1400,900", "--virtual-time-budget=60000", "--dump-dom",
                             f"{base}/web/3d/index.html?build={TWIN_BUILD}&mesh={mesh_id}&selftest=anim"], prof, timeout)
        finally:
            remove_profile(prof, prof, root=REPO / "scratch")
        m = re.search(r'<pre id="selftest"[^>]*>(.*?)</pre>', html, re.S)
        if not m or not m.group(1).strip():
            return dict(ok=False, why="the self-test did not run")
        res = json.loads(m.group(1).replace("&quot;", '"').replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&"))
        pc = res.get("pose_check") or {}
        return dict(mesh_id=res.get("mesh_id"), badge=res.get("badge"), pose_check_mm=pc.get("d_mm"),
                    parts_loaded=res.get("parts_loaded"), missing=res.get("missing"),
                    ok=res.get("mesh_id") == mesh_id and res.get("missing") == 0 and pc.get("d_mm") is not None
                    and pc["d_mm"] <= 1.0 and "matches this build" in (res.get("badge") or ""))
    finally:
        kill_tree(srv)


def replay(step: Path, mesh_id: str, snapshot: Path, cam_faces: str, viewer: bool = True) -> dict:
    """The mesh set and part map of an export already in the twin, rebuilt into scratch/ and compared with the
    committed ones, plus the viewer's self-test on the committed set: the proof that the mesh, map and viewer steps
    reproduce what is there when nothing changed ("no change -> the set unchanged"). Writes nothing in the repo."""
    from tools import mesh_pipeline, twin_partmap
    root = REPO / "scratch" / "cad_sync" / "replay"
    out = mesh_pipeline.convert(Path(step), mesh_id, root, 0.05, 0.5, Path(snapshot))
    new, old = read_json(out / "parts.json"), read_json(REPO / "data" / "meshes" / mesh_id / "parts.json")
    keep = ("node", "product", "occurrence", "assembly", "bbox_B", "faces", "material_class")
    strip = lambda m: [{k: p.get(k) for k in keep} for p in m["parts"]]  # noqa: E731
    mesh_diff = twin_partmap.diff(strip(old), strip(new), "parts", tol=1e-3)
    res = dict(mesh_id=mesh_id, frame_check=new["frame_check"], n_parts=(old["n_parts"], new["n_parts"]),
               n_faces=(old["n_faces"], new["n_faces"]), parts_json_differences=mesh_diff[:20],
               n_parts_json_differences=len(mesh_diff))
    committed = read_json(twin_partmap.out_path(mesh_id))
    build = committed["preset"].split("build:", 1)[1] if committed["preset"].startswith("build:") else None
    built = twin_partmap.build_map(mesh_id, committed["preset"] if build is None else "cad_baseline",
                                   mesh_root=root, cam_faces=Path(cam_faces), build=build)
    # the map records the sha256 of parts.json, which holds its generation time: a rebuilt file always differs there
    pm_diff = [d for d in twin_partmap.diff(committed, built) if not d.startswith(".mesh.parts_json_sha256")]
    res.update(partmap_differences=pm_diff[:20], n_partmap_differences=len(pm_diff),
               partmap={p: dict(residual_mm=built["parts"][p]["residual_mm"], animated=built["parts"][p]["animated"])
                        for p in twin_partmap.RIGID_PARTS},
               unassigned_nodes=built["unassigned"]["n_nodes"])
    if viewer:
        res["viewer"] = viewer_check(mesh_id)
    return res


# -------------------------------------------------------------------------------------------------- reference
def load_reference() -> dict:
    return read_json(REFERENCE) if REFERENCE.exists() else dict(parts={}, whats_wrong_known=KNOWN_ISSUES_TWIN13)


def accept_parts(ref: dict, rec: dict, names: list[str], by: str, reg: dict) -> list[str]:
    """Copy the record's values of the parts named (registry names expand to their 'also' parts) into the reference."""
    done = []
    for k, v in rec["parts"].items():
        n, _ = registry_entry(reg, k)
        if k in names or k.split("@")[0] in names or (n is not None and n in names):
            ref["parts"][k] = dict(v, source=f"{rec['date']} {rec['tag']} read, accepted by {by}")
            done.append(k)
    # LIMB-TWIN: a part named here that the read no longer holds (deleted in the CAD by that task) leaves the reference
    for k in [k for k in ref["parts"] if k not in rec["parts"] and (k in names or k.split("@")[0] in names)]:
        del ref["parts"][k]
        done.append(f"{k} (removed)")
    ref["updated"] = _dt.date.today().isoformat()
    return done


# --------------------------------------------------------------------------------------------------------- CLI
def _record_path(date: str, tag: str) -> Path:
    return RECORDS / f"{date}_{tag}.json"


def park_refusal(rec: dict, g: dict, task: str | None, src: Path | None = None, pending_dir: Path | None = None,
                 rows: list | None = None) -> Path:
    """CAD-STALE part 3: a refusing read is committed as a visible pending resync, not hidden in audit_out/.

    The record moves from data/cad_sync/records/ to data/cad_sync/pending/<date>_<tag>.json (records/ keeps only reads
    the reference holds, as tests/test_cad_sync.py requires) and a short list <date>_<tag>.pending.json names the
    refused parts, the task whose run refused, and how to clear them. `python -m px2_twin.cad_stale` and CUT-READY list
    every open one; CAD-RESYNC-AUTO turns it into a queued resync task. Nothing is accepted here.
    """
    pdir = pending_dir or PENDING
    pdir.mkdir(parents=True, exist_ok=True)
    stem = f"{rec['date']}_{rec.get('tag', 'sync')}"
    dst = pdir / f"{stem}.json"
    write_json(dst, rec)
    if src is not None and src.exists() and src.resolve() != dst.resolve():
        src.unlink()  # the record itself now lives in pending/ (same content, committed)
    refused = sorted({f["part"] for f in g["findings"] if f.get("refuse")})
    regs = sorted({f["registry"] for f in g["findings"] if f.get("refuse") and f.get("registry")})
    todo = [r for r in (rows or []) if r.get("verdict") not in ("PASS", "INFO")]
    lst = {"status": "open", "date": rec["date"], "tag": rec.get("tag"),
           "task": task or os.environ.get("RUN2_TASK") or "unknown (pass --task)",
           "record": rel(dst), "refused": refused, "registry_entries": regs,
           "findings": [f["message"] for f in g["findings"] if f.get("refuse")],
           "todo": [f"{r['part']}: {r['check']} ({r['verdict']}) {r.get('note', '')}".strip() for r in todo],
           "clear_by": ["re-validate each part (python -m tools.cad_sync sim <part>, or the task its registry recipe "
                        "names), then: python -m tools.cad_sync accept <parts> --by <task> --record " + rel(dst),
                        "python -m tools.cad_sync pending --close " + rel(pdir / f"{stem}.pending.json") +
                        " --by <task> (closes only when the guard on this record passes against the reference)"]}
    write_json(pdir / f"{stem}.pending.json", lst)
    print(f"\nREFUSED -> pending resync committed: {rel(pdir / f'{stem}.pending.json')} ({len(refused)} parts). "
          "Commit data/cad_sync/pending/ with your task; do not move it to audit_out/.")
    return pdir / f"{stem}.pending.json"


def close_pending(path: Path, by: str, reference: Path | None = None) -> tuple[bool, list[str]]:
    """Close a pending refusal once the guard on its record passes against the current reference (nothing loosened)."""
    lst = read_json(path)
    rec = read_json(REPO / lst["record"]) if not Path(lst["record"]).is_absolute() else read_json(lst["record"])
    g = guard(rec["parts"], read_json(reference or REFERENCE), load_registry())
    still = sorted({f["part"] for f in g["findings"] if f.get("refuse")})
    if still:
        return False, still
    lst.update(status="closed", closed_by=by, closed=_dt.date.today().isoformat())
    write_json(path, lst)
    return True, []


def run_sync(args, mode: str) -> int:
    reg = load_registry()
    ref = load_reference()
    date = args.date or _dt.date.today().isoformat()
    if args.record:
        rec = read_json(args.record)
        print(f"Record {args.record} (read {rec['date']}, no SolidWorks this run).")
    else:
        part_steps = ()
        if mode == "sim":
            part_steps = tuple(p for p in args.parts if registry_entry(reg, p)[1] and
                               registry_entry(reg, p)[1]["recipe"].get("run") == "tensioner_fe")
        rec = sw_export_and_read(date, args.tag, reg, export_assembly=not args.no_step, part_steps=part_steps,
                                 discard_open=args.discard_open)
        write_json(_record_path(date, args.tag), rec)
        print(f"Record written: {rel(_record_path(date, args.tag))}")
    bad = new_issues(rec.get("whats_wrong", []), ref.get("whats_wrong_known", KNOWN_ISSUES_TWIN13))
    if bad:
        print(f"STOP: new rebuild error(s) since the reference: {bad}. The CAD is broken: fix it in SolidWorks first.")
        return 2
    turned = turned_pads(rec)
    if turned:
        print(f"STOP: rear-pin pads turned end for end: {turned}. Turn them back in the CAD first (docs/cad/PAD-TURN/CHANGE_LOG.md).")
        return 2
    cov = coverage(reg, rec["parts"])
    g = guard(rec["parts"], ref, reg, tuple(args.accept or ()))
    print_guard(g)
    if cov["missing"]:
        print(f"Registry: parts in neither list of data/cad_sim_deps.json: {cov['missing']}")
    rows = []
    if mode == "sim":
        flagged = sorted({f["registry"] for f in g["findings"] if f["refuse"] and f["registry"]})
        targets = flagged if args.parts == ["all"] else args.parts
        for p in targets:
            name, e = registry_entry(reg, p)
            if e is None:
                rows.append(dict(part=p, check="registry", before="-", after="-", margin=None, verdict="FAIL",
                                 note="not in data/cad_sim_deps.json"))
                continue
            r = e["recipe"]
            if r["kind"] == "auto":
                got = RECIPES[r["run"]](rec, ref, args)
                if r.get("todo_on_material") and material_changed(rec, ref, reg, name):
                    got.append(dict(part=name, check="material change: what the mass check does not cover", before="-",
                                    after="-", margin=None, verdict="TO DO", note="needs a task: " + r["todo_on_material"]))
                rows += got
                if all(x["verdict"] in ("PASS", "INFO") for x in got) and not args.record_only:
                    acc = accept_parts(ref, rec, [name], f"cad_sync sim {name} ({r['run']} PASS)", reg)
                    write_json(REFERENCE, ref)
                    print(f"{name}: re-validated, reference updated for {acc}")
            elif r["kind"] == "none":
                rows.append(dict(part=name, check="none needed", before="-", after="-", margin=None, verdict="PASS",
                                 note=r["why"]))
            else:
                rows.append(dict(part=name, check="no automatic re-validation", before="-", after="-", margin=None,
                                 verdict="TO DO", note="needs a task: " + r["todo"]))
        print_verdict(rows)
        rec.setdefault("verdicts", []).append(dict(mode="sim", parts=targets, rows=rows))
        if not args.record:
            write_json(_record_path(date, args.tag), rec)
        g = guard(rec["parts"], ref, reg, tuple(args.accept or ()))
        if any(r["verdict"] in ("FAIL", "NOT CONVERGED") for r in rows):
            print("\nFAIL: the part(s) above do not pass. Nothing was marked validated; the twin is not updated.")
            if not args.record:
                park_refusal(rec, g, args.task, _record_path(date, args.tag), rows=rows)
            return 1
        print_guard(g)
    if g["verdict"] != "PASS":
        print("\nNot updating the twin. Re-validate the parts above (sim mode or a task), then run again.")
        if not args.record:
            park_refusal(rec, g, args.task, _record_path(date, args.tag), rows=rows)
        return 1
    if args.accept:
        acc = accept_parts(ref, rec, list(args.accept), "Gabriel (--accept, cosmetic)", reg)
        write_json(REFERENCE, ref)
    if args.no_mesh or "step" not in rec:
        print("\nGuard PASS. Mesh set, part map and viewer skipped (--no-mesh or no STEP in this record).")
        return 0
    mesh_id = args.mesh_id or f"px2_{date}"
    from tools.twin_partmap import CAM_FACES_DEFAULT
    cam = args.cam_faces or str(CAM_FACES_DEFAULT)
    mm = mesh_and_map(rec, date, mesh_id, cam)
    print(f"\nMesh set {mesh_id}: {mm.get('n_parts')} parts, frame check {mm['frame_check']['status']} "
          f"({mm['frame_check'].get('distance_mm')} mm)")
    if mm.get("stop"):
        print("STOP: " + mm["stop"])
        return 2
    for p, q in mm["partmap"].items():
        print(f"  {p:15s} residual {q['residual_mm']} mm animated {q['animated']}")
    print(f"  unassigned nodes {mm['unassigned_nodes']}, material classes unassigned {mm['unassigned_material']}")
    print(f"  plastic sliders along their slots: {mm['slider_faults'] or 'yes'}")
    v = {} if args.no_viewer else viewer_check(mesh_id)
    print(f"Viewer: {v}")
    print("\nCommit: data/meshes/{0}/, px2_twin/web/3d/meshes/{0}/, px2_twin/web/3d/meshes/index.json, "
          "px2_twin/web/3d/twin/partmap_{0}.json, data/cad_snapshots/{1}_CAD-SYNC_export.json, "
          "data/cad_snapshots/classification.json, data/cad_sync/".format(mesh_id, date))
    print(f"Tests: python -m pytest {TESTS}")
    ok = mm["unassigned_nodes"] == 0 and not mm["slider_faults"] and (v.get("ok", True) is not False)
    return 0 if ok else 1


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.cad_sync", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("cosmetic", "sim"):
        p = sub.add_parser(name)
        if name == "sim":
            p.add_argument("parts", nargs="+", help="parts to re-validate (registry names), or 'all' (every flagged part)")
            p.add_argument("--levels", type=int, default=3, help="FE levels (3 = L0, L1, L2: the convergence check)")
            p.add_argument("--step-part", help="STEP of the part to use instead of exporting it (with --record)")
            p.add_argument("--record-only", action="store_true", help="do not update the reference after a PASS")
        p.add_argument("--record", help="use a record already read instead of SolidWorks")
        p.add_argument("--date", help="export date (default today)")
        p.add_argument("--tag", default="sync", help="record name suffix")
        p.add_argument("--accept", nargs="*", help="parts no sim reads whose change is meant (cosmetic)")
        p.add_argument("--no-step", action="store_true", help="read only, no assembly STEP export")
        p.add_argument("--no-mesh", action="store_true", help="stop after the guard")
        p.add_argument("--no-viewer", action="store_true", help="skip the headless viewer check")
        p.add_argument("--mesh-id", help="mesh set id (default px2_<date>)")
        p.add_argument("--cam-faces", help="cam face export for the part map (default twin_partmap's: the cam's current export)")
        p.add_argument("--discard-open", action="store_true", help="drop unsaved changes in open SolidWorks documents")
        p.add_argument("--task", help="the task running this read (named in a pending refusal; default $RUN2_TASK)")
    p = sub.add_parser("replay", help="rebuild a committed mesh set and part map into scratch/ and compare")
    p.add_argument("--step", default=None, help="the set's STEP (default OneDrive PX2/STEP/PX2_2026-12-04.STEP)")
    p.add_argument("--mesh-id", default="px2_2026-12-04")
    p.add_argument("--snapshot", default=str(SNAP_DIR / "2026-12-04_TWIN-13_export.json"))
    p.add_argument("--cam-faces", default=str(EXPORTS_DIR / "2026-12-04_TWIN-13_raw" / "twin13_cams_allfaces.json"))
    p.add_argument("--no-viewer", action="store_true")
    p = sub.add_parser("guard")
    p.add_argument("--record", required=True)
    p.add_argument("--reference", default=str(REFERENCE))
    p.add_argument("--accept", nargs="*")
    p = sub.add_parser("registry")
    p.add_argument("--record", help="record to check coverage against (default the newest)")
    p = sub.add_parser("pending", help="list the committed refusals still open, or close one")
    p.add_argument("--close", help="a data/cad_sync/pending/*.pending.json to close (only if its guard now passes)")
    p.add_argument("--by", help="the task closing it")
    p = sub.add_parser("accept")
    p.add_argument("parts", nargs="+")
    p.add_argument("--by", required=True, help="the task (or person) that re-validated them")
    p.add_argument("--record", help="record holding the new values (default the newest)")
    a = ap.parse_args(argv)

    if a.cmd in ("cosmetic", "sim"):
        return run_sync(a, a.cmd)
    if a.cmd == "replay":
        from tools.cad_sync_sw import PX2_DIR
        step = Path(a.step) if a.step else PX2_DIR / "STEP" / "PX2_2026-12-04.STEP"
        r = replay(step, a.mesh_id, Path(a.snapshot), a.cam_faces, viewer=not a.no_viewer)
        print(_dump(r))
        ok = (r["frame_check"]["status"] == "PASS" and r["n_parts_json_differences"] == 0
              and r["n_partmap_differences"] == 0 and r.get("viewer", {}).get("ok", True))
        print("REPLAY:", "the set is unchanged (mesh, part map and viewer as committed)" if ok else "DIFFERENT")
        return 0 if ok else 1
    newest = (sorted(RECORDS.glob("*.json"))[-1] if RECORDS.exists() and any(RECORDS.glob("*.json")) else None)
    if a.cmd == "guard":
        reg = load_registry()
        ref = read_json(a.reference)
        g = guard(read_json(a.record)["parts"], ref, reg, tuple(a.accept or ()))
        print_guard(g)
        return 0 if g["verdict"] == "PASS" else 1
    if a.cmd == "registry":
        reg = load_registry()
        rp = a.record or newest
        cov = coverage(reg, read_json(rp)["parts"])
        print(f"{rp}: {cov['n_parts']} parts; in neither list: {cov['missing'] or 'none'}")
        return 1 if cov["missing"] else 0
    if a.cmd == "pending":
        if a.close:
            if not a.by:
                print("--close needs --by <task>")
                return 2
            ok, still = close_pending(Path(a.close), a.by)
            print(f"closed {a.close}" if ok else f"still refused against the reference: {still}")
            return 0 if ok else 1
        lst = [read_json(p) | {"file": rel(p)} for p in sorted(PENDING.glob("*.pending.json"))] if PENDING.exists() else []
        opn = [x for x in lst if x.get("status", "open") == "open"]
        for x in opn:
            print(f"{x['file']}: {x['date']} {x['task']}: {', '.join(x['refused'])}")
        print(f"{len(opn)} open pending refusal(s)")
        return 1 if opn else 0
    if a.cmd == "accept":
        reg = load_registry()
        ref = load_reference()
        rec = read_json(a.record or newest)
        acc = accept_parts(ref, rec, a.parts, a.by, reg)
        write_json(REFERENCE, ref)
        print(f"reference updated for {acc}")
        return 0 if acc else 1
    return 2


if __name__ == "__main__":
    sys.exit(main())
