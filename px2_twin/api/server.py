"""FastAPI server exposing TwinEngine, presets, schemas, sweeps, and the web cockpit."""

from __future__ import annotations

import gzip
import hashlib
import json
import math
import os
import threading
from pathlib import Path
from contextlib import asynccontextmanager
from typing import Any, Literal

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from starlette.datastructures import Headers
from starlette.staticfiles import NotModifiedResponse

# Gabriel's twin (served from C:\PX2work\main) reads the run's shared build cache, C:\PX2work\run2_state\
# twin_build_cache, which the merges pre-warm for main's new tip: after a twin code change it starts warm instead of
# a ~14 min build. Set before px2_twin.twin.build is imported (it reads the variable once). Safe: build.cache_key
# hashes every .py of core/twin/sims/effort and the build's inputs, and the ring tables, toy packs and answers in that
# folder are keyed by it, so a hit is always for the code being served. An explicit PX2_TWIN_CACHE_DIR wins; in a
# worktree (no run2_state beside the checkout) nothing changes.
_RUN_BUILD_CACHE = Path(__file__).resolve().parents[2].parent / "run2_state" / "twin_build_cache"
if not os.environ.get("PX2_TWIN_CACHE_DIR") and _RUN_BUILD_CACHE.is_dir():
    os.environ["PX2_TWIN_CACHE_DIR"] = str(_RUN_BUILD_CACHE)

from px2_twin.api import precompressed

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import TwinEngine, apply_overrides, list_presets, load_preset
from px2_twin.core.paths import WEB_DIR
from px2_twin.core.schema import CalibrationData, DesignSpec
from px2_twin.twin.defaults import DEFAULT_BUILD


@asynccontextmanager
async def _lifespan(_app: FastAPI):
    """TWIN-6: warm the twin's default build in a background thread at start (PX2_TWIN_WARM=0 turns it off)."""
    if os.environ.get("PX2_TWIN_WARM", "1") != "0":
        from px2_twin.twin.service import SERVICE

        SERVICE.warm_in_background(DEFAULT_BUILD)
        if os.environ.get("PX2_TOY_WARM", "1") != "0":
            # TOY-PLAY-FIX: Play's packs (lever ~14 min cold, latch ~13 min) are baked once per build, in child
            # processes, after the twin
            from px2_twin.api.toy_bake import BAKER

            BAKER.warm_after(SERVICE, DEFAULT_BUILD)
    yield
    from px2_twin.api.toy_bake import BAKER

    BAKER.stop()
    # TOY-SHOT-REF: the background bolt grid stops with the server (between two bolts)
    from px2_twin.twin import toy_shot_pack

    toy_shot_pack.stop_background()


app = FastAPI(title="PX2 Digital Twin", version="0.1.0", lifespan=_lifespan)
ENGINE = TwinEngine()
# TWIN-6: the twin timeline is about 4.5 MB of JSON. TWIN-SPEED: binaries are never gzipped on the fly (level 9 on
# every request made px2.glb take 18-47 s on loopback); JSON and text at level 5; large binaries go pre-compressed.
app.add_middleware(GZipMiddleware, minimum_size=1000, compresslevel=precompressed.JSON_GZIP_LEVEL,
                   exclude_content_types=precompressed.GZIP_EXCLUDED_TYPES)


class _NoCacheStaticFiles(StaticFiles):
    """Serve /web files with Cache-Control: no-cache so browsers revalidate ETag (304). TWIN-SPEED: px2.glb and the
    other large binaries come from the pre-compressed cache (precompressed.py) to a client that accepts gzip."""

    async def get_response(self, path: str, scope) -> Response:
        import anyio

        resp = None
        if scope["method"] in ("GET", "HEAD") and Path(path).suffix.lower() in precompressed.PRECOMPRESS_SUFFIXES:
            try:
                full_path, st = await anyio.to_thread.run_sync(self.lookup_path, path)
            except (OSError, ValueError):
                full_path, st = "", None
            if st is not None and os.path.isfile(full_path):
                req_headers = Headers(scope=scope)
                resp = await anyio.to_thread.run_sync(
                    lambda: precompressed.binary_response(full_path, req_headers, stat_result=st))
                if self.is_not_modified(resp.headers, req_headers):
                    resp = NotModifiedResponse(resp.headers)
        if resp is None:
            resp = await super().get_response(path, scope)
        resp.headers["Cache-Control"] = "no-cache"
        return resp


if WEB_DIR.exists():
    app.mount("/web", _NoCacheStaticFiles(directory=str(WEB_DIR)), name="web")


class RunRequest(BaseModel):
    preset: str = "frozen_2026_11_29"
    overrides: dict[str, Any] = Field(default_factory=dict)
    cad_snapshot: str = "2026-11-29_baseline"
    targets: list[str] | None = None
    calibration: CalibrationData | None = None  # CORE-03, docs/core/calibration.md


