"""CAD-SYNC: TENS-ROOT2's Tensioner FE re-run on the part as drawn in SolidWorks (its STEP export), not on a model.

Same model as TENS-ROOT2 (`root_fe.py`: TET10, nodal-averaged von Mises per kN of cable, the M6 shank bearing + the
cable-height couple through the knob flange and washer, rear block clamped on the handle cheek y 10.5 + the mirror
plane; E 68.9 GPa nu 0.33, linear, `assumed`), same knob positions and cable directions (`root2.py`), same loads and
allowables (`report.py`: 154 gr shot at E40, rear stop E40, dry fire at the cam's limit; yield 7075-T6 503,
6061-T6 276 MPa, `assumed`). What changes: the geometry is the SolidWorks part itself (chamfers, Gabriel's fillets,
every hole), read from its STEP export by OpenCASCADE in gmsh, so a cosmetic or shape change made in the CAD is
re-checked without anyone rebuilding a model by hand.

Part frame -> frame B (measured, CAD-A3 section 2 and the 12-04 mesh set's bbox): the part origin sits at
B(-247.487, -0.05, 23.0), part y = B z - 23 (the plate's top face is part y 0), part z = -(B y + 0.05) (the mirror
plane of the part is part z 0). The half model keeps B y >= -0.05 (the +Y wing), as TENS-ROOT2.

Convergence as TENS-ROOT2: L0 (h 0.6 over the root box, 0.8 within 8 mm of each knob, 1.6 far), then L1 / L2 with
balls of 3.0 / 0.3 and 1.5 / 0.15 mm round the six largest real peaks of the previous level (root and wing). A peak
is converged when it changes by < 5 % on the last halving; one that does not is reported, never hidden.

    python docs/tens_root/sync_fe.py <step> <tag> [levels]   -> scratch/cad_sync/fe/<tag>.jsonl, verdict printed
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "docs" / "tens_opt"))

PART_ORIGIN_B = (-247.487, -0.05, 23.0)
Y_SYM = -0.05
LEVELS = [(None, None), (3.0, 0.3), (1.5, 0.15)]
OUT_DIR = ROOT / "scratch" / "cad_sync" / "fe"

# TENS-ROOT2's cases (root2.py): knob at (b), at C ((c) setting), 2 mm down the take-up leg, at the leg end L;
# brace (shot) and rear-stop cable directions. The load-model variants (stiff flange, R9 washer) are not re-run:
# TENS-ROOT2 found them -0.1 % and not used.
CASE_SETTING = {"b brace": ("b", "shot"), "b rear stop": ("b", "rear_stop"),
                "c brace": ("c", "shot"), "c rear stop": ("c", "rear_stop"),
                "c leg2 brace": ("c", "shot"), "c leg2 rear stop": ("c", "rear_stop"),
                "c L brace": ("c", "shot"), "c L rear stop": ("c", "rear_stop")}
# TENS-ROOT2 section 3, 7075-T6, finest mesh (the reference this re-run must reproduce on TENS-ROOT2's geometry)
TENS_ROOT2 = {
    ("b brace", "root"): 2.16, ("b brace", "wing"): 1.56,
    ("c brace", "root"): 1.30, ("c brace", "wing"): 1.14,
    ("c leg2 brace", "root"): 1.21, ("c leg2 brace", "wing"): 1.13,
    ("c L brace", "root"): 1.25, ("c L brace", "wing"): 1.50,
    ("b rear stop", "root"): 3.06, ("b rear stop", "wing"): 3.76,
    ("c rear stop", "root"): 2.16, ("c rear stop", "wing"): 2.88,
    ("c leg2 rear stop", "root"): 2.40, ("c leg2 rear stop", "wing"): 3.34,
    ("c L rear stop", "root"): 2.42, ("c L rear stop", "wing"): 3.73,
}
CONV_LIMIT_PCT = 5.0
MARGIN_MIN = 1.0  # yield / stress: one shot and one dry fire without yield (DESIGN_LOCK 2, TENS-ROOT2)


def cases():
    import root2
    out = []
    for c in root2.CASES_B + root2.CASES_C[:2] + root2.CASES_LEG:
        out.append(dict(name=c["name"], knob=c["knob"], d=c["d"]))
    return out


def _restore_process_env(saved: dict) -> None:
    """Put the OS-level process environment back to `saved` (a copy of os.environ taken before gmsh.initialize).

    On Windows gmsh.initialize rewrites the Win32 process PATH and adds PYTHONPATH behind os.environ's back;
    later CreateProcess calls (e.g. powershell.exe or git in test_px2ops_identity) then fail with WinError 2.
    Same workaround as px2_twin/sims/carriage_statics/plate_notch_round.py (commit a5bcb6b9).
    """
    if os.name == "nt":
        import ctypes

        setenv = ctypes.windll.kernel32.SetEnvironmentVariableW
        for k, v in saved.items():
            setenv(ctypes.c_wchar_p(k), ctypes.c_wchar_p(v))
            os.putenv(k, v)
        for k in ("PYTHONPATH", "PYTHONHOME"):
            if k not in saved:
                setenv(ctypes.c_wchar_p(k), ctypes.c_wchar_p(None))
                if hasattr(os, "unsetenv"):
                    os.unsetenv(k)
        return
    for k, v in saved.items():
        os.putenv(k, v)
    for k in ("PYTHONPATH", "PYTHONHOME"):
        if k not in saved:
            os.unsetenv(k)


def placed_half(step):
    """(bounding box, volume) of the half part placed in frame B, mm (a check of the transform; no mesh)."""
    import gmsh
    env0 = dict(os.environ)
    gmsh.initialize()
    try:
        gmsh.option.setNumber("General.Terminal", 0)
        _place(step)
        ents = gmsh.model.getEntities(3)
        box = gmsh.model.occ.getBoundingBox(3, ents[0][1])
        return [round(v, 4) for v in box], sum(gmsh.model.occ.getMass(3, t) for _, t in ents)
    finally:
        if gmsh.isInitialized():
            gmsh.finalize()
        _restore_process_env(env0)


def _place(step):
    """Import the STEP into the current gmsh model, place it in frame B, keep B y >= -0.05. Returns the volume tags."""
    import gmsh
    gmsh.model.add("step")
    occ = gmsh.model.occ
    ents = occ.importShapes(str(step))
    vols = [e for e in ents if e[0] == 3]
    if len(vols) != 1:
        vols = occ.fuse(vols[:1], vols[1:])[0] if len(vols) > 1 else vols
    occ.rotate(vols, 0, 0, 0, 1, 0, 0, math.pi / 2)  # (x, y, z)_part -> (x, -z, y)
    occ.translate(vols, *PART_ORIGIN_B)
    occ.synchronize()
    x0, y0, z0, x1, y1, z1 = occ.getBoundingBox(3, vols[0][1])
    half = occ.addBox(x0 - 5, Y_SYM, z0 - 5, (x1 - x0) + 10, (y1 - Y_SYM) + 5, (z1 - z0) + 10)
    cut, _ = occ.intersect(vols, [(3, half)])
    occ.synchronize()
    return cut


def mesh_step(step, h_far=1.6, h_root=0.6, balls=(), h_bear=0.8, knob=None, grad=0.3):
    """The STEP part, placed in frame B and cut at the mirror plane (B y >= -0.05), meshed with root_fe's size field."""
    import gmsh
    import root_fe
    env0 = dict(os.environ)
    gmsh.initialize()
    try:
        gmsh.option.setNumber("General.Terminal", 0)
        cut = _place(step)
        info_vol = sum(gmsh.model.occ.getMass(3, t) for _, t in cut)
        out = root_fe._field_generate(h_far, h_root, balls, h_bear, knob, grad)
        out.info["geometry_path"] = f"step {Path(step).name}"
        out.info["half_volume_mm3"] = round(info_vol, 3)
        return out
    finally:
        if gmsh.isInitialized():
            gmsh.finalize()
        _restore_process_env(env0)


