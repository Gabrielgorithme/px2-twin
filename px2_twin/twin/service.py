"""TWIN-6: the twin service behind /api/twin/* (docs/handoffs/TWIN-6.md, TWIN-PLAN section 7).

One shot setting = (build, bolt mass or dry fire, string EA, sample count). The answer is the cycle timeline of the
build's cached ``run_build`` result with the launch and after_shot phases of that shot, plus the shot row, the build
definition and its notes, and where the answer came from (cache hit or computed, seconds).

No physics here (TWIN-PLAN 3.2 rule 1). Per build the service holds:
- the ``TwinResult`` of ``run_build`` (disk cache of TWIN-1, scratch/twin_cache/);
- the shot's static family, built once by ``shot_dynamics.sim.family_setup`` with the inputs ``run_build`` gave the
  sim, and its ``Fields`` per EA (the stretch table is built once and reused).
A shot setting is then:
- the build's own shot_dynamics output, untouched, when the run already holds that timeline (its EA and its
  timeline bolt, or its dry fire): the answer is exactly ``CycleModel.from_result(run_build(...))``;
- otherwise ``shot_dynamics.sim.rerun_shot`` (``simulate`` on the cached fields, one bolt, the dry fire per EA once),
  put in place of the run's shot_dynamics output; the loading phases are the run's, unchanged.
The cycle timeline is always ``CycleModel(...).timeline(n)`` (the adapter). Answers are cached in memory and on disk
(scratch/twin_cache/answers/), keyed by the build's run_build cache key and the request. Solves are serialised by
one lock; a cached answer is read without it.
"""

from __future__ import annotations

import hashlib
import json
import threading
import time
from pathlib import Path
from typing import Any

from px2_twin.core.bolt_estimate import best_estimate
from px2_twin.twin.measured import measured_inputs
from px2_twin.twin.slot_geometry import carriage_slots
from px2_twin.twin.build import (CACHE_DIR, _v, build_design, cache_key, cam_mass_overrides, cam_polylines, list_builds, nock_kink,
                                 load_definition, run_build)
from px2_twin.twin.fe_fields import gz_hit_body

SERVICE_VERSION = "1.0.0"  # TWIN-6 (TWIN-8 adds the opt-in effort block; the answer without it is unchanged)
from px2_twin.twin.defaults import DEFAULT_BUILD  # TWIN-FIX3: p2_sized (was p2_pick)
BOLT_GR_MIN, BOLT_GR_MAX = 100, 600  # TWIN-PLAN 7 TWIN-6: 100 to 600 gr, step 1 gr
EA_KN_ALLOWED = (75.0, 300.0, 1200.0)  # BAL-04's string EA band (assumed): 75 / 300 (nominal) / 1200 kN
ANSWER_DIR = CACHE_DIR / "answers"


class NotReady(Exception):
    """The build is still warming; ``progress`` says how far."""

    def __init__(self, build: str, progress: str) -> None:
        super().__init__(progress)
        self.build, self.progress = build, progress


class _Build:
    """What one warmed build holds in memory."""

    def __init__(self, name: str) -> None:
        self.name = name
        self.defn: dict[str, Any] = {}
        self.key = ""
        self.res: Any = None
        self.cad: Any = None
        self.setup: Any = None
        self.engine: Any = None
        self.fields: dict[float, Any] = {}
        self.dry: dict[float, Any] = {}  # dry-fire ShotResult per EA (N)
        # TWIN-RING: BAL-11's ring-down stretch table (built once, disk-cached), its Fields per EA, the runs per setting
        self.ring_table: dict | None = None
        self.ring_fields: dict[Any, Any] = {}
        self.dry_table: dict | None = None  # DRYFIRE-RING: the dry fire's past-brace poses and table (disk-cached)
        self.ring: dict[tuple[float | None, float], dict[str, Any]] = {}
        self.validation: dict[str, Any] | None = None
        self.release_poses: Any = None  # toy_shot_pack.release: the latch's pose at the break and open (once per build)
        self.gaps: Any = None  # TIMELINE-GAPS: the cocking table and the release model (built once per build)


