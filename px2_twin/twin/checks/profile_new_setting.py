"""SOLVE-PROF: profile where the ~9 seconds of a never-solved shot setting go.

Hand-run diagnostic script (not in the merge suite). Warms ``p2_pick`` on a private
``TwinService(answer_dir=<temp>, disk_cache=False)`` and verifies the real answer cache
(``scratch/twin_cache/answers``) is completely unchanged before and after.

Run:
    C:\\Users\\gabri\\.venvs\\px2-twin\\Scripts\\python.exe -m px2_twin.twin.checks.profile_new_setting
"""

from __future__ import annotations

import argparse
import cProfile
import contextlib
import functools
import gzip
import json
import os
import pstats
import statistics
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import psutil

from px2_twin.twin import service as svc_mod
from px2_twin.twin.service import ANSWER_DIR, DEFAULT_BUILD, TwinService

REPO = Path(__file__).resolve().parents[3]
DEFAULT_OUT = REPO / "docs" / "handoffs" / "solve_profile.json"
DEFAULT_BOLTS = (287, 288, 383)
CPROFILE_BOLTS = (291, 292, 385)
ABLATION_BOLT = 311


def _pc_load() -> dict[str, Any]:
    """Snapshot CPU, memory, and relevant active processes on the PC."""
    cpu_pct = psutil.cpu_percent(interval=0.5)
    vm = psutil.virtual_memory()
    interesting = ("python", "ccx", "calculix", "sldworks", "msedge", "chrome", "node", "claude", "gemini", "pytest")
    procs: list[dict[str, Any]] = []
    other_rss_mb = 0.0
    for proc in psutil.process_iter(["pid", "name", "cpu_times", "memory_info", "cmdline"]):
        try:
            info = proc.info
            name = (info.get("name") or "").strip()
            lname = name.lower()
            mem = info.get("memory_info")
            rss_mb = (mem.rss / (1024.0 * 1024.0)) if mem else 0.0
            if any(k in lname for k in interesting) or rss_mb >= 200.0:
                cmd = info.get("cmdline") or []
                cmd_s = " ".join(cmd)[:160]
                ct = info.get("cpu_times")
                cpu_s = round((ct.user + ct.system), 1) if ct else None
                procs.append({
                    "pid": info["pid"],
                    "name": name,
                    "rss_mb": round(rss_mb, 1),
                    "cpu_s": cpu_s,
                    "is_self": info["pid"] == os.getpid(),
                    "cmd": cmd_s,
                })
            else:
                other_rss_mb += rss_mb
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            continue
    procs.sort(key=lambda r: (-(r["rss_mb"] or 0.0), r["pid"]))
    return {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "cpu_count_logical": psutil.cpu_count(logical=True),
        "cpu_count_physical": psutil.cpu_count(logical=False),
        "cpu_percent": round(cpu_pct, 1),
        "mem_used_gb": round(vm.used / (1024.0**3), 2),
        "mem_total_gb": round(vm.total / (1024.0**3), 2),
        "mem_percent": round(vm.percent, 1),
        "active_workers": procs,
        "other_processes_rss_mb": round(other_rss_mb, 1),
    }


def _snapshot_dir(path: Path) -> list[dict[str, Any]] | None:
    """Capture sorted relative paths, byte sizes, and mtimes for a directory."""
    if not path.exists():
        return None
    out = []
    for p in sorted(path.rglob("*")):
        if p.is_file():
            st = p.stat()
            out.append({
                "rel": p.relative_to(path).as_posix(),
                "size": int(st.st_size),
                "mtime_ns": int(st.st_mtime_ns),
            })
    return out


class _JsonProxy:
    """Delegate json module attributes while routing dumps/loads through timed hooks."""

    def __init__(self, orig_json: Any, dumps_fn: Any, loads_fn: Any) -> None:
        self._orig = orig_json
        self.dumps = dumps_fn
        self.loads = loads_fn

    def __getattr__(self, name: str) -> Any:
        return getattr(self._orig, name)


