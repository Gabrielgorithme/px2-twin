"""As-built latch geometry read from the merged CAD-02 snapshot (TRIG-16).

Reads ``data/cad_snapshots/2026-12-01_asbuilt.json`` key ``latch_polygons.parts`` and returns, for
NutV2-1, Sear-1, TriggerLeft-1 and TriggerRight-1:

* every planar y face (``Part.faces``) with its loops in frame B (x, z in mm), exact arcs kept;
* the solid y bands (``Part.bands``) with the outline valid in each band, the holes, the removed
  regions (nut string slot), the local features (sear blind hole, trigger spot face, counterbores);
* ``Part.section(y)``: the exact section at any y, the spot-face notch narrowing with y included;
* the pivot the CAD gives (``Part.pivot_B``) and the same outlines in the part's pivot frame
  (``Part.to_pivot``): B axes, origin at the pivot, i.e. the simulator's ``*_poly_rel_B`` convention
  with angle 0 = the pose saved in the CAD (Load configuration).

Nothing is typed in: every number comes from the snapshot through this reader. Geometry only.
No contact is solved here and no rule is evaluated. Provenance of every coordinate: CAD
(the snapshot's own label); quantities computed here (areas, chord errors, overlaps) are derived.

Nothing in the shipped twin imports this module (TRIG-16 acceptance: new files only).
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np

REPO = Path(__file__).resolve().parents[3]
SNAPSHOT = REPO / "data" / "cad_snapshots" / "2026-12-01_asbuilt.json"
PARTS_KEY = "latch_polygons.parts"
PART_NAMES = ("NutV2-1", "Sear-1", "TriggerLeft-1", "TriggerRight-1")

# Joining tolerance of the snapshot's own loops: its "max_joint_gap_mm" is 0.0001 on every exact loop.
JOIN_TOL_MM = 1e-3
# Chord tolerance used only when an exact arc is turned into points (figures, distances, shapely).
ARC_CHORD_MM = 1e-3


# --------------------------------------------------------------------------------------- segments
@dataclass
class Seg:
    """One edge of a loop, oriented along the loop. kind: line | arc | polyline (points only)."""
    kind: str
    p0: np.ndarray
    p1: np.ndarray
    c: np.ndarray | None = None      # arc centre
    r: float | None = None           # arc radius
    sweep: float = 0.0               # arc signed sweep, rad (ccw > 0), from p0 to p1
    pts: np.ndarray | None = None    # polyline points, p0 .. p1

    def reversed(self) -> "Seg":
        return Seg(self.kind, self.p1, self.p0, self.c, self.r, -self.sweep,
                   None if self.pts is None else self.pts[::-1].copy())

    def points(self, chord: float = ARC_CHORD_MM) -> np.ndarray:
        """Points from p0 to p1 inclusive. Arcs at a sagitta <= chord."""
        if self.kind == "line":
            return np.vstack([self.p0, self.p1])
        if self.kind == "polyline":
            return self.pts
        a0 = math.atan2(self.p0[1] - self.c[1], self.p0[0] - self.c[0])
        n = 1
        if self.r > chord:
            dth = 2.0 * math.acos(max(-1.0, 1.0 - chord / self.r))
            n = max(1, int(math.ceil(abs(self.sweep) / dth)))
        th = a0 + np.linspace(0.0, self.sweep, n + 1)
        out = np.column_stack([self.c[0] + self.r * np.cos(th), self.c[1] + self.r * np.sin(th)])
        out[0], out[-1] = self.p0, self.p1
        return out

    def bulge_area(self) -> float:
        """Signed area between the arc and its chord (Green, ccw positive). 0 for line and polyline."""
        if self.kind != "arc":
            return 0.0
        t = abs(self.sweep)
        return math.copysign(0.5 * self.r * self.r * (t - math.sin(t)), self.sweep)


def _ang(c, p) -> float:
    return math.atan2(p[1] - c[1], p[0] - c[0])


def _arc_from_snapshot(s: dict) -> Seg:
    """Arc with direction fixed by its mid point pm (the ccw flag and span are cross-checked)."""
    c = np.array(s["c"], float)
    p0, p1, pm = (np.array(s[k], float) for k in ("p0", "p1", "pm"))
    a0, a1, am = _ang(c, p0), _ang(c, p1), _ang(c, pm)
    ccw = (a1 - a0) % (2 * math.pi)
    via = (am - a0) % (2 * math.pi)
    sweep = ccw if via <= ccw else ccw - 2 * math.pi
    # coordinates are rounded to 1e-4 mm: the span read from them can differ by about 2e-4 / r rad
    span_tol = 0.01 + math.degrees(2.0e-4 / float(s["r"]))
    if abs(abs(math.degrees(sweep)) - s["span_deg"]) > span_tol or (sweep > 0) != bool(s["ccw"]):
        raise ValueError(f"arc direction disagrees with snapshot span/ccw: {s}")
    return Seg("arc", p0, p1, c, float(s["r"]), sweep)


def _seg_from_snapshot(s: dict) -> Seg:
    t = s["type"]
    if t == "line":
        return Seg("line", np.array(s["p0"], float), np.array(s["p1"], float))
    if t == "arc":
        return _arc_from_snapshot(s)
    if t == "polyline":
        pts = np.array(s["pts"], float)
        return Seg("polyline", pts[0].copy(), pts[-1].copy(), pts=pts)
    raise ValueError(t)


def _circle_segs(c, r) -> list[Seg]:
    c = np.array(c, float)
    a, b = c + [r, 0.0], c - [r, 0.0]
    return [Seg("arc", a, b, c, float(r), math.pi), Seg("arc", b, a, c, float(r), math.pi)]


# ------------------------------------------------------------------------------------------ loops
@dataclass
class Loop:
    """A closed loop, chained and oriented ccw, exact where the snapshot gives lines and arcs."""
    segs: list[Seg]
    outer: bool
    key: str                          # snapshot key the loop came from
    gaps: list[float] = field(default_factory=list)   # joint gaps closed by straight lines, mm
    circle: tuple[np.ndarray, float] | None = None    # when the loop is one full circle

    # -- provenance of the outline
    @property
    def polyline_edges(self) -> int:
        return sum(s.kind == "polyline" for s in self.segs)

    @property
    def exact(self) -> bool:
        return self.polyline_edges == 0 and max(self.gaps, default=0.0) <= JOIN_TOL_MM

    @property
    def max_gap(self) -> float:
        return max(self.gaps, default=0.0)

    def chord_error_bound(self) -> float:
        """Largest chord error of the points-only edges (mm); 0 for an exact loop.

        Bound under one stated assumption: between two samples the edge bends no more sharply than the
        sharpest of the circles through the neighbouring sample triples (a spline edge from a fillet
        run-out has smooth curvature). Sagitta of each chord on that circle: r - sqrt(r^2 - (L/2)^2)."""
        worst = 0.0
        for s in self.segs:
            if s.kind != "polyline" or len(s.pts) < 3:
                if s.kind == "polyline":   # two points only: no curvature known, no bound
                    return float("inf")
                continue
            p = s.pts
            a, b, c = p[:-2], p[1:-1], p[2:]
            la = np.hypot(*(b - a).T)
            lb = np.hypot(*(c - b).T)
            lc = np.hypot(*(c - a).T)
            cross = np.abs((b - a)[:, 0] * (c - a)[:, 1] - (b - a)[:, 1] * (c - a)[:, 0])
            with np.errstate(divide="ignore", invalid="ignore"):
                rad = np.where(cross > 1e-12, la * lb * lc / (2.0 * cross), np.inf)
            chords = np.hypot(*(p[1:] - p[:-1]).T)
            for i, L in enumerate(chords):
                neigh = [rad[j] for j in (i - 1, i) if 0 <= j < len(rad)]
                r = min(neigh)
                if not np.isfinite(r):
                    continue
                h = L / 2.0
                sag = r - math.sqrt(max(r * r - h * h, 0.0)) if r > h else r
                worst = max(worst, sag)
        return worst

    # -- geometry
    def points(self, chord: float = ARC_CHORD_MM) -> np.ndarray:
        """Closed outline as points (first point not repeated)."""
        out = [s.points(chord)[:-1] for s in self.segs]
        return np.vstack(out)

    def area(self) -> float:
        """Exact area of the loop as returned: shoelace on the segment end points and polyline points,
        plus the exact circular segment of every arc. Positive (loops are ccw)."""
        if self.circle is not None:
            return math.pi * self.circle[1] ** 2
        v = np.vstack([s.points()[:-1] if s.kind == "polyline" else s.p0[None, :] for s in self.segs])
        x, z = v[:, 0], v[:, 1]
        a = 0.5 * float(np.sum(x * np.roll(z, -1) - np.roll(x, -1) * z))
        return a + sum(s.bulge_area() for s in self.segs)

    def arcs(self) -> list[Seg]:
        return [s for s in self.segs if s.kind == "arc"]

    def zmin(self) -> float:
        """Exact lowest z: segment ends, polyline points, and the bottom of every arc whose sweep passes it."""
        z = min(float(seg.points()[:, 1].min()) if seg.kind == "polyline" else min(seg.p0[1], seg.p1[1])
                for seg in self.segs)
        for a in self.arcs():
            a0 = math.atan2(a.p0[1] - a.c[1], a.p0[0] - a.c[0])
            to_bottom = (-math.pi / 2 - a0) % (2 * math.pi) if a.sweep > 0 else (a0 + math.pi / 2) % (2 * math.pi)
            if to_bottom <= abs(a.sweep):
                z = min(z, float(a.c[1] - a.r))
        return z

    def bbox(self) -> tuple[float, float, float, float]:
        p = self.points()
        return float(p[:, 0].min()), float(p[:, 0].max()), float(p[:, 1].min()), float(p[:, 1].max())

    def shifted(self, dx: float, dz: float) -> "Loop":
        d = np.array([dx, dz])
        segs = [Seg(s.kind, s.p0 + d, s.p1 + d, None if s.c is None else s.c + d, s.r, s.sweep,
                    None if s.pts is None else s.pts + d) for s in self.segs]
        circ = None if self.circle is None else (self.circle[0] + d, self.circle[1])
        return Loop(segs, self.outer, self.key, list(self.gaps), circ)


def _chain(raw: list[Seg]) -> tuple[list[Seg], list[float]]:
    """Order and orient unordered segments into one closed chain; returns the gaps it had to close."""
    todo = list(raw)
    out = [todo.pop(0)]
    gaps: list[float] = []
    while todo:
        end = out[-1].p1
        best = None
        for i, s in enumerate(todo):
            for rev in (False, True):
                q = s.p1 if rev else s.p0
                d = float(np.hypot(*(q - end)))
                if best is None or d < best[0]:
                    best = (d, i, rev)
        d, i, rev = best
        s = todo.pop(i)
        out.append(s.reversed() if rev else s)
        gaps.append(d)
    gaps.append(float(np.hypot(*(out[-1].p1 - out[0].p0))))
    # close every gap above the join tolerance with a straight line, and say so (Loop.gaps)
    closed: list[Seg] = []
    for k, s in enumerate(out):
        closed.append(s)
        nxt = out[(k + 1) % len(out)]
        if np.hypot(*(nxt.p0 - s.p1)) > JOIN_TOL_MM:
            closed.append(Seg("line", s.p1.copy(), nxt.p0.copy()))
    return closed, gaps


def _loop_from_snapshot(lo: dict, key: str) -> Loop:
    segs = lo["segments"]
    if len(segs) == 1 and segs[0]["type"] == "circle":
        c, r = np.array(segs[0]["c"], float), float(segs[0]["r"])
        return Loop(_circle_segs(c, r), bool(lo["outer"]), key, [0.0, 0.0], (c, r))
    chain, gaps = _chain([_seg_from_snapshot(s) for s in segs])
    loop = Loop(chain, bool(lo["outer"]), key, gaps)
    if loop.area() < 0:
        loop.segs = [s.reversed() for s in reversed(loop.segs)]
    return loop


def _replace_run(loop: Loop, a: np.ndarray, b: np.ndarray, removed_expected: list) -> Loop:
    """Replace the run of segments of `loop` between vertices a and b (the run whose inner vertices are
    `removed_expected`) by one straight line a-b. Raises if the run's vertices are not those expected."""
    v = [s.p0 for s in loop.segs]
    n = len(v)
    ia = int(np.argmin([np.hypot(*(p - a)) for p in v]))
    ib = int(np.argmin([np.hypot(*(p - b)) for p in v]))
    exp = np.array(removed_expected, float)
    for i0, i1, fwd in ((ia, ib, True), (ib, ia, True)):
        inner = [v[(i0 + k) % n] for k in range(1, (i1 - i0) % n)]
        if len(inner) == len(exp) and all(np.min(np.hypot(*(exp - p).T)) < JOIN_TOL_MM for p in inner):
            keep = [loop.segs[(i1 + k) % n] for k in range(n - (i1 - i0) % n)]
            new = [Seg("line", v[i0].copy(), v[i1].copy())] + keep
            return Loop(new, loop.outer, loop.key + " (notch closed)", list(loop.gaps))
    raise ValueError("notch run not found in loop")


