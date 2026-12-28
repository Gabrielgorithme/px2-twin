"""STR-HAND: the string's hand-over from the carriage teeth to the nut as one continuous contact phase.

Gabriel (12-05): "there is a transition phase where the nut starts catching while the string still contacts the
sliders, so the string shape is more intricate." This module is the one model of that phase. latch_contact (its
per-frame contact set and support forces), the seat function (``string_seat.contact_set_at``) and the twin's hand-over
channel and drawing (``core.cycle_adapters``) all call it; nothing else models the hand-over.

Frame B, mm, N. Plan view (x, y >= 0) of one half of the primary string, symmetric about y 0; z per point.

Supports (each is a kink arc of the served cord's centreline, STR-SEAT convention: centre (seat x + r, kink_y), r =
edge radius + served offset 1.336 mm; the cord is pulled forward (+x), every support is in front of it):

- ``nut``: the frozen NutV2 seat (``string_seat.seat("nut")``: side face |y| 3.3125, R0.5 roll-out -> kink (2.8125,
  1.836)). Its centre-run x turns with the nut about the pivot (B -185.9867, 16.0), axis -y (``nut_seat_xz``).
- ``teeth``: the CAR-W carriage teeth as built (``TEETH``), read from TWIN-EXP2's mesh set px2_2026-12-07_final
  (PlateSliderV3 / _M in the carriage frame, rear pin origin, at the string's height z_C 18.8-19.8): rear face at
  x_C -1.30 (notch bottom -1.42 at z_C 18.8), flat from |y| 3.9 to 4.5, then an R1.5 round (fit residual < 0.04 mm)
  to the side face at |y| 6.0 -> kink (4.5, 2.836). ``sliders`` (STR-SEAT's |y| 10 sharp-edge seat, what draw_force's
  hook draw of the builds still uses) is the other carriage seat, for the cross-check against STR-SEAT section 5 and
  for builds that keep it.

Phases, as the carriage goes forward from the rear stop (``carriage_x``: the carriage's centre-run x, rear pin + hx):

- ``carriage``: only the carriage touches (nut seat in front of the cord).
- ``carriage+nut turning``: the nut, over-closed by latch_contact's spring bias (``nut_over_deg``), meets the cord and
  is pushed open by it onto the sear; it carries only its return spring (no spring torque in the latch spec: 0 N,
  assumed). The cord stays on the teeth.
- ``carriage+nut``: the nut stands on the sear (latched angle); its seat holds the centre run while the teeth, going
  forward, still wrap the cord: the half-string runs centre -> nut arc -> straight -> teeth arc -> cam. The limbs see
  the carriage state with the string shortened by the detour dL (STR-SEAT section 5's model, here with the arcs
  exact and the climb in z): draw_force is solved with delta_Lp - dL at the teeth kink.
- ``nut``: the teeth have left the cord (their arc is inside the taut path): the latched state on the nut kink.

Per pose: contact set, the 3D half path, tension Tp, the force on each support (vector, N), the nut's torque about its
pivot (N.mm, positive = pushing the nut open, the sense latch_contact's string torque uses; the sear holds it), and the
string share each support carries. Labels: geometry from CAD (mesh read) and STR-SEAT; forces simulated (draw_force on
the build's limb E and an assumed served offset); the nut's return spring assumed 0.
"""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass, field, replace
from typing import Any, Callable

from px2_twin.core.string_seat import Seat, seat

VERSION = "1.1.0"  # STRETCH-ON: with strings that stretch, the string shortened by the detour keeps the whole string's brace tension as its reference

# CAR-W teeth as built (mesh px2_2026-12-07_final, read by STR-HAND, docs/handoffs/STR-HAND.md section 2)
TEETH_EDGE_Y_B = 6.0
TEETH_EDGE_R_MM = 1.5
TEETH_INNER_Y_B = 3.9
TEETH_REAR_FACE_XC = -1.30  # carriage frame x of the rear face at z_C 19.5 (seat hx -2.8 + offset 1.336 = -1.464)
TEETH_MESH = "px2_2026-12-07_final"

# NutV2 pivot (frame B) and its turn axis (-y), as the twin poses the nut (meshes parts.json cad_pose)
NUT_PIVOT_B = (-185.9867, 16.0)
NUT_GROOVE_Z_B = 25.0831  # latch_contact.CAD_STRING_GROOVE_Z_B: the CAD groove's deepest point
GROOVE_PLAY_MM = 2.25 - 1.336  # NutV2 groove r2.25 (CAD-D1) minus the served cord's centreline offset (STR-SIZE)
# The cord is held at the groove bottom (assumed): a frictionless cord would ride up to 0.36 mm into the groove's play
# while the nut carries little (the climb to the teeth notch pulls it up), but the served cord's bending stiffness spreads
# that 1 mm climb and the load effect is negligible (STR-HAND section 3). True = the ride-up model.
GROOVE_RIDE = False
NUT_SPRING_N = 0.0  # force the nut's return spring puts on the cord while the cord pushes it onto the sear (assumed)