class _StageProfiler:
    """Exclusive stack-based wall-clock stage profiler via temporary monkeypatching."""

    def __init__(self) -> None:
        self.acc: dict[str, float] = {}
        self.calls: dict[str, int] = {}
        self._stack: list[list[Any]] = []
        self._restores: list[tuple[Any, str, Any]] = []

    def _enter(self, stage: str) -> None:
        now = time.perf_counter()
        if self._stack:
            parent_stage, parent_t = self._stack[-1]
            self.acc[parent_stage] = self.acc.get(parent_stage, 0.0) + (now - parent_t)
        self._stack.append([stage, now])
        self.calls[stage] = self.calls.get(stage, 0) + 1

    def _exit(self) -> None:
        now = time.perf_counter()
        stage, t0 = self._stack.pop()
        self.acc[stage] = self.acc.get(stage, 0.0) + (now - t0)
        if self._stack:
            self._stack[-1][1] = now

    def _current(self) -> str | None:
        return self._stack[-1][0] if self._stack else None

    def _wrap_fn(self, stage_fn: Any, orig: Any) -> Any:
        @functools.wraps(orig)
        def wrapped(*args: Any, **kwargs: Any) -> Any:
            stage = stage_fn(self) if callable(stage_fn) else stage_fn
            if stage is None:
                return orig(*args, **kwargs)
            self._enter(stage)
            try:
                return orig(*args, **kwargs)
            finally:
                self._exit()

        return wrapped

    def _patch(self, obj: Any, attr: str, stage_fn: Any) -> None:
        orig = getattr(obj, attr)
        self._restores.append((obj, attr, orig))
        setattr(obj, attr, self._wrap_fn(stage_fn, orig))

    @contextlib.contextmanager
    def measure(self) -> Any:
        from px2_twin.core import cycle as cycle_mod
        from px2_twin.core import cycle_adapters as ca_mod
        from px2_twin.sims.shot_dynamics import losses as losses_mod
        from px2_twin.sims.shot_dynamics import model as model_mod
        from px2_twin.sims.shot_dynamics import ringdown as rd_mod
        from px2_twin.sims.shot_dynamics import sim as sd_sim_mod
        from px2_twin.twin import effort_timeline as eff_mod
        from px2_twin.twin import ring as ring_mod

        self.acc.clear()
        self.calls.clear()
        self._stack.clear()
        self._restores.clear()

        # Patch service.json first so dumps/loads inside service.py are timed accurately
        orig_json = svc_mod.json
        self._restores.append((svc_mod, "json", orig_json))
        timed_dumps = self._wrap_fn(
            lambda p: "json_dumps_body" if p._current() == "service_compute" else "effort_json_dumps",
            orig_json.dumps,
        )
        timed_loads = self._wrap_fn("effort_json_loads", orig_json.loads)
        svc_mod.json = _JsonProxy(orig_json, timed_dumps, timed_loads)

        try:
            self._patch(TwinService, "timeline", "service_other")
            self._patch(TwinService, "_compute", "service_compute")
            self._patch(sd_sim_mod, "rerun_shot", "shot_rerun_other")
            self._patch(model_mod, "simulate", "shot_simulate")
            self._patch(sd_sim_mod, "simulate", "shot_simulate")
            self._patch(
                sd_sim_mod,
                "timeline",
                lambda p: "ring_timeline" if any(s in ("ring_other", "ringdown") for s, _ in p._stack) else "shot_timeline",
            )
            self._patch(rd_mod, "ring_fields", "ring_fields_init")
            self._patch(ring_mod, "ring_fields", "ring_fields_init")
            self._patch(losses_mod, "simulate_losses", "ring_simulate")
            self._patch(rd_mod, "simulate_losses", "ring_simulate")
            self._patch(rd_mod, "ringdown", "ring_other")
            self._patch(ring_mod, "ringdown", "ring_other")
            self._patch(ca_mod.CycleModel, "from_result", "cycle_model_init")
            self._patch(ca_mod.CycleModel, "timeline", "timeline_assemble_other")
            self._patch(ca_mod.CycleModel, "sample", "timeline_uniform")
            self._patch(ca_mod.CycleModel, "_dense_shot", "timeline_dense_shot")
            self._patch(ca_mod.CycleModel, "native_samples", "timeline_native_events")
            # Attribute _smooth inside native_samples to timeline_native_events so native scan cost is clear
            self._patch(
                ca_mod.CycleModel,
                "_smooth",
                lambda p: None if any(s == "timeline_native_events" for s, _ in p._stack) else "timeline_smooth",
            )
            self._patch(ca_mod.CycleModel, "_seams", "timeline_seams")
            self._patch(ca_mod.CycleModel, "parts", "timeline_parts_points")
            self._patch(ca_mod.CycleModel, "_point_results", "timeline_parts_points")
            self._patch(cycle_mod.CycleTimeline, "model_dump", "model_dump")
            self._patch(eff_mod, "effort_block", "effort_block")

            yield self
        finally:
            for obj, attr, orig in reversed(self._restores):
                setattr(obj, attr, orig)
            self._restores.clear()