class CycleRequest(BaseModel):
    preset: str = "frozen_2026_11_29"
    overrides: dict[str, Any] = Field(default_factory=dict)
    cad_snapshot: str = "2026-11-29_baseline"
    u: float | None = None          # one sample at u; None -> timeline
    n: int | None = 241             # timeline samples, uniform in u; None -> every native sim sample
    include_shapes: bool = True
    calibration: CalibrationData | None = None  # CORE-03: the timeline of a calibrated run
    # TWIN-5 (contract 1.2.0): None = launch and after_shot not simulated (as before); "timeline" = shot_dynamics'
    # timeline bolt; "dry_fire" = its dry-fire timeline
    shot: Literal["timeline", "dry_fire"] | None = None


class SweepRequest(BaseModel):
    preset: str = "frozen_2026_11_29"
    overrides: dict[str, Any] = Field(default_factory=dict)
    cad_snapshot: str = "2026-11-29_baseline"
    param: str
    values: list[Any]


@app.get("/")
def index():
    """The front page is the workstation, variation A "one canvas" (TWIN-UI4-A, Gabriel 12-05) on the default build
    p2_sized, the BCY-sized strings (TWIN-FIX3, Gabriel 12-10, DESIGN_LOCK 1; p2_pick until then, still selectable).
    The classic workstation stays at /web/3d/ws.html and the 2D panels at /panels."""
    return RedirectResponse(url=f"/web/3d/ws_v/a/index.html?build={DEFAULT_BUILD}")


@app.get("/panels")
def panels():
    index_path = WEB_DIR / "index.html"
    if not index_path.exists():
        raise HTTPException(status_code=404, detail="Web UI not found")
    return FileResponse(str(index_path))


@app.get("/api/schema")
def get_schema():
    order = ENGINE.execution_order()
    sims_meta = [
        {
            "name": s.name,
            "label": s.label,
            "plane": s.plane,
            "version": s.version,
            "requires": s.requires,
            "design_sections": list(s.design_sections) if s.design_sections else None,
        }
        for s in (ENGINE.sims[n] for n in order)
    ]
    return {
        "design_schema": DesignSpec.model_json_schema(),
        "sims": sims_meta,
        "dag_order": order,
    }


@app.get("/api/presets")
def get_presets():
    names = list_presets()
    return {
        "names": names,
        "presets": {n: load_preset(n).model_dump() for n in names},
    }