# ------------------------------------------------------------------------------------------ faces
@dataclass
class Face:
    y: float
    normal_y: int                  # outward normal along y: material lies on the -normal side
    outer: Loop
    holes: list[Loop]
    area_snapshot: float           # exact face area from the CAD (net of holes)
    key: str

    def area(self) -> float:
        return self.outer.area() - sum(h.area() for h in self.holes)


# ------------------------------------------------------------------------------------------ bands
@dataclass
class Feature:
    kind: str                      # blind_hole | spot_face | counterbore
    y_band: tuple[float, float]
    data: dict[str, Any]
    key: str


@dataclass
class Band:
    """Solid material between y_lo and y_hi with one outline valid over the whole band."""
    y_lo: float
    y_hi: float
    outer: Loop
    holes: list[Loop]
    removed: list[Loop]            # regions cut away inside this band (nut string slot)
    features: list[Feature]
    key: str
    note: str = ""

    @property
    def width(self) -> float:
        return self.y_hi - self.y_lo


@dataclass
class Section:
    """The section of a part at one y, built from the bands and features (see Part.section)."""
    y: float
    outer: Loop
    holes: list[Loop]
    removed: list[Loop]
    features: list[Feature]
    band_key: str

    def polygon(self):
        """shapely polygon of the solid section (removed regions and holes cut)."""
        from shapely.geometry import Polygon
        g = Polygon(self.outer.points(), [h.points() for h in self.holes])
        for r in self.removed:
            g = g.difference(Polygon(r.points()))
        return g