PHASES = ("carriage", "carriage+nut turning", "carriage+nut", "nut")
ANG_TOL = 1e-9  # rad: a support whose wrap angle is below this is not in contact


def teeth_seat() -> Seat:
    """The CAR-W teeth as built, as a Seat (kink (4.5, 2.836) with the served offset)."""
    s = seat("sliders", edge_y_B=TEETH_EDGE_Y_B, edge_r_mm=TEETH_EDGE_R_MM)
    return replace(s, name="teeth", part="PlateSliderV3 / PlateSliderV3_M teeth (CAR-W, Gabriel's tooth edit)",
                   contact_y_B=(TEETH_INNER_Y_B, TEETH_EDGE_Y_B),
                   source=("STR-HAND mesh read of px2_2026-12-07_final (TWIN-EXP2): rear face x_C -1.30 from |y| 3.9, "
                           "R1.5 round to the side face |y| 6.0; served offset data/string_spec.json (STR-SIZE)"),
                   provenance="from CAD (mesh read); assumed (served offset, STR-SIZE)")


def carriage_seat(name: str = "teeth") -> Seat:
    return teeth_seat() if name == "teeth" else seat(name)


def nut_seat_xz(rel_deg: float, x0: float, z0: float, pivot: tuple[float, float] = NUT_PIVOT_B) -> tuple[float, float]:
    """The nut's centre-run seat point (x, z) with the nut turned rel_deg from its latched angle (positive = closing
    further, about -y: the seat moves rearward). (x0, z0) is the latched seat point."""
    a = math.radians(rel_deg)
    dx, dz = x0 - pivot[0], z0 - pivot[1]
    return (pivot[0] + dx * math.cos(a) - dz * math.sin(a), pivot[1] + dx * math.sin(a) + dz * math.cos(a))


def nut_rel_deg_at(x: float, x0: float, z0: float, pivot: tuple[float, float] = NUT_PIVOT_B) -> float:
    """The nut's turn from latched at which its seat x is x (bisection over 0-30 deg; seat x decreases with it)."""
    lo, hi = 0.0, 30.0
    for _ in range(80):
        m = 0.5 * (lo + hi)
        if nut_seat_xz(m, x0, z0, pivot)[0] > x:
            lo = m
        else:
            hi = m
    return 0.5 * (lo + hi)


# ---------------------------------------------------------------- plan-view geometry (analytic, exact arcs)

def _tangent_dir(c1: tuple[float, float, float], c2: tuple[float, float, float]) -> float | None:
    """Direction angle phi of the cord leaving circle c1 for circle c2 (x, y, r), both on the cord's right (front)
    side: (c2 - c1) . n_right = r2 - r1 with n_right = (sin phi, -cos phi). None if one contains the other."""
    dx, dy = c2[0] - c1[0], c2[1] - c1[1]
    d = math.hypot(dx, dy)
    if d <= abs(c2[2] - c1[2]) + 1e-12:
        return None
    return math.atan2(dy, dx) + math.asin((c2[2] - c1[2]) / d)


def _pt(c: tuple[float, float, float], phi: float) -> tuple[float, float]:
    """The point of circle c where the cord travelling along phi touches it (centre on the right)."""
    return (c[0] - c[2] * math.sin(phi), c[1] + c[2] * math.cos(phi))


def _arc_pts(c, phi0: float, phi1: float, step_deg: float = 5.0) -> list[tuple[float, float]]:
    n = max(1, int(math.ceil(abs(phi0 - phi1) / math.radians(step_deg))))
    return [_pt(c, phi0 + (phi1 - phi0) * k / n) for k in range(n + 1)]