def _solve_timed(
    svc: TwinService,
    build: str,
    bolt_gr: float | None,
    ea_kN: float,
    *,
    n: int | None = 241,
    include_shapes: bool = True,
    effort: bool = True,
    ringdown: bool = True,
    smooth: bool = True,
    profile_stages: bool = True,
) -> tuple[dict[str, Any], str]:
    """Run one TwinService.timeline call and measure wall, CPU, stages, and payload sizes."""
    prof = _StageProfiler()
    t_wall0 = time.perf_counter()
    t_cpu0 = time.process_time()
    if profile_stages:
        with prof.measure():
            body = svc.timeline(
                build=build,
                bolt_gr=bolt_gr,
                dry_fire=bolt_gr is None,
                ea_kN=ea_kN,
                n=n,
                include_shapes=include_shapes,
                effort=effort,
                ringdown=ringdown,
                smooth=smooth,
            )
    else:
        body = svc.timeline(
            build=build,
            bolt_gr=bolt_gr,
            dry_fire=bolt_gr is None,
            ea_kN=ea_kN,
            n=n,
            include_shapes=include_shapes,
            effort=effort,
            ringdown=ringdown,
            smooth=smooth,
        )
    wall_s = time.perf_counter() - t_wall0
    cpu_s = time.process_time() - t_cpu0

    raw_bytes = len(body.encode("utf-8"))
    t_gz0 = time.perf_counter()
    gz_bytes = len(gzip.compress(body.encode("utf-8"), compresslevel=6))
    gz_s = time.perf_counter() - t_gz0

    parsed = json.loads(body)
    cache_status = (parsed.get("cache") or {}).get("status")
    n_samples = len(parsed.get("samples") or [])

    stages_s = {k: round(v, 5) for k, v in prof.acc.items()} if profile_stages else {}
    # Combine service_compute + service_other into service_other for clean display while keeping exact sum
    if "service_compute" in stages_s:
        stages_s["service_other"] = round(stages_s.get("service_other", 0.0) + stages_s.pop("service_compute"), 5)
    stages_sum_s = sum(stages_s.values()) if stages_s else 0.0
    unaccounted_pct = ((wall_s - stages_sum_s) / wall_s * 100.0) if (profile_stages and wall_s > 0) else None

    rec = {
        "bolt_gr": bolt_gr,
        "ea_kN": ea_kN,
        "n": n,
        "include_shapes": include_shapes,
        "effort": effort,
        "ringdown": ringdown,
        "smooth": smooth,
        "wall_s": round(wall_s, 4),
        "cpu_s": round(cpu_s, 4),
        "cpu_wall_ratio": round(cpu_s / wall_s, 3) if wall_s > 0 else None,
        "stages_s": stages_s,
        "stages_calls": dict(prof.calls) if profile_stages else {},
        "stages_sum_s": round(stages_sum_s, 4) if profile_stages else None,
        "unaccounted_pct": round(unaccounted_pct, 3) if unaccounted_pct is not None else None,
        "n_samples": n_samples,
        "raw_bytes": raw_bytes,
        "gzip6_bytes": gz_bytes,
        "gzip6_s": round(gz_s, 4),
        "cache_status": cache_status,
    }
    return rec, body