@dataclass
class Part:
    name: str
    role: str
    pivot_B: tuple[float, float]
    y_levels: list[float]
    faces: list[Face]
    bands: list[Band]
    features: list[Feature]
    edge_treatments: Any
    raw: dict
    key: str
    notes: dict[str, Any] = field(default_factory=dict)

    @property
    def y_range(self) -> tuple[float, float]:
        return min(b.y_lo for b in self.bands), max(b.y_hi for b in self.bands)

    def face(self, y: float) -> Face:
        return next(f for f in self.faces if abs(f.y - y) < 1e-6)

    def bands_at(self, y: float) -> list[Band]:
        return [b for b in self.bands if b.y_lo - 1e-9 <= y <= b.y_hi + 1e-9]

    def section(self, y: float) -> Section | None:
        """Exact section at y. Spot face: notch length 2*sqrt(r^2 - y^2) along the tab (snapshot law).
        Counterbore: hole radius replaced by the counterbore radius inside its y span."""
        inside = [b for b in self.bands if b.y_lo < y < b.y_hi] or self.bands_at(y)
        if not inside:
            return None
        b = inside[0]
        outer, holes = b.outer, list(b.holes)
        feats = [f for f in self.features if f.y_band[0] - 1e-9 <= y <= f.y_band[1] + 1e-9]
        for f in feats:
            if f.kind == "spot_face" and "notch_loop_at_y" in f.data:
                outer = f.data["notch_loop_at_y"](y)
            if f.kind == "counterbore":
                c, r = f.data["c"], f.data["r"]
                holes = [h for h in holes if not (h.circle is not None and np.hypot(*(h.circle[0] - c)) < 1e-3)]
                holes.append(Loop(_circle_segs(c, r), False, f.key, [0.0, 0.0], (np.array(c), r)))
        return Section(y, outer, holes, list(b.removed), feats, b.key)

    def to_pivot(self, pts: np.ndarray) -> np.ndarray:
        """Frame B (x, z) -> the part's pivot frame: B axes, origin at the CAD pivot, pose as saved."""
        return np.asarray(pts, float) - np.asarray(self.pivot_B, float)

    def loop_in_pivot_frame(self, loop: Loop) -> Loop:
        return loop.shifted(-self.pivot_B[0], -self.pivot_B[1])