def half_path(x_hold: float, nut_c: tuple[float, float, float] | None, car_c: tuple[float, float, float] | None,
              tangent_xy: tuple[float, float]) -> dict[str, Any]:
    """The taut half-string from the centre run (x_hold, 0) along +y, over the nut circle and/or the carriage circle
    (x, y, r; cord on their rear/outer side), to the cam tangent point. x_hold is the rear point of the first support;
    the second is touched only if it turns the cord further than going straight to the cam would (exact arcs)."""
    P = (float(tangent_xy[0]), float(tangent_xy[1]))
    Pc = (P[0], P[1], 0.0)
    first = None
    for c in (nut_c, car_c):
        if c is not None and abs(c[0] - c[2] - x_hold) < 1e-9:
            first = c
            break
    if first is None:
        raise ValueError("x_hold is not the rear point of either support")
    other = car_c if first is nut_c else nut_c
    pts = [(x_hold, 0.0), (x_hold, first[1])]
    length = first[1]
    phi = math.pi / 2.0
    touched = []
    phi_p = _tangent_dir(first, Pc)
    phi_o = _tangent_dir(first, other) if other is not None else None
    use_other = False
    if other is not None and phi_o is not None and phi_o < phi - ANG_TOL:
        phi_o_out = _tangent_dir(other, Pc)
        if phi_o_out is not None and phi_o_out < phi_o - ANG_TOL and phi_o > phi_p - ANG_TOL:
            use_other = True
    phi1 = phi_o if use_other else phi_p
    arc = _arc_pts(first, phi, phi1)
    pts.extend(arc[1:])
    length += first[2] * (phi - phi1)
    touched.append({"c": first, "phi_in": phi, "phi_out": phi1})
    if use_other:
        a, b = _pt(first, phi1), _pt(other, phi1)
        seg = math.hypot(b[0] - a[0], b[1] - a[1])
        length += seg
        pts.append(b)
        phi2 = _tangent_dir(other, Pc)
        arc = _arc_pts(other, phi1, phi2)
        pts.extend(arc[1:])
        length += other[2] * (phi1 - phi2)
        touched.append({"c": other, "phi_in": phi1, "phi_out": phi2, "seg": seg})
        last_phi, last_c = phi2, other
    else:
        last_phi, last_c = phi1, first
    e = _pt(last_c, last_phi)
    length += math.hypot(P[0] - e[0], P[1] - e[1])
    pts.append(P)
    return {"touched": touched, "points": pts, "length": length}


def _z_nodes(hp: dict[str, Any], z0: float, cam_z: float, z_teeth: float | None) -> tuple[list[float], list[float]]:
    """Cumulative plan length and z at each polyline point: the centre run and the first support at z0; with two
    supports the straight between them climbs to z_teeth and the teeth arc stays there (their notch holds the cord's
    height); the last leg runs straight to the cam track z."""
    pts = hp["points"]
    L = [0.0]
    for k in range(1, len(pts)):
        L.append(L[-1] + math.hypot(pts[k][0] - pts[k - 1][0], pts[k][1] - pts[k - 1][1]))
    t = hp["touched"]
    two = len(t) == 2 and z_teeth is not None
    if two:
        ea = _pt(t[0]["c"], t[0]["phi_out"])  # leaves the nut
        eb = _pt(t[1]["c"], t[1]["phi_in"])  # reaches the teeth
        xb = _pt(t[1]["c"], t[1]["phi_out"])  # leaves the teeth
        ia = min(range(len(pts)), key=lambda k: math.hypot(pts[k][0] - ea[0], pts[k][1] - ea[1]))
        ib = min(range(len(pts)), key=lambda k: math.hypot(pts[k][0] - eb[0], pts[k][1] - eb[1]))
        ic = min(range(len(pts)), key=lambda k: math.hypot(pts[k][0] - xb[0], pts[k][1] - xb[1]))
    else:
        ia = ib = ic = min(range(len(pts)), key=lambda k: math.hypot(
            pts[k][0] - _pt(t[0]["c"], t[0]["phi_out"])[0], pts[k][1] - _pt(t[0]["c"], t[0]["phi_out"])[1]))
    zt = z_teeth if two else z0
    z = []
    last = len(pts) - 1
    for k in range(len(pts)):
        if k <= ia:
            z.append(z0)
        elif k <= ib:
            z.append(z0 + (zt - z0) * (L[k] - L[ia]) / max(L[ib] - L[ia], 1e-12))
        elif k <= ic:
            z.append(zt)
        else:
            z.append(zt + (cam_z - zt) * (L[k] - L[ic]) / max(L[last] - L[ic], 1e-12))
    return L, z


def path3(hp: dict[str, Any], z0: float, cam_z: float, z_teeth: float | None = None
          ) -> list[tuple[float, float, float]]:
    """The 3D half path of half_path() (z per _z_nodes)."""
    _, z = _z_nodes(hp, z0, cam_z, z_teeth)
    return [(x, y, z[k]) for k, (x, y) in enumerate(hp["points"])]


def dirs3(hp: dict[str, Any], z0: float, cam_z: float, z_teeth: float | None = None) -> list[tuple[tuple, tuple]]:
    """Per touched support, (t_in, t_out) unit vectors of the cord (3D): level along +y on the centre run; the
    straight between the supports with its climb; the leg with its slope to the cam track."""
    L, z = _z_nodes(hp, z0, cam_z, z_teeth)
    pts = hp["points"]

    def u(phi: float, k0: int, k1: int) -> tuple[float, float, float]:
        dl = max(L[k1] - L[k0], 1e-12)
        sl = (z[k1] - z[k0]) / dl
        n = math.sqrt(1.0 + sl * sl)
        return (math.cos(phi) / n, math.sin(phi) / n, sl / n)

    t = hp["touched"]
    last = len(pts) - 1
    if len(t) == 2:
        ia = min(range(len(pts)), key=lambda k: math.hypot(pts[k][0] - _pt(t[0]["c"], t[0]["phi_out"])[0],
                                                           pts[k][1] - _pt(t[0]["c"], t[0]["phi_out"])[1]))
        ib = min(range(len(pts)), key=lambda k: math.hypot(pts[k][0] - _pt(t[1]["c"], t[1]["phi_in"])[0],
                                                           pts[k][1] - _pt(t[1]["c"], t[1]["phi_in"])[1]))
        ic = min(range(len(pts)), key=lambda k: math.hypot(pts[k][0] - _pt(t[1]["c"], t[1]["phi_out"])[0],
                                                           pts[k][1] - _pt(t[1]["c"], t[1]["phi_out"])[1]))
        mid = u(t[0]["phi_out"], ia, ib)
        return [((0.0, 1.0, 0.0), mid), (mid, u(t[1]["phi_out"], ic, last))]
    ia = min(range(len(pts)), key=lambda k: math.hypot(pts[k][0] - _pt(t[0]["c"], t[0]["phi_out"])[0],
                                                       pts[k][1] - _pt(t[0]["c"], t[0]["phi_out"])[1]))
    return [((0.0, 1.0, 0.0), u(t[0]["phi_out"], ia, last))]


