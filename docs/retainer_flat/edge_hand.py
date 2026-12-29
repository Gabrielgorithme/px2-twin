"""Hand check of edge.py: a flat steel punch with a rounded edge pressed on an aluminium half plane (plane strain, no friction, elastic).
Pressed until the pressure 0.55 mm inside the edge is the global solve's (P_IN); gives the peak pressure and the largest von Mises under the edge.
python -m docs.retainer_flat.edge_hand"""
import numpy as np

P_IN = 148.0                    # MPa, 310b142c2d356bcd at 0.5 to 0.6 mm from the edge, 92 to 115 degrees round the hole
ES = 1 / ((1 - 0.33**2) / 68900 + (1 - 0.3**2) / 210000)


def punch(R, k=np.inf, half=1.9, h=0.008):
    x = np.arange(-half - R, half + R, h) + h / 2
    e = np.maximum(0, np.abs(x) - half)
    gap = R - np.sqrt(np.maximum(0, R * R - e * e))
    d = x[:, None] - x[None]
    s = lambda t: t * np.log(np.abs(t) / 100 + 1e-300) - t            # integral of ln|t / 100 mm|: far from the kernel's own singular width
    A = -2 / (np.pi * ES) * (s(d + h / 2) - s(d - h / 2)) + np.eye(len(x)) / k
    on = np.ones(len(x), bool)

    def press(depth):
        nonlocal on
        on = np.ones(len(x), bool)
        while True:
            p = np.zeros(len(x))
            p[on] = np.linalg.solve(A[np.ix_(on, on)], depth - gap[on])
            if (p >= 0).all():
                return p
            on &= p > 0
    i = np.abs(x - (half - 0.55)).argmin()
    lo, hi = 0.0, 0.1
    for _ in range(22):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if press(m)[i] < P_IN else (lo, m)
    p = press(hi)
    z = np.geomspace(0.004, 0.4, 60)
    X, Z = np.meshgrid(x[x > half - 0.4], z)
    r4 = lambda q: ((X - q) ** 2 + Z**2) ** 2
    sx = sz = t = 0
    for q, v in zip(x, p):
        if v:
            c = -2 * v * h / np.pi / r4(q)
            sx, sz, t = sx + c * (X - q) ** 2 * Z, sz + c * Z**3, t + c * (X - q) * Z**2
    sy = 0.33 * (sx + sz)
    vm = np.sqrt(((sx - sz) ** 2 + (sz - sy) ** 2 + (sy - sx) ** 2) / 2 + 3 * t**2)
    j = np.unravel_index(vm.argmax(), vm.shape)
    return p.max(), vm.max(), Z[j], X[j] - half, np.ptp(x[p > 0]) / 2 - half


if __name__ == "__main__":
    for R in (0.3, 0.5, 1.0):
        for k in (3e5, 1.5e6, np.inf):
            a = punch(R, k)
            print(f"round R{R}, contact stiffness {k:g}: pressure {a[0]:.0f} MPa, von Mises {a[1]:.0f} MPa at {a[2]:.3f} mm deep, {a[3]:+.2f} mm past the round's start; touches {a[4]:.2f} mm of the round")