# -------------------------------------------------------------------------------------- the reader
def load_snapshot_json(path: str | Path = SNAPSHOT) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _faces(name: str, p: dict) -> list[Face]:
    faces = []
    for i, L in enumerate(p["layers"]):
        key = f"{PARTS_KEY}.{name}.layers[{i}]"
        loops = [_loop_from_snapshot(lo, f"{key}.loops[{j}]") for j, lo in enumerate(L["loops"])]
        outer = [lo for lo in loops if lo.outer]
        if len(outer) != 1:
            raise ValueError(f"{key}: {len(outer)} outer loops")
        faces.append(Face(float(L["y"]) + 0.0, int(L["outward_normal_y"]), outer[0],
                          [lo for lo in loops if not lo.outer],
                          float(L["face_area_mm2_net_of_holes_all_faces_at_this_y"]), key))
    return faces


def _band_faces(faces: list[Face], lo: float, hi: float) -> tuple[list[Face], list[Face]]:
    """Faces at the band limits: (bounding: outward normal points away from the band,
    inward: normal points into the band = the band is a void over that face's loop)."""
    bounding, inward = [], []
    for f in faces:
        if abs(f.y - lo) < 1e-6:
            (bounding if f.normal_y < 0 else inward).append(f)
        elif abs(f.y - hi) < 1e-6:
            (bounding if f.normal_y > 0 else inward).append(f)
    return bounding, inward


