"""FE-MOVE2: the moving mid-plate field with a finer station mesh at the front slot's rear end and around the rear hole.

FE-EXPORT moved the field onto MID-BR's pick case on the final CAD (0be9d9e03202f3f8: MidPlateV2 tied to OutPlateV2 at
the front screws, front screw rings held in y, rear holes of both plates held). This script:
  stations case  pick_case(final_cad) + two refinement balls (SPOTS) at h H_SPOT; its mesh carries the stations
  conv           the sample-83 / -107 pin loads as linear flat patches on the station model, spots at h 0.5 and 0.25
  truth          three slow-slide frames: both plates as the stations case (same supports and tie) + two iglidur
                 sliders in frictional contact (mu 0.2), slider pitch free (FE-MOVE's step-6 model)
  check          the three frames against the exported field (decoded as the backend does), FE-MOVE's limits

    python docs/fe/fe_move/move2.py solve      # Winder batch (checkpointed; cached solves are never relaunched)
    python docs/fe/fe_move/move2.py conv       # two-density table at the spots
    python docs/fe/fe_move/move2.py check      # slow-slide table vs data/fe_fields (after stations + export-all)
"""

from __future__ import annotations

import gc
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "docs" / "fe" / "crosscheck"))

import mid_br as MB  # noqa: E402
import study as S  # noqa: E402
from px2_twin.twin import fe_moving as MV  # noqa: E402
from tools import fe  # noqa: E402
from tools.fe.twin import interpolate  # noqa: E402

# LIMB-TWIN (12-18, coordinator: re-solve FE-MOVE on the 12-17 parts): both plates from the twin mesh set px2_2026-12-17
# (STOPS-CAD stop holes and boss, TRIG-STOCK bush hole on MidPlateV2; OutPlateV2 likewise), same loads, supports, ties,
# refinement and materials as FE-MOVE2's final-CAD model; move2_ckpt.json keeps the px2_2026-12-07_final keys.
MESH_SET = "px2_2026-12-17"
CKPT = HERE / "move2_1217_ckpt.json"
OUT = HERE / "move2.json"
H_SPOT = 0.5
# FE-MOVE step 6 worst points: front slot rear end (-180.9, 5.8, 15.3) and above the rear hole (-185.3, 7.5, 18.8)
SPOTS = [dict(name="front_slot_rear_end", at=[-181.0, 5.5, 15.5], r=3.5),
         dict(name="rear_hole_186_16", at=[-186.0, 5.5, 16.0], r=4.5)]
# The station study's own groove-edge ball (tools/fe convergence pass C of 051d2348: at pass A's peak, r 6 hp, h hp,
# hp = pass-A edge / 4); the governing peak there is a singular corner (not converged), so the truth mesh copies it.
GROOVE_BALL_FINAL = dict(at=[2.341525784131383, 6.249681426126188, 10.765903340107807], r=0.6298534511404685,
                         h=0.6298534511404685 / 6.0)
# LIMB-TWIN 12-18: the 12-17 station study 37470a4bc8f237a4's own ball (pass A's peak, hp = 0.0786 from its convergence
# line "local h 0.157 to 0.0786 mm", r = 6 hp); its pass-A peak sits 0.073 mm from 051d2348's, so the old ball is not reused.
GROOVE_BALL = dict(at=[2.2919912949903276, 6.199999809265137, 10.786355645586218], r=6.0 * 0.0786, h=0.0786)
FRAMES = [38, 83, 107]                  # FE-MOVE step-6 samples (p2_pick, 250 gr, EA 300, n 241)
# Option (b) (coordinator 12-10 01:45): frame 83's far-field fail sat on the front lower screw hole's wall where it meets
# the plate face y 3.5 (singular: the hole carries the y hold and the tie). MID-BR's h 0.4 front-hole balls (r 2.0 at
# y 5.5) stop 2.53 mm short of that hole-edge ring. FRONT_BALLS: one r 2.0 ball on each hole axis at each mid-plate face
# (y 3.5, 7.5), covering the edge ring (r 1.55) with 0.45 mm to spare, at h H_FRONT, in the station mesh and the truth
# mesh alike. (r 3.0 balls through the whole thickness took pass A to 250,809 nodes: too big for the local station
# factorisation, which took 4.9 GB at 183,002.)
H_FRONT = 0.25
FRONT_BALLS = [dict(at=[cx, y, cz], r=2.0) for (cx, cz), _ in MB.FRONT_HOLES for y in (3.5, 7.5)]


def _on_mesh_set(c: dict) -> dict:
    """MID-BR's final-CAD pick case with both plates taken from MESH_SET (LIMB-TWIN 12-18)."""
    g = dict(c["geometry"], mesh_set=MESH_SET)
    g["also"] = [dict(a, mesh_set=MESH_SET) for a in g["also"]]
    return dict(c, geometry=g)


