"""FE-LIVE reference code: a changed setting arrives in one fast answer.

Written and run by the coordinator on 2026-12-06 against the live twin server (build p2_pick, 372 samples) with 15
generated FE fields (12 single-load, 3 multi-load). Copy the functions; the numbers of the run are at the bottom.

What was measured on today's code, an already-solved setting, PC, two FE workers busy:
  the page waits 525 ms for the shot answer: about 400 ms of it is the web server compressing the same 9.9 MB of
    JSON again at every request (the plain answer takes 81 ms);
  then POST /api/fe_fields/scale: 207 ms with 2 fields, of which 135 ms is parsing the 5 MB cached answer again;
    with 15 fields its answer is 1,015 kB and the per-sample evaluation 80 ms, every call.
The three functions below remove all of it for a setting seen before:
  transpose()/expand()   the per-sample list of one field as columns, lossless (15 fields: 1,015 kB -> see below)
  fields_signature()     one cheap key for "the FE field files are the same as last time"
  gz_hit_body()          the answer compressed once and kept, sent as it is afterwards

Run:  PYTHONPATH=<repo> python docs/fe/twin_gpu/fe_live_reference.py <scratch folder>   (needs the twin server on 8791)
"""

from __future__ import annotations

import gzip
import hashlib
import json
from pathlib import Path
from typing import Any


