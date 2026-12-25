"""TIMELINE-GAPS (Gabriel 12-22): the timeline the twin plays, without its two gaps. Used by the smooth answer only
(``CycleModel.attach_gaps``, set by ``TwinService.cycle_model`` for ``"smooth": true``); without it nothing changes.

1. The cocking stroke, to the rear stop and back. While the carriage holds the string, the string force, the cable
   tensions, the loads on the axles and limb tips, and the cam and limb poses come from the table Play cocks on (toy
   pack part=cocking: draw_force solved with the string on the carriage hooks, brace to rear stop). The whole stroke
   uses it, not the last 1.7 mm only: the curve the timeline had (the string on the nut's seat) is 3.8 % lower at full
   draw, so switching there would put a step at the join; at brace both are 0 N. On the way back the split between
   teeth and nut is the build's own hand-over table (px2_twin.core.string_handover), as in Play; the cams, limbs and
   cables are drawn there from the pack's own solve of the shared string (px2_twin.twin.handover_bow, BOW-JUMP).
   The carriage forces are carriage_statics' equations at every sample (return_stroke.solve_point_sense) on the force
   the teeth carry, friction against the motion. At the rear stop the hand eases off before the lever moves: the slot
   friction turns from against pulling to against returning with the carriage still (segment latch.ease_off, each sample
   in balance; how friction is shared on the way, evenly by both pins, is assumed). Off the teeth the string puts no load on the lever; weight and sliding drag have no model, and the sample
   says so.
2. The release. The nut, sear and string start together at t = 0 of the shot: nut and sear from the release model
   (docs/trig_stops/release_model.py) driven by this shot's own string (px2_twin.toy.toy_trigger.release_from_shot, the
   table Play's shot pack carries), read at the shot sim's own time_s; string, cams, limbs and bolt stay shot_dynamics' samples. The release segment is the instant of the break:
   everything held latched while the drawing passes from draw_force's latched state to the shot's t = 0 (marked blend).
"""

from __future__ import annotations

import bisect
import hashlib
import json
import math
import os
from pathlib import Path
from types import SimpleNamespace
from typing import Any

from px2_twin.core import string_handover as SH
from px2_twin.core.cycle import Contact, Force, LineContact, Missing, Scalar

VERSION = "1.2.0"   # 1.2.0: the bow's own pose through the hand-over (BOW-JUMP). 1.1.0: nut and sear driven by each shot's own string
MODELS_MEET = 0.02     # the hooks table and the hand-over table may differ by this at the rear stop (the task's park limit)
EASE_SHARE = 0.15      # part of pull_away's u span given to ease_off, the hand easing off on the rear stop (display only)
RELEASE_SHARE = 0.25   # part of the release segment's u span it keeps (nothing moves in it now); the shot gets the rest
NUT_ARM_MM, SEAR_ARM_MM = 10.0, 20.0   # lever arms turning angles into mm for the extra release samples (assumed size)
RELEASE_TOL_MM = 0.5   # drawn nut / sear motion within this of the release model between two samples
REPO = Path(__file__).resolve().parents[2]
SRC_BOW = "toy pack part=cocking (draw_force, string on the carriage hooks; linear between table points)"
SRC_POSE = "; cams, limbs and cables: the same pack's handover_bow (string_handover solved on the hooks table's seat)"
SRC_CAR = "carriage_statics' equations (return_stroke.solve_point_sense) on the string force the teeth carry"
SRC_HO = "px2_twin.core.string_handover (latch_contact.handover table)"
SRC_REL = "release model (docs/trig_stops/release_model.py) driven by this shot's string, as Play, at this sample's shot time"
BOW_FORCES = ("strings_on_axle_", "string_tension_", "cable_tension_", "pin_load_", "tip_on_limb_", "string_on_nut",
              "string_on_hooks")
CARRIAGE_FORCES = ("midarm_on_carriage", "hand_on_lever", "front_pin_slot", "rear_pin_slot")
DROPPED_NOTES = ("carriage_statics forces not attached", "two string forces in this sample",
                 "carriage forces are carriage_statics' solve")
NO_RETURN_LOAD = ("the string is on the nut and puts no load on the carriage (0 N on the lever from it); the hand force "
                  "left, the weight and sliding drag of the carriage and lever, is not modelled")
