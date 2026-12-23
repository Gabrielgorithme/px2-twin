"""Round an optimised outline BEFORE the solve, so the shape that is calculated is the shape a person can dimension.

An outline from an optimiser or an OCC script has radii of 4.500154 and centres at 12.088552. Fully defined afterwards, it
gives odd dimensions nobody can edit (Gabriel, 12-23). Here radii, arc centres and corners go to the coarsest round grid
(0.5, 0.25, 0.1, 0.05 mm) that keeps the whole outline within `tol` of the original; tangent joints stay tangent. Then the
calculation runs on the rounded loop and `sketch_from_intent` draws it with the same round numbers.

Never on tracks, bores, fits or frozen parts: list those segments in `keep` ({index: reason}); they stay exactly as they are.

    from tools.sw.round_outline import round_outline
    r = round_outline(loop, tol=0.05, thickness=4.2, keep={0: "let-out track"})
    r["loop"], r["max_distance_mm"], r["volume_change_mm3"], r["table"]
    python -m tools.sw.round_outline loops.json neckwall 0 --thickness 4.2      (loops.json as in docs/cad/CAM-DRYPROOF-CAD)

loop: closed list of (x, y, centre | None): the segment starts at (x, y), ends at the next start; centre given = an arc, the
shorter way round. mm.
"""
from __future__ import annotations

import argparse
import json
import math

GRIDS = (0.5, 0.25, 0.1, 0.05)
TANGENT_TOL = math.radians(0.6)       # joints closer to tangent than this stay tangent


def _sub(a, b):
    return a[0] - b[0], a[1] - b[1]


def _sweep(a, b, c):
    """Signed angle of the arc a -> b about c, the shorter way."""
    t = math.atan2(b[1] - c[1], b[0] - c[0]) - math.atan2(a[1] - c[1], a[0] - c[0])
    return (t + math.pi) % (2 * math.pi) - math.pi


def _dir(seg, end):
    """Unit direction of travel at the start (0) or end (1) of a segment (a, b, centre | None)."""
    a, b, c = seg
    if c is None:
        d = _sub(b, a)
    else:
        s = 1 if _sweep(a, b, c) > 0 else -1
        r = _sub(b if end else a, c)
        d = (-s * r[1], s * r[0])
    n = math.hypot(*d) or 1.0
    return d[0] / n, d[1] / n


def segments(loop):
    return [((x, y), tuple(loop[(i + 1) % len(loop)][:2]), None if c is None else tuple(c)) for i, (x, y, c) in enumerate(loop)]


def sample(loop, step=0.05):
    out = []
    for a, b, c in segments(loop):
        if c is None:
            n = max(2, int(math.dist(a, b) / step))
            out += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
        else:
            s, r, t = _sweep(a, b, c), math.dist(a, c), math.atan2(a[1] - c[1], a[0] - c[0])
            n = max(2, int(abs(s) * r / step))
            out += [(c[0] + r * math.cos(t + s * k / n), c[1] + r * math.sin(t + s * k / n)) for k in range(n)]
    return out


def _to_segment(p, seg):
    a, b, c = seg
    if c is None:
        d = _sub(b, a)
        k = max(0.0, min(1.0, ((p[0] - a[0]) * d[0] + (p[1] - a[1]) * d[1]) / ((d[0] ** 2 + d[1] ** 2) or 1.0)))
        return math.dist(p, (a[0] + k * d[0], a[1] + k * d[1]))
    s, t = _sweep(a, b, c), _sweep(a, p, c) if math.dist(p, c) > 1e-12 else 0.0
    on = 0 <= t <= s if s > 0 else s <= t <= 0
    return abs(math.dist(p, c) - math.dist(a, c)) if on else min(math.dist(p, a), math.dist(p, b))


def distance(old, new, step=0.05):
    """Largest distance between two outlines, both ways (mm)."""
    so, sn = segments(old), segments(new)
    return max(max(min(_to_segment(p, s) for s in sn) for p in sample(old, step)),
               max(min(_to_segment(p, s) for s in so) for p in sample(new, step)))


def area(loop):
    """Signed area, exact for lines and arcs (mm2)."""
    t = 0.0
    for a, b, c in segments(loop):
        t += (a[0] * b[1] - b[0] * a[1]) / 2
        if c is not None:
            s = _sweep(a, b, c)
            t += math.dist(a, c) ** 2 * (s - math.sin(s)) / 2
    return t