def station_case(h_spot: float = H_SPOT, h_front: float | None = H_FRONT) -> dict:
    """h_front None: the first FE-MOVE2 station study (051d2348, no front-hole balls)."""
    c = _on_mesh_set(MB.pick_case(True, final_cad=True))
    c["name"] = f"midbr_pick_1217_fronty_mv2_h{h_spot:g}".replace(".", "p")
    c["refine"] = c["refine"] + [dict(at=s["at"], r=s["r"], h=h_spot) for s in SPOTS]
    if h_front is not None:
        c["name"] += f"_fh{h_front:g}".replace(".", "p")
        c["refine"] = c["refine"] + [dict(b, h=h_front) for b in FRONT_BALLS]
    return c


def _pin_rows(samps: list, idx: int):
    s = samps[idx]
    xR = float(s["poses"]["carriage"]["origin_B"][0])
    return s, xR + 20.0, float(s["scalars"]["carriage_N1_N"]["value"]), xR, float(s["scalars"]["carriage_N2_N"]["value"])


def _rear_wall(n2: float) -> str:
    return "rear_low" if n2 >= 0.0 else "rear_up"


def conv_case(tag: str, xF: float, n1: float, xR: float, n2: float, h_spot: float,
              h_front: float | None = None) -> dict:
    """The station model (supports, tie, mesh) loaded by the frame's two pins as flat 3 mm patches (linear).
    h_front None: the first study's cases (cached); a value adds FRONT_BALLS at that h (front-hole convergence)."""
    c = station_case(h_spot, h_front)
    c["name"] = f"femove2_conv_{tag}_h{h_spot:g}".replace(".", "p") + (
        f"_fh{h_front:g}".replace(".", "p") if h_front is not None else "")
    a2 = abs(n2)
    c["refine"] = [r for r in c["refine"] if r.get("r") != 2.5] + [
        dict(at=[xF, 5.5, 14.9], r=2.5, h=0.5), dict(at=[xR, 5.5, MB.Z_FLANK[_rear_wall(n2)]], r=2.5, h=0.5)]
    c["loads"] = [fe.force(dict(MB.flank(xF, "front_low"), body=0), [-0.1 * n1, 0.0, -0.5 * n1]),
                  fe.force(dict(MB.flank(xR, _rear_wall(n2)), body=0),
                           [-0.1 * a2, 0.0, (-0.5 if n2 >= 0 else 0.5) * a2])]
    c["converge"] = False
    return c


def truth_case(tag: str, xF: float, n1: float, xR: float, n2: float, ux_slide: float = -0.05,
               h_front: float | None = H_FRONT, groove_ball: dict | None = None) -> tuple[dict, float]:
    """FE-MOVE's slow-slide frame (S._slow_slide_case) on the station model: both final-CAD plates, rear holes held,
    front rings held in y and tied (x, z), the station mesh's refinement (spots, front holes, bridge ball, and its
    groove-edge ball GROOVE_BALL), sliders as bodies 2 and 3."""
    c0, zr_con = S._slow_slide_case(tag, xF, n1, xR, n2, ux_slide)
    pk = _on_mesh_set(MB.pick_case(True, final_cad=True))

    def rebody(sel, b):
        return {**sel, "body": b} if isinstance(sel, dict) and "body" in sel else sel

    fixes = list(pk["fix"])
    for f in c0["fix"][1:]:      # c0 fix 0 = rear holes of the plate alone; 1.. = slider y / x drives on bodies 1, 2
        f = json.loads(json.dumps(f))
        f["on"] = [rebody(s, s["body"] + 1) for s in f["on"]] if isinstance(f["on"], list) else rebody(f["on"], f["on"]["body"] + 1)
        fixes.append(f)
    loads = []
    for ld in c0["loads"]:
        ld = json.loads(json.dumps(ld))
        ld["on"] = rebody(ld["on"], ld["on"]["body"] + 1)
        loads.append(ld)
    contacts = []
    for ct in c0["contacts"]:
        ct = json.loads(json.dumps(ct))
        for k in ("slave", "master"):
            if ct[k].get("body", 0) > 0:
                ct[k]["body"] += 1
        contacts.append(ct)
    geom = dict(pk["geometry"])
    geom["also"] = list(pk["geometry"]["also"]) + list(c0["geometry"]["also"])
    c = dict(c0)
    c.update(
        name=f"femove2_ss3_{tag}",
        geometry=geom,
        material=["7075-T6", "6061-T6", S.IGLIDUR_W300, S.IGLIDUR_W300],
        allowable=[S.KEY_ALLOWABLE_MPA, 276.0, 60.0, 60.0],
        refine=[r for r in pk["refine"] if r.get("r") != 2.5] + [dict(at=s["at"], r=s["r"], h=H_SPOT) for s in SPOTS]
        + [r for r in c0["refine"] if r["r"] != 14.0] + [dict(groove_ball or GROOVE_BALL)]
        + ([dict(b, h=h_front) for b in FRONT_BALLS] if h_front is not None else []),
        fix=fixes, loads=loads, contacts=contacts, ties=pk["ties"],
    )
    if h_front is not None:
        c["name"] = f"femove2_ss4_{tag}"
    return c, zr_con


def _timeline_samples() -> list:
    return S._default_timeline()["samples"]