SIM = {"provenance": "simulated", "basis": "derived"}
RULE = {"provenance": "assumed", "basis": "adapter"}


class CockingTable:
    """The hooks table of the cocking pack, read linearly as Play reads it."""

    def __init__(self, pack: dict[str, Any]) -> None:
        t = pack["tables"]["hooks"]
        self.xs = [float(v) for v in t["x"]["values"]]
        self.cols = {k: c["values"] for k, c in t["columns"].items()}
        tp = self.cols["Tp_N"]
        if any(b >= a for a, b in zip(tp, tp[1:])):
            raise ValueError("cocking table: Tp does not fall along x (the hand-over needs it to)")
        self._neg_tp = [-float(v) for v in tp]
        hb = (pack.get("handover_bow") or {}).get("table")
        self.bow = None if hb is None else ([float(v) for v in hb["x"]["values"]],
                                            {k: c["values"] for k, c in hb["columns"].items()})

    def _at(self, col: str, i: int, f: float) -> Any:
        a, b = self.cols[col][i], self.cols[col][i + 1]
        if isinstance(a, (list, tuple)):
            return [[p + (q - p) * f for p, q in zip(u, v)] if isinstance(u, (list, tuple)) else u + (v - u) * f
                    for u, v in zip(a, b)]
        return a + (b - a) * f

    def row(self, x: float) -> dict[str, Any]:
        """draw_force's row format (cycle_adapters._draw_state) at rear-pin x."""
        x = min(self.xs[-1], max(self.xs[0], x))
        i = min(len(self.xs) - 2, max(0, bisect.bisect_right(self.xs, x) - 1))
        f = (x - self.xs[i]) / (self.xs[i + 1] - self.xs[i])
        g = lambda c: self._at(c, i, f)  # noqa: E731
        pairs = lambda v: v if isinstance(v[0], (list, tuple)) else [v[k:k + 2] for k in range(0, len(v), 2)]  # noqa: E731
        line = pairs(g("string_primary_left_xy"))
        (ax, ay), (bx, by) = line[-1], line[-2]
        n = math.hypot(bx - ax, by - ay) or 1.0
        return {"hook_N": g("string_force_N"), "Tp_N": g("Tp_N"), "Ts_N": g("Ts_N"), "sigma_MPa": g("limb_sigma_MPa"),
                "strain_pct": g("limb_strain_pct"), "U_J": g("limb_energy_J"), "tip_deg": g("limb_tip_deg"),
                "phi_deg": g("cam_phi_deg"), "draw_mm": g("draw_mm"), "axle_xy": (g("axle_x_mm"), g("axle_y_mm")),
                "Fx_N": g("axle_load_x_N"), "Fy_N": g("axle_load_y_N"), "limb_xy": pairs(g("limb_left_xy")),
                "primary_tangent_xy": tuple(g("primary_tangent_xy")),
                "secondary_tangent_xy": tuple(g("secondary_tangent_xy")), "u_primary": ((bx - ax) / n, (by - ay) / n)}

    def shared_pose(self, x: float) -> dict[str, Any]:
        """The bow's own pose while teeth and nut share the string at rear-pin x, as entries of ``row`` (empty: this
        build has no such table). Poses only: forces and strains stay the row's."""
        if self.bow is None:
            return {}
        xs, cols = self.bow
        x = min(xs[-1], max(xs[0], x))
        i = min(len(xs) - 2, max(0, bisect.bisect_right(xs, x) - 1))
        f = (x - xs[i]) / (xs[i + 1] - xs[i])
        q = {k: [a + (b - a) * f for a, b in zip(v[i], v[i + 1])] if isinstance(v[i], (list, tuple))
             else v[i] + (v[i + 1] - v[i]) * f for k, v in cols.items()}
        bx, by, ax, ay = q["string_primary_left_xy"][-4:]
        n = math.hypot(bx - ax, by - ay) or 1.0
        limb = q["limb_left_xy"]
        return {"tip_deg": q["limb_tip_deg"], "phi_deg": q["cam_phi_deg"], "axle_xy": (q["axle_x_mm"], q["axle_y_mm"]),
                "limb_xy": [limb[k:k + 2] for k in range(0, len(limb), 2)],
                "primary_tangent_xy": tuple(q["primary_tangent_xy"]),
                "secondary_tangent_xy": tuple(q["secondary_tangent_xy"]), "u_primary": ((bx - ax) / n, (by - ay) / n)}

    def x_at_tp(self, tp: float) -> float:
        """Rear-pin x where the table's Tp is tp (Play's rule for the bow while teeth and nut share the string)."""
        v = -float(tp)
        if v <= self._neg_tp[0]:
            return self.xs[0]
        if v >= self._neg_tp[-1]:
            return self.xs[-1]
        i = bisect.bisect_right(self._neg_tp, v) - 1
        a, b = self._neg_tp[i], self._neg_tp[i + 1]
        return self.xs[i] + (v - a) / (b - a) * (self.xs[i + 1] - self.xs[i])