def _cprofile_one(svc: TwinService, build: str, bolt_gr: float, ea_kN: float) -> dict[str, Any]:
    """Run one cold setting under cProfile and extract top functions by tottime and cumtime."""
    pr = cProfile.Profile()
    t0 = time.perf_counter()
    c0 = time.process_time()
    pr.enable()
    body = svc.timeline(
        build=build,
        bolt_gr=bolt_gr,
        dry_fire=False,
        ea_kN=ea_kN,
        n=241,
        include_shapes=True,
        effort=True,
        ringdown=True,
        smooth=True,
    )
    pr.disable()
    wall_s = time.perf_counter() - t0
    cpu_s = time.process_time() - c0

    ps = pstats.Stats(pr)
    entries = []
    for (filename, lineno, funcname), (cc, nc, tt, ct, _callers) in ps.stats.items():
        rel = filename
        try:
            rel = Path(filename).resolve().relative_to(REPO.resolve()).as_posix()
        except Exception:
            rel = filename
        entries.append({
            "file": rel,
            "line": lineno,
            "func": funcname,
            "prim_calls": cc,
            "ncalls": nc,
            "tottime_s": round(tt, 4),
            "cumtime_s": round(ct, 4),
            "pct_tottime": round(100.0 * tt / wall_s, 2) if wall_s > 0 else 0.0,
            "pct_cumtime": round(100.0 * ct / wall_s, 2) if wall_s > 0 else 0.0,
        })

    by_tot = sorted(entries, key=lambda e: -e["tottime_s"])[:35]
    by_cum = sorted(entries, key=lambda e: -e["cumtime_s"])[:35]
    parsed = json.loads(body)
    return {
        "bolt_gr": bolt_gr,
        "ea_kN": ea_kN,
        "wall_s": round(wall_s, 4),
        "cpu_s": round(cpu_s, 4),
        "n_samples": len(parsed.get("samples") or []),
        "raw_bytes": len(body.encode("utf-8")),
        "top_tottime": by_tot,
        "top_cumtime": by_cum,
    }


def _json_sizes(obj: Any) -> tuple[int, int]:
    b = json.dumps(obj, separators=(",", ":"), allow_nan=False).encode("utf-8")
    return len(b), len(gzip.compress(b, compresslevel=6))


def _answer_breakdown(body: str) -> dict[str, Any]:
    """Break down the payload JSON size by top-level key, phase, sample field, shape, and effort."""
    data = json.loads(body)
    total_raw = len(body.encode("utf-8"))
    total_gz = len(gzip.compress(body.encode("utf-8"), compresslevel=6))

    top_level: dict[str, dict[str, Any]] = {}
    for k, v in data.items():
        r, g = _json_sizes(v)
        top_level[k] = {"raw_bytes": r, "gzip6_bytes": g, "pct_raw": round(100.0 * r / total_raw, 2)}

    samples = data["samples"]
    phase_groups = {
        "pre_launch": [s for s in samples if s["phase"] not in ("launch", "after_shot")],
        "launch": [s for s in samples if s["phase"] == "launch"],
        "after_shot": [s for s in samples if s["phase"] == "after_shot" and s["segment"] != "ring_down"],
        "ring_down": [s for s in samples if s["segment"] == "ring_down"],
    }
    by_phase = {}
    for name, grp in phase_groups.items():
        r, g = _json_sizes(grp)
        by_phase[name] = {"count": len(grp), "raw_bytes": r, "gzip6_bytes": g, "pct_raw": round(100.0 * r / total_raw, 2)}

    sample_fields = ("shapes", "scalars", "poses", "forces", "contacts", "line_contacts", "notes", "missing")
    by_sample_field = {}
    for fld in sample_fields:
        r, g = _json_sizes([s.get(fld) for s in samples])
        by_sample_field[fld] = {"raw_bytes": r, "gzip6_bytes": g, "pct_raw": round(100.0 * r / total_raw, 2)}
    meta_only = [{k: v for k, v in s.items() if k not in sample_fields} for s in samples]
    r_meta, g_meta = _json_sizes(meta_only)
    by_sample_field["sample_meta"] = {"raw_bytes": r_meta, "gzip6_bytes": g_meta, "pct_raw": round(100.0 * r_meta / total_raw, 2)}

    # Breakdown inside shapes
    shape_keys = sorted({k for s in samples for k in (s.get("shapes") or {})})
    by_shape_key = {}
    for sk in shape_keys:
        vals = [s["shapes"][sk] for s in samples if sk in (s.get("shapes") or {})]
        r, g = _json_sizes(vals)
        by_shape_key[sk] = {"sample_count": len(vals), "raw_bytes": r, "gzip6_bytes": g}
    pts_only = [[v.get("points_B") for v in (s.get("shapes") or {}).values()] for s in samples]
    r_pts, g_pts = _json_sizes(pts_only)
    shapes_raw = by_sample_field["shapes"]["raw_bytes"]
    shapes_detail = {
        "points_B_only_raw": r_pts,
        "points_B_only_gz": g_pts,
        "metadata_strings_raw": shapes_raw - r_pts,
        "by_key": by_shape_key,
    }

    # Breakdown inside scalars (value vs metadata strings)
    scalars_vals_only = [
        {k: v.get("value") for k, v in (s.get("scalars") or {}).items()}
        for s in samples
    ]
    r_sval, _ = _json_sizes(scalars_vals_only)
    scalars_detail = {
        "values_only_raw": r_sval,
        "metadata_strings_raw": by_sample_field["scalars"]["raw_bytes"] - r_sval,
    }

    # Breakdown inside effort
    eff = data.get("effort") or {}
    effort_detail = {}
    for k, v in eff.items():
        r, g = _json_sizes(v)
        effort_detail[k] = {"raw_bytes": r, "gzip6_bytes": g, "pct_effort": round(100.0 * r / max(1, top_level["effort"]["raw_bytes"]), 2)}

    return {
        "total_raw_bytes": total_raw,
        "total_gzip6_bytes": total_gz,
        "n_samples": len(samples),
        "top_level": top_level,
        "samples_by_phase": by_phase,
        "samples_by_field": by_sample_field,
        "shapes_detail": shapes_detail,
        "scalars_detail": scalars_detail,
        "effort_detail": effort_detail,
    }