class _Shape:
    """The outline as round-able numbers: arcs (centre, radius, turn) and corners; joints and lines follow from them."""

    def __init__(self, loop):
        self.seg = segments(loop)
        self.n = len(self.seg)
        self.arc = {i: [c[0], c[1], math.dist(a, c), 1 if _sweep(a, b, c) > 0 else -1] for i, (a, b, c) in enumerate(self.seg) if c}
        self.tan, self.corner = [], {}
        for i in range(self.n):                 # joint i = between segment i-1 and i
            u, v = _dir(self.seg[i - 1], 1), _dir(self.seg[i], 0)
            t = abs(math.atan2(u[0] * v[1] - u[1] * v[0], u[0] * v[0] + u[1] * v[1])) < TANGENT_TOL
            self.tan.append(t and (i in self.arc or (i - 1) % self.n in self.arc))
            if not self.tan[i]:
                self.corner[i] = list(self.seg[i][0])

    def copy(self):
        s = object.__new__(_Shape)
        s.seg, s.n, s.tan = self.seg, self.n, self.tan
        s.arc, s.corner = {k: list(v) for k, v in self.arc.items()}, {k: list(v) for k, v in self.corner.items()}
        return s

    def build(self):
        """-> loop. Raises ValueError if the numbers don't make a closed outline."""
        n = self.n
        for i in range(n):                      # arcs tangent to the arc before them: the centre distance follows from the radii
            j = (i - 1) % n
            if self.tan[i] and i in self.arc and j in self.arc and i != 0:
                p, q = self.arc[j], self.arc[i]
                want = p[2] + q[2] if p[3] != q[3] else abs(p[2] - q[2])
                d = math.hypot(q[0] - p[0], q[1] - p[1])
                if want < 1e-9 or d < 1e-9:
                    raise ValueError("arcs on one centre")
                q[0], q[1] = p[0] + (q[0] - p[0]) * want / d, p[1] + (q[1] - p[1]) * want / d
        J = [None] * n
        for i in range(n):                      # joints that need no line
            j = (i - 1) % n
            if self.tan[i] and i in self.arc and j in self.arc:
                p, q = self.arc[j], self.arc[i]
                d = math.hypot(q[0] - p[0], q[1] - p[1])
                want = p[2] + q[2] if p[3] != q[3] else abs(p[2] - q[2])
                if abs(d - want) > 1e-6:
                    raise ValueError("arcs no longer tangent")
                s = 1 if p[3] != q[3] or p[2] > q[2] else -1
                J[i] = (p[0] + s * p[2] * (q[0] - p[0]) / d, p[1] + s * p[2] * (q[1] - p[1]) / d)
            elif not self.tan[i]:
                J[i] = tuple(self.corner[i])
        for i in range(n):                      # lines: tangent to a circle or through a corner at each end
            if i in self.arc:
                continue
            ends = []
            for k, nb in ((i, (i - 1) % n), ((i + 1) % n, (i + 1) % n)):
                if self.tan[k] and nb in self.arc:
                    x, y, r, s = self.arc[nb]
                    ends.append((x, y, s * r))
                else:
                    ends.append((*self.corner[k], 0.0))
            (x0, y0, r0), (x1, y1, r1) = ends
            dx, dy = x1 - x0, y1 - y0           # travel direction u, left normal m: m.(centre - line) = turn * r
            L, h = math.hypot(dx, dy), r1 - r0
            if L <= abs(h):
                raise ValueError("no common tangent")
            best = None
            w = math.sqrt(L * L - h * h)
            for sg in (1, -1):
                m = ((h * dx - sg * w * dy) / L ** 2, (h * dy + sg * w * dx) / L ** 2)
                u = (m[1], -m[0])
                v = _dir(self.seg[i], 0)
                c = u[0] * v[0] + u[1] * v[1]
                if best is None or c > best[0]:
                    best = (c, m)
            m = best[1]
            for (x, y, r), k in zip(ends, (i, (i + 1) % n)):
                if J[k] is None:
                    J[k] = (x - r * m[0], y - r * m[1])
        for i in list(self.arc):                # a corner on an arc: slide it onto the arc along the radius
            x, y, r, _s = self.arc[i]
            for k, other in ((i, (i - 1) % n), ((i + 1) % n, (i + 1) % n)):
                if not self.tan[k]:
                    d = math.dist(J[k], (x, y))
                    if other in self.arc or d < 1e-9:
                        if abs(d - r) > 1e-6:
                            raise ValueError("corner between two arcs left one of them")
                        continue
                    J[k] = self._on_circle(J[k], J[other if k == i else (other + 1) % n], (x, y), r)
        if any(p is None for p in J):
            raise ValueError("open joint")
        return [(J[i][0], J[i][1], (self.arc[i][0], self.arc[i][1]) if i in self.arc else None) for i in range(n)]

    @staticmethod
    def _on_circle(p, q, c, r):
        """Where the line p-q meets the circle, nearest to p."""
        L = math.dist(p, q)
        if L < 1e-9:
            raise ValueError("short line")
        u = ((q[0] - p[0]) / L, (q[1] - p[1]) / L)
        f = _sub(p, c)
        b = f[0] * u[0] + f[1] * u[1]
        disc = b * b - (f[0] ** 2 + f[1] ** 2 - r * r)
        if disc < 0:
            raise ValueError("line misses the arc")
        t = min((-b + math.sqrt(disc), -b - math.sqrt(disc)), key=abs)
        return p[0] + t * u[0], p[1] + t * u[1]