class ReleaseModel:
    """Nut, sear and trigger after the break, as Play replays them: opening angles from the latched pose."""

    def __init__(self, replay: dict[str, Any], roll: dict[str, Any]) -> None:
        self.t = [float(r[0]) for r in replay["rows"]]  # ms
        self.nut = [float(r[2]) for r in replay["rows"]]
        self.sear = [float(r[3]) for r in replay["rows"]]
        self.x = [float(r[1]) - float(replay["rows"][0][1]) for r in replay["rows"]]  # the string on it, mm from latched
        self.horn = replay["horn_x_mm"]  # [nut opening deg, how far forward the horn lets the string be, mm]
        self.events = {k: float(v) for k, v in replay["events"].items()}
        self.so = [float(v) for v in roll["sear_open_deg"]]
        self.floor = [float(v) for v in roll["trigger_min_deg"]]

    @staticmethod
    def _lin(xs: list[float], ys: list[float], x: float) -> float:
        if x <= xs[0]:
            return ys[0]
        if x >= xs[-1]:
            return ys[-1]
        i = bisect.bisect_right(xs, x) - 1
        return ys[i] + (ys[i + 1] - ys[i]) * (x - xs[i]) / (xs[i + 1] - xs[i])

    def string_x(self, t_ms: float) -> float:
        """Travel of the string the release model turns the nut with, mm forward of latched."""
        return self._lin(self.t, self.x, t_ms)

    def horn_x(self, nut_open_deg: float) -> float:
        """How far forward of latched the nut's front horn lets the string be at this opening, mm."""
        return self._lin([r[0] for r in self.horn], [r[1] for r in self.horn], nut_open_deg)

    def at(self, t_ms: float) -> tuple[float, float, float]:
        """(nut opening, sear opening, smallest trigger angle the sear's roller leaves), deg."""
        sear = self._lin(self.t, self.sear, t_ms)
        return self._lin(self.t, self.nut, t_ms), sear, self._lin(self.so, self.floor, sear)


def release_inputs(res: Any, cad: Any, cache: Path | None = None) -> dict[str, Any]:
    """What every shot's release takes from the build: the latch's pose at the break and open (``poses``) and the roller
    limit of its latch outlines (``roll``) (seconds; kept in ``cache``, whose name carries the build key and
    ``inputs_fingerprint``)."""
    if cache is not None and cache.exists():
        return json.loads(cache.read_text(encoding="utf-8"))
    from px2_twin.sims.latch_contact.sim import _build_latch_cfg, _LatchSim
    from px2_twin.toy import toy_trigger as TT

    lc = res.sims["latch_contact"]
    sim = _LatchSim(_build_latch_cfg(res.design, cad))
    brk = [f for f in lc["frames"] if f["phase"] == "trigger_pull"][-1]
    roll = TT.roll_limit(sim, {}, float(brk["sear_deg"]), TT.ROLL_OPEN_DEG,
                         trig_from_deg=float(brk["trigger_deg"]))
    kept = {"poses": TT.release_poses(sim, lc),
            "roll": {k: [float(v) for v in roll[k]] for k in ("sear_open_deg", "trigger_min_deg")}}
    if cache is not None:
        cache.parent.mkdir(parents=True, exist_ok=True)
        tmp = cache.with_suffix(f".{os.getpid()}.tmp")
        tmp.write_text(json.dumps(kept, separators=(",", ":")), encoding="utf-8", newline="\n")
        tmp.replace(cache)
    return kept