def groove_seat(xc: float, xn: float, zn: float, tangent_xy, car: Seat, nut: Seat, cam_z: float,
                z_teeth: float | None = None) -> tuple[float, float, float]:
    """Where the cord's centre run sits in the NutV2 groove while the nut holds it: (x, z, g). The groove (r2.25)
    leaves the served cord GROOVE_PLAY_MM of play; the cord sits where the groove's normal is along the force it puts
    on the nut (angle g above horizontal): centre = groove centre (xn - play, zn) + play (cos g, sin g). g follows from
    the cord's climb to the teeth notch (z_teeth) or the cam track (fixed point, geometry only). (xn, zn) is the seat
    point at g = 0."""
    if not GROOVE_RIDE:
        return xn, zn, 0.0
    car_c = None if xc is None else (xc + car.kink_r_mm, car.kink_y_B, car.kink_r_mm)
    gx = xn - GROOVE_PLAY_MM
    g = 0.0
    for _ in range(400):
        xe, ze = gx + GROOVE_PLAY_MM * math.cos(g), zn + GROOVE_PLAY_MM * math.sin(g)
        hp = half_path(xe, (xe + nut.kink_r_mm, nut.kink_y_B, nut.kink_r_mm), car_c, tangent_xy)
        t = dirs3(hp, ze, cam_z, z_teeth)[0][1]
        g_new = math.atan2(t[2], t[0]) if t[0] > 1e-12 else math.copysign(math.pi / 2, t[2])
        if abs(g_new - g) < 1e-11:
            g = g_new
            break
        g = 0.5 * (g + g_new)
    return gx + GROOVE_PLAY_MM * math.cos(g), zn + GROOVE_PLAY_MM * math.sin(g), g


def drawn_half(xc: float | None, zc: float, xn: float | None, zn: float | None, tangent_xy, cam_z: float,
               car: Seat | None = None, nut: Seat | None = None) -> dict[str, Any]:
    """The model's half-string at one pose, geometry only (the twin's drawing): carriage centre-run point (xc, zc),
    the nut's seat point (xn, zn) at its current angle (None = the nut is not at its working level), this state's
    cam tangent point; xc None = the carriage is not at its working level (tilted away). Returns the touching supports, the centre run (x, z) and the 3D half path (y >= 0)."""
    car = car or teeth_seat()
    nut = nut or seat("nut")
    if xc is None and xn is None:
        raise ValueError("drawn_half needs the carriage or the nut at its working level")
    car_c = None if xc is None else (xc + car.kink_r_mm, car.kink_y_B, car.kink_r_mm)
    if xn is None or (xc is not None and xc <= xn + 1e-12):
        hp = half_path(xc, None, car_c, tangent_xy)
        cset = ["carriage", "nut"] if xn is not None and abs(xc - xn) < 1e-9 else ["carriage"]
        return {"set": cset, "centre": (xc, zc), "points": path3(hp, zc, cam_z), "wrap_nut_deg": 0.0}
    xe, ze, _ = groove_seat(xc, xn, zn, tangent_xy, car, nut, cam_z, zc)
    hp = half_path(xe, (xe + nut.kink_r_mm, nut.kink_y_B, nut.kink_r_mm), car_c, tangent_xy)
    cset = ["nut", "carriage"] if len(hp["touched"]) == 2 else ["nut"]
    return {"set": cset, "centre": (xe, ze), "points": path3(hp, ze, cam_z, zc),
            "wrap_nut_deg": math.degrees(hp["touched"][0]["phi_in"] - hp["touched"][0]["phi_out"])}


# ---------------------------------------------------------------- one pose

