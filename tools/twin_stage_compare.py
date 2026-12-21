"""Audit P-D (12-21): prove a staged twin build equals a monolithic one, field by field, before the switch goes on.

Runs, each in its own process with its own empty cache folder (no build-level hit, no engine node cache):
  A  monolithic   PX2_TWIN_STAGED_CACHE=0                      (the build as it has always been computed)
  B  staged cold  PX2_TWIN_STAGED_CACHE=1, stage folder empty   (stages computed, pickled, read back)
  C  staged warm  PX2_TWIN_STAGED_CACHE=1, B's stage folder     (stages read from the cache: the real gain)
and for the shot family cache (service._family):
  F1 family built and pickled (build loaded from A's cache), F2 family read from F1's pickle;
  each answers the build's default timeline and a 377 gr timeline on its own empty answers folder.

Compared: A vs B, A vs C (the whole TwinResult JSON, as the cache stores and the server serves it) and F1 vs F2 (the
timeline answers without their "cache" field). Integers, strings, booleans and None exactly; floats with
math.isclose(rel_tol=REL_TOL, abs_tol=ABS_TOL) and NaN equal to NaN; lists by length then item. Excluded: the
TwinResult's ``timings_ms`` (wall times, different in any two runs) and ``cache_hits``. Floats that are within the
tolerance but not bit-identical are counted and listed separately. Exit 0 only when nothing differs.

    python -m tools.twin_stage_compare                  # p2_sized (about 3 cold builds: ~45 min on a quiet PC)
    python -m tools.twin_stage_compare p2_sized p2_pick --out scratch/stage_compare

Then, if it passed, set build.STAGED_CACHE_DEFAULT = True (one line) and record the run's output in the commit.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[1]
REL_TOL = 1e-12
ABS_TOL = 1e-12
EXCLUDE_TOP = ("timings_ms", "cache_hits")


def diff(a: Any, b: Any, path: str = "", out: list[str] | None = None, inexact: list[str] | None = None) -> list[str]:
    """Every difference between two JSON values, as 'path: a != b' lines; ``inexact`` collects float paths that pass
    the tolerance without being bit-identical."""
    out = [] if out is None else out
    if isinstance(a, bool) or isinstance(b, bool) or a is None or b is None or isinstance(a, str) or isinstance(b, str):
        if type(a) is not type(b) or a != b:
            out.append(f"{path}: {a!r} != {b!r}")
    elif isinstance(a, (int, float)) and isinstance(b, (int, float)):
        if isinstance(a, int) and isinstance(b, int):
            if a != b:
                out.append(f"{path}: {a} != {b}")
        else:
            fa, fb = float(a), float(b)
            if math.isnan(fa) and math.isnan(fb):
                pass
            elif not math.isclose(fa, fb, rel_tol=REL_TOL, abs_tol=ABS_TOL):
                out.append(f"{path}: {fa!r} != {fb!r} (diff {fa - fb:.3g})")
            elif fa != fb and inexact is not None:
                inexact.append(f"{path}: {fa!r} vs {fb!r}")
    elif isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b), key=str):
            if k not in a or k not in b:
                out.append(f"{path}/{k}: only in {'first' if k in a else 'second'}")
            else:
                diff(a[k], b[k], f"{path}/{k}", out, inexact)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append(f"{path}: list length {len(a)} != {len(b)}")
        for i, (x, y) in enumerate(zip(a, b)):
            diff(x, y, f"{path}[{i}]", out, inexact)
    else:
        out.append(f"{path}: type {type(a).__name__} != {type(b).__name__}")
    return out


def _strip(res: dict) -> dict:
    return {k: v for k, v in res.items() if k not in EXCLUDE_TOP}


def child(mode: str, build: str, outfile: str) -> int:
    """One run in this process (the parent sets the environment). Writes the JSON to compare to ``outfile``."""
    from px2_twin.twin import build as B

    t0 = time.time()
    stages = B.CACHE_DIR / "stages"
    before = sorted(p.name for p in stages.glob("*.pkl")) if stages.is_dir() else []
    if mode in ("A", "B", "C"):
        assert B.STAGED_CACHE == (mode != "A"), f"switch not as asked for run {mode}"
        res = B.run_build(build, use_cache=(mode == "A"))  # A leaves the build in its folder for F1/F2
        data = json.loads(res.model_dump_json())
    else:
        from px2_twin.twin import service as S

        had = sorted(p.name for p in B.CACHE_DIR.glob(f"{build}_*_family_*.pkl"))
        svc = S.TwinService(answer_dir=Path(outfile).with_suffix(".answers"))
        svc.warm(build)
        data = {"had_family_pickle": had}
        for g, ring in ((None, False), (377, False), (377, True)):  # the run's own shot, one on the family, its ring-down
            ans = json.loads(svc.timeline(build=build, bolt_gr=g, ringdown=ring))
            ans.pop("cache", None)
            data[f"timeline_{g}_ring{int(ring)}"] = ans
    after = sorted(p.name for p in stages.glob("*.pkl")) if stages.is_dir() else []
    meta = {"mode": mode, "build": build, "seconds": round(time.time() - t0, 1), "stage_files_before": before,
            "stage_files_after": after}
    Path(outfile).write_text(json.dumps({"meta": meta, "data": data}), encoding="utf-8", newline="\n")
    print(json.dumps(meta), flush=True)
    return 0


def run_child(mode: str, build: str, cache: Path, outdir: Path, staged: bool) -> dict:
    env = {k: v for k, v in os.environ.items() if k not in ("PX2_TWIN_NODE_CACHE",)}
    env.update(PX2_TWIN_CACHE_DIR=str(cache), PX2_TWIN_STAGED_CACHE="1" if staged else "0", PX2_TWIN_WARM="0",
               PX2_TOY_WARM="0")
    cache.mkdir(parents=True, exist_ok=True)
    out = outdir / f"{build}_{mode}.json"
    print(f"--- {build} run {mode} (cache {cache}, staged {staged})", flush=True)
    r = subprocess.run([sys.executable, "-m", "tools.twin_stage_compare", "--child", mode, build, str(out)],
                       cwd=str(REPO), env=env)
    if r.returncode != 0:
        raise SystemExit(f"run {mode} of {build} failed with code {r.returncode}")
    return json.loads(out.read_text(encoding="utf-8"))


def report(name: str, a: Any, b: Any) -> int:
    inexact: list[str] = []
    d = diff(a, b, "", None, inexact)
    print(f"{name}: {len(d)} difference(s) beyond rel {REL_TOL:g} / abs {ABS_TOL:g}; "
          f"{len(inexact)} float(s) within it but not bit-identical")
    for line in d[:200]:
        print("   DIFF " + line)
    for line in inexact[:50]:
        print("   inexact " + line)
    return len(d)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("builds", nargs="*", default=["p2_sized"])
    ap.add_argument("--out", default=str(REPO / "scratch" / "stage_compare"))
    ap.add_argument("--child", nargs=3, metavar=("MODE", "BUILD", "OUTFILE"))
    a = ap.parse_args()
    if a.child:
        return child(*a.child)
    root = Path(a.out) / time.strftime("%Y%m%d_%H%M%S")
    bad = 0
    for build in a.builds:
        A = run_child("A", build, root / build / "mono", root, staged=False)
        B_ = run_child("B", build, root / build / "staged", root, staged=True)
        C = run_child("C", build, root / build / "staged", root, staged=True)
        hits = set(C["meta"]["stage_files_before"])
        print(f"{build}: stage files written by B: {len(B_['meta']['stage_files_after'])}; read by C: {len(hits)}; "
              f"seconds A {A['meta']['seconds']}, B {B_['meta']['seconds']}, C {C['meta']['seconds']}")
        if not hits:
            print("   FAIL: run C found no stage files (the staged path was not exercised)")
            bad += 1
        bad += report(f"{build} A (monolithic) vs B (staged, cold)", _strip(A["data"]), _strip(B_["data"]))
        bad += report(f"{build} A (monolithic) vs C (staged, from cache)", _strip(A["data"]), _strip(C["data"]))
        F1 = run_child("F1", build, root / build / "mono", root, staged=False)
        F2 = run_child("F2", build, root / build / "mono", root, staged=False)
        if F1["data"]["had_family_pickle"] or not F2["data"]["had_family_pickle"]:
            print("   FAIL: F1 should build the family and F2 read its pickle; pickles seen "
                  f"{F1['data']['had_family_pickle']} / {F2['data']['had_family_pickle']}")
            bad += 1
        f1 = {k: v for k, v in F1["data"].items() if k != "had_family_pickle"}
        f2 = {k: v for k, v in F2["data"].items() if k != "had_family_pickle"}
        bad += report(f"{build} F1 (family built) vs F2 (family from pickle)", f1, f2)
    print("PASS: staged equals monolithic" if not bad else f"FAIL: {bad} problem(s)")
    print(f"outputs in {root}")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
