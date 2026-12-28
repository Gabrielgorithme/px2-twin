"""The three M6 screws of the bow piece against the vertical M4 holes of the riser, in the bow body as drawn -> prints the metal left between them (real frame, mm). Holes read from the CAD triangles (12-27)."""
import numpy as np

P0, AX = np.array([-309.101, 15.67]), np.array([0.92052, -0.39071])      # middle of the rear seat, into the metal
M4 = {"left half": (-292.685, 13.5, 11.0, 15.0), "right half": (-292.685, -13.6, 11.0, -15.0), "middle": (-284.444, 4.45, 11.0, 0.0)}      # x, y, bottom z, y of the M6


def solid(r, n=41):
    """points of a disc of radius r"""
    a, b = np.meshgrid(np.linspace(-r, r, n), np.linspace(-r, r, n))
    k = a * a + b * b <= r * r + 1e-9
    return np.c_[a[k], b[k]]


def left(name, depth, r6, r4, tip=True):
    """least distance from the vertical hole's flat bottom and wall to the M6 bore (axis depth, drill's 118 degree tip behind it)"""
    x, y, z, y6 = M4[name]
    d = solid(r4)
    p = np.concatenate([np.c_[x + d[:, 0], y + d[:, 1], np.full(len(d), h)] for h in np.arange(z, z + 9, 0.3)])
    q = p[:, [0, 2]] - P0
    s = q @ AX
    rad = np.hypot(q @ np.array([-AX[1], AX[0]]), p[:, 1] - y6)
    side = np.hypot(np.maximum(rad - r6, 0), np.maximum(s - depth, 0))
    side = np.where((rad < r6) & (s < depth), -(r6 - rad), side)
    if tip:                                                              # cone in front of the bore
        t = np.linspace(0, 1, 25)
        cone = np.c_[depth + t * 2.5 * np.tan(np.radians(31)), 2.5 * (1 - t)]
        side = np.minimum(side, np.hypot(s[:, None] - cone[None, :, 0], rad[:, None] - cone[None, :, 1]).min(1))
    return round(float(side.min()), 2)


if __name__ == "__main__":
    for n, now in (("left half", 20.0), ("right half", 20.0), ("middle", 23.0)):
        for depth in (now, 15.0, 14.0, 13.0):
            print(n, "M6", depth, "deep: drill to drill", left(n, depth, 2.5, 1.65), " thread to thread", left(n, depth, 3.0, 2.0))