@app.post("/api/run")
def run_twin(req: RunRequest):
    try:
        base = load_preset(req.preset)
        design = apply_overrides(base, req.overrides)
        cad = load_snapshot(req.cad_snapshot)
        res = ENGINE.run(design, cad=cad, targets=req.targets, preset_name=req.preset,
                         calibration=req.calibration)
        body = res.model_dump()
        body["validation"] = ENGINE.validation(cad=cad, targets=req.targets).model_dump()  # CORE-05
        return body
    except (FileNotFoundError, KeyError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/cycle")
def run_cycle(req: CycleRequest):
    """Cycle timeline contract v1 (docs/core/cycle_contract.md)."""
    from px2_twin.core.cycle import CONTRACT_VERSION
    from px2_twin.core.cycle_adapters import CycleModel

    try:
        base = load_preset(req.preset)
        design = apply_overrides(base, req.overrides)
        cad = load_snapshot(req.cad_snapshot)
        res = ENGINE.run(design, cad=cad, preset_name=req.preset, calibration=req.calibration)
        cm = CycleModel.from_result(res, cad=cad, engine=ENGINE, shot=req.shot)
        validation = ENGINE.validation(cad=cad).model_dump()  # CORE-05, contract 1.1.0
        if req.u is not None:
            return {"contract_version": CONTRACT_VERSION, "sample": cm.sample(req.u).model_dump(),
                    "validation": validation}
        tl = cm.timeline(n=req.n, include_shapes=req.include_shapes)
        tl.validation = validation
        return tl.model_dump()
    except (FileNotFoundError, KeyError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/cycle/schema")
def cycle_schema():
    from px2_twin.core.cycle import CONTRACT_VERSION, CycleSample, CycleTimeline

    return {
        "contract_version": CONTRACT_VERSION,
        "timeline": CycleTimeline.model_json_schema(),
        "sample": CycleSample.model_json_schema(),
    }


@app.get("/api/validation")
def get_validation(cad_snapshot: str = "2026-11-29_baseline"):
    """CORE-05: audit status per sim and the aggregation gate, for the CAD snapshot given."""
    try:
        return ENGINE.validation(cad=load_snapshot(cad_snapshot)).model_dump()
    except (FileNotFoundError, KeyError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/sweep")
def run_sweep(req: SweepRequest):
    try:
        base = load_preset(req.preset)
        design = apply_overrides(base, req.overrides)
        cad = load_snapshot(req.cad_snapshot)
        rows = ENGINE.sweep(design, req.param, req.values, cad=cad)
        return {"param": req.param, "rows": rows}
    except (FileNotFoundError, KeyError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


# ---- TWIN-6: the twin service (px2_twin/twin/service.py, docs/handoffs/TWIN-6.md) ----------------------------------


class TwinTimelineRequest(BaseModel):
    build: str = DEFAULT_BUILD
    bolt_gr: float | None = None  # None: shot_dynamics' timeline bolt (250 gr); 100 to 600 gr, whole grains
    dry_fire: bool = False
    ea_kN: float | None = None  # None: the build's EA (p2_pick 300 kN, p2_sized 222.5); BAL-04's 75 / 300 / 1200 or the build's own band
    n: int | None = 241  # timeline samples, uniform in u; None -> every native sim sample
    include_shapes: bool = True
    effort: bool = False  # TWIN-8: add the effort block (per-sample effort per part, rows, peaks, no-model list)
    # TWIN-RING: add the shot's aftermath run on past BAL-03's end (segment after_shot.ring_down); off: as before
    ringdown: bool = False
    # TWIN-SMOOTH: display layer with no jumps between stages, the bolt on the rail and in flight; off: as before
    smooth: bool = False
    fe: bool = False  # FE-LIVE: add the compact fe_scales block in the shot answer; off: as before


@app.get("/api/twin/builds")
def twin_builds():
    from px2_twin.twin.service import SERVICE

    return SERVICE.builds()


@app.get("/api/twin/run_info")
def twin_run_info(build: str = DEFAULT_BUILD):
    """TWIN-9: the build's checks and the bolt sim's design data (for the viewer's HUD and bolt); 202 while warming."""
    from px2_twin.twin.service import SERVICE, NotReady

    try:
        return SERVICE.run_info(build)
    except NotReady as exc:
        return JSONResponse(status_code=202, content={"status": "warming", "build": exc.build,
                                                      "progress": exc.progress, "retry_after_s": 2})
    except FileNotFoundError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.get("/api/twin/ranges")
def twin_ranges(build: str = DEFAULT_BUILD):
    """TWIN-RANGES: the likely range of each main output and the readings taken on the real bow (px2_twin/api/ranges.py)."""
    from px2_twin.api.ranges import ranges

    return ranges(build)


@app.get("/api/twin/latch_geometry")
def twin_latch_geometry(build: str = DEFAULT_BUILD):
    """TWIN-UI: the latch sim's 2D outlines of the build (nut, sear with the rings the nut meets, trigger); 202 while
    warming. Copies of run_build's latch_contact output, for the workstation's trigger section."""
    from px2_twin.twin.service import SERVICE, NotReady

    try:
        return SERVICE.latch_geometry(build)
    except NotReady as exc:
        return JSONResponse(status_code=202, content={"status": "warming", "build": exc.build,
                                                      "progress": exc.progress, "retry_after_s": 2})
    except FileNotFoundError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/twin/toy_pack")
def twin_toy_pack(build: str = DEFAULT_BUILD, part: str = "cocking", bolt_gr: str | None = None,
                  ea_kN: float | None = None):
    """TOY-TAB: Play mode's tables for the build (px2_twin.twin.toy_pack), baked once per build from its own sims and
    cached beside the build cache. 409 with the column, its bound and its measured error when a column misses T-grid.

    TOY-SHOT-REF: ``part=shot&bolt_gr=<whole grains 100-600 | dry>`` (``ea_kN``: optional, the build's EA by default,
    one of the twin's allowed values) is the shot sim's own baked run for that bolt (px2_twin.twin.toy_shot_pack);
    202 while the build warms; the first request of a build starts the bolt grid in the background."""
    if part == "shot":
        return _toy_shot(build, bolt_gr, ea_kN)
    import px2_twin.toy.toy_latch  # noqa: F401  (TOY-LATCH-TAB: registers part=latch)
    import px2_twin.toy.toy_trigger  # noqa: F401  (TOY-TRIG-REF: registers part=trigger)
    import px2_twin.toy.toy_trigger_loads  # noqa: F401  (TOY-TRIG: registers part=trigger_loads)
    import px2_twin.toy.toy_bolt_rail  # noqa: F401  (TOY-SHOT: registers part=bolt_rail)
    import px2_twin.decock.decock  # noqa: F401  (PLAY-DECOCK: registers part=decock)
    from px2_twin.twin.toy_pack import ToyPackRefused, get_pack

    try:
        from px2_twin.api.toy_bake import BACKGROUND_PARTS, BAKER

        if part in BACKGROUND_PARTS:
            # TOY-PLAY-FIX: never baked inside a request; 202 while the single background bake runs
            st = BAKER.ensure(build, part)
            if st["status"] == "failed":
                raise HTTPException(status_code=500, detail=f"toy pack {part} for {build}: {st.get('error')}")
            if st["status"] != "ready":
                return JSONResponse(status_code=202, content=st)
        return get_pack(build, part)
    except ToyPackRefused as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


def _toy_shot(build: str, bolt_gr: str | None, ea_kN: float | None):
    from px2_twin.twin.build import list_builds, load_definition
    from px2_twin.twin.service import NotReady, validate_request
    from px2_twin.twin.toy_shot_pack import packs

    if build not in list_builds():
        raise HTTPException(status_code=400, detail=f"unknown build {build!r}; known: {list_builds()}")
    if bolt_gr is None:
        raise HTTPException(status_code=400, detail="part=shot needs bolt_gr: whole grains 100-600, or dry")
    dry = bolt_gr.strip().lower() == "dry"
    try:
        g, ea = validate_request(None if dry else float(bolt_gr), dry, ea_kN, load_definition(build))
        body, status = packs().get(build, g, ea)
    except NotReady as exc:
        return JSONResponse(status_code=202, content={"status": "warming", "build": exc.build,
                                                      "progress": exc.progress, "retry_after_s": 2})
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return Response(content=body, media_type="application/json", headers={"X-Toy-Shot-Cache": status})


def cushion_law(build: str, carriage: dict) -> dict:
    """PLAY-CUSHIONS: the inputs of the timeline's cushion placement (core/cycle_smooth.cushion_poses, called by
    cycle_adapters._sm_cushions), copied for Play, which evaluates the same law on its own carriage pose: the pins in
    carriage frame C (design.carriage dx, zF - zR, closer_rod_C), stow_kinematics' front arc and its closer-rod path
    (samples by progress, the order _sm_cushions builds it in). Copies only; the build is warm (called after
    SERVICE.mechanism_geometry)."""
    from px2_twin.core import cycle_smooth as cs
    from px2_twin.twin.service import SERVICE

    sk = SERVICE.warm(build).res.sims["stow_kinematics"]
    rows = sorted(sk["samples"], key=lambda r: r["progress"])
    return {"front_c": [float(carriage["dx"]), float(carriage["zF"]) - float(carriage["zR"])],
            "closer_c": [float(v) for v in carriage["closer_rod_C"]],
            "arc_c": [float(v) for v in sk["front_arc_center_B"]][:2], "arc_r": float(sk["front_arc_radius_mm"]),
            "on_arc_mm": cs.ON_ARC_MM, "ids": dict(cs.CUSHIONS),
            "closer_path": [[float(r["closer_rod_x_B"]), float(r["closer_rod_z_B"])] for r in rows],
            "source": "cycle_smooth.cushion_poses inputs as cycle_adapters._sm_cushions passes them: design.carriage "
                      "pins, stow_kinematics front_arc_center_B / front_arc_radius_mm and samples' closer_rod path",
            "provenance": "design inputs assumed; stow_kinematics simulated"}


_KNOB_EYE: dict | None = None


def knob_eye() -> dict:
    """TWIN-GAB4 item 1: the cable's eye round the first CableKnob (floor R6), which the older builds' mesh sets still draw, from CAD-STR
    as it was for that knob (docs/cad/CAD-STR/string_geometry_2026-12-17.json; string_geometry.json follows the knob in his CAD),
    LoadCableP_ext Path_EyeKnob: groove centreline radius, knob centre to the eye's throat on the span line, the loop
    length and the eye's z step from the span. The page draws the eye about the knob of its own mesh (follows a CAD
    export); the cam wrap comes from the cam tracks above."""
    global _KNOB_EYE
    if _KNOB_EYE is None:
        src = Path(__file__).resolve().parents[2] / "docs" / "cad" / "CAD-STR" / "string_geometry_2026-12-17.json"
        g = json.loads(src.read_text(encoding="utf-8"))
        part = g["parts"]["LoadCableP_ext"]
        sk = {s["name"]: s for s in part["sketches"]}
        eye, span = sk["Path_EyeKnob"], sk["Path_Span"]
        arc = next(s for s in eye["segs"] if s["k"] == "A")
        # The throat is where the free span leaves the eye. CAD-GAB3 (12-11) moved that straight leg out of Path_Span
        # into the 3D line Path_SpanFree (eye plane z -> cam plane); older files keep it as Path_Span's first L segment.
        free = sk.get("Path_SpanFree")
        throat = (free["segs"][0]["p0"][:2] if free else next(s for s in span["segs"] if s["k"] == "L")["p0"])
        d = math.dist(throat, arc["c"])
        _KNOB_EYE = {
            "r_mm": float(arc["r"]), "throat_mm": float(d), "loop_mm": float(g["lengths"]["LoadCableP_ext"]["knob_eye_loop"]),
            "dz_mm": float(eye["z"]) - float(span["z"]),
            "z_mm": float(eye["z"]),  # TWIN-FIX4: the eye's (and the throat's) CAD height, the knob groove mid-plane
            "wrap_deg": 360.0 - 2.0 * math.degrees(math.acos(float(arc["r"]) / d)),
            "source": "docs/cad/CAD-STR/string_geometry_2026-12-17.json LoadCableP_ext (Path_EyeKnob, Path_SpanFree or Path_Span, lengths.knob_eye_loop)",
            "provenance": "assumed (CAD-STR cord centreline on the R7.5 x R1.5 knob groove)",
        }
    return _KNOB_EYE


def knob_eye_for(build: str) -> dict:
    """The eye for the knob the build's mesh set draws: CAD-STR's on the old knob; on the knob of KNOB-B-CAD (its set holds
    the M6x10 screw) string_spec.json's: round the floor of the groove, at the groove's height (CAD-RESYNC-KNOB)."""
    old, repo = knob_eye(), Path(__file__).resolve().parents[2]
    index = json.loads((repo / "px2_twin/web/3d/meshes/index.json").read_text(encoding="utf-8"))
    mesh = index.get("builds", {}).get(build, index["default"])
    parts = json.loads((repo / "px2_twin/web/3d/meshes" / mesh / "parts.json").read_text(encoding="utf-8"))["parts"]
    if not any(p["product"] == "M6x10 Countersunk" for p in parts):
        return old
    run = next(r for r in json.loads((repo / "data/string_spec.json").read_text(encoding="utf-8"))["runs"] if r["id"] == "cable")
    e = run["build"]["knob_eye"]
    r, d, z = e["centreline_radius_mm"], e["throat_from_knob_centre_mm"], e["z_B_mm"]
    return {"r_mm": r, "throat_mm": d, "loop_mm": run["build"]["knob_eye_loop_mm"], "dz_mm": old["dz_mm"] + z - old["z_mm"], "z_mm": z,
            "wrap_deg": 360.0 - 2.0 * math.degrees(math.acos(r / d)),
            "source": "data/string_spec.json runs[cable].build.knob_eye (KNOB-B-CAD: groove floor D16.6, throat 23.5 mm)",
            "provenance": "assumed (cord radius from STR-SIZE; knob and groove from CAD)"}


_CAM_ENDS: dict | None = None
# CAD-STR's Load pose (docs/established/CAD-STR.md): full draw, axle B(-65.0747, 84.2725), cam angle 175.0747 deg.
# The *_ext string paths are drawn in that pose, so p_cam = R(-phi) (p_B - axle) brings them into the cam frame.
_CADSTR_LOAD_AXLE = (-65.0747, 84.2725)
_CADSTR_LOAD_PHI = 175.0747


def cam_ends() -> dict:
    """TWIN-FIX4 item 4 (Gabriel 12-11 "the main string doesn't fully wrap around the cam and come to its attach
    point"): the string ends past the cam tracks, in the cam frame (left cam; the right one is its mirror in y), from
    CAD-STR (docs/cad/CAD-STR/string_geometry.json, Load configuration):
      primary: Path_EndPlus after the R32.836 track arc (the R9.836 turn and the straight to the eye's throat), then
               Path_EyePlus round the R3.559 end post;
      cable:   Path_EyeH1 round the R7.682 H1 post, its throat at the served cable track's anchor end.
    The page draws each from the served track's anchor end (index 0, where the string model's wrap ends) to the throat,
    then the eye: tangent legs from the throat to the post circle and the arc round its far side."""
    global _CAM_ENDS
    if _CAM_ENDS is None:
        src = Path(__file__).resolve().parents[2] / "docs" / "cad" / "CAD-STR" / "string_geometry.json"
        g = json.loads(src.read_text(encoding="utf-8"))
        ax, ay = _CADSTR_LOAD_AXLE
        ph = math.radians(_CADSTR_LOAD_PHI)
        c, s = math.cos(ph), math.sin(ph)

        def tc(p):
            x, y = p[0] - ax, p[1] - ay
            return [round(x * c + y * s, 4), round(-x * s + y * c, 4)]

        def sk(part):
            return {k["name"]: k for k in g["parts"][part]["sketches"]}

        def arc_pts(sg, n=24):
            cx, cy = sg["c"][:2]
            a0 = math.atan2(sg["p0"][1] - cy, sg["p0"][0] - cx)
            a1 = math.atan2(sg["p1"][1] - cy, sg["p1"][0] - cx)
            da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi  # the short way (these turns are < 180 deg)
            return [tc((cx + sg["r"] * math.cos(a0 + da * k / n), cy + sg["r"] * math.sin(a0 + da * k / n))) for k in range(n + 1)]

        def eye(e):
            a = next(x for x in e["segs"] if x["k"] == "A")
            return {"throat": tc(e["segs"][0]["p0"]), "post_c": tc(a["c"]), "post_r": float(a["r"])}

        pr = sk("LoadPrimaryString_ext")
        segs = pr["Path_EndPlus"]["segs"]
        it = next(i for i, x in enumerate(segs) if x["k"] == "A" and abs(x["r"] - 32.836) < 0.01)
        tail: list = []
        for x in segs[it + 1:]:
            pts = arc_pts(x) if x["k"] == "A" else [tc(x["p0"]), tc(x["p1"])]
            tail.extend(pts if not tail else pts[1:])
        prim = {"tail": tail, "track_end_cad": tc(segs[it]["p1"]), **eye(pr["Path_EyePlus"])}
        ca = sk("LoadCableP_ext")
        # The twin's cable track runs on round the disc past the point where the CAD cable leaves it for the H1 eye
        # (its anchor end is 4.0-4.1 mm from the CAD throat, 11.8 mm from the post centre against the CAD's 12.0): a
        # straight back to the CAD throat would fold the cable back on itself. The eye starts at the model's anchor
        # (the track end, where the string model's cable ends) and goes round the CAD H1 post.
        cab = {"tail": [], "throat_at_track_end": True, **eye(ca["Path_EyeH1"])}
        _CAM_ENDS = {
            "primary": prim, "cable": cab,
            "z_from": "the string's own plane (its tube's z at the tangent point), as the cam wrap",
            "pose": {"axle_B": list(_CADSTR_LOAD_AXLE), "phi_deg": _CADSTR_LOAD_PHI},
            "source": "docs/cad/CAD-STR/string_geometry.json (LoadPrimaryString_ext Path_EndPlus / Path_EyePlus, "
                      "LoadCableP_ext Path_EyeH1), in the cam frame through CAD-STR's Load pose",
            "provenance": "from CAD (CAD-STR cord centrelines)",
        }
    return _CAM_ENDS


# PLAY-SHOT-START: the answer is a copy of a warm build's data, fixed by its cache key, but every request rebuilt the
# whole design for it (build_design: 8 to 24 s measured 12-21), and Play waits for it. Kept per key.
_MECH_GEO: dict[tuple[str, str], dict[str, Any]] = {}
_MECH_LOCK = threading.Lock()


@app.get("/api/twin/mechanism_geometry")
def twin_mechanism_geometry(build: str = DEFAULT_BUILD):
    """TWIN-UI: the 2D inputs of the workstation's mechanism sections (carriage, plates and sliders, lever, slots,
    cam tracks, slider_beam maxima); copies of the build's design and run outputs; 202 while warming."""
    from px2_twin.twin.service import SERVICE, NotReady

    try:
        if SERVICE.state(build) != "ready":
            SERVICE.mechanism_geometry(build)  # starts the warm-up and raises NotReady (or its own error)
        key = (build, SERVICE.warm(build).key)
        with _MECH_LOCK:  # a second request waits for the first one's answer instead of computing its own
            if key not in _MECH_GEO:
                mg = SERVICE.mechanism_geometry(build)
                _MECH_GEO[key] = {**mg, "knob_eye": knob_eye_for(build), "cam_ends": cam_ends(),
                                  "cushions": cushion_law(build, mg["carriage"])}
            return _MECH_GEO[key]
    except NotReady as exc:
        return JSONResponse(status_code=202, content={"status": "warming", "build": exc.build,
                                                      "progress": exc.progress, "retry_after_s": 2})
    except FileNotFoundError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/twin/string_spec")
def twin_string_spec():
    """TWIN-UI2: the strings' drawn diameters and centreline offsets (data/string_spec.json, STR-SIZE), or the marked
    Ø2.0 placeholder while the file is absent. One reader: px2_twin.twin.string_spec."""
    from px2_twin.twin.string_spec import string_spec

    return string_spec()


@app.get("/api/twin/audits")
def twin_audits():
    """TWIN-UI: the run's passed audits (docs/established), for the workstation's validation matrix (read-only)."""
    from px2_twin.twin.audits import passed_audits

    return passed_audits()


@app.post("/api/twin/timeline")
def twin_timeline(req: TwinTimelineRequest, request: Request):
    """Cycle timeline of one shot setting on a build (contract 1.2.0) plus shot, build and cache; 202 while warming."""
    from px2_twin.twin.service import SERVICE, NotReady

    try:
        if "gzip" in request.headers.get("accept-encoding", "") and request.headers.get("x-fe-live-old") != "1":
            gz = SERVICE.timeline_gz(build=req.build, bolt_gr=req.bolt_gr, dry_fire=req.dry_fire, ea_kN=req.ea_kN,
                                     n=req.n, include_shapes=req.include_shapes, effort=req.effort,
                                     ringdown=req.ringdown, smooth=req.smooth, fe=req.fe)
            if gz is not None:
                return Response(content=gz, media_type="application/json",
                                headers={"Content-Encoding": "gzip", "Vary": "Accept-Encoding"})
        body = SERVICE.timeline(build=req.build, bolt_gr=req.bolt_gr, dry_fire=req.dry_fire, ea_kN=req.ea_kN,
                                n=req.n, include_shapes=req.include_shapes, effort=req.effort, ringdown=req.ringdown,
                                smooth=req.smooth, fe=req.fe)
    except NotReady as exc:
        return JSONResponse(status_code=202, content={"status": "warming", "build": exc.build,
                                                      "progress": exc.progress, "retry_after_s": 2})
    except (FileNotFoundError, KeyError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    return Response(content=body, media_type="application/json")


# ---- FE-TEX: read-only FE fields + live linear parameter scaling ---------------------------------------------------


class FEScaleRequest(BaseModel):
    build: str = DEFAULT_BUILD
    bolt_gr: float | None = None
    dry_fire: bool = False
    ea_kN: float | None = None
    n: int | None = 241
    ringdown: bool = False
    smooth: bool = False
    sample_index: int | None = None
    include_samples: bool = True
    mesh_set: str | None = None
    compact: bool = False


@app.get("/api/fe_fields")
def fe_fields_list(request: Request, mesh_set: str | None = None, build: str | None = None):
    """Auto-discover all exported FE field cases under data/fe_fields/. TWIN-SPEED: the answer (its JSON bytes and
    their gzip) is kept by (_fe_files_signature(), mesh_set, build): rebuilding it took 10-30 s under load. The
    signature covers every file the answer reads or stamps into a ?k= URL, so a changed FE file changes the answer
    (within the signature's 10 s re-read)."""
    from fastapi.encoders import jsonable_encoder

    from px2_twin.twin.fe_fields import discover_fe_fields

    key = (_fe_files_signature(), mesh_set, build)
    hit = _FE_LIST_CACHE.get(key)
    if hit is None:
        body = JSONResponse(content=jsonable_encoder(discover_fe_fields(mesh_set=mesh_set, build=build))).body
        hit = (body, gzip.compress(body, compresslevel=precompressed.JSON_GZIP_LEVEL, mtime=0))
        while len(_FE_LIST_CACHE) >= 8:
            _FE_LIST_CACHE.pop(next(iter(_FE_LIST_CACHE)))
        _FE_LIST_CACHE[key] = hit
    if "gzip" in request.headers.get("accept-encoding", "").lower():
        return Response(content=hit[1], media_type="application/json",
                        headers={"Content-Encoding": "gzip", "Vary": "Accept-Encoding"})
    return Response(content=hit[0], media_type="application/json", headers={"Vary": "Accept-Encoding"})


_FE_LIST_CACHE: dict[tuple, tuple[bytes, bytes]] = {}


@app.post("/api/fe_fields/scale")
def fe_fields_scale(req: FEScaleRequest):
    """Compute live scaling factors for all registered FE fields from the current twin build/parameters."""
    from px2_twin.twin.fe_fields import compute_fe_scales
    from px2_twin.twin.service import NotReady, SERVICE

    try:
        body = SERVICE.timeline(
            build=req.build, bolt_gr=req.bolt_gr, dry_fire=req.dry_fire, ea_kN=req.ea_kN,
            n=req.n, include_shapes=False, effort=False, ringdown=req.ringdown, smooth=req.smooth,
        )
    except NotReady as exc:
        return JSONResponse(status_code=202, content={"status": "warming", "build": exc.build,
                                                      "progress": exc.progress, "retry_after_s": 2})
    except (FileNotFoundError, KeyError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    # TWIN-FIX4 item 2: compute_fe_scales took 1.8-4.7 s in-process under load. Its answer depends only on the
    # timeline body (the build's answer for this request), the request and the FE field files, so it is kept by
    # (request, body hash, field-file signature); the FE self-check's fallback asks again what the page asked first.
    key = (req.model_dump_json(), hashlib.sha1(body.encode("utf-8") if isinstance(body, str) else body).hexdigest(),
           _fe_files_signature())
    hit = _FE_SCALE_CACHE.get(key)
    if hit is not None:
        return hit
    payload = json.loads(body)
    res = compute_fe_scales(
        payload, sample_index=req.sample_index, include_samples=req.include_samples,
        mesh_set=req.mesh_set, build=req.build,
    )
    if req.compact:
        from px2_twin.twin.fe_fields import compact_scales

        res = compact_scales(res)
    while len(_FE_SCALE_CACHE) >= 16:
        _FE_SCALE_CACHE.pop(next(iter(_FE_SCALE_CACHE)))
    _FE_SCALE_CACHE[key] = res
    return res


_FE_SCALE_CACHE: dict[tuple, Any] = {}


_FE_SIG: list = [0.0, None]


def _fe_files_signature() -> tuple:
    """Size and mtime of every field file, manifest and moving texture, and of the meshes' index (a re-exported field
    changes the key; TWIN-SPEED: every file /api/fe_fields reads or stamps into a ?k= URL, .f32/.u16/.u32 and the
    top-level moving textures included). Stat-ing the ~480 files takes 0.3-0.4 s on a loaded PC, so the signature is
    re-read at most every 10 s. TWIN-FE-CACHE: the signature starts with the resolved fields and meshes folders, and
    the 10 s memo is only reused for the same folders, so a folder switch (FE_FIELDS_DIR or MESHES_DIR re-pointed)
    re-reads at once and never keys an answer built from the other folder's fields."""
    import time

    from px2_twin.twin import fe_fields as _fef

    fe_dir, mesh_dir = Path(_fef.FE_FIELDS_DIR), Path(_fef.MESHES_DIR)
    dirs = (str(fe_dir.resolve()), str(mesh_dir.resolve()))
    now = time.monotonic()
    if _FE_SIG[1] is None or _FE_SIG[1][0] != dirs or now - _FE_SIG[0] > 10.0:
        files = [f for f in (*fe_dir.glob("*/*"), *fe_dir.glob("*/px2_*/*"), *fe_dir.glob("*")) if f.is_file()]  # TWIN-FE-PICK: mesh-set variants
        if (mesh_dir / "index.json").is_file():
            files.append(mesh_dir / "index.json")
        _FE_SIG[1] = (dirs, tuple(sorted((f.name, f.parent.name, st.st_size, st.st_mtime_ns)
                                         for f in files for st in (f.stat(),))))
        _FE_SIG[0] = now
    return _FE_SIG[1]


@app.get("/api/fe_check/{part_dir}/{name}")
def fe_check_file(part_dir: str, name: str, mesh_set: str | None = None):
    """GPU-MOVE check-only: FE-MOVE's server-side u at five samples of the draw (``live_u``), read by the page
    self-check (ws_v/a/fe_check.js) to compare with what the graphics card draws. Two fixed names, one folder per
    part (``data/fe_fields/<part>/_check/``), read-only; the public /api/fe_fields route keeps refusing ``_check``.

    TOY-FE decision 17 (coordinator 12-19): ``?mesh_set=<set>`` picks the list recorded for the build's mesh set:
    ``<part>/<set>/_check/`` (the list of TWIN-FE-PICK's mesh-set variant) when it exists, else ``<part>/_check/`` only
    when the main export that list was made from (its ``field_id``) is itself on ``<set>``; anything else is a 404, never
    a fallback that would compare a drawn mesh with another mesh's list. Without the parameter: ``<part>/_check/``."""
    import json as _json
    import re as _re

    from px2_twin.twin.fe_fields import FE_FIELDS_DIR

    if name not in ("moving_5samples.json", "moving_5samples.f32") or not _re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_]*", part_dir):
        raise HTTPException(status_code=403, detail="not a check file")
    target = Path(FE_FIELDS_DIR) / part_dir / "_check" / name
    if mesh_set is not None:
        if not _re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", mesh_set) or ".." in mesh_set:
            raise HTTPException(status_code=403, detail="not a mesh set")
        variant = Path(FE_FIELDS_DIR) / part_dir / mesh_set / "_check" / name
        if variant.is_file():
            target = variant
        else:
            try:
                chk = _json.loads((Path(FE_FIELDS_DIR) / part_dir / "_check" / "moving_5samples.json").read_text(encoding="utf-8"))
                fid = str(chk["field_id"])
                if not _re.fullmatch(r"[A-Za-z0-9_]+/[A-Za-z0-9_]+", fid):
                    raise ValueError(fid)
                main_set = _json.loads((Path(FE_FIELDS_DIR) / f"{fid}.json").read_text(encoding="utf-8")).get("mesh_set")
            except (OSError, ValueError, KeyError, TypeError):
                main_set = None
            if main_set != mesh_set:
                raise HTTPException(status_code=404, detail=f"no check file recorded for mesh set {mesh_set}")
    if not target.is_file():
        raise HTTPException(status_code=404, detail="check file not found")
    media = "application/json" if name.endswith(".json") else "application/octet-stream"
    return FileResponse(str(target), media_type=media)


@app.get("/api/fe_fields/{rel_path:path}")
def fe_field_file(rel_path: str, request: Request):
    """Serve one read-only file (.json, .f16, .f32, .u16, .u32) strictly under data/fe_fields/."""
    from px2_twin.twin.fe_fields import resolve_fe_field_path

    raw_url = request.url.path
    if ".." in raw_url or "%2e" in raw_url.lower() or "\\" in raw_url or "%5c" in raw_url.lower():
        raise HTTPException(status_code=403, detail="Path outside data/fe_fields refused")
    try:
        target = resolve_fe_field_path(rel_path)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    media = "application/json" if target.suffix.lower() == ".json" else "application/octet-stream"
    headers = {"Cache-Control": "public, max-age=31536000, immutable"} if "k" in request.query_params else None
    # TWIN-SPEED: the large textures and arrays go from the pre-compressed cache (once per file version)
    return precompressed.binary_response(target, request.headers, media_type=media, headers=headers)