def _snap(v, g):
    return round(round(v / g) * g, 6)


def round_outline(loop, tol=0.05, thickness=None, keep=None, grids=GRIDS, step=0.1):
    """Rounds radii, then centres, then corners, one by one, coarsest grid first, never letting the whole outline leave `tol`.
    keep: {segment index: reason}: that arc (and the corners at its ends) stays exact.
    -> {loop, max_distance_mm, area_change_mm2, volume_change_mm3 (with thickness), kept, table: [(what, old, new, grid)]}.
    grid None in the table = no round value fits within tol; the number stays as it was: name it and say why, or raise tol."""
    keep = {int(k): v for k, v in (keep or {}).items()}
    loop = [(float(x), float(y), None if c is None else (float(c[0]), float(c[1]))) for x, y, c in loop]
    s = _Shape(loop)
    table = []
    held = {k for i in keep for k in (i, (i + 1) % s.n)}

    def attempt(put, olds, what):
        nonlocal s
        for g in grids:
            t = s.copy()
            put(t, g)
            try:
                new = t.build()
                ok = distance(loop, new, step) <= tol - 1e-6
            except (ValueError, ZeroDivisionError):
                ok = False
            if ok:
                s = t
                table.append((what, olds, get(t), g))
                return
        table.append((what, olds, olds, None))

    s.build()
    for i in sorted(s.arc):
        if i in keep:
            continue

        def get(t, i=i):
            return round(t.arc[i][2], 6)
        attempt(lambda t, g, i=i: t.arc[i].__setitem__(2, max(_snap(t.arc[i][2], g), g)), round(s.arc[i][2], 6), "arc %d radius" % i)
    for i in sorted(s.arc):
        if i in keep or (i != 0 and s.tan[i] and (i - 1) in s.arc):      # tangent to the arc before: its centre follows
            continue

        def get(t, i=i):                                                  # noqa: F811
            return tuple(round(v, 6) for v in t.arc[i][:2])
        attempt(lambda t, g, i=i: t.arc[i].__setitem__(slice(0, 2), [_snap(v, g) for v in t.arc[i][:2]]),
                tuple(round(v, 6) for v in s.arc[i][:2]), "arc %d centre" % i)
    for i in sorted(s.corner):
        if i in held:
            continue

        def get(t, i=i):                                                  # noqa: F811
            return tuple(round(v, 6) for v in t.corner[i])
        attempt(lambda t, g, i=i: t.corner.__setitem__(i, [_snap(v, g) for v in t.corner[i]]),
                tuple(round(v, 6) for v in s.corner[i]), "corner %d" % i)
    new = s.build()
    da = abs(area(new)) - abs(area(loop))
    return {"loop": new, "max_distance_mm": distance(loop, new, step / 2), "area_change_mm2": da,
            "volume_change_mm3": None if thickness is None else da * thickness, "kept": keep, "table": table}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("file")
    ap.add_argument("key", nargs="?")
    ap.add_argument("index", nargs="?", type=int, default=0)
    ap.add_argument("--tol", type=float, default=0.05)
    ap.add_argument("--thickness", type=float)
    ap.add_argument("--keep", default="{}", help='JSON {"segment index": "reason"}')
    a = ap.parse_args(argv)
    data = json.load(open(a.file, encoding="utf8"))
    loop = data[a.key][a.index]["loop"] if a.key else data
    r = round_outline(loop, a.tol, a.thickness, json.loads(a.keep))
    for w, o, n, g in r["table"]:
        print("%-16s %-28s -> %-22s %s" % (w, o, n, "grid %g" % g if g else "NOT ROUND"))
    print("largest distance %.4f mm, area change %+.4f mm2" % (r["max_distance_mm"], r["area_change_mm2"])
          + ("" if r["volume_change_mm3"] is None else ", volume change %+.3f mm3" % r["volume_change_mm3"]))
    return r


if __name__ == "__main__":
    main()