@dataclass
class HandoverPose:
    carriage_x_B: float  # carriage centre-run x (rear pin + hx)
    carriage_z_B: float
    nut_x_B: float  # nut centre-run x at this nut angle
    nut_z_B: float
    nut_rel_deg: float  # nut turn from latched (+ = over-closed)
    phase: str
    contact_set: list[str]
    centre_x_B: float  # where the centre run (y 0) is
    centre_z_B: float
    dL_mm: float  # string consumed by the detour over the nut (per half)
    Tp_N: float
    F_carriage_N: float  # x force on the carriage (both teeth)
    F_carriage_B: tuple[float, float, float]  # force vector on the +y tooth (the -y one mirrors y)
    F_nut_N: float  # x force on the nut
    F_nut_B: tuple[float, float, float]
    nut_share: float  # F_nut / (F_nut + F_carriage)
    nut_torque_Nmm: float  # string torque on the nut about its pivot, + = pushing it open (the sear holds it)
    wrap_nut_deg: float
    wrap_carriage_deg: float
    half_path_B: list[tuple[float, float, float]] = field(default_factory=list)
    strain_pct: float | None = None
    strain_total_pct: float | None = None
    U_J: float | None = None

    def as_dict(self, path: bool = True) -> dict[str, Any]:
        d = asdict(self)
        if not path:
            d.pop("half_path_B")
        return d


def _unit3(a, b):
    v = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
    n = math.sqrt(sum(c * c for c in v)) or 1.0
    return (v[0] / n, v[1] / n, v[2] / n)