def _counterbores(name: str, faces: list[Face]) -> list[Feature]:
    """Annular faces (outer loop a full circle): the counterbore void runs from the face along its outward
    normal to the nearest face that carries a circle or arc of the same centre and radius."""
    out = []
    for f in faces:
        if f.outer.circle is None:
            continue
        c, r = f.outer.circle
        cands = []
        for g in faces:
            if g is f or (g.y - f.y) * f.normal_y <= 0:
                continue
            for lo in [g.outer] + g.holes:
                hit = (lo.circle is not None and np.hypot(*(lo.circle[0] - c)) < 1e-3 and abs(lo.circle[1] - r) < 1e-3) \
                    or any(np.hypot(*(s.c - c)) < 1e-3 and abs(s.r - r) < 1e-3 for s in lo.arcs())
                if hit:
                    cands.append(g.y)
        if not cands:
            raise ValueError(f"{f.key}: counterbore without an end face")
        y_end = min(cands, key=lambda y: abs(y - f.y))
        through = f.holes[0].circle if f.holes else None
        out.append(Feature("counterbore", (min(f.y, y_end), max(f.y, y_end)),
                           {"c": np.array(c), "r": r, "y_seat": f.y, "y_open": y_end,
                            "through_hole_r": None if through is None else through[1]},
                           f"{f.key} (annular face) + {PARTS_KEY}.{name}.counterbores"))
    return out