def ea_allowed(defn: dict[str, Any]) -> tuple[float, ...]:
    """The EA values a build answers: BAL-04's band, plus the build's own nominal and band (STR-MODEL: a build on
    the sized cords carries STR-SIZE's 222.5 kN, 158.9-270.2)."""
    ea = defn.get("ea_kN") or {}
    own = [ea.get("value")] + list(ea.get("band") or [])
    return tuple(sorted(set(EA_KN_ALLOWED) | {float(v) for v in own if v is not None}))


def validate_request(bolt_gr: float | None, dry_fire: bool, ea_kN: float | None, defn: dict[str, Any]) -> tuple[float | None, float]:
    """(bolt_gr or None for the dry fire, ea_kN) checked against the limits; ValueError otherwise."""
    ea = float(_v(defn, "ea_kN")) if ea_kN is None else float(ea_kN)
    allowed = ea_allowed(defn)
    if ea not in allowed:
        raise ValueError(f"ea_kN must be one of {allowed} (BAL-04 band and the build's own), got {ea_kN}")
    if dry_fire:
        return None, ea
    if bolt_gr is None:
        raise ValueError("bolt_gr is required unless dry_fire is true")
    g = float(bolt_gr)
    if not (BOLT_GR_MIN <= g <= BOLT_GR_MAX) or g != round(g):
        raise ValueError(f"bolt_gr must be a whole number of grains from {BOLT_GR_MIN} to {BOLT_GR_MAX}, got {bolt_gr}")
    return g, ea