class HandoverModel:
    """The hand-over over a carriage travel, for one build (design, cad, cam polylines, length path).

    solver(design, kink_y, kink_r, xs) -> list of draw_force DrawPoint (or None) at the string xs. The default calls
    draw_force with the build's length path; dL shortens the string through design.limbs_strings.delta_Lp_mm."""

    def __init__(self, design, cad, cam_polylines=None, length_kink_y: float | None = None,
                 carriage: str = "teeth", latched_x_B: float = -183.135, latched_z_B: float = NUT_GROOVE_Z_B,
                 carriage_z_B: float | None = None, nut_over_deg: float = 0.0,
                 solver: Callable | None = None) -> None:
        self.design, self.cad, self.polys, self.lky = design, cad, cam_polylines, length_kink_y
        self.car = carriage_seat(carriage)
        self.nut = seat("nut")
        self.x0, self.z0 = float(latched_x_B), float(latched_z_B)
        c = design.carriage
        self.hx = float(c.hx)
        self.zc = float(c.zs) if carriage_z_B is None else float(carriage_z_B)
        self.nut_over = float(nut_over_deg)
        self.cam_z = float(cad.cam.primary_track_z_B)
        self._solver = solver
        self._cache: dict[tuple, Any] = {}
        self.n_solves = 0
        self._stretch: Any = None  # STRETCH-ON: (solved, StringStretch or None) of the detour solves

    # draw_force at one string x on one kink, with the string shortened by dL
    def _df(self, kink: tuple[float, float], x: float, dL: float):
        key = (round(kink[0], 9), round(kink[1], 9), round(x, 9), round(dL, 7))
        if key in self._cache:
            return self._cache[key]
        if self._solver is not None:
            p = self._solver(kink, x, dL)
        else:
            from px2_twin.sims.draw_force.sim import SIM as DF

            d = self.design
            if abs(dL) > 0:
                d = d.model_copy(deep=True)
                d.limbs_strings.delta_Lp_mm = float(d.limbs_strings.delta_Lp_mm) - float(dL)
            _, _, probes, _ = DF._solve(d, self.cad, probe_string_xs=[x], length_kink_y=self.lky,
                                        cam_polylines=self.polys, kink_y=kink[0], kink_r=kink[1],
                                        stretch=self._detour_stretch(kink) if abs(dL) > 0 else None)
            p = probes[0] if probes else None
            self.n_solves += 1
        self._cache[key] = p
        return p

    def _detour_stretch(self, kink: tuple[float, float]) -> Any:
        """STRETCH-ON. The detour takes dL out of the SAME string, so its length stays true at the whole string's brace
        tensions, not at those of a bow braced with a string dL shorter. None: strings of fixed length."""
        if self._stretch is None:
            from px2_twin.sims.draw_force.sim import SIM as DF
            from px2_twin.sims.draw_force.stretch import StringStretch, design_stretch

            st = design_stretch(self.design)
            if st is not None:
                out, _, _, _ = DF._solve(self.design, self.cad, length_kink_y=self.lky, cam_polylines=self.polys,
                                         kink_y=kink[0], kink_r=kink[1])
                s = out.string_stretch
                st = StringStretch(s.ea_primary_N, s.ea_cable_N, (s.Tp0_N, s.Ts0_N))
            self._stretch = (st,)
        return self._stretch[0]

    def _batch(self, kink: tuple[float, float], xs: list[float]) -> None:
        """Fill the cache for several xs at dL 0 in one draw_force solve."""
        todo = [x for x in xs if (round(kink[0], 9), round(kink[1], 9), round(x, 9), 0.0) not in self._cache]
        if not todo or self._solver is not None:
            return
        from px2_twin.sims.draw_force.sim import SIM as DF

        _, _, probes, _ = DF._solve(self.design, self.cad, probe_string_xs=todo, length_kink_y=self.lky,
                                    cam_polylines=self.polys, kink_y=kink[0], kink_r=kink[1])
        self.n_solves += 1
        for x, p in zip(todo, probes):
            self._cache[(round(kink[0], 9), round(kink[1], 9), round(x, 9), 0.0)] = p

    def nut_at(self, carriage_x: float) -> tuple[float, float, float]:
        """(nut seat x, z, turn from latched) at this carriage pose: over-closed until the cord reaches it, pushed open
        with the cord onto the sear, then latched."""
        xo, zo = nut_seat_xz(self.nut_over, self.x0, self.z0)
        if carriage_x <= xo:
            return xo, zo, self.nut_over
        if carriage_x >= self.x0:
            return self.x0, self.z0, 0.0
        a = nut_rel_deg_at(carriage_x, self.x0, self.z0)
        x, z = nut_seat_xz(a, self.x0, self.z0)
        return x, z, a

    def pose(self, rear_pin_x: float, dL_guess: float | None = None) -> HandoverPose:
        xc = float(rear_pin_x) + self.hx
        xn, zn, rel = self.nut_at(xc)
        car, nut = self.car, self.nut
        if xc <= xn + 1e-12:  # carriage holds the centre run (nut in front, or level and turning with it)
            p = self._df(car.kink, xc, 0.0)
            if p is None:
                raise ValueError(f"draw_force has no state at carriage x {xc:.3f}")
            hp = half_path(xc, None, (xc + car.kink_r_mm, car.kink_y_B, car.kink_r_mm), p.primary_tangent_xy)
            level = abs(xc - xn) < 1e-9  # the cord just reaches the nut seat
            turning = (0.0 < rel < self.nut_over - 1e-9) or (level and rel > 1e-9)
            phase = "carriage+nut turning" if turning else ("carriage+nut" if level else "carriage")
            cset = ["carriage", "nut"] if (turning or level) else ["carriage"]
            return self._forces(p, hp, xc, self.zc, rel, phase, cset, 0.0, nut_spring=turning, xn=xn, zn=zn)
        # The nut holds the centre run (latched). dL (string consumed by the detour over the nut, per half) does not
        # depend on the cam tangent point while the teeth wrap the cord: path(nut -> teeth -> P) minus path(teeth
        # only -> P) is the same for any P past the teeth's exit. The contact set is decided on the solved state's P.
        # In z the teeth's rear face is a concave notch (bottom at z_C 19.3-19.5, lower lip 1.5 mm rearward at z_C
        # 18.0 in the mesh): it holds the cord at the carriage seat z; the cord climbs from the nut groove to it on the
        # straight between them. The groove (r2.25) leaves the served cord GROOVE_PLAY_MM of play: the cord sits where
        # the groove's normal is along the force it puts on the nut (angle g above horizontal), centre = groove centre
        # + play (cos g, sin g); g follows from that climb (fixed point on the latched state's cam point).
        car_c = (xc + car.kink_r_mm, car.kink_y_B, car.kink_r_mm)
        p_nut = self._df(nut.kink, xn, 0.0)
        if p_nut is None:
            raise ValueError(f"draw_force has no state at nut x {xn:.3f}")
        P0 = p_nut.primary_tangent_xy
        xe, ze, g = groove_seat(xc, xn, zn, P0, car, nut, self.cam_z, self.zc)
        nut_e = (xe + nut.kink_r_mm, nut.kink_y_B, nut.kink_r_mm)
        dL = self._detour(xc, xe, ze)
        if dL is not None:
            p = self._df(car.kink, xc, dL)
            if p is not None:
                hp = half_path(xe, nut_e, car_c, p.primary_tangent_xy)
                if len(hp["touched"]) == 2:
                    return self._forces(p, hp, xe, ze, rel, "carriage+nut", ["nut", "carriage"], dL, g)
        hp = half_path(xe, nut_e, None, P0)
        return self._forces(p_nut, hp, xe, ze, rel, "nut", ["nut"], 0.0, g)

    def _detour(self, xc: float, xn: float, zn: float) -> float | None:
        """dL: string consumed by the nut detour against the teeth-only path at the same carriage x (per half), with
        the climb from the nut groove to the teeth notch on the straight between them. None when the teeth would not
        turn the cord after the nut."""
        car, nut = self.car, self.nut
        car_c = (xc + car.kink_r_mm, car.kink_y_B, car.kink_r_mm)
        nut_c = (xn + nut.kink_r_mm, nut.kink_y_B, nut.kink_r_mm)
        phi1 = _tangent_dir(nut_c, car_c)
        if phi1 is None or phi1 >= math.pi / 2 - ANG_TOL:
            return None
        a, b = _pt(nut_c, phi1), _pt(car_c, phi1)
        seg = math.hypot(math.hypot(b[0] - a[0], b[1] - a[1]), self.zc - zn)
        det = nut_c[1] + nut_c[2] * (math.pi / 2 - phi1) + seg + car_c[2] * (phi1 - math.pi / 2)
        return det - car_c[1]

    def _path3(self, hp: dict[str, Any], z0: float) -> list[tuple[float, float, float]]:
        return path3(hp, z0, self.cam_z, self.zc)

    def _dirs(self, hp: dict[str, Any], z0: float) -> list[tuple[tuple, tuple]]:
        return dirs3(hp, z0, self.cam_z, self.zc)

    def _forces(self, p, hp, xh, zh, rel, phase, cset, dL, g=0.0, nut_spring=False, xn=None, zn=None
                ) -> HandoverPose:
        """Tension from the draw_force state p; the force on each touched support is Tp (t_out - t_in) per half (the
        nut gets both halves: y cancels); the nut's torque about its pivot at the groove contact (served offset along
        the force), + = opening."""
        tp = float(p.Tp_N)
        dirs = self._dirs(hp, zh)
        # the supports in path order: the carriage alone while it holds the centre run (a nut level with the cord, or
        # turning onto the sear, touches it without load), else the nut then the teeth while they still wrap it
        names = ["carriage"] if cset[0] == "carriage" else ["nut", "carriage"][:len(hp["touched"])]
        F = {"nut": (0.0, 0.0, 0.0), "carriage": (0.0, 0.0, 0.0)}
        wrap = {"nut": 0.0, "carriage": 0.0}
        for nm, (ti, to), t in zip(names, dirs, hp["touched"]):
            f = tuple(tp * (to[i] - ti[i]) for i in range(3))
            F[nm] = (2 * f[0], 0.0, 2 * f[2]) if nm == "nut" else f
            wrap[nm] = math.degrees(t["phi_in"] - t["phi_out"])
        if nut_spring and NUT_SPRING_N > 0:
            F["nut"] = (NUT_SPRING_N, 0.0, 0.0)
        f_car_x = 2 * F["carriage"][0]
        f_nut_x = F["nut"][0]
        tot = f_car_x + f_nut_x
        xn = xh if xn is None else xn
        zn = zh if zn is None else zn
        gn = math.atan2(F["nut"][2], F["nut"][0]) if F["nut"][0] > 0 else 0.0
        cx, cz = xn + self.nut.offset_mm * math.cos(gn), zn + self.nut.offset_mm * math.sin(gn)
        rx, rz = cx - NUT_PIVOT_B[0], cz - NUT_PIVOT_B[1]
        tau = rz * F["nut"][0] - rx * F["nut"][2]
        return HandoverPose(
            carriage_x_B=0.0, carriage_z_B=self.zc, nut_x_B=xn, nut_z_B=zn, nut_rel_deg=rel, phase=phase,
            contact_set=cset, centre_x_B=xh, centre_z_B=zh, dL_mm=dL, Tp_N=tp, F_carriage_N=f_car_x,
            F_carriage_B=F["carriage"], F_nut_N=f_nut_x, F_nut_B=F["nut"],
            nut_share=(f_nut_x / tot) if tot > 0 else 0.0, nut_torque_Nmm=tau, wrap_nut_deg=wrap["nut"],
            wrap_carriage_deg=wrap["carriage"], half_path_B=self._path3(hp, zh),
            strain_pct=getattr(p, "strain_pct", None), strain_total_pct=getattr(p, "strain_total_pct", None),
            U_J=getattr(p, "U_J", None))

    def transitions(self) -> dict[str, float]:
        """Exact carriage centre-run xs of the contact changes: the cord meets the over-closed nut, the nut lands on
        the sear (latched seat), the teeth leave the cord (their arc touches the latched nut-only path: bisection on
        the latched state's cam point, which is the state there)."""
        xo, _ = nut_seat_xz(self.nut_over, self.x0, self.z0)
        p_nut = self._df(self.nut.kink, self.x0, 0.0)
        P0 = p_nut.primary_tangent_xy
        xe, ze, _ = groove_seat(self.x0 + 1.0, self.x0, self.z0, P0, self.car, self.nut, self.cam_z)
        nut_e = (xe + self.nut.kink_r_mm, self.nut.kink_y_B, self.nut.kink_r_mm)

        def wraps(xc: float) -> bool:
            car_c = (xc + self.car.kink_r_mm, self.car.kink_y_B, self.car.kink_r_mm)
            return len(half_path(xe, nut_e, car_c, P0)["touched"]) == 2

        lo, hi = self.x0 + 1e-6, self.x0 + 60.0
        if not wraps(lo):
            rel = lo
        else:
            for _ in range(100):
                m = 0.5 * (lo + hi)
                lo, hi = (m, hi) if wraps(m) else (lo, m)
            rel = 0.5 * (lo + hi)
        return {"nut_touch_x_B": xo, "nut_on_sear_x_B": self.x0, "teeth_release_x_B": rel}

    def sweep(self, rear_pin_xs: list[float], with_transitions: bool = True) -> list[HandoverPose]:
        """Poses over a carriage travel (rear pin xs), plus the exact transition poses; the carriage-only poses are
        solved in one draw_force run."""
        xs = sorted(set(round(float(x), 9) for x in rear_pin_xs))
        if with_transitions:
            tr = self.transitions()
            xs = sorted(set(xs) | {round(v - self.hx, 9) for v in tr.values() if xs[0] - 1e-9 <= v - self.hx <= xs[-1]})
        xs_c = [x + self.hx for x in xs if x + self.hx <= self.nut_at(x + self.hx)[0] + 1e-12]
        self._batch(self.car.kink, xs_c)
        self._batch(self.nut.kink, [self.x0])
        out = []
        for x in xs:
            ps = self.pose(x)
            ps.carriage_x_B = x + self.hx
            out.append(ps)
        return out

    def table(self, step_mm: float = 0.25, after_mm: float = 2.0) -> dict[str, Any]:
        """The hand-over table the build stores and latch_contact / the twin read (no paths: they are re-drawn per
        pose by drawn_half)."""
        poses = self.sweep(handover_window(self, step_mm, after_mm))
        return {"version": VERSION, "carriage_seat": self.car.as_dict(), "nut_seat": self.nut.as_dict(),
                "hx": self.hx, "latched_x_B": self.x0, "latched_z_B": self.z0, "nut_over_deg": self.nut_over,
                "step_mm": step_mm, "transitions": self.transitions(),
                "poses": [p.as_dict(path=False) for p in poses],
                "provenance": ("simulated (px2_twin.core.string_handover on draw_force; geometry from CAD mesh read and "
                               "STR-SEAT; limb E as the build labels it; served offset and the nut's return spring "
                               "(0 N) assumed)")}