def records(path):
    p = Path(path)
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines()] if p.exists() else []


def run_series(step, tag, levels=3, out_dir=OUT_DIR):
    """L0..L(levels-1) on the STEP geometry; each level solved once (re-runs reuse the record). Returns the records."""
    import root2
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"{tag}.jsonl"
    cs = cases()
    knob = cs[2]["knob"]
    balls, prev = [], None
    for lev in range(levels):
        r, h = LEVELS[lev]
        if lev > 0:
            balls = balls + [[*a, r, h] for a in root2.peaks_of(prev)]
        jtag = f"{tag}|clamp|L{lev}"
        job = dict(tag=jtag, series=tag, level=lev, geometry={"step": str(step)}, knob=knob, cases=cs,
                   h_root=0.6, balls=balls, support="clamp", out=str(out))
        done = [x for x in records(out) if x["job"]["tag"] == jtag and x["job"]["balls"] == balls]
        if not done:
            jp = out_dir / (jtag.replace("|", "_") + ".json")
            jp.write_text(json.dumps(job), encoding="utf-8", newline="\n")
            subprocess.run([sys.executable, str(HERE / "root_fe.py"), str(jp)], check=True)
            done = [x for x in records(out) if x["job"]["tag"] == jtag]
        prev = done[-1]
    return [x for x in records(out) if x["job"]["series"] == tag]