def _run_ablation(svc: TwinService, build: str, bolt_gr: float = ABLATION_BOLT) -> list[dict[str, Any]]:
    """Measure isolated flag ablations plus workstation dense & FE scale requests."""
    b = svc._builds[build]

    def clear_setting() -> None:
        svc._answers.clear()
        svc._efforts.clear()
        b.ring.clear()

    variants = [
        ("full_page", bolt_gr, 300.0, dict(n=241, include_shapes=True, effort=True, ringdown=True, smooth=True)),
        ("no_effort", bolt_gr, 300.0, dict(n=241, include_shapes=True, effort=False, ringdown=True, smooth=True)),
        ("no_shapes", bolt_gr, 300.0, dict(n=241, include_shapes=False, effort=True, ringdown=True, smooth=True)),
        ("no_smooth", bolt_gr, 300.0, dict(n=241, include_shapes=True, effort=True, ringdown=True, smooth=False)),
        ("no_ringdown", bolt_gr, 300.0, dict(n=241, include_shapes=True, effort=True, ringdown=False, smooth=True)),
        ("minimal", bolt_gr, 300.0, dict(n=241, include_shapes=False, effort=False, ringdown=False, smooth=False)),
    ]
    out: list[dict[str, Any]] = []
    for label, g, ea, kw in variants:
        clear_setting()
        rec, _ = _solve_timed(svc, build, g, ea, **kw)
        rec["variant"] = label
        out.append(rec)

    # Workstation dense request (workstation.js:379) fired after full_page (ringdown already in b.ring, answer not cached for n=None)
    clear_setting()
    _solve_timed(svc, build, bolt_gr, 300.0, n=241, include_shapes=True, effort=True, ringdown=True, smooth=True, profile_stages=False)
    rec_ws, _ = _solve_timed(svc, build, bolt_gr, 300.0, n=None, include_shapes=False, effort=False, ringdown=True, smooth=False)
    rec_ws["variant"] = "ws_dense_warm_ring"
    out.append(rec_ws)

    # FE scale extra request (server.py:316) fired after full_page (before FE-LIVE)
    clear_setting()
    _solve_timed(svc, build, bolt_gr, 300.0, n=241, include_shapes=True, effort=True, ringdown=True, smooth=True, profile_stages=False)
    from px2_twin.twin.fe_fields import compute_fe_scales

    t0 = time.perf_counter()
    c0 = time.process_time()
    rec_fe_tl, fe_body = _solve_timed(svc, build, bolt_gr, 300.0, n=241, include_shapes=False, effort=False, ringdown=True, smooth=True)
    fe_parsed = json.loads(fe_body)
    fe_scales = compute_fe_scales(fe_parsed, include_samples=True, build=build)
    fe_json = json.dumps(fe_scales, separators=(",", ":"), allow_nan=False)
    fe_wall = time.perf_counter() - t0
    fe_cpu = time.process_time() - c0
    rec_fe_tl["variant"] = "fe_scale_extra_req"
    rec_fe_tl["wall_s"] = round(fe_wall, 4)
    rec_fe_tl["cpu_s"] = round(fe_cpu, 4)
    rec_fe_tl["fe_scales_raw_bytes"] = len(fe_json.encode("utf-8"))
    rec_fe_tl["fe_scales_gzip6_bytes"] = len(gzip.compress(fe_json.encode("utf-8"), compresslevel=6))
    rec_fe_tl["fe_n_fields"] = len(fe_scales.get("fields") or {})
    out.append(rec_fe_tl)

    # EA change to 1200 kN (never-warmed EA: fields + ring_fields + dry_fire + bolt + ringdown)
    clear_setting()
    rec_ea, _ = _solve_timed(svc, build, bolt_gr, 1200.0, n=241, include_shapes=True, effort=True, ringdown=True, smooth=True)
    rec_ea["variant"] = "ea_change_1200"
    out.append(rec_ea)

    return out


