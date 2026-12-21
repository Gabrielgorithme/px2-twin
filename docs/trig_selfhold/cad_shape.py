"""TRIG-SELFHOLD steps 6 and 7: contact outline of the release block cut from a SolidWorks STEP export of the part.

The STEP (part frame) is meshed, put at the block's place in PX2 (the instance transform of data/cad_sync/reference.json)
and swapped for the block in the CAD export's scene; cad_contact.extract then builds the trigger outline and the contact
chain exactly as it does for the build. px2_twin/cad_outline.py is the independent check (0.05 mm).

    python docs/trig_selfhold/cad_shape.py [step] [old|new]   -> arcs, deviations, what is added / removed against today
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from px2_twin import cad_outline as CO  # noqa: E402
from px2_twin.sims.latch_contact import cad_contact as CC  # noqa: E402

STEP = ROOT / "docs/cad/TRIG-SELFHOLD/TriggerReleaseBlock_copy.step"
FACE_R = 4.0


def mesh_B(step=STEP, tol=2e-4):
    """Block mesh in frame B (mm) from its STEP."""
    import cascadio
    import trimesh
    out = ROOT / "scratch" / "sh" / (Path(step).stem + ".glb")
    out.parent.mkdir(parents=True, exist_ok=True)
    cascadio.step_to_glb(str(step), str(out), tol, 0.02)
    m = trimesh.load(out, force="mesh")
    m.apply_scale(1000.0)                              # glTF is in metres
    t = json.loads((ROOT / "data/cad_sync/reference.json").read_text(encoding="utf-8"))
    t = _find(t, "TriggerReleaseBlock")["instances"][0]["transform"]
    M = np.eye(4)
    M[:3, :3], M[:3, 3] = np.reshape(t[:9], (3, 3)).T, t[9:]     # SolidWorks keeps the rotation by columns
    m.apply_transform(M)
    return m


def _find(d, k):
    if isinstance(d, dict):
        if isinstance(d.get(k), dict) and "instances" in d[k]:
            return d[k]
        for v in d.values():
            r = _find(v, k)
            if r:
                return r
    return None


def scene_with(step=STEP):
    import trimesh
    sc = CC._scene(CC.MESH_SET)
    T, g = sc.graph[CC.BLOCK_NODE]
    m = mesh_B(step)
    m.apply_transform(np.linalg.inv(T))
    sc.geometry[g] = trimesh.Trimesh(m.vertices, m.faces, process=False)
    return sc


def _cut(m, y):
    from shapely.geometry import MultiLineString
    from shapely.ops import polygonize, unary_union
    s = m.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0])
    return unary_union(list(polygonize(unary_union(MultiLineString([d[:, [0, 2]] for d in s.discrete])))))


def cheek_strip():
    """What the trigger halves show in front of the block's face only outside the pocket (|y| > 3.5): the roller is 6 mm
    long (|y| <= 3) between the sear arms, so it never meets it, but a projection along y would put it on the face."""
    from shapely.geometry import box
    from shapely.ops import unary_union
    sc = CC._scene(CC.MESH_SET)
    H = [CC._mesh(sc, n) for n in CC.TRIGGER_NODES[:2]]
    mid = [_cut(m, y) for m, y in zip(H, (3.45, -3.45))]
    out = unary_union([CO._project_y(m.vertices, m.faces) for m in H]).difference(unary_union(mid).buffer(1e-4))
    return out.intersection(box(-199.4, -1.95, -197.0, 2.2))


def extract(step=STEP, face_r=FACE_R):
    """cad_contact.extract on the export with this block in it, cheek_strip() taken off in front of the face."""
    keep = CC._scene, CC.FACE_R_MM
    sc = scene_with(step)
    try:
        CC._scene, CC.FACE_R_MM = (lambda _: sc), face_r
        got = CC.extract()
    finally:
        CC._scene, CC.FACE_R_MM = keep
    from shapely.geometry import Polygon
    T = np.asarray(got["pivots_B"]["trigger"])
    m = mesh_B(step)
    blk = Polygon(CO.outline_of(CO._project_y(m.vertices, m.faces), 0.0))
    ring = Polygon(np.asarray(got["profiles_rel_B"]["trigger"]) + T)
    ring = ring.difference(cheek_strip().difference(blk).buffer(1e-3, join_style=2)).union(blk)
    got["profiles_rel_B"]["trigger"] = CC._ring(ring.buffer(2e-3, join_style=2).buffer(-2e-3, join_style=2), T, 5e-4)
    return got


def apply(spec, step=STEP):
    """Put this block into a spec (trigger outline and contact chain), trigger at the CAD pose."""
    got = extract(step)
    assert got["pivots_B"]["trigger"] == spec["pivots_B"]["trigger"]
    spec["profiles_rel_B"]["trigger"] = got["profiles_rel_B"]["trigger"]
    spec["cad_contact"]["sear_trigger"]["blade"]["chain_rel_trigger_B"] = got["sear_trigger"]["blade"]["chain_rel_trigger_B"]


def main(step=STEP, which="new"):
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    r = 6.0 if which == "old" else FACE_R
    m = mesh_B(step)
    old = CC._mesh(CC._scene(CC.MESH_SET), CC.BLOCK_NODE)
    a, b = (CO.outline_of(CO._project_y(q.vertices, q.faces), 0.0) for q in (m, old))
    print("volume mm3", round(m.volume, 3), "today", round(old.volume, 3), "watertight", m.is_watertight)
    print("against today's block: max off", CO.outline_deviation(a, b)["max"])
    A, B = Polygon(a), Polygon(b)
    add = A.difference(B)
    print("added mm2", add.area, "removed mm2", B.difference(A).area, "furthest added point from today's block",
          max([B.distance(__import__("shapely").Point(p)) for p in a]))
    got = extract(step, r)
    print(json.dumps(got["readback"]["block"], indent=1))
    ring = np.asarray(got["profiles_rel_B"]["trigger"]) + got["pivots_B"]["trigger"]
    # independent check: a plain cut of the CAD at the roller's end (y = +-2.9), halves and block, front of the block
    for n, y in zip(CC.TRIGGER_NODES[:2], (2.9, -2.9)):
        cad = CO.outline_of(unary_union([_cut(CC._mesh(CC._scene(CC.MESH_SET), n), y), A]).buffer(5e-3).buffer(-5e-3))
        print(f"sim outline against the CAD cut at y {y}:",
              CO.assert_outline_matches(ring, cad, region=((-199.6, -2.4), (-197.3, 2.0)))["max"])


if __name__ == "__main__":
    main(*sys.argv[1:])