def solve_all(where: str = "winder", which: str = "all") -> None:
    """Winder batch, in the order the next steps need them; each slot resumes from the FE cache (a cached solve is
    never relaunched). The truth frames need the station study first (they copy its groove-edge ball)."""
    for slot, case in _jobs(which):
        t0 = time.time()
        r = fe.checkpoint_solve(CKPT, slot, case, where=where, quiet=True, timeout_s=5400.0)
        print(f"{time.strftime('%H:%M:%S')} {slot}: {r.get('status')} key {r.get('key')} nodes {r.get('n_nodes')} "
              f"peak {r.get('peak_vm', float('nan')):.2f} MPa solve {r.get('solve_s')} s mem {r.get('mem_GB')} GB "
              f"({time.time() - t0:.0f} s)", flush=True)
        del r
        gc.collect()


def groove_ball() -> dict:
    """The station study's groove-edge ball (convergence pass C at pass A's peak, r 6 hp, h hp). The front-hole balls
    leave the groove mesh as it was: pass A's peak must sit where 051d2348's did, else stop (re-derive by hand)."""
    r = fe.load(_ckpt_key("stations_fh"))
    at = np.array(r["peaks_by_pass"][0]["at"], dtype=float)
    d = float(np.linalg.norm(at - np.array(GROOVE_BALL["at"])))
    if d > 0.05:
        raise SystemExit(f"stations_fh pass-A peak moved {d:.3f} mm from 051d2348's: groove ball must be re-derived")
    return dict(GROOVE_BALL, at=[float(v) for v in at])


def _ckpt_key(slot: str) -> str:
    return json.loads(CKPT.read_text(encoding="utf-8"))["slots"][slot]["key"]


def _key(case: dict) -> str:
    from tools.fe.case import cache_key, normalise
    return cache_key(normalise(case), where="winder")


def _jobs(which: str) -> list:
    """Slots of the front-hole re-run (option (b)). The first run's slots (stations, truth_*, conv_*) stay in the
    checkpoint as its record; those cases are still built by station_case(h_front=None) / conv_case(h_front=None)."""
    samps = _timeline_samples()
    jobs = []
    if which in ("all", "stations"):
        jobs.append(("stations_fh", station_case()))
    if which in ("all", "truth"):
        gb = groove_ball()
        for idx in FRAMES:
            s, xF, n1, xR, n2 = _pin_rows(samps, idx)
            jobs.append((f"truth4_{idx}", truth_case(f"s{idx}_{s['phase']}", xF, n1, xR, n2, groove_ball=gb)[0]))
    if which in ("all", "conv"):
        for idx in (83, 107):
            s, xF, n1, xR, n2 = _pin_rows(samps, idx)
            for h in (0.5, 0.25):
                jobs.append((f"conv_{idx}_h{h:g}", conv_case(f"s{idx}", xF, n1, xR, n2, h)))
    if which in ("all", "convf"):
        for idx in (83, 107):
            s, xF, n1, xR, n2 = _pin_rows(samps, idx)
            for hf in (H_FRONT, H_FRONT / 2):
                jobs.append((f"convf_{idx}_fh{hf:g}", conv_case(f"s{idx}", xF, n1, xR, n2, H_SPOT, hf)))
    return jobs


def solve_bg(which: str, only: list[str] | None = None) -> None:
    """tools/fe background solves (one detached process per case, picked up later from the cache by key; a case
    whose solve is already running is not started twice)."""
    for slot, case in _jobs(which):
        if only and slot not in only:
            continue
        # 14400 s: the client's wait (timeout + 120 s) includes the queue time, and at 5400 s two of the three truth
        # frames timed out in the queue and were solved with nobody reading them (continuation 3); the runner
        # clamps the solve itself to 7200 s (run2/coord/winder_runner.py), so only the wait grows (continuation 4)
        r = fe.solve(case, where="winder", background=True, quiet=True, timeout_s=14400.0)
        print(slot, r.get("status"), r.get("key"), flush=True)


RUNNER_LOG = Path("C:/PX2work/run2_state/winder_runner.log")


CLOAD_TOL_N = 1e-5   # per nodal load component; the bearing loads are recomputed from %.9g coordinates (107: 2.65e-6 N)


def inp_same_but_cload(a: Path, b: Path) -> float:
    """Max |difference| of *CLOAD values between two .inp files that must be identical line for line otherwise
    (same mesh, sets, contacts, steps; same node and dof in every load line). Raises if anything else differs or
    a load differs by more than CLOAD_TOL_N."""
    from tools.fe import ccx
    la = a.read_text(encoding="utf-8").splitlines()
    lb = b.read_text(encoding="utf-8").splitlines()
    if len(la) != len(lb):
        raise ccx.FEError(f"rewritten .inp has {len(lb)} lines, the solved one {len(la)}: not finishing")
    d_max, block = 0.0, None
    for x, y in zip(la, lb):
        if x.startswith("*"):
            block = x.upper().split(",")[0]
        if x == y:
            continue
        if block != "*CLOAD" or x.rsplit(",", 1)[0] != y.rsplit(",", 1)[0]:
            raise ccx.FEError(f"rewritten .inp differs outside *CLOAD ({x[:40]!r} vs {y[:40]!r}): not finishing")
        d_max = max(d_max, abs(float(x.rsplit(",", 1)[1]) - float(y.rsplit(",", 1)[1])))
    if d_max > CLOAD_TOL_N:
        raise ccx.FEError(f"rewritten .inp loads differ by {d_max:.3g} N > {CLOAD_TOL_N:g} N: not finishing")
    return d_max


