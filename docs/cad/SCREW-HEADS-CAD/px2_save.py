"""SCREW-HEADS-CAD: PX2 stores the places of the parts in its flexible subassemblies; until it is saved once, the new body screw opens 3.0 mm out of its plate. Rebuilt in both configurations, compared with itself as opened, saved only if nothing but the changed parts moved (state["sh_save"]), then opened again and read without a rebuild."""
ROOT = state["sh_root"]
MINE = ("FrontLimbHolder", "10x12 Dowel", "M3x10 Countersunk", "M4x10 LowHead", "M3x25 Countersunk")
P = ROOT + r"\Assemblies\PX2.SLDASM"
leaf = lambda n: n.split("/")[-1].rpartition("-")[0]
name = lambda d: cast(cast(d.ConfigurationManager, "IConfigurationManager").ActiveConfiguration, "IConfiguration").Name


def read(d):
    return {c.Name2: [v * (1 if i < 9 else 1e3) for i, v in enumerate(cast(c.Transform2, "IMathTransform").ArrayData[:12])] for c in components(d) if c.GetSuppression2() != 0}


def moved(p, q):
    return {n: round(math.dist(p[n][9:], q[n][9:]), 4) for n in q if n in p and max(abs(x - y) for x, y in zip(p[n], q[n])) > 1e-3}


def both(d, rebuild):
    o, first = {}, name(d)
    for cfg in [first] + [c for c in d.GetConfigurationNames() if c != first]:
        d.ShowConfiguration2(cfg)
        if rebuild:
            d.EditRebuild3()
        o[cfg] = read(d)
        print("  ", cfg, "rebuilt" if rebuild else "as it is", len(o[cfg]), "messages", whats_wrong(d))
    d.ShowConfiguration2(first)
    if rebuild:
        d.EditRebuild3()
    return o


d = open_doc(P)
activate(d)
start = name(d)
p0 = both(d, False)
p1 = both(d, True)
p2 = both(d, True)
ok = True
for c in p0:
    m = moved(p0[c], p1[c])
    print(c, "moved by the rebuild", m, "| by the next one", moved(p1[c], p2[c]))
    ok = ok and all(leaf(n) in MINE for n in m) and not moved(p1[c], p2[c]) and not whats_wrong(d)
print("only the changed parts:", ok)
if ok and state.get("sh_save"):
    assert name(d) == start
    print(save_verified(d))
    close_own(discard=True)
    d = open_doc(P)
    activate(d)
    p3 = both(d, False)
    for c in p3:
        print(c, "opened again, against the rebuilt one:", moved(p1[c], p3[c]))
close_own(discard=True)