NUM_KEYS = ("Tp_N", "F_carriage_N", "F_nut_N", "nut_share", "nut_torque_Nmm", "dL_mm", "wrap_nut_deg",
            "wrap_carriage_deg", "nut_rel_deg", "centre_x_B", "centre_z_B")


def at(table: dict[str, Any], carriage_x: float) -> dict[str, Any]:
    """The table at a carriage centre-run x: numbers linear between the bracketing poses (the transitions are poses,
    so each phase is interpolated inside itself), the phase and contact set of the pose range it falls in. Beyond the
    table: its end poses (the carriage-only end is the rear stop; past the teeth's release the latched nut state)."""
    P = table["poses"]
    x = float(carriage_x)
    if x <= P[0]["carriage_x_B"]:
        return {k: P[0][k] for k in (*NUM_KEYS, "phase", "contact_set")}
    if x >= P[-1]["carriage_x_B"]:
        return {k: P[-1][k] for k in (*NUM_KEYS, "phase", "contact_set")}
    for a, b in zip(P, P[1:]):
        if a["carriage_x_B"] <= x <= b["carriage_x_B"]:
            w = (x - a["carriage_x_B"]) / max(b["carriage_x_B"] - a["carriage_x_B"], 1e-12)
            src = b if w >= 1.0 - 1e-12 else a  # a pose range [a, b) has a's phase: every change is a pose
            out = {k: a[k] + (b[k] - a[k]) * w for k in NUM_KEYS}
            out.update(phase=src["phase"], contact_set=list(src["contact_set"]))
            return out
    raise AssertionError("unreachable")