def _spot_face(name: str, p: dict, y0_outer: Loop, band_lo: float, band_hi: float) -> tuple[Feature, Loop]:
    sf = p["stack"]["spot_face"]
    key = f"{PARTS_KEY}.{name}.stack.spot_face"
    r = float(sf["cylinder"]["r"])
    corners = np.array(sf["notch_on_y0_outline_B_xz"], float)
    a, b = (np.array(q, float) for q in sf["tab_top_edge_without_the_notch_B_xz"])
    # the four notch corners: two on the tab top line (a, b side), two on the floor
    on_top = [q for q in corners if min(np.hypot(*(q - a)), np.hypot(*(q - b))) < JOIN_TOL_MM]
    floor = [q for q in corners if min(np.hypot(*(q - a)), np.hypot(*(q - b))) >= JOIN_TOL_MM]
    # the y 0 loop's own vertices: the notch mouth corners next to a and b are on the top line too
    inner = [q for q in corners if not any(np.allclose(q, t) for t in (a, b))]
    closed = _replace_run(y0_outer, a, b, inner)
    t_hat = (b - a) / np.hypot(*(b - a))
    mid = 0.5 * (a + b)
    ys = sorted(float(v) for v in sf["y_band_this_half"])
    floor = sorted(floor, key=lambda q: float(np.dot(q - mid, t_hat)))
    tops = sorted(on_top, key=lambda q: float(np.dot(q - mid, t_hat)))
    full_half = float(np.dot(tops[-1] - mid, t_hat))      # = r at y 0

    def notch_loop_at_y(y: float) -> Loop:
        h = math.sqrt(max(r * r - y * y, 0.0))
        if h < 1e-9:
            return closed
        s = h / full_half
        p_top0, p_top1 = mid + (tops[0] - mid) * s, mid + (tops[-1] - mid) * s
        fmid = 0.5 * (floor[0] + floor[-1])
        p_fl0, p_fl1 = fmid + (floor[0] - fmid) * s, fmid + (floor[-1] - fmid) * s
        # closed loop: replace its line a-b (first segment) by a .. top0 -> floor0 -> floor1 -> top1 .. b
        first = closed.segs[0]
        if not (np.allclose(first.p0, a) or np.allclose(first.p0, b)):
            raise ValueError("closed tab edge is not the first segment")
        u, v = first.p0, first.p1
        order = [p_top0, p_fl0, p_fl1, p_top1] if np.dot(v - u, t_hat) > 0 else [p_top1, p_fl1, p_fl0, p_top0]
        poly = [u] + order + [v]
        segs = [Seg("line", poly[k].copy(), poly[k + 1].copy()) for k in range(len(poly) - 1)] + closed.segs[1:]
        return Loop(segs, True, f"{y0_outer.key} with {key} at |y| {abs(y):.3f}", list(closed.gaps))

    feat = Feature("spot_face", (ys[0], ys[1]), {
        "r": r, "depth_mm": float(sf["dimensions"]["D1@Cut-Extrude3@TriggerLeft"]),
        "floor_centre_B_xz": sf["floor_centre_B_xz"], "mouth_centre_B_xz": sf["mouth_centre_B_xz"],
        "notch_corners_y0": corners.tolist(), "notch_length_at_y": lambda y: 2.0 * math.sqrt(max(r * r - y * y, 0.0)),
        "notch_loop_at_y": notch_loop_at_y,
    }, key)
    return feat, closed