def _summarize_stages(runs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    keys = sorted({k for r in runs for k in r["stages_s"]})
    med_wall = statistics.median(r["wall_s"] for r in runs)
    rows = []
    for k in keys:
        vals = [r["stages_s"].get(k, 0.0) for r in runs]
        med = statistics.median(vals)
        rows.append({
            "stage": k,
            "values_s": [round(v, 4) for v in vals],
            "median_s": round(med, 4),
            "pct_of_median_wall": round(100.0 * med / med_wall, 2) if med_wall > 0 else 0.0,
        })
    rows.sort(key=lambda r: -r["median_s"])
    return rows


def _print_report(report: dict[str, Any]) -> None:
    print(f"\n=== SOLVE-PROF ({report['build']}, EA {report['ea_kN']} kN) ===")
    ld = report["pc_load_before"]
    print(f"PC load before: CPU {ld['cpu_percent']}% ({ld['cpu_count_logical']} logical), "
          f"RAM {ld['mem_used_gb']}/{ld['mem_total_gb']} GB ({ld['mem_percent']}%), "
          f"active workers: {len(ld['active_workers'])}")
    print(f"Warm build: {report['warm']['wall_s']:.2f} s wall, {report['warm']['cpu_s']:.2f} s CPU")

    print("\n--- Pass A: Three never-cached settings (stage timers, unprofiled) ---")
    for r in report["pass_a_runs"]:
        print(f"  {r['bolt_gr']} gr: wall {r['wall_s']:.3f} s, cpu {r['cpu_s']:.3f} s "
              f"(cpu/wall {r['cpu_wall_ratio']:.2f}), sum {r['stages_sum_s']:.3f} s "
              f"(unaccounted {r['unaccounted_pct']:+.2f}%), {r['n_samples']} samples, "
              f"{r['raw_bytes']/1e6:.2f} MB raw / {r['gzip6_bytes']/1e3:.1f} kB gz")

    print("\n--- Stage breakdown (median of 3 runs) ---")
    print(f"{'Stage':<26} {'Median s':>9} {'% wall':>8}  Runs (s)")
    for row in report["stage_summary"]:
        vs = ", ".join(f"{v:.3f}" for v in row["values_s"])
        print(f"{row['stage']:<26} {row['median_s']:>9.4f} {row['pct_of_median_wall']:>7.1f}%  [{vs}]")

    if report.get("pass_b_cprofile"):
        print("\n--- Pass B: cProfile top functions by cumtime (first run) ---")
        cp0 = report["pass_b_cprofile"][0]
        print(f"  {cp0['bolt_gr']} gr under cProfile: wall {cp0['wall_s']:.3f} s, cpu {cp0['cpu_s']:.3f} s")
        for fn in cp0["top_cumtime"][:15]:
            print(f"  {fn['pct_cumtime']:5.1f}% cum ({fn['cumtime_s']:.3f}s) | {fn['pct_tottime']:5.1f}% self | "
                  f"ncalls {fn['ncalls']:<7} | {fn['file']}:{fn['line']}({fn['func']})")

    if report.get("answer_breakdown"):
        ab = report["answer_breakdown"]
        print(f"\n--- Answer breakdown ({ab['n_samples']} samples, {ab['total_raw_bytes']/1e6:.2f} MB raw, "
              f"{ab['total_gzip6_bytes']/1e3:.1f} kB gz) ---")
        for k, v in sorted(ab["top_level"].items(), key=lambda kv: -kv[1]["raw_bytes"]):
            if v["raw_bytes"] >= 1000:
                print(f"  top[{k:<14}] {v['raw_bytes']/1e3:8.1f} kB raw ({v['pct_raw']:5.1f}%), {v['gzip6_bytes']/1e3:6.1f} kB gz")
        for k, v in sorted(ab["samples_by_field"].items(), key=lambda kv: -kv[1]["raw_bytes"]):
            print(f"  sample.{k:<13} {v['raw_bytes']/1e3:8.1f} kB raw ({v['pct_raw']:5.1f}%), {v['gzip6_bytes']/1e3:6.1f} kB gz")

    if report.get("ablation"):
        print("\n--- Flag & request ablation (311 gr) ---")
        for r in report["ablation"]:
            print(f"  {r['variant']:<20} wall {r['wall_s']:6.3f} s, cpu {r['cpu_s']:6.3f} s, "
                  f"{r['n_samples']:>4} samples, {r['raw_bytes']/1e6:6.2f} MB raw / {r['gzip6_bytes']/1e3:7.1f} kB gz")

    ac = report["answer_cache"]
    print(f"\nAnswer cache unchanged: {ac['unchanged']} ({ac['count_before']} -> {ac['count_after']} files)")


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="SOLVE-PROF: profile never-solved twin shot settings")
    ap.add_argument("--build", default=DEFAULT_BUILD)
    ap.add_argument("--ea", type=float, default=300.0)
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--skip-ablation", action="store_true")
    ap.add_argument("--skip-cprofile", action="store_true")
    args = ap.parse_args()

    cache_before = _snapshot_dir(ANSWER_DIR)
    load_before = _pc_load()

    with tempfile.TemporaryDirectory(prefix="px2_solve_prof_") as tmp_dir:
        svc = TwinService(answer_dir=Path(tmp_dir), disk_cache=False)

        tw0 = time.perf_counter()
        cw0 = time.process_time()
        svc.warm(args.build)
        warm_info = {
            "wall_s": round(time.perf_counter() - tw0, 4),
            "cpu_s": round(time.process_time() - cw0, 4),
        }

        pass_a: list[dict[str, Any]] = []
        first_body = ""
        for idx, g in enumerate(DEFAULT_BOLTS):
            rec, body = _solve_timed(svc, args.build, float(g), args.ea)
            if rec["cache_status"] != "computed":
                raise RuntimeError(f"Expected computed for {g} gr, got {rec['cache_status']}")
            pass_a.append(rec)
            if idx == 0:
                first_body = body

        load_mid = _pc_load()

        pass_b: list[dict[str, Any]] = []
        if not args.skip_cprofile:
            for g in CPROFILE_BOLTS:
                pass_b.append(_cprofile_one(svc, args.build, float(g), args.ea))

        breakdown = _answer_breakdown(first_body)
        ablation = [] if args.skip_ablation else _run_ablation(svc, args.build, ABLATION_BOLT)
        load_after = _pc_load()

    cache_after = _snapshot_dir(ANSWER_DIR)
    unchanged = cache_before == cache_after
    if not unchanged:
        raise RuntimeError(f"Real answer cache changed! before={len(cache_before or [])}, after={len(cache_after or [])}")

    med_a_wall = statistics.median(r["wall_s"] for r in pass_a)
    med_b_wall = statistics.median(r["wall_s"] for r in pass_b) if pass_b else None
    report = {
        "build": args.build,
        "ea_kN": args.ea,
        "pc_load_before": load_before,
        "pc_load_mid": load_mid,
        "pc_load_after": load_after,
        "warm": warm_info,
        "pass_a_runs": pass_a,
        "stage_summary": _summarize_stages(pass_a),
        "pass_b_cprofile": pass_b,
        "cprofile_overhead_ratio": round(med_b_wall / med_a_wall, 3) if (med_b_wall and med_a_wall > 0) else None,
        "answer_breakdown": breakdown,
        "ablation": ablation,
        "answer_cache": {
            "path": str(ANSWER_DIR),
            "unchanged": unchanged,
            "count_before": len(cache_before or []),
            "count_after": len(cache_after or []),
        },
    }

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
    _print_report(report)
    print(f"Wrote {args.out}")


if __name__ == "__main__":
    main()
