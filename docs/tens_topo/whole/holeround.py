"""TENS-TOPO: the bar Gabriel approved, with both knob holes flared at the top and nothing else touched: cut into the finished solid, not drawn again.

    python -m docs.tens_topo.whole.holeround <Tensioner_x.step> <radius> <from the top> <name>     -> result/Tensioner_<name>.step (his part's frame), result/<name>_frame_B.step

The flare: an arc of <radius> that leaves the hole's wall smoothly <from the top> under the arm's top. The knob's foot covers it. The knob then stops pressing on the wall lower down, where the bending arm stretches it less (judge.py tip).
`final`: 6 2.5 -> 0.55 mm wider at the top; a plain R1.5 round (1.5 1.5) was tried first and is weaker. `flare` (BAR-TOP-LOAD): 10 3.5, cut from `final`.
The kernel's mm3 printed here is not exact on the sculpted faces: use docs/tens_topo/flarecheck.py."""
import sys

import gmsh
import numpy as np

from docs.tens_topo import build as B
from docs.tens_topo import tip as T


def main(src, radius, depth, name):
    R, h = float(radius), float(depth)
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        occ = gmsh.model.occ
        v = [e for e in occ.importShapes(src) if e[0] == 3]
        occ.affineTransform(v, B.AFFINE)
        was = occ.getMass(*v[0])
        for s in (B.S, np.array([B.S[0], 2 * B.YM - B.S[1]])):
            z, q = 19.0 - h, T.R_IN + R
            tool = occ.cut([(3, occ.addCylinder(*s, z, 0, 0, h + 0.2, q - np.sqrt(max(R**2 - min(h + 0.2, R) ** 2, 0))))], [(3, occ.addTorus(*s, z, q, R))])[0]
            v = occ.cut(v, tool)[0]
        occ.synchronize()
        if len(v) != 1 or len(gmsh.model.getEntities(3)) != 1:
            raise RuntimeError(f"solids {gmsh.model.getEntities(3)}")
        print("mm3", round(was, 1), "->", round(occ.getMass(*v[0]), 1), "faces", len(gmsh.model.getEntities(2)))
        back = np.linalg.inv(np.array([*B.AFFINE, 0, 0, 0, 1][:16]).reshape(4, 4)).ravel().tolist()
        for p, turn in ((B.HERE / f"result/{name}_frame_B.step", None), (B.HERE / f"result/Tensioner_{name}.step", back)):
            if turn:
                occ.affineTransform(v, turn)
                occ.synchronize()
            gmsh.write(str(p))
            p.write_bytes(p.read_bytes().replace(b"\r\n", b"\n"))
    finally:
        gmsh.finalize()


if __name__ == "__main__":
    main(*sys.argv[1:])