def _part(name: str, p: dict) -> Part:
    key = f"{PARTS_KEY}.{name}"
    faces = _faces(name, p)
    features: list[Feature] = []
    features += _counterbores(name, faces)
    stack = p["stack"]
    sh = stack.get("blind_hole")
    if sh:
        features.append(Feature("blind_hole", (float(sh["y_band"][0]), float(sh["y_band"][1])), {
            "d": 2.0 * float(sh["r"]), "r": float(sh["r"]), "depth_mm": float(sh["dimensions"]["D1@Cut-Extrude1@Sear"]),
            "mouth_centre_B_xz": sh["mouth_centre_B_xz"], "floor_centre_B_xz": sh["floor_centre_B_xz"],
            "axis_into_material_B_xz": sh["axis_into_material_B_xz"],
            "material_behind_the_floor": sh["material_behind_the_floor"],
        }, f"{key}.stack.blind_hole"))

    bands: list[Band] = []
    removed_specs = []
    part_notes: dict[str, Any] = {}
    for k, sb in enumerate(stack["bands"]):
        lo, hi = sorted((float(sb["y_from"]) + 0.0, float(sb["y_to"]) + 0.0))
        bkey = f"{key}.stack.bands[{k}]"
        bounding, inward = _band_faces(faces, lo, hi)
        if inward and not bounding:
            removed_specs.append((lo, hi, inward[0], bkey))
            continue
        f = max(bounding, key=lambda g: g.outer.area())
        bands.append(Band(lo, hi, f.outer, list(f.holes), [], [], f"{bkey} <- {f.key}"))
    # removed regions: split the solid band(s) they fall in
    for lo, hi, f, bkey in removed_specs:
        new = []
        for b in bands:
            if hi <= b.y_lo or lo >= b.y_hi:
                new.append(b)
                continue
            cuts = sorted({b.y_lo, b.y_hi, max(lo, b.y_lo), min(hi, b.y_hi)})
            for y0, y1 in zip(cuts[:-1], cuts[1:]):
                inside = lo <= y0 and y1 <= hi
                new.append(Band(y0, y1, b.outer, list(b.holes), list(b.removed) + ([f.outer] if inside else []),
                                list(b.features), b.key + (f"; removed {bkey} <- {f.key}" if inside else "")))
        bands = new
        # a removed region is a face of the part at the slot wall: whatever of it lies outside the outer-face
        # outline is material the outer flat does not show (edge fillets between the flat and the side wall)
        from shapely.geometry import Polygon
        outside = Polygon(f.outer.points()).difference(Polygon(bands[0].outer.points()))
        removed_specs_out = {"slot_face_outside_flat_mm2": float(outside.area),
                             "slot_face_outside_flat_bounds_B": [round(v, 4) for v in outside.bounds] if outside.area else None}
        part_notes.update(removed_specs_out)
        if outside.area > 1e-3:
            for b in bands:
                if not b.removed:
                    b.note = (f"outline is the flat of the outer face; the section below it is larger where edge fillets "
                              f"run: the slot wall face ({f.key}) reaches {outside.area:.3f} mm2 outside it, "
                              f"x {outside.bounds[0]:.3f}..{outside.bounds[2]:.3f}, z {outside.bounds[1]:.3f}..{outside.bounds[3]:.3f}. "
                              "The fillet surfaces are not in the snapshot")
    # spot face: split the band that holds the y 0 outline at the spot face's |y| limit
    if "spot_face" in stack:
        sf_feat = None
        new = []
        for b in bands:
            if b.y_lo <= 0.0 <= b.y_hi and sf_feat is None:
                sf_feat, closed = _spot_face(name, p, b.outer, b.y_lo, b.y_hi)
                y_lim = sf_feat.y_band[1] if b.y_hi > 0 else sf_feat.y_band[0]
                if b.y_hi > 0:
                    new.append(Band(b.y_lo, y_lim, b.outer, b.holes, b.removed, [sf_feat], b.key,
                                    "y 0 outline with the spot-face notch at its y 0 length; it narrows to 0 at the band end (Part.section)"))
                    new.append(Band(y_lim, b.y_hi, closed, b.holes, b.removed, [], b.key + f"; {sf_feat.key} closed",
                                    "y 0 outline, notch closed by the tab top edge"))
                else:
                    new.append(Band(b.y_lo, y_lim, closed, b.holes, b.removed, [], b.key + f"; {sf_feat.key} closed",
                                    "y 0 outline, notch closed by the tab top edge"))
                    new.append(Band(y_lim, b.y_hi, b.outer, b.holes, b.removed, [sf_feat], b.key,
                                    "y 0 outline with the spot-face notch at its y 0 length; it narrows to 0 at the band end (Part.section)"))
            else:
                new.append(b)
        bands = new
        features.append(sf_feat)
    y0_keys = [f.key for f in faces if abs(f.y) < 1e-9]
    for b in bands:
        b.features = [f for f in features if f.y_band[0] < b.y_hi - 1e-9 and f.y_band[1] > b.y_lo + 1e-9]
        if "not_prismatic" in stack and any(b.outer.key.startswith(k) for k in y0_keys):
            b.note = (b.note + "; " if b.note else "") + (
                "mid-plane section of a non-prismatic blade: the blade narrows toward |y| 3.75 (stack.not_prismatic)")
    bands.sort(key=lambda b: b.y_lo)
    return Part(name, p["role"], (float(p["pivot_B"][0]), float(p["pivot_B"][1])), [float(v) + 0.0 for v in p["y_levels"]],
                faces, bands, features, p.get("edge_treatments"), p, key, part_notes)


def load_asbuilt(path: str | Path = SNAPSHOT) -> dict[str, Part]:
    """All four latch parts of the merged CAD-02 snapshot, keyed by component name."""
    snap = load_snapshot_json(path)
    parts = snap["latch_polygons"]["parts"]
    missing = [n for n in PART_NAMES if n not in parts]
    if missing:
        raise KeyError(f"snapshot lacks {missing}")
    return {n: _part(n, parts[n]) for n in PART_NAMES}


# -------------------------------------------------------------------------- comparisons (geometry)
def area_table(parts: dict[str, Part]) -> list[dict]:
    """Per face: area of the returned outline (outer - holes) vs the snapshot's exact face area."""
    rows = []
    for n, P in parts.items():
        for f in P.faces:
            loops = [f.outer] + f.holes
            rows.append({
                "part": n, "y": f.y, "key": f.key, "area_reader": f.area(), "area_snapshot": f.area_snapshot,
                "diff": f.area() - f.area_snapshot, "exact": all(lo.exact for lo in loops),
                "polyline_edges": sum(lo.polyline_edges for lo in loops),
                "max_gap": max(lo.max_gap for lo in loops),
                "chord_error_bound": max(lo.chord_error_bound() for lo in loops),
                # the snapshot gives areas to 1e-3 mm2: half a unit of rounding added
                "tolerance": sum(area_error_bound(lo) for lo in loops) + 0.0005,
            })
    return rows