def inputs_fingerprint() -> str:
    """The code and data outside the build's own cache key that this module's numbers come from."""
    from px2_twin.toy.toy_trigger import SEAR_STOP_FILE
    from px2_twin.twin.toy_pack import toy_code_fingerprint

    h = hashlib.sha256(f"{VERSION}|{toy_code_fingerprint()}".encode())
    for p in (REPO / "docs" / "trig_stops" / "release_model.py", SEAR_STOP_FILE):
        h.update(p.read_bytes().replace(b"\r\n", b"\n"))
    return h.hexdigest()[:16]


class TimelineGaps:
    def __init__(self, cocking_pack: dict[str, Any], release: dict[str, Any], rear_pin: dict | None = None) -> None:
        self.table = CockingTable(cocking_pack)
        self.release_in = release  # release_inputs
        self._releases: dict[str, ReleaseModel] = {}
        self.rear_pin = rear_pin
        self._flanks: Any = None

    RELEASE_NOTE = ("the sear breaks here and everything is still latched; nut, sear, string, cams, limbs and bolt start "
                    "together at t = 0 of the shot (next stage). The release stage is only the drawing passing from "
                    "draw_force's latched state to the shot's own first sample")

    @staticmethod
    def add_segments(table: dict[tuple[str, str], tuple]) -> None:
        """latch.ease_off: the rear-stop pose of pull_away's first frame, held while the hand eases off."""
        _, _, c0, _, _, _, _, state, _ = table[("latch", "pull_away")]
        table[("latch", "ease_off")] = (
            "friction_turned", "-", 0.0, 1.0, ["carriage_statics", "draw_force", "latch_contact"], True, [0.0, 0.5, 1.0],
            lambda _c: state(c0), "On the rear stop, nothing moves: the hand eases off until the slot friction has turned "
            "from holding against the pull to holding against the string.")

    def spans(self, spans: list[tuple[str, str, float]]) -> list[tuple[str, str, float]]:
        """The release segment keeps RELEASE_SHARE of its u, launch gets the rest; ease_off takes
        EASE_SHARE of pull_away's; every other span as given."""
        w = {n: v for _, n, v in spans}
        if self.joined:
            i = next(k for k, v in enumerate(spans) if v[1] == "pull_away")
            p, n, v = spans[i]
            spans = [*spans[:i], (p, "ease_off", v * EASE_SHARE), (p, n, v * (1.0 - EASE_SHARE)), *spans[i + 1:]]
        give = w.get("release", 0.0) * (1.0 - RELEASE_SHARE) if "launch" in w else 0.0
        return [(p, n, v - give if n == "release" else v + give if n == "launch" else v) for p, n, v in spans]

    def prepare(self, cm: Any) -> None:
        """Checks that this build's two tables meet (the spec's park limit), before its segments are built."""
        self.off_by = None
        if cm.ho:
            # the table's pose at nut_on_sear is the fully latched state (the solver's nut-only answer at that single x)
            # between two shared ones: read through it, the string would go to the nut and back within 0.25 mm
            end = float(cm.ho["transitions"]["teeth_release_x_B"])
            cm.ho = {**cm.ho, "poses": [p for p in cm.ho["poses"] if p["phase"] != "nut" or p["carriage_x_B"] > end - 1e-9]}
            r = SH.at(cm.ho, float(cm.design.carriage.rear_stop_x_B) + float(cm.ho["hx"]))
            self.off_by = abs(self.table.row(float(cm.design.carriage.rear_stop_x_B))["hook_N"] / r["F_carriage_N"] - 1.0)
        self.joined = self.off_by is not None and self.off_by <= MODELS_MEET

    def describe(self, segs: list[Any]) -> None:
        """What the segments play now, in their own words."""
        for g in segs:
            if g.meta.name == "release":
                g.meta.sources = ["latch_contact", "draw_force", "shot_dynamics"]
                g.meta.description = ("The instant the sear breaks: all parts latched, the drawing passes from draw_force's "
                                      "latched state to the shot's t = 0.")
            elif g.meta.name in ("draw", "close", "pull_away") and self.joined:
                g.meta.description += (" Bow loads and poses from the hooks table Play cocks on; lever loads by "
                                       "carriage_statics' equations at each sample.")
            elif g.meta.name in ("launch", "after_shot", "ring_down") and g.meta.coord_name == "time_s":
                g.meta.description += " Nut, sear and trigger from the release model driven by this shot's string, on the same clock."

    def apply(self, cm: Any, s: Any) -> None:
        """One assembled sample, before the display layer draws it."""
        if s.phase in ("draw", "latch", "stow"):
            if self.joined or s.phase == "stow":
                self.cocking(cm, s)
            elif s.phase == "latch":
                s.notes.append("the cocking stroke of this build stays on draw_force's nut-seat curve: its hooks table and "
                               "its hand-over table " + ("are not both there" if self.off_by is None else
                               f"differ by {100.0 * self.off_by:.1f} % at the rear stop (limit {100.0 * MODELS_MEET:g} %)")
                               + ", so joining them would draw a step")
        elif s.phase in ("launch", "after_shot"):
            self.opening(cm, s)

    # ---- 1. the cocking stroke ---------------------------------------------------------------------------------

    def cocking(self, cm: Any, s: Any) -> None:
        """Rewrite the bow and carriage loads of one draw, latch or stow sample (before the display layer draws it)."""
        car = s.poses["carriage"].origin_B
        x = float(car[0])
        back = s.segment in ("ease_off", "pull_away")
        if s.phase == "stow":
            self._off_the_teeth(s)
            return
        ho = None
        if back:
            tr = cm.ho["transitions"]
            xc = x + float(cm.ho["hx"])
            if xc >= tr["teeth_release_x_B"]:
                self._off_the_teeth(s)
                return
            if xc >= tr["nut_touch_x_B"]:
                ho = SH.at(cm.ho, xc)
        row = self.table.row(x if ho is None else self.table.x_at_tp(ho["Tp_N"]))
        if ho is not None:
            row.update(self.table.shared_pose(x))
        f_car = float(row["hook_N"]) if ho is None else float(ho["F_carriage_N"])
        f_nut = 0.0 if ho is None else float(ho["F_nut_N"])
        sense = 1.0 - 2.0 * float(s.coord_value) if s.segment == "ease_off" else -1.0 if back else 1.0
        self._bow(cm, s, row, x, ho)
        self._string_supports(cm, s, x, f_car, f_nut, ho)
        self._carriage(cm, s, x, f_car, sense)
        if s.segment == "ease_off":
            s.notes.append(f"on the rear stop, lever still: the hand eases off and the slot friction turns round (here "
                           f"{sense:+.2f} of its full value, + = against pulling); both pins turn evenly (assumed), and "
                           "how long it takes is a display choice")

    def _bow(self, cm: Any, s: Any, row: dict[str, Any], x: float, ho: dict | None) -> None:
        S = s.scalars
        s.forces = [f for f in s.forces if not f.id.startswith(BOW_FORCES)]
        s.missing = [m for m in s.missing if not m.item.startswith(("cams, limb tips", "carriage forces"))]
        s.notes = [n for n in s.notes if not n.startswith(DROPPED_NOTES)]
        for k in ("limb_strain_overtravel_pct", "draw_mm_overtravel", "string_force_overtravel_N",
                  "carriage_hand_overtravel_N"):
            S.pop(k, None)
        sx = x + float(cm.design.carriage.hx)
        sz = float(S["string_z_B"].value) if "string_z_B" in S else float(cm.design.carriage.zs)
        from px2_twin.core.string_seat import seat_for

        src = SRC_BOW if ho is None else SRC_BOW + ", at the draw where its Tp is the hand-over's (as Play)" + (
            SRC_POSE if self.table.bow else "")
        cm._draw_state(s, sx, sz, "carriage", "derived", hooks_from_draw_force=False,
                       seat=seat_for(s.phase, "carriage") if cm._on_seats() else None, row=row, row_src=src)
        S["string_x_B"] = Scalar(value=sx if ho is None else float(ho["centre_x_B"]), unit="mm",
                                 source="string seat on the carriage (rear pin + carriage.hx)" if ho is None else SRC_HO,
                                 **SIM)
        full = cm.df.brace_x_B - cm.df.full_draw_string_x_B
        if float(row["draw_mm"]) > full + 1e-6:
            # the 0.77 % limb rule is judged at full draw; the cocking peak past it is reported under its own name
            # (TWIN-GAB5), so the effort rows keep the full-draw value there
            S["limb_strain_overtravel_pct"] = S.pop("limb_strain_pct")
            s.missing.append(Missing(
                item="limb strain for the limb rule (judged at full draw)",
                reason=f"draw {float(row['draw_mm']):.2f} mm is outside full-draw range (0 to {full:.2f} mm): the cocking "
                "peak is limb_strain_overtravel_pct", owner="draw_force"))

    def _string_supports(self, cm: Any, s: Any, x: float, f_car: float, f_nut: float, ho: dict | None) -> None:
        S = s.scalars
        sx, sz = float(S["string_x_B"].value), float(S["string_z_B"].value) if "string_z_B" in S else 0.0
        src = SRC_BOW if ho is None else SRC_HO
        fwd = (1.0, 0.0, 0.0)
        seat_x = x + float(cm.design.carriage.hx)
        s.string_holder = "carriage"
        S["string_holder"] = Scalar(value="carriage", source=src, **SIM)
        s.forces.append(Force(id="string_on_hooks", on="carriage", value_N=f_car, point_B=(seat_x, 0.0, sz),
                              direction_B=fwd, source=src, **SIM))
        if ho is not None:
            s.forces.append(Force(id="string_on_nut", on="nut", value_N=f_nut, point_B=(sx, 0.0, sz), direction_B=fwd,
                                  source=src, **SIM))
        for c in s.contacts:
            if c.id == "hook_string":
                c.active, c.point_B, c.normal_force_N, c.normal_B = True, (seat_x, 0.0, sz), f_car, fwd
            elif c.id == "nut_string":
                c.active, c.normal_force_N = ho is not None, f_nut if ho is not None else None
                c.point_B = (sx, 0.0, sz) if ho is not None else None
            else:
                continue
            c.source, c.provenance, c.basis = src, "simulated", "derived"
        if s.segment not in ("ease_off", "pull_away"):
            return
        # nut -> sear -> trigger: latch_contact solves it latched under the whole string force; until then it follows
        # the string's torque on the nut
        end = cm.lc.pull_end
        share = 0.0 if ho is None else float(ho["nut_torque_Nmm"]) / float(cm.ho["poses"][-1]["nut_torque_Nmm"])
        S.pop("trigger_breakaway_force_N", None)
        s.contacts = [c for c in s.contacts if c.id not in ("nut_sear", "sear_trigger")]
        s.missing = [m for m in s.missing if not m.item.startswith("trigger finger / break-away")]
        for cid, bodies, pk, nk, fk in (("nut_sear", ("nut", "sear"), "contact_ns_B", "fn_ns_B", "N_ns_N"),
                                        ("sear_trigger", ("sear", "trigger"), "contact_st_B", "fn_st_B", "N_st_N")):
            pt, nv = end.get(pk), end.get(nk)
            on = share > 0.0 and pt is not None
            s.contacts.append(Contact(
                id=cid, bodies=bodies, active=on, evaluated=True, normal_on=bodies[1],
                point_B=(float(pt[0]), 0.0, float(pt[1])) if on else None,
                normal_B=(float(nv[0]), 0.0, float(nv[1])) if on and nv is not None else None,
                normal_force_N=share * float(end.get(fk) or 0.0),
                source=f"latch_contact (latched, whole string force) x the string's torque on the nut ({SRC_HO}); the "
                       "return springs' few newtons left out", **SIM))

    def _off_the_teeth(self, s: Any) -> None:
        s.missing = [m for m in s.missing if not m.item.startswith("carriage motion and hand force")]
        s.missing.append(Missing(item="hand force on the return stroke, string off the carriage", reason=NO_RETURN_LOAD,
                                 owner="carriage_statics / stow_kinematics"))
        s.notes = [n for n in s.notes if not n.startswith("carriage_statics forces not attached")]

    def _carriage(self, cm: Any, s: Any, x: float, f: float, sense: float) -> None:
        from px2_twin.sims.carriage_statics.return_stroke import solve_point_sense

        dsg, S = cm.design, s.scalars
        cg, ps, lv = dsg.carriage, dsg.plates_sliders, dsg.lever
        r = solve_point_sense(dsg, x, f, sense)
        way = "pulling" if sense >= 1.0 else "letting the lever come back" if sense <= -1.0 else "friction turning round"
        src = f"{SRC_CAR}, {way}"
        area = 2.0 * ps.slider_flat_mm * (ps.t_out_mm + ps.t_mid_mm)  # carriage_statics.sim._solve_point's formulas
        bend = 8.0 * ps.pin_bending_a_mm / (math.pi * ps.dowel_d_mm ** 3)
        n1, n2 = r["N1"], r["N2"]
        for k, v, unit in (("F_N", f, "N"), ("hand_N", r["hand_signed_N"], "N"), ("C_N", r["C"], "N"), ("N1_N", n1, "N"),
                           ("N2_N", n2, "N"), ("p1_MPa", ps.K_uneven * abs(n1) / area, "MPa"),
                           ("p2_MPa", ps.K_uneven * abs(n2) / area, "MPa"), ("sb1_MPa", bend * abs(n1), "MPa"),
                           ("sb2_MPa", bend * abs(n2), "MPa"), ("lever_angle_deg", r["lever_deg"], "deg"),
                           ("jam", r["jam"], ""), ("string_x_B", x + float(cg.hx), "mm")):
            S[f"carriage_{k}"] = Scalar(value=v, unit=unit, source=src, **SIM)
        s.forces = [q for q in s.forces if not q.id.startswith(CARRIAGE_FORCES)]
        s.contacts = [c for c in s.contacts if c.id not in ("front_pin_slot", "rear_pin_slot")]
        u, rp = r["u"], (x, float(cg.zR))
        s.forces.append(Force(id="midarm_on_carriage", on="carriage", value_N=r["C"],
                              point_B=(x + cg.qx, 0.0, cg.zR + cg.qz), direction_B=(-u[0], 0.0, -u[1]), source=src, **SIM))
        s.forces.append(Force(id="hand_on_lever", on="lever", value_N=r["hand_signed_N"], source=src, **SIM,
                              note=f"at grip radius {lv.grip_radius_mm} mm, normal to the lever; {way}"))
        mu, hw = float(ps.mu) * abs(sense), float(ps.slot_width_mm) / 2.0
        fdir = (1.0 if sense >= 0.0 else -1.0, 0.0, 0.0)  # on the carriage, against its motion
        for cid, pin, n in (("front_pin_slot", (x + cg.dx, cg.zF), n1), ("rear_pin_slot", rp, n2)):
            sg = 1.0 if n >= 0.0 else -1.0
            pt = (pin[0], 0.0, pin[1] - sg * hw)
            s.contacts.append(Contact(id=cid, bodies=("carriage", "plates"), active=True, point_B=pt,
                                      normal_B=(0.0, 0.0, sg), normal_on="carriage", normal_force_N=abs(n),
                                      friction_force_N=mu * abs(n), friction_direction_B=fdir, source=src, **SIM))
            s.forces.append(Force(id=f"{cid}_normal", on="carriage", value_N=abs(n), point_B=pt,
                                  direction_B=(0.0, 0.0, sg), source=src, **SIM))
            s.forces.append(Force(id=f"{cid}_friction", on="carriage", value_N=mu * abs(n), point_B=pt, direction_B=fdir,
                                  source=src, **SIM, note=f"Coulomb friction, mu {ps.mu} (assumed), against the motion"))
        tilt = float(s.poses["carriage"].angle_deg)
        if abs(tilt) > 1e-3:
            s.notes.append(f"carriage loads are solved with the carriage upright; the pose shown is tilted {tilt:.3f} deg")
        self._slider_flanks(cm, s, r)

    def _slider_flanks(self, cm: Any, s: Any, r: dict[str, Any]) -> None:
        """slider_beam's per-slider model on this sample's pin loads (the same beam as its stored paths)."""
        s.line_contacts = []
        if cm.ps is None:
            return
        if self._flanks is None:
            from px2_twin.sims.slider_beam.per_slider import PerSliderModel
            from px2_twin.sims.slider_beam.trig22 import rear_pin_design

            self._flanks = PerSliderModel(cm.design, rear_pin_design(cm.design, self.rear_pin))
        got = self._flanks.evaluate([SimpleNamespace(C_N=r["C"], u_coupler=r["u"], N1_N=r["N1"], N2_N=r["N2"])])
        flat = float(cm.design.plates_sliders.slider_flat_mm)
        count = {"D1": 0, "D2": 0}
        for m in cm.ps.meta:
            pin = m["id"].split("_", 1)[0]
            j = count[pin]
            count[pin] += 1
            v = {k: float(a[0, j]) for k, a in got[pin].items()}
            s.line_contacts.append(LineContact(
                id=m["id"], bodies=("carriage", "plates"), on_pin=m["on_pin"], cad_part=m["cad_part"],
                y_range_B=tuple(m["y_range_B"]), load_N=v["load_N"], p_mean_MPa=v["p_mean_MPa"],
                p_peak_MPa=v["p_peak_MPa"], p_bore_peak_MPa=v["p_peak_MPa"] * flat / float(m["dowel_d_mm"]),
                pv_MPa_mps=v["p_mean_MPa"] * cm.ps.speed_mps, wall="upper" if v["net_N"] >= 0.0 else "lower",
                net_N=v["net_N"], source=cm.ps.source))

    # ---- 2. the release ----------------------------------------------------------------------------------------

    def release(self, cm: Any) -> ReleaseModel:
        """Nut and sear of this model's shot, driven by its string (about a second per shot, kept per build)."""
        from px2_twin.toy import toy_trigger as TT

        rows = cm.shot.out["dry_fire_timeline" if cm.shot.mode == "dry_fire" else "timeline"]
        key = repr([(r["time_s"], r["nock_B"][0]) for r in rows if r["time_s"] <= 9e-3])
        if key not in self._releases:
            self._releases[key] = ReleaseModel(TT.release_from_shot(rows, self.release_in["poses"]), self.release_in["roll"])
        return self._releases[key]

    def opening(self, cm: Any, s: Any) -> None:
        """Nut, sear and trigger of one shot sample, on the shot's clock from the latched pose at the break."""
        t = s.scalars.get("time_s")
        if t is None:
            return
        rel = self.release(cm)
        nut, sear, floor = rel.at(float(t.value) * 1e3)
        ref = self._latched(cm)
        note = (f"nut and sear: {SRC_REL}; the shot does not feel them (it lets the string go at once), no friction; it "
                f"ends at {rel.t[-1]:.2f} ms, the last pose is held")
        for part, a, src in (("nut", ref["nut"].angle_deg - nut, SRC_REL), ("sear", ref["sear"].angle_deg + sear, SRC_REL),
                             ("trigger", min(ref["trigger"].angle_deg, -floor),
                              "display rule: the trigger stays where the finger broke the shot, or as far back as the "
                              "opening sear's roller pushes it (latch_contact outlines)")):
            pv = SIM if part != "trigger" else RULE
            s.poses[part] = ref[part].model_copy(update={"angle_deg": float(a), "source": src, **pv})
        s.notes = [n for n in s.notes if not n.startswith("nut, sear, trigger: last latch_contact fire frame")] + [note]
        s.scalars.pop("latch_t_mm", None)

    @staticmethod
    def _latched(cm: Any) -> dict[str, Any]:
        """The trigger group at the break: latch_contact's first release frame (kept in the model's own cache)."""
        if "gaps_latched" not in cm._sm_cache:
            rel = next(g for g in cm.segs if g.meta.phase == "release")
            cm._sm_cache["gaps_latched"] = cm._assemble(rel, rel.meta.coord_start, rel.meta.u0,
                                                        rel.state(rel.meta.coord_start)).poses
        return cm._sm_cache["gaps_latched"]

    def extra_keys(self, cm: Any, keys: list[float]) -> list[float]:
        """The shot sim's own sample times that the nut and sear need while they open (straight lines between two kept
        samples stay within RELEASE_TOL_MM of the release model at every native time between them)."""
        rel = self.release(cm)
        ks = [k for k in keys if k * 1e3 <= rel.t[-1]] + [k for k in keys if k * 1e3 > rel.t[-1]][:1]
        ang = [rel.at(k * 1e3) for k in ks]
        Y = [(math.radians(a) * NUT_ARM_MM, math.radians(b) * SEAR_ARM_MM, math.radians(c) * SEAR_ARM_MM) for a, b, c in ang]
        keep, k = [0] if ks else [], 0
        while k < len(ks) - 1:
            j = k + 1
            while j + 1 < len(ks) and all(
                    abs(Y[k][c] + (Y[j + 1][c] - Y[k][c]) * (ks[m] - ks[k]) / (ks[j + 1] - ks[k]) - Y[m][c]) <= RELEASE_TOL_MM
                    for m in range(k + 1, j + 1) for c in range(3)):
                j += 1
            keep.append(j)
            k = j
        return [ks[i] for i in keep]


__all__ = ["CockingTable", "ReleaseModel", "TimelineGaps", "inputs_fingerprint", "release_inputs"]