class TwinService:
    """Builds, shot settings and their caches. One instance per server (``SERVICE``)."""

    def __init__(self, answer_dir: Path = ANSWER_DIR, disk_cache: bool = True) -> None:
        self.answer_dir = Path(answer_dir)
        self.disk_cache = disk_cache
        self._solve = threading.Lock()  # one solve at a time
        self._state = threading.Lock()  # guards the dicts below
        self._builds: dict[str, _Build] = {}
        self._progress: dict[str, str] = {}
        self._errors: dict[str, str] = {}
        self._threads: dict[str, threading.Thread] = {}
        self._answers: dict[str, str] = {}  # request key -> answer JSON without the "cache" field
        self._efforts: dict[str, str] = {}  # request key -> effort block JSON (TWIN-8)
        self._fe_scales: dict[str, str] = {}  # request key -> compact FE scale block JSON, for self._fe_sig
        self._fe_sig: str | None = None       # the field-set signature those blocks belong to
        self._gz: dict[tuple, bytes] = {}     # (request key, effort, fe signature or None) -> gz_hit_body
        self._just_computed: dict[int, tuple[str, float]] = {}  # thread id -> (key, t0) from timeline_gz

    # ---- builds ---------------------------------------------------------

    def builds(self) -> dict[str, Any]:
        out = []
        for name in list_builds():
            d = load_definition(name)
            out.append({"name": name, "label": d.get("label"), "note": d.get("note"), "notes": list(d.get("notes", [])),
                        "definition_file": f"data/twin/builds/{name}.json", "definition": d,
                        "ea_kN": {"default": float(_v(d, "ea_kN")), "allowed": list(ea_allowed(d))},
                        "state": self.state(name), "progress": self._progress.get(name),
                        "error": self._errors.get(name)})
        return {"default": DEFAULT_BUILD, "builds": out,
                "limits": {"bolt_gr": [BOLT_GR_MIN, BOLT_GR_MAX], "bolt_gr_step": 1, "ea_kN": list(EA_KN_ALLOWED)},
                "service_version": SERVICE_VERSION}

    def run_info(self, name: str = DEFAULT_BUILD) -> dict[str, Any]:
        """TWIN-9: what the viewer needs from the build's run besides the timeline: its checks (run_build's own list,
        the reference bolts at the build's EA) and the bolt sim's design data, to draw the nearest designed bolt.
        Copies only; raises NotReady while the build warms."""
        from px2_twin.core.paths import PACKAGE_DIR, PROJECT_DIR

        b = self._ready(name)
        bolt = b.res.sims.get("bolt") or {}
        # the design file the bolt sim names in its output, read as data (no sim code imported here)
        design_file = PACKAGE_DIR / "sims" / "bolt" / bolt.get("design_file", "bolts_v1.json")
        des = json.loads(design_file.read_text(encoding="utf-8"))
        return {
            "build": b.name, "label": b.defn.get("label"), "preset_name": b.res.preset_name,
            "cad_version": b.res.cad_version, "cache_key": b.key,
            "checks": [c.model_dump(mode="json") for c in b.res.checks],
            "checks_basis": ("run_build's checks of this build: the loading sims and shot_dynamics at its reference "
                             "bolts (the build's bolts_gr: 190 / 250 / 400 gr since BOLT-190, 154 gr kept as a regression row; "
                             "p2_pick 154 / 250 / 400) and dry fire, string EA of the build; a bolt mass, dry fire "
                             "or EA chosen in the viewer re-runs the shot only and does not re-evaluate these checks"),
            "design_limb_width_mm": b.res.design.limbs_strings.limb_width_mm,
            # STR-MODEL: the EA this build answers by default and the values it accepts (BAL-04's band + its own)
            "ea_kN": {"default": float(_v(b.defn, "ea_kN")), "allowed": list(ea_allowed(b.defn)),
                      "source": (b.defn.get("ea_kN") or {}).get("source")},
            "bolt": {
                "source": "bolt sim (BAL-08): sims.bolt of run_build, dimensions from its design file",
                "design_file": design_file.relative_to(PROJECT_DIR).as_posix(),
                "provenance": bolt.get("provenance"),
                "rows": [{k: r.get(k) for k in ("id", "material", "target_gr", "length_mm", "mass_g", "mass_gr",
                                                 "com_from_nock_mm", "shaft_free_length_mm", "foc_pct", "rod_mass_g",
                                                 "vane_mass_g", "static_margin_cal", "static_margin_pct_L")}
                         for r in bolt.get("rows", [])],
                "nock": bolt.get("nock"),
                "shaft": des.get("shaft"), "tang": des.get("tang"), "point": des.get("point"),
                # BOLT-VANES: the vanes' design data and the bolt sim's fletch mesh (bolt-local frame), drawn as is
                "vanes": des.get("vanes"), "fletch": bolt.get("fletch"),
                # BOLT-NOCK: the drawn bolt on its CAD rest line (shot.js updateBolt)
                "display_pose": bolt.get("display_pose"), "tang_end": bolt.get("tang_end"),
            },
        }

    def latch_geometry(self, name: str = DEFAULT_BUILD) -> dict[str, Any]:
        """TWIN-UI: the latch sim's own 2D geometry of this build (frame B, XZ), for the workstation's trigger section:
        nut, sear and trigger outlines about their pivots, and the sear rings the nut meets (forked sear), which the
        cycle contract does not carry. Copies of run_build's latch_contact output; raises NotReady while warming."""
        b = self._ready(name)
        lc = b.res.sims.get("latch_contact") or {}
        keys = ("nut_pivot_B", "sear_pivot_B", "trigger_pivot_B", "nut_poly_rel_B", "sear_poly_rel_B",
                "trigger_poly_rel_B", "sear_vs_nut_rings_rel_B", "nut_width_mm", "latched_N_ns_N", "latched_N_st_N",
                "nut_sear_hertz_MPa", "sear_break_deg", "min_push_deg", "min_push_limit_deg", "peak_trigger_pull_N",
                "corner_R1_latch_mm", "corner_R3_latch_mm", "corner_R4_mm")
        return {"build": b.name, "cache_key": b.key, "frame": "B, XZ plane (x, z) in mm; poly_rel_B about the pivot at "
                "pose angle 0, placed by the cycle contract's pose (rotation from +X toward +Z)",
                "source": "latch_contact output of run_build (copied, not recomputed)", "provenance": "simulated",
                **{k: lc.get(k) for k in keys}}

    def mechanism_geometry(self, name: str = DEFAULT_BUILD) -> dict[str, Any]:
        """TWIN-UI: the 2D inputs the workstation's mechanism sections draw from (frame B, mm). Copies only: the
        build's design (carriage pins, plates and sliders, lever, the limits the carriage checks use), the build
        definition's rear-pin override, the plate slots as the CAD read them, the cam tracks the run solved with
        (cam frame) and slider_beam's path maxima and rear-pin result. Nothing recomputed; raises NotReady while
        warming."""
        b = self._ready(name)
        design = build_design(b.defn)
        lim = design.limits
        cam = None
        polys = cam_polylines(b.defn, design)
        if polys is not None:
            def pts(poly, keep=360):
                arr = poly[0] if isinstance(poly, tuple) else poly
                step = max(1, len(arr) // keep)
                return [[round(float(q[0]), 3), round(float(q[1]), 3)] for q in arr[::step]]
            cam = {"name": _v(b.defn, "cam"), "primary": pts(polys[0]), "cable": pts(polys[1]),
                   "frame": "cam frame (mm), origin on the axle; plan view XY: point_B = axle_B + R(cam_phi) * p, "
                            "R rotating from +X toward +Y (draw_force / string_opt _to_cam inverse); left cam, the "
                            "right cam is its mirror in y (symmetry assumed)",
                   "source": b.defn["cam"].get("builder"), "provenance": b.defn["cam"].get("provenance")}
        sb = b.res.sims.get("slider_beam") or {}
        slots = None
        snap = Path(__file__).resolve().parents[2] / "data" / "cad_snapshots" / "2026-12-01_asbuilt_2.json"
        if snap.exists():
            sp = json.loads(snap.read_text(encoding="utf-8")).get("slots_all_plates") or {}
            slots = {"plates": sp.get("plates"), "source": "data/cad_snapshots/2026-12-01_asbuilt_2.json "
                     "slots_all_plates", "provenance": "from CAD", "note": "12-01 read; CAD-C (12-03) widened "
                     "the rear slot to 6.2 for the D5 rear pin (build definition rear_pin)"}
        return {"build": b.name, "cache_key": b.key, "frame": "B (x forward, y left, z up), mm",
                "carriage": design.carriage.model_dump(), "plates_sliders": design.plates_sliders.model_dump(),
                "lever": design.lever.model_dump(),
                "limits": {"w300_static_limit_MPa": lim.w300_static_limit_MPa,
                           "flank_pressure_target_MPa": lim.flank_pressure_target_MPa,
                           "pin_bending_limit_MPa": lim.pin_bending_limit_MPa,
                           "provenance": "assumed (preset limits)"},
                "rear_pin": b.defn.get("rear_pin"), "slots": slots, "cam": cam,
                # TWIN-MEAS: the MidPlate's cuts as centrelines (stow curve and closer branch included), for the 2D
                # carriage and linkage sections (px2_twin/twin/slot_geometry.py)
                "slot_paths": carriage_slots(design.carriage),
                "slider_beam": {**{k: sb.get(k) for k in ("path_max", "rear_pin", "rear_pin_points",
                                                          "worst_flank_peak_MPa", "evaluated_draw_mm")},
                                # SLIDE-CHK: the per-slider result without its point series (those are in the samples)
                                "per_slider": ({k: v for k, v in sb["per_slider"].items() if k != "paths"}
                                               if sb.get("per_slider") else None)},
                "source": "build_design(definition) and run_build outputs (copied, not recomputed)",
                "provenance": "design inputs assumed or from CAD as tagged; slider_beam simulated"}

    def state(self, name: str) -> str:
        if name in self._builds:
            return "ready"
        if name in self._errors:
            return "error"
        if name in self._threads and self._threads[name].is_alive():
            return "warming"
        return "cold"

    def warm(self, name: str = DEFAULT_BUILD) -> _Build:
        """Load the build (run_build, disk-cached) and its shot family; blocking. Idempotent."""
        if name in self._builds:
            return self._builds[name]
        with self._solve:
            if name in self._builds:
                return self._builds[name]
            from px2_twin.core.cad_import import load_snapshot
            from px2_twin.core.engine import TwinEngine
            from px2_twin.sims.shot_dynamics.sim import family_setup

            t0 = time.perf_counter()
            b = _Build(name)
            b.defn = load_definition(name)
            b.engine = TwinEngine()
            b.cad = load_snapshot(_v(b.defn, "cad_snapshot"))
            b.key = cache_key(name, b.defn, b.engine)
            self._progress[name] = "1/3 running the build (run_build: about 70 s cold, a few s from its disk cache)"
            b.res = run_build(name, engine=b.engine)
            self._progress[name] = (f"2/3 building the shot's static family (about 25 s; build loaded in "
                                    f"{time.perf_counter() - t0:.1f} s)")
            # the inputs run_build gives shot_dynamics (build.py _run_uncached), so the family is the run's own
            design = build_design(b.defn)
            nky, nkr = nock_kink(b.defn)  # STR-MODEL: the sized cord round the nock when the build has a string_model
            b.setup = self._family(b, lambda: family_setup(design, b.cad, nky, float(_v(b.defn, "length_kink_y")),
                                                           cam_mass_overrides(b.defn, design, b.cad),
                                                           cam_polylines(b.defn, design), nock_kink_r=nkr))
            self._progress[name] = ("3/3 string stretch tables (the after-shot ring-down's: about 45 s the first time, "
                                    "then from disk) and validation")
            self._fields(b, float(b.res.sims["shot_dynamics"]["ea_N"]))
            self._ring_table(b)  # TWIN-RING
            b.validation = b.engine.validation(cad=b.cad).model_dump()
            with self._state:
                self._builds[name] = b
                self._progress[name] = f"ready in {time.perf_counter() - t0:.1f} s"
            return b

    def warm_in_background(self, name: str = DEFAULT_BUILD) -> None:
        with self._state:
            if name in self._builds or (name in self._threads and self._threads[name].is_alive()):
                return
            self._errors.pop(name, None)
            self._progress[name] = "0/3 queued"

            def go() -> None:
                try:
                    self.warm(name)
                except Exception as exc:  # reported by state()/builds(), the request gets a 500 with it
                    self._errors[name] = f"{type(exc).__name__}: {exc}"

            t = threading.Thread(target=go, name=f"twin-warm-{name}", daemon=True)
            self._threads[name] = t
            t.start()

    def _ready(self, name: str) -> _Build:
        if name not in list_builds():
            raise FileNotFoundError(f"unknown build {name!r}; known: {list_builds()}")
        if name in self._builds:
            return self._builds[name]
        if name in self._errors:
            raise RuntimeError(f"build {name} failed to warm: {self._errors[name]}")
        self.warm_in_background(name)
        raise NotReady(name, self._progress.get(name, "warming"))

    def _fields(self, b: _Build, ea_n: float) -> Any:
        if ea_n not in b.fields:
            b.fields[ea_n] = b.setup.fields(ea_n)
        return b.fields[ea_n]

    # ---- one shot setting -----------------------------------------------

    def shot_output(self, name: str, bolt_gr: float | None, ea_kN: float) -> dict[str, Any]:
        """The shot_dynamics output dict of this setting (see the module doc). Call under the solve lock."""
        from px2_twin.sims.shot_dynamics.sim import rerun_shot

        b = self._builds[name]
        sd = b.res.sims["shot_dynamics"]
        ea_n = ea_kN * 1e3
        if ea_n == float(sd["ea_N"]) and (bolt_gr is None or bolt_gr == float(sd["timeline_bolt_gr"])):
            return sd
        f = self._fields(b, ea_n)
        same_ea = ea_n == float(sd["ea_N"])  # then the run's own dry fire is that setting's: kept as it is
        out, dry = rerun_shot(sd, f, bolt_gr, b.res.sims.get("shot_energy"), dry=b.dry.get(ea_n), with_dry=not same_ea)
        if dry is not None:
            b.dry[ea_n] = dry
        return out

    def ring_output(self, name: str, bolt_gr: float | None, ea_kN: float, sd: dict[str, Any]) -> dict[str, Any]:
        """TWIN-RING: shot_dynamics.ringdown for this setting (``sd``: its shot_dynamics output), cached per setting.
        The stretch table is BAL-11's ring-down table on the build's own family, built once and kept on disk next to
        the run_build cache. Call under the solve lock."""
        from px2_twin.twin.ring import ring_run

        b = self._builds[name]
        key = (bolt_gr, ea_kN)
        if key not in b.ring:
            table, dry = (None, self._dry_table(b)) if bolt_gr is None else (self._ring_table(b), None)
            b.ring[key] = ring_run(b.setup, ea_kN * 1e3, table, b.ring_fields, sd, bolt_gr, dry)
        return b.ring[key]

    def _family(self, b: _Build, compute: Any) -> Any:
        """The shot's static family (shot_dynamics.sim.family_setup, about 25 s), pickled beside the build cache under
        the build's key (audit P-D 12-21: every server start and pre-warm rebuilt it). The key covers the build's
        inputs and every .py of core/twin/sims/effort, and the pickle is taken before ``fields()`` fills the setup's
        stretch table, so a loaded family is the freshly built one. Unreadable or unpicklable: built as before."""
        import pickle

        path = CACHE_DIR / f"{b.name}_{b.key[:24]}_family_{SERVICE_VERSION}.pkl"
        if self.disk_cache and path.exists():
            try:
                return pickle.loads(path.read_bytes())
            except Exception:  # noqa: BLE001  (an older or broken pickle: rebuild it)
                pass
        setup = compute()
        if self.disk_cache:
            try:
                from px2_twin.twin.stage_cache import atomic_write

                atomic_write(path, pickle.dumps(setup, protocol=pickle.HIGHEST_PROTOCOL))
            except Exception:  # noqa: BLE001  (best effort: the family is in memory either way)
                pass
        return setup

    def _ring_table(self, b: _Build) -> dict:
        """TWIN-RING: BAL-11's ring-down stretch table on the build's family (about 45 s), kept on disk next to the
        run_build cache (scratch/twin_cache/), loaded from there when present."""
        from px2_twin.twin.ring import RING_VERSION, load_ring_table

        if b.ring_table is None:
            path = CACHE_DIR / f"{b.name}_{b.key}_ring_table_{RING_VERSION}.pkl"
            b.ring_table = load_ring_table(b.setup, path if self.disk_cache else None)
        return b.ring_table

    def _dry_table(self, b: _Build) -> dict:
        """DRYFIRE-RING: the dry fire's solved past-brace poses and stretch table, built at the first dry fire asked for
        (1-3 min), kept on disk next to the ring-down table."""
        from px2_twin.twin.ring import RING_VERSION, load_dry_table

        if b.dry_table is None:
            path = CACHE_DIR / f"{b.name}_{b.key}_dry_table_{RING_VERSION}.pkl"
            b.dry_table = load_dry_table(b.setup, b.defn, b.cad, path if self.disk_cache else None)
        return b.dry_table

    def _gaps(self, b: _Build) -> Any:
        """TIMELINE-GAPS: what the smooth timeline takes from Play's cocking table and release model, per build."""
        if b.gaps is None:
            from px2_twin.twin import timeline_gaps as TG
            from px2_twin.twin.build import rear_pin
            from px2_twin.twin.toy_pack import get_pack

            path = CACHE_DIR / f"{b.name}_{b.key}_release_{TG.inputs_fingerprint()}.json"
            b.gaps = TG.TimelineGaps(get_pack(b.name, "cocking"),
                                     TG.release_inputs(b.res, b.cad, path if self.disk_cache else None), rear_pin(b.defn))
        return b.gaps

    def cycle_model(self, name: str, bolt_gr: float | None, ea_kN: float, ringdown: bool = False,
                    smooth: bool = False) -> Any:
        """ringdown (TWIN-RING): the shot output carries the run past BAL-03's end (``ringdown`` for a bolt,
        ``dry_fire_ringdown`` for the dry fire), which the adapter plays as the segment after_shot.ring_down."""
        from px2_twin.core.cycle_adapters import CycleModel

        b = self._builds[name]
        sims = dict(b.res.sims)
        sd = self.shot_output(name, bolt_gr, ea_kN)
        own = sd is b.res.sims["shot_dynamics"]
        if ringdown:
            sd = dict(sd)
            sd["dry_fire_ringdown" if bolt_gr is None else "ringdown"] = self.ring_output(name, bolt_gr, ea_kN, sd)
        sims["shot_dynamics"] = sd
        res = b.res.model_copy(update={"sims": sims})
        cm = CycleModel.from_result(res, cad=b.cad, engine=b.engine, shot="dry_fire" if bolt_gr is None else "timeline",
                                  smooth=smooth, gaps=self._gaps(b) if smooth else None)
        cm.shot_is_build_run = own
        return cm

    def _request_key(self, b: _Build, bolt_gr: float | None, ea_kN: float, n: int | None, include_shapes: bool,
                     ringdown: bool = False, smooth: bool = False) -> str:
        from px2_twin.sims.shot_dynamics.sim import SIM as SHOT_SIM
        from px2_twin.core.cycle import CONTRACT_VERSION

        req = {"service": SERVICE_VERSION, "build_key": b.key, "contract": CONTRACT_VERSION,
               "shot_sim": SHOT_SIM.version, "bolt_gr": bolt_gr, "ea_kN": ea_kN, "n": n, "shapes": include_shapes}
        # TWIN-MEAS: the answer's build block carries the measured inputs in force (labels read from
        # data/twin/measured_inputs.json, the preset, data/string_spec.json); their digest keeps a cached answer honest
        req["measured"] = hashlib.sha256(json.dumps(measured_inputs(b.res.design, b.defn), sort_keys=True)
                                         .encode("utf-8")).hexdigest()[:16]
        if ringdown:  # TWIN-RING: only then, so that every earlier answer keeps its key
            from px2_twin.twin.ring import RING_VERSION

            req["ringdown"] = RING_VERSION
        if smooth:  # TWIN-SMOOTH: likewise, only then
            from px2_twin.core.cycle_smooth import VERSION as SMOOTH_VERSION

            req["smooth"] = SMOOTH_VERSION
            from px2_twin.twin.timeline_gaps import inputs_fingerprint

            req["gaps"] = inputs_fingerprint()
        return hashlib.sha256(json.dumps(req, sort_keys=True).encode("utf-8")).hexdigest()[:32]

    def _timeline_body(self, build: str = DEFAULT_BUILD, bolt_gr: float | None = None, dry_fire: bool = False,
                       ea_kN: float | None = None, n: int | None = 241, include_shapes: bool = True,
                       effort: bool = False, ringdown: bool = False, smooth: bool = False,
                       fe: bool = False) -> tuple[str, str, str, tuple[str, bool, str | None], float]:
        t0 = time.perf_counter()
        if build not in list_builds():
            raise FileNotFoundError(f"unknown build {build!r}; known: {list_builds()}")
        defn = load_definition(build)
        if bolt_gr is None and not dry_fire:
            from px2_twin.sims.shot_dynamics.sim import TIMELINE_BOLT_GR

            bolt_gr = TIMELINE_BOLT_GR
        g, ea = validate_request(bolt_gr, dry_fire, ea_kN, defn)
        if n is not None:
            n = max(2, int(n))
        b = self._ready(build)
        key = self._request_key(b, g, ea, n, include_shapes, ringdown, smooth)
        body, status = self._answers.get(key), "hit (memory)"
        path = self.answer_dir / f"{build}_{key}.json"
        if body is None and self.disk_cache and path.exists():
            body, status = path.read_text(encoding="utf-8"), "hit (disk)"
            self._answers[key] = body
        if body is None:
            with self._solve:
                body = self._answers.get(key)
                if body is None:
                    body = self._compute(b, g, ea, n, include_shapes, ringdown, smooth)
                    self._answers[key] = body
                    if self.disk_cache:
                        self.answer_dir.mkdir(parents=True, exist_ok=True)
                        tmp = path.with_suffix(".tmp")
                        tmp.write_text(body, encoding="utf-8", newline="\n")
                        tmp.replace(path)
                    status = "computed"
        parsed = None
        eff = fs = sig = None
        if fe:
            from px2_twin.twin.fe_fields import (FE_FIELDS_DIR, active_mesh_info, compact_scales,
                                                 compute_fe_scales, fields_signature)

            sig = fields_signature(FE_FIELDS_DIR, active_mesh_info(build=build)["glb_sha256"])
            if sig != self._fe_sig:
                self._fe_scales.clear()
                self._gz = {k: v for k, v in self._gz.items() if k[2] is None}
                self._fe_sig = sig
            fs = self._fe_scales.get(key)
            if fs is None:
                parsed = json.loads(body)
                fs = json.dumps(compact_scales(compute_fe_scales(parsed, build=build)),
                                separators=(",", ":"), allow_nan=False)
                self._fe_scales[key] = fs
        if effort:
            eff = self._efforts.get(key)
            if eff is None:
                from px2_twin.twin.effort_timeline import effort_block

                parsed = parsed if parsed is not None else json.loads(body)
                eff = json.dumps(effort_block(parsed), separators=(",", ":"), allow_nan=False)
                self._efforts[key] = eff
            body = body[:-1] + ',"effort":' + eff + "}"
        if fe:
            body = body[:-1] + ',"fe_scales":' + fs + "}"
        return body, status, key, (key, effort, sig), t0

    def timeline(self, build: str = DEFAULT_BUILD, bolt_gr: float | None = None, dry_fire: bool = False,
                 ea_kN: float | None = None, n: int | None = 241, include_shapes: bool = True,
                 effort: bool = False, ringdown: bool = False, smooth: bool = False,
                 fe: bool = False) -> str:
        """The answer as a JSON string. Raises NotReady while the build warms, ValueError on a bad request.

        ``effort`` (TWIN-8, default off = TWIN-6's answer unchanged): add the ``effort`` block of
        ``px2_twin.twin.effort_timeline`` (per-sample effort of every part, rows, peaks, no-model list), computed from
        this answer's own samples and point results and cached in memory with it."""
        body, status, key, _gk, t0 = self._timeline_body(
            build=build, bolt_gr=bolt_gr, dry_fire=dry_fire, ea_kN=ea_kN, n=n,
            include_shapes=include_shapes, effort=effort, ringdown=ringdown, smooth=smooth, fe=fe,
        )
        prev = self._just_computed.pop(threading.get_ident(), None)
        if prev is not None and prev[0] == key and status == "hit (memory)":
            status, t0 = "computed", prev[1]
        cache = {"status": status, "seconds": round(time.perf_counter() - t0, 3), "key": key}
        return body[:-1] + ',"cache":' + json.dumps(cache) + "}"

    def timeline_gz(self, build: str = DEFAULT_BUILD, bolt_gr: float | None = None, dry_fire: bool = False,
                    ea_kN: float | None = None, n: int | None = 241, include_shapes: bool = True,
                    effort: bool = False, ringdown: bool = False, smooth: bool = False,
                    fe: bool = False) -> bytes | None:
        """Kept gzip bytes for a memory or disk hit, or None on the request that computed the answer."""
        body, status, key, gk, t0 = self._timeline_body(
            build=build, bolt_gr=bolt_gr, dry_fire=dry_fire, ea_kN=ea_kN, n=n,
            include_shapes=include_shapes, effort=effort, ringdown=ringdown, smooth=smooth, fe=fe,
        )
        tid = threading.get_ident()
        if not status.startswith("hit"):
            self._just_computed[tid] = (key, t0)
            return None
        self._just_computed.pop(tid, None)
        gz = self._gz.get(gk)
        if gz is None:
            gz = self._gz[gk] = gz_hit_body(body, key)
        return gz

    def _compute(self, b: _Build, bolt_gr: float | None, ea_kN: float, n: int | None, include_shapes: bool,
                 ringdown: bool = False, smooth: bool = False) -> str:
        cm = self.cycle_model(b.name, bolt_gr, ea_kN, ringdown, smooth)
        tl = cm.timeline(n=n, include_shapes=include_shapes)
        tl.validation = b.validation
        body = tl.model_dump(mode="json")
        sd = cm.shot.out
        body["shot"] = {
            "mode": "dry_fire" if bolt_gr is None else "bolt", "bolt_gr": bolt_gr, "ea_kN": ea_kN,
            "row": cm.shot.row, "E_shot_J": sd["E_shot_J"], "E_shot_basis": sd["E_shot_basis"],
            "latched_string_x_B": sd["latched_string_x_B"], "dt_us": sd["dt_us"],
            "source": ("shot_dynamics: the build's own run" if cm.shot_is_build_run else
                       "shot_dynamics.sim.rerun_shot: simulate() on the build's cached family and fields at this EA"),
            "provenance": sd["provenance"],
        }
        best = best_estimate(bolt_gr, sd["E_shot_J"], ea_kN, cm.shot.row["efficiency"])  # TWIN-HONEST: beside the upper estimate
        if best:
            body["shot"]["best_estimate"] = best
        if ringdown:
            body["shot"]["ringdown"] = cm.shot.ring
        bs = b.res.summary.get("build", {})
        body["build"] = {"name": b.name, "label": b.defn.get("label"), "definition_file": bs.get("definition"),
                         "definition": b.defn, "notes": list(b.defn.get("notes", [])), "cache_key": b.key,
                         "provenance": bs.get("provenance"),
                         # TWIN-MEAS: the measured inputs in force (count, names, sources; px2_twin/twin/measured.py).
                         # Labels only: no number of the answer depends on them.
                         "measured_inputs": measured_inputs(b.res.design, b.defn)}
        body["twin_request"] = {"build": b.name, "bolt_gr": bolt_gr, "dry_fire": bolt_gr is None, "ea_kN": ea_kN,
                                "n": n, "include_shapes": include_shapes, "service_version": SERVICE_VERSION}
        if ringdown:
            body["twin_request"]["ringdown"] = True
        if smooth:
            body["twin_request"]["smooth"] = True
        return json.dumps(body, separators=(",", ":"), allow_nan=False)


SERVICE = TwinService()