def area_error_bound(loop: Loop) -> float:
    """Bound (mm2) on the area error of the returned loop against the true face, from its own data:
    exact edges: coordinates rounded to 1e-4 mm, each vertex off by <= 0.71e-4 -> perimeter * 0.71e-4;
    points-only edges: per chord 2/3 * L * sagitta bound (Loop.chord_error_bound);
    joint gaps closed by a straight line of length g: <= g^2 / 2 (true edge within g/2 of the line)."""
    per = float(np.sum(np.hypot(*np.diff(np.vstack([loop.points(), loop.points()[:1]]), axis=0).T)))
    b = per * 0.71e-4
    s = loop.chord_error_bound()
    for seg in loop.segs:
        if seg.kind == "polyline":
            b += (2.0 / 3.0) * s * float(np.sum(np.hypot(*np.diff(seg.pts, axis=0).T)))
    b += sum(0.5 * g * g for g in loop.gaps if g > JOIN_TOL_MM)
    return b


def y_intervals_at(part: Part, pt, tol: float = 0.05) -> list[tuple[float, float]]:
    """y intervals over which the part has material at (or within tol of) the B point pt (x, z)."""
    from shapely.geometry import Point
    q = Point(float(pt[0]), float(pt[1]))
    out: list[tuple[float, float]] = []
    for b in part.bands:
        ys = [b.y_lo, b.y_hi]
        spot = [f for f in b.features if f.kind == "spot_face"]
        if spot:   # the notch varies with y: sample it
            ys = list(np.linspace(b.y_lo, b.y_hi, 85))
        segs = []
        for y0, y1 in zip(ys[:-1], ys[1:]):
            s = part.section(0.5 * (y0 + y1))
            if s is not None and s.polygon().distance(q) <= tol:
                segs.append((y0, y1))
        for s in segs:
            if out and abs(out[-1][1] - s[0]) < 1e-9:
                out[-1] = (out[-1][0], s[1])
            else:
                out.append(s)
    return out


def intersect_intervals(a, b) -> list[tuple[float, float]]:
    out = []
    for p in a:
        for q in b:
            lo, hi = max(p[0], q[0]), min(p[1], q[1])
            if hi > lo + 1e-9:
                out.append((lo, hi))
    return out


def closest_points(pa, pb):
    """Closest points between two shapely geometries and their distance."""
    from shapely.ops import nearest_points
    a, b = nearest_points(pa, pb)
    return (a.x, a.y), (b.x, b.y), pa.distance(pb)


def outline_distance(sim_pts: np.ndarray, cad_pts: np.ndarray, step: float = 0.05) -> dict[str, float]:
    """Mean and largest distance between two closed outlines (densified to `step`), both directions."""
    from shapely.geometry import LinearRing, Point

    def dens(p):
        q = np.vstack([p, p[:1]])
        out = []
        for a, b in zip(q[:-1], q[1:]):
            n = max(1, int(math.ceil(np.hypot(*(b - a)) / step)))
            out.append(a + (b - a) * np.linspace(0, 1, n, endpoint=False)[:, None])
        return np.vstack(out)

    ra, rb = LinearRing(cad_pts), LinearRing(sim_pts)
    d_s = np.array([ra.distance(Point(*p)) for p in dens(sim_pts)])
    d_c = np.array([rb.distance(Point(*p)) for p in dens(cad_pts)])
    d_v = np.array([ra.distance(Point(*p)) for p in sim_pts])   # at the sim's own vertices (CAD-02 audit method)
    return {"sim_vertices_to_cad_mean": float(d_v.mean()), "sim_vertices_to_cad_max": float(d_v.max()),
            "sim_to_cad_mean": float(d_s.mean()), "sim_to_cad_max": float(d_s.max()),
            "cad_to_sim_mean": float(d_c.mean()), "cad_to_sim_max": float(d_c.max())}