def handover_window(model: HandoverModel, step_mm: float = 0.5, after_mm: float = 2.0) -> list[float]:
    """Rear-pin xs from the rear stop through the whole hand-over to after_mm past the teeth's release."""
    rs = float(model.design.carriage.rear_stop_x_B)
    _prefetch_carriage(model, rs, step_mm)
    xs, x = [], rs
    end = None
    while True:
        xs.append(round(x, 9))
        if end is None:
            ps = model.pose(x)
            if ps.phase == "nut":
                end = x + after_mm
        if end is not None and x >= end - 1e-9:
            break
        x += step_mm
        if x > rs + 60:
            break
    return xs


def _prefetch_carriage(model: HandoverModel, rs: float, step_mm: float) -> None:
    """Speed only (coord 12-20): the window's carriage-held poses (the cord on the teeth, in front of the nut: decided
    by nut_at, pure geometry) in one draw_force solve (``_batch``) instead of one whole draw_force solve per pose in
    ``pose``. Same numbers: the xs are the window loop's own floats, and draw_force marches each probe on its own from
    its nearest solved sweep state (``_solve_raw`` step 5), so a probe in a batch is bit-identical to a probe alone.
    A p2_sized build solved 13 such poses one by one (about 13 of its 54 draw_force solves)."""
    xcs, x = [], rs
    while True:
        xc = float(x) + model.hx
        if xc <= model.nut_at(xc)[0] + 1e-12:
            xcs.append(xc)
        x += step_mm
        if x > rs + 60:
            break
    if len(xcs) > 1:
        model._batch(model.car.kink, xcs)