def verdict(recs):
    """Convergence and margins per case and region from one series' records (finest level last)."""
    import report as R1
    LD = R1.loads()
    by_lev = {}
    for x in recs:
        by_lev[x["job"]["level"]] = x
    levs = sorted(by_lev)
    fin, prev = by_lev[levs[-1]], (by_lev[levs[-2]] if len(levs) > 1 else None)
    rows = []
    for case, (st, kind) in CASE_SETTING.items():
        for reg in ("root", "wing"):
            p = fin["cases"][case]["regions"][reg][0]
            per = p["vm"]
            chg = None
            if prev is not None:
                q = prev["cases"][case]["regions"][reg][0]
                chg = round(100 * (per - q["vm"]) / q["vm"], 1)
            ld = LD[st]
            mpa = per * ld[kind] / 1000
            row = dict(case=case, part=reg, per_kN=per, at=p["at"], change_pct=chg, load_N=round(ld[kind], 1),
                       MPa=round(mpa, 0), margin_7075=round(R1.SY["7075-T6"] / mpa, 2),
                       margin_6061=round(R1.SY["6061-T6"] / mpa, 2), tens_root2=TENS_ROOT2.get((case, reg)))
            if kind == "shot":
                dmpa = per * ld["dry_fire"] / 1000
                row["dry_fire_MPa"] = round(dmpa, 0)
                row["dry_fire_margin_7075"] = round(R1.SY["7075-T6"] / dmpa, 2)
                row["largest_EA_kN_7075"] = round(R1.ea_at(ld["band"], R1.SY["7075-T6"] / (per / 1000)), 0)
            if row["tens_root2"]:  # stress difference to TENS-ROOT2's finest mesh (same loads: margin ratio)
                row["vs_tens_root2_pct"] = round(100 * (row["tens_root2"] / row["margin_7075"] - 1), 1)
            row["converged"] = chg is not None and abs(chg) < CONV_LIMIT_PCT
            row["pass"] = row["margin_7075"] >= MARGIN_MIN and row.get("dry_fire_margin_7075", 9) >= MARGIN_MIN
            rows.append(row)
    return dict(levels=[dict(level=by_lev[L]["job"]["level"], n_tet=by_lev[L]["n_tet"], secs=by_lev[L]["secs"],
                             peak_mem_GB=by_lev[L]["peak_mem_GB"]) for L in levs], rows=rows)


def print_table(v, title):
    print(f"\n{title}")
    print("| case | part | MPa/kN | last change % | MPa | margin 7075 | TENS-ROOT2 | stress vs TENS-ROOT2 % | "
          "dry fire MPa / margin | largest EA kN | verdict |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for r in v["rows"]:
        df = f"{r['dry_fire_MPa']:.0f} / {r['dry_fire_margin_7075']}" if "dry_fire_MPa" in r else "-"
        ea = f"{r['largest_EA_kN_7075']:.0f}" if "largest_EA_kN_7075" in r else "-"
        ok = ("PASS" if r["pass"] else "FAIL") + ("" if r["converged"] else " (not converged)")
        print(f"| {r['case']} | {r['part']} | {r['per_kN']:.0f} | {r['change_pct']} | {r['MPa']:.0f} | "
              f"{r['margin_7075']} | {r['tens_root2']} | {r.get('vs_tens_root2_pct')} | {df} | {ea} | {ok} |")
    for L in v["levels"]:
        print(f"  L{L['level']}: {L['n_tet']} TET10, {L['secs']} s, peak {L['peak_mem_GB']} GB")


if __name__ == "__main__":
    step, tag = sys.argv[1], sys.argv[2]
    nlev = int(sys.argv[3]) if len(sys.argv) > 3 else 3
    recs = run_series(step, tag, nlev)
    v = verdict(recs)
    print_table(v, f"Tensioner FE on {Path(step).name} ({tag})")