def mesh_from_inp(inp: Path):
    """The tools/fe Mesh a .inp was written from: nodes (*NODE, %.9g), C3D10 elements per *ELEMENT ELSET=B<body>
    (element ids are the mesh's own order + 1), boundary faces rebuilt by tools.fe.mesh.finish. Used by
    finish_from_frd so an orphaned solve is read back on the exact mesh Winder solved, not on a re-mesh (gmsh with
    several threads does not mesh twice alike); write_inp of this mesh must give the same bytes, which the caller
    checks."""
    from tools.fe.mesh import finish
    nodes, els, block, bi = [], [], None, -1
    with open(inp, encoding="utf-8") as f:
        for ln in f:
            if ln.startswith("*"):
                u = ln.upper()
                if u.startswith("*NODE,") and "NSET=NALL" in u:
                    block = "n"
                elif u.startswith("*ELEMENT,") and "TYPE=C3D10" in u:
                    block, bi = "e", int(u.split("ELSET=B")[1].split(",")[0])
                else:
                    block = None
                continue
            if block == "n":
                nodes.append(ln)
            elif block == "e":
                els.append(f"{bi},{ln}")
    X = np.loadtxt(nodes, delimiter=",")
    assert np.array_equal(X[:, 0], np.arange(1, len(X) + 1)), "node ids are not 1..N"
    E = np.loadtxt(els, delimiter=",", dtype=np.int64)
    order = np.argsort(E[:, 1])
    E = E[order]
    assert np.array_equal(E[:, 1], np.arange(1, len(E) + 1)), "element ids are not 1..M"
    return finish(X[:, 1:4].copy(), (E[:, 2:12] - 1).astype(np.int32), E[:, 0].astype(E.dtype))


def finish_from_frd(slot: str) -> None:
    """Build result.json for a slot whose solve Winder finished after its tools/fe client had stopped waiting (the
    runner unpacks <job>.frd/.dat/.log into the cache folder, but nobody reads them). Runs tools/fe's own solve on the
    same case with the runner call replaced by the runner's logged CCX_DONE line. The mesh is read back from the solved
    .inp (mesh_from_inp), which must predate that request's logged start, and write_inp must rewrite it identically
    except *CLOAD values within CLOAD_TOL_N (inp_same_but_cload); every post-processing check of run_ccx and solve
    runs unchanged. Nothing is sent to Winder."""
    import hashlib
    import os
    import re
    from tools.fe import ccx
    from tools.fe.case import settings
    case = dict(_jobs("truth") + _jobs("convf") + _jobs("conv"))[slot]
    key = _key(case)
    d = settings()["cache"] / key
    if fe.is_cached(key):
        print(slot, key, "already cached")
        return
    job = case["name"]
    inp, frd = d / f"{job}.inp", d / f"{job}.frd"
    if not (frd.is_file() and inp.is_file()):
        raise SystemExit(f"{slot} {key}: no {job}.frd in the cache folder (not solved yet)")
    h0 = hashlib.sha256(inp.read_bytes()).hexdigest()
    done = [ln for ln in RUNNER_LOG.read_text(encoding="utf-8", errors="replace").splitlines()
            if "solve done" in ln and f" {job}.inp " in ln]
    starts = [ln for ln in RUNNER_LOG.read_text(encoding="utf-8", errors="replace").splitlines()
              if "solve start" in ln and str(inp).lower() in ln.lower()]
    if not done or not starts:
        raise SystemExit(f"{slot}: no runner 'solve done' line for {inp}")
    out = re.search(r"CCX_DONE -?\d+ \d+ \d+", done[-1]).group(0) + "\n"
    # the .frd must come from the .inp on disk: that request's start was logged after the .inp was last written
    # (frame 83's orphan started 03:52 on an .inp a later client re-meshed at 03:56: refused)
    from datetime import datetime
    rid = done[-1].split("solve done")[1].split(":")[0].strip()
    st = [ln for ln in starts if f"solve start {rid}:" in ln]
    if not st:
        raise SystemExit(f"{slot}: no 'solve start {rid}' line for {inp}")
    t_start = datetime.fromisoformat(st[-1][1:st[-1].index("]")]).timestamp()
    if inp.stat().st_mtime > t_start:
        raise SystemExit(f"{slot}: {inp.name} was written after Winder started solve {rid}: its .frd belongs to an "
                         "earlier mesh, not finishing")

    def fake_runner(op, wait_s, **payload):
        p = Path(payload["inp_path"])
        if p.resolve() != inp.resolve():
            raise ccx.FEError("regenerated .inp is not the solved one's path: not finishing")
        if hashlib.sha256(p.read_bytes()).hexdigest() != h0:
            d_max = inp_same_but_cload(inp.with_suffix(".inp.solved"), p)
            print(f"{slot}: rewritten .inp identical to the solved one except *CLOAD values, max diff {d_max:.3g} N "
                  f"(limit {CLOAD_TOL_N:g} N)", flush=True)
        return {"ok": True, "out": out}

    # mesh read back from the solved .inp (kept as <job>.inp.solved), not re-meshed: write_inp then rewrites the
    # same file and fake_runner proves it byte for byte (continuation 4; a re-mesh never matched, Decision 12)
    import shutil
    from tools.fe import api as fe_api
    shutil.copy2(inp, inp.with_suffix(".inp.solved"))
    mesh0 = mesh_from_inp(inp)
    fe_api.build_mesh = lambda c, h, balls: (mesh0, h)
    ccx._via_runner = fake_runner
    os.environ["PX2_FE_CHILD"] = "1"           # the original client may still be waiting on its own request
    try:
        r = fe.solve(case, where="winder", quiet=False, timeout_s=5400.0)
    finally:
        shutil.copy2(inp.with_suffix(".inp.solved"), inp)    # the cache keeps the .inp Winder actually solved
    print(slot, key, r.get("status"), "from", done[-1][:60], flush=True)