# ---------------------------------------------------------------------------------------------------------------
# 1. Lossless transpose of a list of flat dicts (the "samples" list of one field in compute_fe_scales' answer)
# ---------------------------------------------------------------------------------------------------------------
def transpose(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """rows -> {"n", "keys", "const", "cols", "dict"}; expand() gives the same rows back, key order included.

    A key missing from a row is not the same as a key holding None, so missing is stored as the marker below (it
    never occurs as a real value). A key whose value is the same in every row goes to "const"; other keys go to
    "cols" (one list of n values). A column of strings is stored as indices into "dict"[key]."""
    n = len(rows)
    keys: list[str] = []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    const: dict[str, Any] = {}
    cols: dict[str, list[Any]] = {}
    dic: dict[str, list[str]] = {}
    for k in keys:
        col = [r.get(k, MISSING) for r in rows]
        if all(_same(v, col[0]) for v in col):
            const[k] = col[0]
        elif all(isinstance(v, str) for v in col):
            names: list[str] = []
            index: dict[str, int] = {}
            idx = []
            for v in col:
                if v not in index:
                    index[v] = len(names)
                    names.append(v)
                idx.append(index[v])
            dic[k] = names
            cols[k] = idx
        else:
            cols[k] = col
    return {"n": n, "keys": keys, "const": const, "cols": cols, "dict": dic}


MISSING = "\u0000missing"


def _same(a: Any, b: Any) -> bool:
    return type(a) is type(b) and a == b  # 1 and 1.0 and True stay different: the JSON text must come back equal


def expand(block: dict[str, Any]) -> list[dict[str, Any]]:
    """The inverse of transpose(). The page has the same ten lines in JavaScript (expandScales, see the spec)."""
    out = []
    for i in range(block["n"]):
        row = {}
        for k in block["keys"]:
            if k in block["const"]:
                v = block["const"][k]
            else:
                v = block["cols"][k][i]
                if k in block["dict"]:
                    v = block["dict"][k][v]
            if v != MISSING:
                row[k] = v
        out.append(row)
    return out


def compact_scales(full: dict[str, Any]) -> dict[str, Any]:
    """compute_fe_scales(payload, include_samples=True) -> the block that rides in the shot answer as "fe_scales".

    Nothing is evaluated here: the numbers are the ones compute_fe_scales made, so a later change to
    evaluate_field_scale (GPU-2's true multi-load peak) needs no change in this function or in the page."""
    return {
        "format": "px2.fe_scales", "version": "1.0",
        "mesh_set": full["mesh_set"], "glb_sha256": full["glb_sha256"], "n_samples": full["n_samples"],
        "fields": {fid: {"peak": e["peak"], "samples_t": transpose(e["samples"])} for fid, e in full["fields"].items()},
    }


def expand_scales(block: dict[str, Any]) -> dict[str, Any]:
    """Back to the shape the page already reads: fields[id] = {"peak", "samples": [...]}."""
    return {
        "mesh_set": block["mesh_set"], "glb_sha256": block["glb_sha256"], "n_samples": block["n_samples"],
        "fields": {fid: {"peak": e["peak"], "samples": expand(e["samples_t"])} for fid, e in block["fields"].items()},
    }


# ---------------------------------------------------------------------------------------------------------------
# 2. "Are the FE field files the same as last time?" in one short string
# ---------------------------------------------------------------------------------------------------------------
def fields_signature(base_dir: Path, glb_sha256: str | None) -> str:
    """Changes when any field .json under base_dir is added, removed or rewritten, or the active mesh set changes.

    Only file names, sizes and modification times are read (no file is opened): 45 files take well under 5 ms."""
    h = hashlib.sha1(str(glb_sha256).encode())
    base = Path(base_dir)
    if base.is_dir():
        for part_dir in sorted(base.iterdir()):
            if not part_dir.is_dir() or part_dir.name.startswith(("_", ".")):
                continue
            for jp in sorted(part_dir.glob("*.json")):
                if jp.name.startswith(("_", ".")):
                    continue
                st = jp.stat()
                h.update(f"{part_dir.name}/{jp.name}|{st.st_size}|{st.st_mtime_ns};".encode())
    return h.hexdigest()[:16]


# ---------------------------------------------------------------------------------------------------------------
# 3. The answer compressed once
# ---------------------------------------------------------------------------------------------------------------
def gz_hit_body(body_without_cache: str, key: str) -> bytes:
    """The bytes to keep in memory per (request key, effort, fe signature) and send as they are on every later hit.

    `body_without_cache` is the answer JSON ending in "}" with the effort and fe_scales blocks already spliced in
    and without the "cache" field. The "cache" field of a kept answer is by definition a memory hit."""
    cache = {"status": "hit (memory)", "seconds": 0.0, "key": key}
    text = body_without_cache[:-1] + ',"cache":' + json.dumps(cache) + "}"
    return gzip.compress(text.encode("utf-8"), compresslevel=6)


# The splice in TwinService.timeline (px2_twin/twin/service.py), written out so nobody has to invent it. `fe` is a
# new keyword of timeline(), default False. Lines marked NEW are new, the others exist today.
SERVICE_PATCH = '''
        # --- in __init__ ---------------------------------------------------------------------------------------
        self._fe_scales: dict[str, str] = {}   # NEW request key -> compact FE scale block JSON, for self._fe_sig
        self._fe_sig: str | None = None        # NEW the field-set signature those blocks belong to
        self._gz: dict[tuple, bytes] = {}      # NEW (request key, effort, fe signature or None) -> gz_hit_body

        # --- in timeline(), after the answer `body` is known (memory, disk or computed) --------------------------
        parsed = None                                                           # NEW parse the 5-10 MB body once
        eff = fs = sig = None
        if fe:                                                                  # NEW block, before the effort block
            from px2_twin.twin.fe_fields import FE_FIELDS_DIR, active_mesh_info, compact_scales, compute_fe_scales, fields_signature
            sig = fields_signature(FE_FIELDS_DIR, active_mesh_info(build=build)["glb_sha256"])
            if sig != self._fe_sig:
                self._fe_scales.clear()
                self._gz = {k: v for k, v in self._gz.items() if k[2] is None}
                self._fe_sig = sig
            fs = self._fe_scales.get(key)
            if fs is None:
                parsed = json.loads(body)
                fs = json.dumps(compact_scales(compute_fe_scales(parsed, build=build)), separators=(",", ":"), allow_nan=False)
                self._fe_scales[key] = fs
        if effort:
            eff = self._efforts.get(key)
            if eff is None:
                from px2_twin.twin.effort_timeline import effort_block
                parsed = parsed if parsed is not None else json.loads(body)     # CHANGED: reuse the parse
                eff = json.dumps(effort_block(parsed), separators=(",", ":"), allow_nan=False)
                self._efforts[key] = eff
            body = body[:-1] + ',"effort":' + eff + "}"
        if fe:
            body = body[:-1] + ',"fe_scales":' + fs + "}"                       # NEW
        # `body` has no "cache" field yet. New method timeline_gz() does the same up to here, then:
        #     gk = (key, effort, sig)
        #     gz = self._gz.get(gk)
        #     if gz is None and status.startswith("hit"):
        #         gz = self._gz[gk] = gz_hit_body(body, key)
        #     return gz            # None on the request that computed the answer: the caller sends the plain text
'''

# The endpoint (px2_twin/api/server.py): send the kept bytes when the browser accepts gzip. Starlette's
# GZipMiddleware leaves a response alone when it already carries Content-Encoding (checked below).
ENDPOINT_PATCH = '''
    if "gzip" in request.headers.get("accept-encoding", ""):
        gz = SERVICE.timeline_gz(...same arguments...)
        if gz is not None:
            return Response(content=gz, media_type="application/json",
                            headers={"Content-Encoding": "gzip", "Vary": "Accept-Encoding"})
    body = SERVICE.timeline(...)            # as today
    return Response(content=body, media_type="application/json")
'''


# ---------------------------------------------------------------------------------------------------------------
# Self-test (the run whose numbers are quoted in the spec)
# ---------------------------------------------------------------------------------------------------------------
if __name__ == "__main__":
    import shutil
    import statistics as st
    import sys
    import time
    import urllib.request

    sys.stdout.reconfigure(encoding="utf-8")
    scratch = Path(sys.argv[1])
    from px2_twin.twin import fe_fields as F
    from px2_twin.twin.effort_timeline import sample_loads

    def post(url, body, gz=False):
        h = {"Content-Type": "application/json"}
        if gz:
            h["Accept-Encoding"] = "gzip"
        r = urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:8791" + url, data=json.dumps(body).encode(), headers=h))
        return r.read()

    def T(f, n=5):
        ts = []
        for _ in range(n):
            t0 = time.perf_counter()
            f()
            ts.append((time.perf_counter() - t0) * 1e3)
        return round(st.median(ts), 2)

    req = {"build": "p2_pick", "bolt_gr": 250, "dry_fire": False, "ea_kN": 300, "n": 241, "ringdown": True, "smooth": True,
           "include_shapes": True, "effort": True}
    raw = post("/api/twin/timeline", req)
    payload = json.loads(raw)
    chans = sorted({c for s in payload["samples"] for c in sample_loads(s)})

    # 15 generated fields from the real demo field's metadata: 9 like the real one (linear + ratio check), one whose
    # reference load makes it pass yield, one nonlinear, one v1.0 (no scaling block), 3 multi-load with 3 bases
    meta0 = json.loads((F.FE_FIELDS_DIR / "SliderBody_MidPlateV2" / "L1_cocking_MID_BR_pick_7075.json").read_text(encoding="utf-8"))
    base = scratch / "fields15"
    if base.exists():
        shutil.rmtree(base)
    for i in range(15):
        m = json.loads(json.dumps(meta0))
        m["part"] = f"Part{i:02d}#1"
        if i < 3:
            m["scaling"] = {"mode": "superposition", "valid_u_max": 1.0,
                            "basis": [{"channel": chans[(3 * i + k) % len(chans)], "ref_load_N": 400.0 + 100 * k} for k in range(3)]}
        elif i == 3:
            m["scaling"]["ref_load_N"] = 20.0
        elif i == 4:
            m["scales_linearly"] = False
        elif i == 5:
            m.pop("scaling")
        else:
            m["scaling"]["channel"] = chans[i % len(chans)]
            m["scaling"]["ratio_check"]["other_channel"] = chans[(i + 5) % len(chans)]
        d = base / f"Part{i:02d}"
        d.mkdir(parents=True)
        (d / "case.json").write_text(json.dumps(m), encoding="utf-8")

    full = F.compute_fe_scales(payload, build="p2_pick", base_dir=base)
    block = compact_scales(full)
    back = expand_scales(block)
    full_txt = json.dumps({k: full[k] for k in ("mesh_set", "glb_sha256", "n_samples", "fields")}, sort_keys=False)
    back_txt = json.dumps(back, sort_keys=False)
    statuses = sorted({s["status"] for e in full["fields"].values() for s in e["samples"]})
    out: dict[str, Any] = {
        "n_samples": full["n_samples"], "fields": len(full["fields"]), "statuses_seen": statuses,
        "round_trip_text_identical": full_txt == back_txt,
        "bytes_old_form": len(json.dumps(full, separators=(",", ":"))),
        "bytes_compact": len(json.dumps(block, separators=(",", ":"))),
        "bytes_compact_gzip6": len(gzip.compress(json.dumps(block, separators=(",", ":")).encode(), 6)),
        "ms_compute_fe_scales_15": T(lambda: F.compute_fe_scales(payload, build="p2_pick", base_dir=base)),
        "ms_transpose_15": T(lambda: compact_scales(full)),
        "ms_expand_15_python": T(lambda: expand_scales(block)),
    }
    # a missing key and a None value both survive
    rows = [{"a": 1, "b": None, "s": "x"}, {"a": 1, "s": "y", "w": [0.5, 0.25]}, {"a": 1, "b": 2.0, "s": "x", "w": [1.0, 0.0]}]
    out["missing_vs_none_ok"] = expand(transpose(rows)) == rows and json.dumps(expand(transpose(rows))) == json.dumps(rows)

    # signature: stable, and it moves when a file is rewritten or added
    s0 = fields_signature(base, "abc")
    s1 = fields_signature(base, "abc")
    p = base / "Part07" / "case.json"
    p.write_text(p.read_text(encoding="utf-8") + " ", encoding="utf-8")
    s2 = fields_signature(base, "abc")
    (base / "Part07" / "case_b.json").write_text("{}", encoding="utf-8")
    s3 = fields_signature(base, "abc")
    out["signature"] = {"stable": s0 == s1, "moves_on_rewrite": s2 != s1, "moves_on_new_file": s3 != s2,
                        "moves_on_mesh_set": fields_signature(base, "abd") != s3, "ms": T(lambda: fields_signature(base, "abc"), 20)}

    # compressed once: sizes and times, and the middleware leaves a pre-compressed answer alone
    body = raw.decode("utf-8")
    body_nc = body[: body.rindex(',"cache":')] + "}"
    body_fe = body_nc[:-1] + ',"fe_scales":' + json.dumps(block, separators=(",", ":")) + "}"
    t0 = time.perf_counter()
    gz = gz_hit_body(body_fe, "k123")
    out["gz"] = {"ms_once": round((time.perf_counter() - t0) * 1e3), "bytes": len(gz), "plain_bytes": len(body_fe),
                 "round_trip": json.loads(gzip.decompress(gz))["cache"]["status"] == "hit (memory)"
                 and json.loads(gzip.decompress(gz))["fe_scales"] == block}
    from fastapi import FastAPI, Request, Response
    from fastapi.middleware.gzip import GZipMiddleware
    from fastapi.testclient import TestClient

    app = FastAPI()
    app.add_middleware(GZipMiddleware, minimum_size=1000)

    @app.post("/t")
    def t(request: Request):
        if "gzip" in request.headers.get("accept-encoding", ""):
            return Response(content=gz, media_type="application/json", headers={"Content-Encoding": "gzip", "Vary": "Accept-Encoding"})
        return Response(content=body_fe, media_type="application/json")

    c = TestClient(app)
    ts, sizes = [], []
    for _ in range(5):
        t0 = time.perf_counter()
        with c.stream("POST", "/t", headers={"Accept-Encoding": "gzip"}) as r:
            rawz = b"".join(r.iter_raw())
            enc = r.headers.get("content-encoding")
        ts.append((time.perf_counter() - t0) * 1e3)
        sizes.append(len(rawz))
    out["middleware"] = {"sent_bytes": sizes[0], "equals_kept_bytes": rawz == gz, "content_encoding": enc,
                         "ms_per_request": round(st.median(ts), 1),
                         "plain_client_gets_text": c.post("/t", headers={"Accept-Encoding": "identity"}).text == body_fe}
    # one small case for the page-side expand test (3 fields x 6 samples that cover every status seen)
    pick = {}
    for fid in ("Part00/case", "Part03/case", "Part07/case"):
        ss = full["fields"][fid]["samples"]
        seen, idx = set(), []
        for i, s in enumerate(ss):
            if s["status"] not in seen:
                seen.add(s["status"])
                idx.append(i)
        idx = (idx + [0, len(ss) // 2, len(ss) - 1, len(ss) // 3, 2 * len(ss) // 3, 1])[:6]
        pick[fid] = [ss[i] for i in idx]
    small_full = {"mesh_set": "m", "glb_sha256": "g", "n_samples": 6, "fields": {f: {"peak": full["fields"][f]["peak"], "samples": v} for f, v in pick.items()}}
    (scratch / "small_case.json").write_text(json.dumps({"full": small_full, "block": compact_scales(small_full)}), encoding="utf-8")
    print(json.dumps(out, indent=1))

# ---------------------------------------------------------------------------------------------------------------
# Numbers of the run (2026-12-06, PC busy with two FE workers): see the end of run2/specs/FE-LIVE.md
# ---------------------------------------------------------------------------------------------------------------
