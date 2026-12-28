"""Half of the lever pair for a sideways push: left arm (new shape) with half the hand bar, crank hole at the origin, middle plane z = 6.5; and the left mid arm."""
from lever_geo import HERE, arm


def pair(gmsh, kind="new", qa=0.5):
    o = gmsh.model.occ
    a = arm(o, gmsh, kind, qa)
    b = [(3, o.addBox(123., 10.5, 1.0, 14., 6.5, 5.5))]                    # the bar as a block a little inside its own outline: its bending does not matter here
    v, _ = o.fuse(a, b)
    o.synchronize()
    assert len(v) == 1, v
    keep = {abs(t) for _, t in gmsh.model.getBoundary(v, oriented=False)}
    o.remove([d for d in o.getEntities(2) if d[1] not in keep], True)
    o.synchronize()


def mid(gmsh):
    gmsh.model.occ.importShapes(str(HERE / "solids/PlateMidarmV2.step"))
    gmsh.model.occ.synchronize()