def _spot_masks(X: np.ndarray) -> dict:
    return {s["name"]: np.linalg.norm(X - np.array(s["at"]), axis=1) <= s["r"] - 0.5 for s in SPOTS}


def conv() -> dict:
    """Two densities at the spots: peak u in each spot ball and pointwise |du| of the fine solve interpolated onto the
    coarse solve's plate surface nodes (u = vm / 455)."""
    from tools.fe.mesh import finish
    from tools.fe.twin import fe_surface
    rows = []
    for idx in (83, 107):
        cases = dict(_jobs("conv"))
        r1, r2 = fe.load(_key(cases[f"conv_{idx}_h0.5"])), fe.load(_key(cases[f"conv_{idx}_h0.25"]))
        f1, f2 = r1.fields(), r2.fields()
        t1 = f1["tets"][f1["body"] == 0]
        _, used = fe_surface(t1, full=False)
        X = f1["nodes"][used].astype(float)
        u1 = f1["vm"][used] / S.ALLOWABLE_MPA
        t2 = f2["tets"][f2["body"] == 0]
        vm2, _ = interpolate(f2["nodes"], t2, f2["vm"], X)
        u2 = np.maximum(vm2, 0.0) / S.ALLOWABLE_MPA
        # Each mesh's own surface-node peak too: interpolating the fine field onto the coarse mesh's nodes on a curved
        # wall (the rear hole, r 1.51) lands just outside the fine mesh's chords and reads low (FE-MOVE2 Decision 6).
        _, used2 = fe_surface(t2, full=False)
        X2 = f2["nodes"][used2].astype(float)
        u2o = f2["vm"][used2] / S.ALLOWABLE_MPA
        m2s = _spot_masks(X2)
        for name, m in _spot_masks(X).items():
            p1, p2 = float(u1[m].max()), float(u2[m].max())
            i1 = int(np.nonzero(m)[0][np.argmax(u1[m])])
            j2 = int(np.nonzero(m2s[name])[0][np.argmax(u2o[m2s[name]])])
            p2o = float(u2o[j2])
            rows.append(dict(sample=idx, spot=name, n_surface_nodes=int(m.sum()), peak_u_h0p5=round(p1, 5),
                             peak_u_h0p25=round(p2, 5), peak_change_pct=round(100 * (p1 / p2 - 1), 2),
                             peak_u_h0p25_own=round(p2o, 5), peak_change_own_pct=round(100 * (p1 / p2o - 1), 2),
                             peak_at_h0p5=[round(float(v), 2) for v in X[i1]],
                             peak_at_h0p25=[round(float(v), 2) for v in X2[j2]],
                             max_pointwise_du=round(float(np.abs(u1[m] - u2[m]).max()), 5),
                             keys=[r1["key"], r2["key"]], n_nodes=[r1["n_nodes"], r2["n_nodes"]]))
            print(json.dumps(rows[-1]), flush=True)
        del f1, f2
        gc.collect()
    _write("convergence", dict(method="station model (both plates, MID-BR pick supports and tie) with the frame's two "
                                     "pins as flat 3 mm patches, spot balls at h 0.5 vs h 0.25; u = vm / 455; peak_change_pct: fine "
                                     "field interpolated onto the coarse surface nodes; peak_change_own_pct: each "
                                     "mesh's own surface-node peak",
                               rows=rows))
    return rows


def _front_masks(X: np.ndarray) -> dict:
    """Plate surface within 2.0 mm of each front hole's axis (x, z): the hole wall and its face corners."""
    return {f"front_hole_{cx:g}_{cz:g}": np.hypot(X[:, 0] - cx, X[:, 2] - cz) <= 2.0 for (cx, cz), _ in MB.FRONT_HOLES}


