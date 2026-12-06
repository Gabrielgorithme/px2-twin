"""Twin motion checker (TWIN-SMOOTH): jumps between consecutive samples of the timeline the 3D viewer plays.

What it reads
    The answer of POST /api/twin/timeline that the viewer loads (build, bolt, EA, ``n`` 241, shapes, ring-down on:
    ``px2_twin/web/3d/cycle.js`` TWIN_REQUEST / TWIN_RINGDOWN), either computed in-process through
    ``px2_twin.twin.service`` or read from a saved answer (``--payload file.json``). No physics is computed here.

What it measures, per sample i (step i -> i+1, the last step is the loop back to sample 0)
    - every rigid part of the part map (lever, midarm, carriage, nut, sear, trigger, cams, limb tips): the 8 corners of
      its CAD bounding box moved by pose(i) o cad_pose^-1, exactly as ``animate.js`` deltaMatrix moves the meshes; a
      part with no pose in a sample keeps the last one (the animator's hold);
    - every shape (string halves, cables, limbs): its polyline resampled to 16 points by arc length (so a change of
      point count when the string changes holder is measured as geometry, not as a topology change), held the same way;
    - the bolt: the origin of its pose (the nock end); its presence (sample where it appears / disappears) is listed
      apart, it is not a jump.
    The step of an item is the largest point displacement (mm). Its drawn speed is step / display time, the display
    time being what playback gives that step at 1x: physical time x slow motion (400, shot.js DEFAULT_SLOWMO) inside
    the timed shot, u step / 0.05 per s (playback.js U_PER_S_AT_1X) elsewhere. A step the viewer does not blend
    (cycle.js frameAtV1: ``blend_across`` false, or the loop back) is drawn as a snap: display time 0.

Threshold (stated, TWIN-SMOOTH)
    A jump is a step of more than ``A_MM`` = 0.5 mm (about one pixel on the default whole-crossbow view) that is either
    a snap, or drawn more than ``RATIO`` = 3 times faster than the fastest of the four steps of the same item around it
    (two before, two after). Motion that speeds up smoothly (the string from rest at release) is not a jump, nor a
    bounce whose turning point falls between two samples (the ring-down); one step that moves much more than the
    steps around it is. Jumps are counted apart at stage changes (two segments, or the loop back) and inside a segment.

How to use
    python -m tools.twin_motion_check                       # p2_pick, 250 gr, EA 300 (the viewer's default shot)
    python -m tools.twin_motion_check --dry-fire
    python -m tools.twin_motion_check --no-smooth           # the raw answer (``"smooth": false``), the "before" state
    ``--smooth`` (default on) asks the in-process answer with ``"smooth": true``, as the 3D viewer does (cycle.js
    TWIN_SMOOTH); ``--no-smooth`` checks the answer without TWIN-SMOOTH's display blends. Ignored with ``--payload``.
    python -m tools.twin_motion_check --payload answer.json --out audit_out/twin_motion/x.json
    About 10 lines are printed (jumps by stage boundary, worst ones, bolt presence, marked blend windows); the full
    per-step table (every item, every step: step mm, neighbours, speed ratio, boundary, snap, blend window) goes to
    ``--out`` (default audit_out/twin_motion/<build>_<shot>.json, git-ignored).
    In Python: ``check(payload)`` returns the same dict; ``summary(result)`` the printed lines.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any

import numpy as np

REPO = Path(__file__).resolve().parents[1]
V3D = REPO / "px2_twin" / "web" / "3d"
A_MM = 0.5
RATIO = 3.0
SLOWMO = 400.0  # shot.js DEFAULT_SLOWMO
U_PER_S = 0.05  # playback.js U_PER_S_AT_1X
N_RESAMPLE = 16
STAGES = {"return": "return", "catch": "catch", "draw": "draw", "latch": "latch", "stow": "stow",
          "trigger_pull": "trigger pull", "release": "release", "launch": "launch", "after_shot": "after-shot"}


# ---------------------------------------------------------------------------- geometry of what the viewer draws
def _rot(axis: list[float], deg: float) -> np.ndarray:
    a = np.asarray(axis, float)
    a = a / np.linalg.norm(a)
    t = math.radians(deg)
    c, s = math.cos(t), math.sin(t)
    x, y, z = a
    return np.array([[c + x * x * (1 - c), x * y * (1 - c) - z * s, x * z * (1 - c) + y * s],
                     [y * x * (1 - c) + z * s, c + y * y * (1 - c), y * z * (1 - c) - x * s],
                     [z * x * (1 - c) - y * s, z * y * (1 - c) + x * s, c + z * z * (1 - c)]])


def _place(pose: dict, cad: dict, pts: np.ndarray) -> np.ndarray:
    """animate.js deltaMatrix: x -> pose(R, o) (cad(R, o))^-1 x."""
    Rc, oc = _rot(cad["axis_B"], cad["angle_deg"]), np.asarray(cad["origin_B"], float)
    Rp, op = _rot(pose["axis_B"], pose["angle_deg"]), np.asarray(pose["origin_B"], float)
    local = (pts - oc) @ Rc  # Rc^T (x - oc)
    return local @ Rp.T + op


def _resample(points: list[list[float]], n: int = N_RESAMPLE) -> np.ndarray:
    P = np.asarray(points, float)
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    L = np.concatenate([[0.0], np.cumsum(seg)])
    if L[-1] <= 0:
        return np.repeat(P[:1], n, axis=0)
    s = np.linspace(0.0, L[-1], n)
    return np.stack([np.interp(s, L, P[:, k]) for k in range(3)], axis=1)


def _probes(partmap: dict, parts_json: dict) -> dict[str, np.ndarray]:
    bbox = {p["node"]: p["bbox_B"] for p in parts_json["parts"]}
    out = {}
    for pid, p in partmap["parts"].items():
        bs = [bbox[n] for n in p["nodes"] if n in bbox]
        if not bs:
            continue
        lo = np.min([b[0] for b in bs], axis=0)
        hi = np.max([b[1] for b in bs], axis=0)
        out[pid] = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
    return out


def _mesh_files(mesh: str | None, build: str | None = None) -> tuple[dict, dict]:
    """The mesh set the viewer shows for this build (meshes/index.json "builds", else its "default")."""
    if mesh is None:
        idx = json.loads((V3D / "meshes" / "index.json").read_text(encoding="utf-8"))
        mesh = (idx.get("builds") or {}).get(build or "") or idx["default"]
    pm = json.loads((V3D / "twin" / f"partmap_{mesh}.json").read_text(encoding="utf-8"))
    pj = json.loads((V3D / "meshes" / mesh / "parts.json").read_text(encoding="utf-8"))
    return pm, pj


# ---------------------------------------------------------------------------- the check
def _blended(a: dict, b: dict, viewer: str) -> bool:
    """cycle.js frameAtV1: ``viewer`` "smooth" (TWIN-SMOOTH) blends the drawing between any two consecutive samples;
    "segment" (before TWIN-SMOOTH) only inside one segment. The loop back is never blended (handled by the caller)."""
    if viewer == "smooth":
        return True
    return a["phase"] == b["phase"] and a["segment"] == b["segment"]


def _window(s: dict) -> float | None:
    v = (s.get("scalars") or {}).get("blend_window", {}).get("value")
    return float(v) if isinstance(v, (int, float)) else None


def _time(s: dict) -> float | None:
    if s["phase"] not in ("launch", "after_shot"):
        return None
    t = (s.get("scalars") or {}).get("time_s", {}).get("value")
    return float(t) if isinstance(t, (int, float)) else None


def _boundary(a: dict, b: dict, loop: bool) -> str:
    if loop:
        return f"loop back ({a['phase']}.{a['segment']} -> {b['phase']}.{b['segment']})"
    if (a["phase"], a["segment"]) == (b["phase"], b["segment"]):
        return f"inside {a['phase']}.{a['segment']}"
    return f"{a['phase']}.{a['segment']} -> {b['phase']}.{b['segment']}"


def tracks(payload: dict, mesh: str | None = None) -> tuple[dict[str, list[np.ndarray | None]], dict]:
    """Per item, per sample: the drawn probe points (None where the item is not drawn)."""
    pm, pj = _mesh_files(mesh, (payload.get("twin_request") or {}).get("build"))
    probes = _probes(pm, pj)
    S = payload["samples"]
    n = len(S)
    out: dict[str, list[np.ndarray | None]] = {}
    for pid, pr in probes.items():
        last, arr = None, []
        for s in S:
            pose = (s.get("poses") or {}).get(pid)
            if pose is not None:
                last = _place(pose, pm["parts"][pid]["cad_pose"], pr)
            arr.append(last)
        out[pid] = arr
    shape_ids = sorted({k for s in S for k, v in (s.get("shapes") or {}).items() if len(v.get("points_B", [])) >= 2})
    for sid in shape_ids:
        last, arr = None, []
        for s in S:
            sh = (s.get("shapes") or {}).get(sid)
            if sh is not None and len(sh.get("points_B", [])) >= 2:
                last = _resample(sh["points_B"])
            arr.append(last)
        out[sid] = arr
    bolt = []
    for s in S:
        pose = (s.get("poses") or {}).get("bolt")
        hidden = any(m.get("item") == "bolt" for m in (s.get("missing") or []))
        bolt.append(np.asarray([pose["origin_B"]], float) if pose is not None and not hidden else None)
    out["bolt"] = bolt
    assert all(len(v) == n for v in out.values())
    return out, pm


def check(payload: dict, mesh: str | None = None, a_mm: float = A_MM, ratio: float = RATIO,
          viewer: str = "smooth") -> dict[str, Any]:
    S = payload["samples"]
    n = len(S)
    tr, _ = tracks(payload, mesh)
    dur = []
    snap = []
    for i in range(n):
        j = (i + 1) % n
        loop = j == 0
        bl = (not loop) and _blended(S[i], S[j], viewer)
        ta, tb = _time(S[i]), _time(S[j])
        d = (tb - ta) * SLOWMO if (ta is not None and tb is not None and tb > ta) else (S[j]["u"] - S[i]["u"]) / U_PER_S
        dur.append(d if bl else 0.0)
        snap.append(not bl)
    rows: list[dict[str, Any]] = []
    presence: list[dict[str, Any]] = []
    for item, arr in tr.items():
        step = np.full(n, np.nan)
        for i in range(n):
            p, q = arr[i], arr[(i + 1) % n]
            if p is None or q is None:
                if (p is None) != (q is None):
                    presence.append({"item": item, "i": i, "j": (i + 1) % n, "event": "appears" if p is None else "disappears",
                                     "at": f"{S[(i + 1) % n]['phase']}.{S[(i + 1) % n]['segment']}"})
                continue
            step[i] = float(np.max(np.linalg.norm(q - p, axis=1)))
        speed = np.array([step[i] / dur[i] if dur[i] > 0 else (math.inf if step[i] > 0 else 0.0) for i in range(n)])
        for i in range(n):
            if np.isnan(step[i]):
                continue
            nb = [speed[k % n] for k in (i - 2, i - 1, i + 1, i + 2) if not np.isnan(step[k % n])]
            nb_fin = [v for v in nb if np.isfinite(v)]
            around = max(nb_fin) if nb_fin else 0.0
            r = (speed[i] / around) if around > 0 else (math.inf if speed[i] > 0 else 0.0)
            j = (i + 1) % n
            jump = bool(step[i] > a_mm and (snap[i] or r > ratio))
            rows.append({"item": item, "i": i, "j": j, "u": S[i]["u"], "step_mm": round(float(step[i]), 4),
                         "neighbour_steps_mm": [round(float(step[k % n]), 4) for k in (i - 2, i - 1, i + 1, i + 2)
                                                if not np.isnan(step[k % n])],
                         "display_s": round(dur[i], 4), "snap": snap[i],
                         "speed_ratio": (round(float(r), 3) if np.isfinite(r) else "inf"),
                         "boundary": _boundary(S[i], S[j], j == 0),
                         "blend_window": _window(S[i]) is not None or _window(S[j]) is not None,
                         "jump": jump})
    jumps = [r for r in rows if r["jump"]]
    for r in jumps:
        r["at_stage_change"] = not r["boundary"].startswith("inside ")
    by_boundary: dict[str, int] = {}
    for r in jumps:
        by_boundary[r["boundary"]] = by_boundary.get(r["boundary"], 0) + 1
    bolt_idx = [i for i, p in enumerate(tr["bolt"]) if p is not None]
    windows = [{"i": i, "phase": s["phase"], "segment": s["segment"], "weight": _window(s)}
               for i, s in enumerate(S) if _window(s) is not None]
    return {
        "viewer": viewer,
        "threshold": {"a_mm": a_mm, "ratio": ratio, "slowmo": SLOWMO, "u_per_s": U_PER_S,
                      "rule": "jump = step > a_mm and (snap, or drawn > ratio x faster than the fastest of the "
                              "2 + 2 steps around it)"},
        "request": payload.get("twin_request"), "n_samples": n, "n_items": len(tr),
        "jumps": jumps, "jumps_by_boundary": by_boundary, "presence": presence,
        "n_at_stage_change": sum(r["at_stage_change"] for r in jumps),
        "bolt": {"first": (f"{S[bolt_idx[0]]['phase']}.{S[bolt_idx[0]]['segment']} (sample {bolt_idx[0]})"
                           if bolt_idx else None),
                 "last": (f"{S[bolt_idx[-1]]['phase']}.{S[bolt_idx[-1]]['segment']} (sample {bolt_idx[-1]})"
                          if bolt_idx else None),
                 "n_samples": len(bolt_idx),
                 "contiguous": bool(bolt_idx) and bolt_idx == list(range(bolt_idx[0], bolt_idx[-1] + 1)),
                 "last_x_B": (float(tr["bolt"][bolt_idx[-1]][0][0]) if bolt_idx else None)},
        "blend_windows": windows,
        "rows": rows,
    }


def summary(res: dict[str, Any]) -> list[str]:
    th = res["threshold"]
    req = res.get("request") or {}
    J = res["jumps"]
    L = [f"twin motion check: {req.get('build')} {'dry fire' if req.get('dry_fire') else str(req.get('bolt_gr')) + ' gr'}"
         f" EA {req.get('ea_kN')} kN, {res['n_samples']} samples x {res['n_items']} items; jump = step > "
         f"{th['a_mm']} mm and (snap or > {th['ratio']:g}x the speed of the 2+2 steps around it)",
         f"jumps at stage changes: {sum(r['at_stage_change'] for r in J)}; inside a segment: "
         f"{sum(not r['at_stage_change'] for r in J)} (items x steps)"]
    for b, k in sorted(res["jumps_by_boundary"].items(), key=lambda x: -x[1])[:4]:
        worst = max((r for r in J if r["boundary"] == b), key=lambda r: r["step_mm"])
        L.append(f"  {b}: {k} items, worst {worst['item']} {worst['step_mm']:.2f} mm (sample {worst['i']}, "
                 f"{'snap' if worst['snap'] else 'x' + str(worst['speed_ratio'])})")
    if len(res["jumps_by_boundary"]) > 4:
        L.append(f"  ... {len(res['jumps_by_boundary']) - 4} more boundaries in the table")
    bo = res["bolt"]
    L.append(f"bolt drawn: {bo['n_samples']} samples, from {bo['first']} to {bo['last']}"
             f"{', contiguous' if bo['contiguous'] else ', NOT contiguous'}"
             + (f", last at x {bo['last_x_B']:.0f} mm" if bo["last_x_B"] is not None else ""))
    W = res["blend_windows"]
    segs = sorted({w["segment"] for w in W})
    L.append(f"marked blend windows: {len(W)} samples" + (f" ({', '.join(segs)})" if W else ""))
    return L


def _payload(args: argparse.Namespace) -> dict:
    if args.payload:
        return json.loads(Path(args.payload).read_text(encoding="utf-8"))
    from px2_twin.twin.service import TwinService

    sv = TwinService()
    sv.warm(args.build)
    body = sv.timeline(args.build, bolt_gr=None if args.dry_fire else args.bolt_gr, dry_fire=args.dry_fire,
                       ea_kN=args.ea_kN, n=241, include_shapes=True, ringdown=True,
                       smooth=args.smooth)
    return json.loads(body)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--payload", help="a saved /api/twin/timeline answer (JSON)")
    ap.add_argument("--build", default="p2_pick")
    ap.add_argument("--bolt-gr", type=float, default=250.0)
    ap.add_argument("--ea-kN", type=float, default=300.0)
    ap.add_argument("--dry-fire", action="store_true")
    ap.add_argument("--smooth", action=argparse.BooleanOptionalAction, default=True,
                    help="ask the answer with smooth: true, as the viewer does (default on; --no-smooth = raw answer)")
    ap.add_argument("--mesh", default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--save-payload", default=None, help="also write the answer checked to this file")
    args = ap.parse_args(argv)
    p = _payload(args)
    if args.save_payload:
        Path(args.save_payload).write_text(json.dumps(p), encoding="utf-8", newline="\n")
    res = check(p, args.mesh)
    req = p.get("twin_request") or {}
    shot = "dry_fire" if req.get("dry_fire") else f"{req.get('bolt_gr', 'x')}gr"
    out = Path(args.out) if args.out else REPO / "audit_out" / "twin_motion" / f"{req.get('build', 'payload')}_{shot}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    for line in summary(res):
        print(line)
    print(f"full table: {out}")
    return 0 if not res["n_at_stage_change"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
