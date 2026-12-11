"""tools/fe command line (see docs/fe/CALCULIX.md).

    python -m tools.fe solve CASE [--where winder|local] [--no-cache] [--background]
    python -m tools.fe map CASE --part NODE --load-case NAME --load "TEXT" [--source STUDY]
    python -m tools.fe export-all [--mesh-set NAME] [--manifest PATH] [--force]
    python -m tools.fe export-bc [--manifest PATH]   (GPU-3: add bc_regions to the exported field JSONs)
    python -m tools.fe describe [NODE]
    python -m tools.fe winder

CASE: a .json file holding the case dict, or "module:function" returning it (e.g. tools.fe.cases:cantilever).
Errors are one line on stderr and exit code 2.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .case import FEError, py_callable


def load_case(spec: str) -> dict:
    p = Path(spec)
    if p.suffix == ".json":
        if not p.exists():
            raise FEError(f"case file not found: {p}")
        return json.loads(p.read_text(encoding="utf-8"))
    if ":" in spec:
        c = py_callable(spec)()
        return c[0] if isinstance(c, tuple) else c     # tools.fe.cases return (case, closed form)
    raise FEError(f"CASE must be a .json file or module:function, not '{spec}'")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.fe")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("solve", "run", "map"):
        s = sub.add_parser(name)
        s.add_argument("case")
        s.add_argument("--where", default="winder", choices=["winder", "local"])
        s.add_argument("--timeout", type=float, default=3600.0)
        s.add_argument("--no-cache", action="store_true")
        s.add_argument("--background", action="store_true")
        if name == "map":
            s.add_argument("--part", required=True)
            s.add_argument("--load-case", required=True)
            s.add_argument("--load", required=True)
            s.add_argument("--source", default="")
            s.add_argument("--allowable", type=float, default=None)
    d = sub.add_parser("describe")
    d.add_argument("part", nargs="?")
    ea = sub.add_parser("export-all")
    ea.add_argument("--mesh-set", default=None)
    ea.add_argument("--manifest", default=None)
    ea.add_argument("--force", action="store_true")
    eb = sub.add_parser("export-bc")
    eb.add_argument("--manifest", default=None)
    sub.add_parser("winder")
    a = ap.parse_args(argv)
    from . import api, twin
    from .ccx import winder_ok
    try:
        if a.cmd == "describe":
            print(twin.describe(a.part))
        elif a.cmd == "export-all":
            res = twin.export_all(manifest_path=a.manifest, mesh_set=a.mesh_set, force=a.force)
            print(f"export-all [{res['mesh_set']}]: {len(res['exported'])} exported, {len(res['skipped'])} skipped")
        elif a.cmd == "export-bc":
            res = twin.export_bc(manifest_path=a.manifest)
            print(f"export-bc: {len(res['written'])} written, {len(res['unchanged'])} unchanged, {len(res['refused'])} refused")
            for x in res["refused"]:
                print("  refused:", x)
        elif a.cmd == "winder":
            print("Winder reachable" if winder_ok() else "Winder unreachable: check it is on and on the network")
        else:
            c = load_case(a.case)
            r = api.solve(c, where=a.where, cache=not a.no_cache, background=a.background and a.cmd != "run",
                          timeout_s=a.timeout)
            if a.cmd == "map" and r.get("status") == "ok":
                twin.map_to_twin(r, a.part, a.load_case, a.load, allowable=a.allowable, source=a.source)
    except FEError as e:
        print(f"FE error: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