def convf() -> dict:
    """Two densities at the front holes (FRONT_BALLS at h 0.25, the station and truth meshes, vs h 0.125): each mesh's
    own surface-node peak around each hole, the fine field interpolated onto the h 0.25 nodes, and the same away from
    the hole-edge rings (>= 0.3 mm from the hole wall's face corners, where the singular corner lives)."""
    from tools.fe.twin import fe_surface
    rows = []
    cases = dict(_jobs("convf"))
    for idx in (83, 107):
        r1 = fe.load(_key(cases[f"convf_{idx}_fh{H_FRONT:g}"]))
        r2 = fe.load(_key(cases[f"convf_{idx}_fh{H_FRONT / 2:g}"]))
        f1, f2 = r1.fields(), r2.fields()
        t1 = f1["tets"][f1["body"] == 0]
        _, used = fe_surface(t1, full=False)
        X = f1["nodes"][used].astype(float)
        u1 = f1["vm"][used] / S.ALLOWABLE_MPA
        t2 = f2["tets"][f2["body"] == 0]
        vm2, _ = interpolate(f2["nodes"], t2, f2["vm"], X)
        u2 = np.maximum(vm2, 0.0) / S.ALLOWABLE_MPA
        _, used2 = fe_surface(t2, full=False)
        X2 = f2["nodes"][used2].astype(float)
        u2o = f2["vm"][used2] / S.ALLOWABLE_MPA
        m2s = _front_masks(X2)
        for name, m in _front_masks(X).items():
            (cx, cz), rh = [(h, r) for h, r in MB.FRONT_HOLES if name == f"front_hole_{h[0]:g}_{h[1]:g}"][0]
            d_ring = np.minimum(np.abs(X[:, 1] - 3.5), np.abs(X[:, 1] - 7.5))
            d_wall = np.abs(np.hypot(X[:, 0] - cx, X[:, 2] - cz) - rh)
            off = m & ~((d_ring < 0.3) & (d_wall < 0.3))
            p1 = float(u1[m].max())
            j2 = int(np.nonzero(m2s[name])[0][np.argmax(u2o[m2s[name]])])
            i1 = int(np.nonzero(m)[0][np.argmax(u1[m])])
            p2o = float(u2o[j2])
            rows.append(dict(sample=idx, spot=name, n_surface_nodes=int(m.sum()),
                             peak_u_h0p25=round(p1, 5), peak_u_h0p125_own=round(p2o, 5),
                             peak_change_own_pct=round(100 * (p1 / p2o - 1), 2),
                             peak_at_h0p25=[round(float(v), 2) for v in X[i1]],
                             peak_at_h0p125=[round(float(v), 2) for v in X2[j2]],
                             max_pointwise_du=round(float(np.abs(u1[m] - u2[m]).max()), 5),
                             max_pointwise_du_off_edge_rings=round(float(np.abs(u1[off] - u2[off]).max()), 5),
                             keys=[r1["key"], r2["key"]], n_nodes=[r1["n_nodes"], r2["n_nodes"]]))
            print(json.dumps(rows[-1]), flush=True)
        del f1, f2
        gc.collect()
    _write("convergence_front_holes", dict(
        method="station model with sample 83 / 107 pins as flat 3 mm patches (as conv), spots h 0.5, FRONT_BALLS "
               "(r 2.0 on each front hole axis at y 3.5 and 7.5) at h 0.25 vs h 0.125; u = vm / 455; surface within "
               "2.0 mm of the hole axis; off_edge_rings drops nodes within 0.3 mm of both a face and the hole wall",
        rows=rows))
    return rows


def convf_first() -> list:
    """Front-hole two-density pair from cached solves only (continuation 6): the h 0.125 partner failed on Winder
    (CalculiX u_realloc while building the matrix structure, 308,028 nodes), so the coarse partner is the first run's
    conv_<idx>_h0.5 (same pins and spots; front holes only MID-BR's h 0.4 balls at y 5.5, so the hole-edge rings at
    the plate's h) and the fine one convf_<idx>_fh0.25 (FRONT_BALLS at h 0.25, the station and truth meshes).
    Same metrics as convf; samples whose two solves are not both cached are listed as pending."""
    from tools.fe.twin import fe_surface
    rows, pending = [], []
    c0, cf = dict(_jobs("conv")), dict(_jobs("convf"))
    for idx in (83, 107):
        k1, k2 = _key(c0[f"conv_{idx}_h0.5"]), _key(cf[f"convf_{idx}_fh{H_FRONT:g}"])
        try:
            r1, r2 = fe.load(k1), fe.load(k2)
        except Exception as e:                                  # not cached: pending, never solved from here
            pending.append(dict(sample=idx, keys=[k1, k2], why=str(e)[:120]))
            continue
        f1, f2 = r1.fields(), r2.fields()
        t1 = f1["tets"][f1["body"] == 0]
        _, used = fe_surface(t1, full=False)
        X = f1["nodes"][used].astype(float)
        u1 = f1["vm"][used] / S.ALLOWABLE_MPA
        t2 = f2["tets"][f2["body"] == 0]
        vm2, _ = interpolate(f2["nodes"], t2, f2["vm"], X)
        u2 = np.maximum(vm2, 0.0) / S.ALLOWABLE_MPA
        _, used2 = fe_surface(t2, full=False)
        X2 = f2["nodes"][used2].astype(float)
        u2o = f2["vm"][used2] / S.ALLOWABLE_MPA
        m2s = _front_masks(X2)
        for name, m in _front_masks(X).items():
            (cx, cz), rh = [(h, r) for h, r in MB.FRONT_HOLES if name == f"front_hole_{h[0]:g}_{h[1]:g}"][0]
            d_ring = np.minimum(np.abs(X[:, 1] - 3.5), np.abs(X[:, 1] - 7.5))
            d_wall = np.abs(np.hypot(X[:, 0] - cx, X[:, 2] - cz) - rh)
            off = m & ~((d_ring < 0.3) & (d_wall < 0.3))
            i1 = int(np.nonzero(m)[0][np.argmax(u1[m])])
            j2 = int(np.nonzero(m2s[name])[0][np.argmax(u2o[m2s[name]])])
            p1, p2o = float(u1[i1]), float(u2o[j2])
            rows.append(dict(sample=idx, spot=name, n_surface_nodes=int(m.sum()),
                             peak_u_coarse=round(p1, 5), peak_u_fh0p25_own=round(p2o, 5),
                             peak_change_own_pct=round(100 * (p1 / p2o - 1), 2),
                             peak_at_coarse=[round(float(v), 2) for v in X[i1]],
                             peak_at_fh0p25=[round(float(v), 2) for v in X2[j2]],
                             max_pointwise_du=round(float(np.abs(u1[m] - u2[m]).max()), 5),
                             max_pointwise_du_off_edge_rings=round(float(np.abs(u1[off] - u2[off]).max()), 5),
                             keys=[r1["key"], r2["key"]], n_nodes=[r1["n_nodes"], r2["n_nodes"]]))
            print(json.dumps(rows[-1]), flush=True)
        del f1, f2
        gc.collect()
    _write("convergence_front_holes_first", dict(
        method="station model with the sample's pins as flat 3 mm patches (as conv), spots h 0.5; coarse: the first "
               "run's conv_<idx>_h0.5 (front holes: MID-BR's h 0.4 balls only, edge rings at the plate h); fine: "
               "convf_<idx>_fh0.25 (FRONT_BALLS r 2.0 at h 0.25); u = vm / 455; surface within 2.0 mm of the hole "
               "axis; peak_change_own_pct: each mesh's own surface-node peak; off_edge_rings drops nodes within "
               "0.3 mm of both a face and the hole wall; the h 0.125 partner failed on Winder (out of memory)",
        rows=rows, pending=pending))
    return rows


