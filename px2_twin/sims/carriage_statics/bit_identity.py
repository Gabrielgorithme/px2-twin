"""STR-12: field-by-field comparison of carriage_statics (and the draw_force check rows) between two dumps.

    python -m px2_twin.sims.carriage_statics.bit_identity dump <out.json>
    python -m px2_twin.sims.carriage_statics.bit_identity compare <ref.json> <new.json>

`dump` runs draw_force then carriage_statics on every shipped preset and writes the full output of both, the
carriage_statics checks and the draw_force checks (draw_force's full output added in the STR-12 rework, which
adds draw_force `hook_points`). `compare` walks every field of the reference recursively
and reports each one that differs (exact equality, floats included), each field added by the new dump, and
each check row added. Fields STR-12 added are listed as "added", never compared against nothing.
"""

from __future__ import annotations

import json
import sys

PRESETS = ("frozen_2026_11_29", "cad_baseline", "asbuilt_2026_11_30", "asbuilt_2026_12_01",
           "frozen_cad_nut_z16", "trigger_v3_candidate", "asbuilt_2026_12_01_gabriel_limits")


def dump(path: str) -> None:
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.core.engine import load_preset
    from px2_twin.sims.carriage_statics.sim import SIM as CAR
    from px2_twin.sims.draw_force.sim import SIM as DRAW

    cad = load_snapshot()
    res = {}
    for p in PRESETS:
        d = load_preset(p)
        o, dch = DRAW.run(d, cad, {})
        c, cch = CAR.run(d, cad, {"draw_force": o})
        res[p] = dict(cs=c.model_dump(mode="json"), cs_checks=[k.model_dump(mode="json") for k in cch],
                      df_checks=[k.model_dump(mode="json") for k in dch], df=o.model_dump(mode="json"))
    with open(path, "w", encoding="utf-8") as f:
        json.dump(res, f, indent=0, sort_keys=True)


def _walk(a, b, path: str, diffs: list[str], counter: list[int]) -> None:
    if isinstance(a, dict) and isinstance(b, dict):
        for k in a:
            if k not in b:
                diffs.append(f"{path}.{k}: missing in new")
            else:
                _walk(a[k], b[k], f"{path}.{k}", diffs, counter)
        return
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            diffs.append(f"{path}: length {len(a)} -> {len(b)}")
        for i, (x, y) in enumerate(zip(a, b)):
            _walk(x, y, f"{path}[{i}]", diffs, counter)
        return
    counter[0] += 1
    if a != b or type(a) is not type(b):
        diffs.append(f"{path}: {a!r} -> {b!r}")


def compare(ref: dict, new: dict) -> dict:
    """Per preset: number of leaf values compared, differing fields, added fields, added/changed check rows."""
    out = {}
    for p, r in ref.items():
        n = new[p]
        diffs: list[str] = []
        cnt = [0]
        _walk(r["cs"], n["cs"], "cs", diffs, cnt)
        added = sorted(set(n["cs"]) - set(r["cs"]))
        df_added: list[str] = []
        if "df" in r and "df" in n:
            _walk(r["df"], n["df"], "df", diffs, cnt)
            df_added = sorted(set(n["df"]) - set(r["df"]))
        rows = {}
        for key in ("cs_checks", "df_checks"):
            rr = {c["id"]: c for c in r[key]}
            nn = {c["id"]: c for c in n[key]}
            for cid, c in rr.items():
                if cid not in nn:
                    diffs.append(f"{key}.{cid}: missing in new")
                    continue
                for fld in c:
                    cnt[0] += 1
                    if c[fld] != nn[cid][fld]:
                        diffs.append(f"{key}.{cid}.{fld}: {c[fld]!r} -> {nn[cid][fld]!r}")
            rows[key + "_added"] = [cid for cid in nn if cid not in rr]
        out[p] = dict(leaves_compared=cnt[0], differing=diffs, cs_fields_added=added, df_fields_added=df_added, **rows)
    return out


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[0] == "dump":
        dump(argv[1])
        return 0
    with open(argv[1], encoding="utf-8") as f:
        ref = json.load(f)
    with open(argv[2], encoding="utf-8") as f:
        new = json.load(f)
    res = compare(ref, new)
    for p, r in res.items():
        print(f"== {p}: {r['leaves_compared']} values compared, {len(r['differing'])} differ")
        for d in r["differing"]:
            print("   DIFF", d[:300])
        print("   cs fields added:", ", ".join(r["cs_fields_added"]))
        print("   df fields added:", ", ".join(r["df_fields_added"]))
        print("   carriage_statics rows added:", r["cs_checks_added"], " draw_force rows added:", r["df_checks_added"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