def _write(k: str, v) -> None:
    d = json.loads(OUT.read_text(encoding="utf-8")) if OUT.is_file() else {}
    d[k] = v
    OUT.write_text(json.dumps(d, indent=1), encoding="utf-8", newline="\n")


def check(fields_dir: Path | None = None) -> dict:
    """FE-MOVE step 6 (S.run_slow_slide's metrics and limits, unchanged) on the truth frames above, against the
    exported field in data/fe_fields."""
    from px2_twin.twin import fe_fields as FF
    from tools.fe.case import settings
    samps = _timeline_samples()
    root = Path(fields_dir) if fields_dir else FF.FE_FIELDS_DIR    # another export tree (e.g. kept outside git)
    part_dir = root / S.PART.split("#")[0]
    meta_j = json.loads((part_dir / "L1_cocking_MID_BR_pick_7075.json").read_text(encoding="utf-8"))
    scaling = meta_j["scaling"]
    mvf = scaling["files"]
    enc = MV.load_moving_encoded(*(FF._resolve_moving_file(part_dir, root, mvf[k])[0]
                                   for k in ("coarse", "fine", "row")), scaling["axis"])
    rs = fe.load(meta_j["fe_key"])
    with np.load(settings()["cache"] / scaling["station_cache"] / "stations.npz") as z:
        surf_nodes = z["surf_nodes"].astype(np.int64)
    X_surf = rs.fields()["nodes"][surf_nodes].astype(float)
    assert int(enc["meta"]["n_vertices"]) == len(X_surf)
    d_holes = np.min([np.hypot(X_surf[:, 0] - hx, X_surf[:, 2] - hz) for hx, hz in S.REAR_HOLES], axis=0)
    br = S.BRIDGE_WIN
    br_mask = ((X_surf[:, 0] >= br["x"][0]) & (X_surf[:, 0] <= br["x"][1])
               & (X_surf[:, 2] >= br["z"][0]) & (X_surf[:, 2] <= br["z"][1]))
    frames = []
    missing = []
    gb = groove_ball()
    fmasks = _front_masks(X_surf)
    for idx in FRAMES:
        s, xF, n1, xR, n2 = _pin_rows(samps, idx)
        case, zr_con = truth_case(f"s{idx}_{s['phase']}", xF, n1, xR, n2, groove_ball=gb)
        key = _key(case)
        if not fe.is_cached(key):
            missing.append(idx)
            continue
        r = fe.load(key)
        fd = r.fields()
        vm_c, _ = interpolate(fd["nodes"], fd["tets"][fd["body"] == 0], fd["vm"], X_surf)
        u_contact = np.maximum(vm_c, 0.0) / S.ALLOWABLE_MPA
        pins = FF._moving_pins_for_sample(scaling, s, {})
        u_live = MV.live_u(enc, pins, 1.0 / S.ALLOWABLE_MPA)
        d_f = np.linalg.norm(X_surf - np.array([xF, 5.5, 14.9]), axis=1)
        d_r = np.linalg.norm(X_surf - np.array([xR, 5.5, zr_con]), axis=1)
        far = (d_f > 3.55 + 3.0) & (d_r > 4.55 + 5.0) & (d_holes > 2.5)
        in_con = ~far & (d_holes > 2.5)
        du = np.abs(u_live - u_contact)
        i_far = int(np.nonzero(far)[0][int(np.argmax(du[far]))])
        i_con = int(np.nonzero(in_con)[0][int(np.argmax(du[in_con]))])
        pk_live_br, pk_con_br = float(u_live[br_mask].max()), float(u_contact[br_mask].max())
        pk_live_far, pk_con_far = float(u_live[far].max()), float(u_contact[far].max())
        i_pk = int(np.nonzero(far)[0][int(np.argmax(u_contact[far]))])
        pk_br_pct = 100.0 * (pk_live_br / pk_con_br - 1.0)
        pk_far_pct = 100.0 * (pk_live_far / pk_con_far - 1.0)
        spots = {}
        for name, m in _spot_masks(X_surf).items():
            spots[name] = dict(max_du=round(float(du[m & (d_holes > 2.5)].max()), 5),
                               peak_live_contact=[round(float(u_live[m].max()), 5), round(float(u_contact[m].max()), 5)])
        for name, m in fmasks.items():
            spots[name] = dict(max_du=round(float(du[m].max()), 5),
                               peak_live_contact=[round(float(u_live[m].max()), 5), round(float(u_contact[m].max()), 5)])
        reac = sum(np.asarray(v, dtype=float) for k, v in r["reactions"].items() if k in ("FIX0", "FIX1"))
        frames.append(dict(
            sample_index=idx, phase=f"{s['phase']}/{s['segment']}", xF_mm=round(xF, 3), xR_mm=round(xR, 3),
            N1_N=round(n1, 3), N2_N=round(n2, 3), fe_key=r["key"], n_nodes=int(r["n_nodes"]), solve_s=r.get("solve_s"),
            plates_support_reaction_xyz_N=[round(float(v), 2) for v in reac],
            expected_xyz_N=[round(0.5 * S.MU_SLIDER * (abs(n1) + abs(n2)), 2), 0.0, round(0.5 * (n1 + n2), 2)],
            pins_backend=[[round(q, 3), round(f, 3)] for q, f in pins],
            far_max_du=round(float(du[far].max()), 5), far_worst_at_B=[round(float(v), 2) for v in X_surf[i_far]],
            far_worst_live_contact=[round(float(u_live[i_far]), 5), round(float(u_contact[i_far]), 5)],
            governing_peak_live_u=round(pk_live_br, 5), governing_peak_contact_u=round(pk_con_br, 5),
            governing_peak_diff_pct=round(pk_br_pct, 2),
            far_peak_live_u=round(pk_live_far, 5), far_peak_contact_u=round(pk_con_far, 5),
            far_peak_diff_pct=round(pk_far_pct, 2), far_peak_at_B=[round(float(v), 2) for v in X_surf[i_pk]],
            contact_zone_max_du=round(float(du[in_con].max()), 5),
            contact_zone_worst_at_B=[round(float(v), 2) for v in X_surf[i_con]],
            spots=spots,
            pass_far_0p03=bool(float(du[far].max()) <= 0.03),
            pass_governing_peak_5pct=bool(abs(pk_br_pct) <= 5.0),
            pass_far_peak_5pct=bool(abs(pk_far_pct) <= 5.0),
        ))
        print(json.dumps(frames[-1]), flush=True)
        del fd
        gc.collect()
    out = dict(method="FE-MOVE step 6 on the station model: both final-CAD plates (MID-BR pick supports and tie) + 2 "
                      "iglidur sliders, frictional contact mu 0.2, slider pitch free; station-mesh refinement incl. the "
                      "two spots at h 0.5, the four front-hole face balls at h 0.25 and the station study's groove-edge ball; live_u decoded from the exported data/fe_fields "
                      "mv_* files with backend pins",
               field_fe_key=meta_j["fe_key"], station_cache=scaling["station_cache"], exported_files=mvf, frames=frames,
               frames_missing=missing,
               pass_all=not missing and all(f["pass_far_0p03"] and f["pass_governing_peak_5pct"] and f["pass_far_peak_5pct"] for f in frames))
    _write("slow_slide", out)
    return out


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "solve"
    if cmd == "solve":
        solve_all(which=sys.argv[2] if len(sys.argv) > 2 else "all")
    elif cmd == "bg":
        solve_bg(sys.argv[2], sys.argv[3:] or None)
    elif cmd == "conv":
        conv()
    elif cmd == "convf":
        convf()
    elif cmd == "convf_first":
        convf_first()
    elif cmd == "finish":
        for sl in sys.argv[2:]:
            finish_from_frd(sl)
    elif cmd == "check":
        check(sys.argv[2] if len(sys.argv) > 2 else None)
    elif cmd == "show":
        c = station_case()
        print(json.dumps(c["refine"]))
        samps = _timeline_samples()
        s, xF, n1, xR, n2 = _pin_rows(samps, 107)
        print(json.dumps(truth_case("x", xF, n1, xR, n2)[0], indent=1, default=str)[:6000])
    else:
        raise SystemExit(f"unknown command {cmd!r}")
