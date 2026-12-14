"""CAD-TOUCH: colour every PX2 leaf component so that no two touching components share a colour.

Touching graph = world bounding boxes (SolidWorks IComponent2.GetBox, read in Load and in Preload) overlapping or
within TOL_MM. Every real contact has overlapping boxes, so this is a superset of the true contacts (conservative):
a colouring valid on it is valid on the real contacts. Colouring: DSATUR greedy over a fixed palette.
Usage: python docs/cad_touch/colorful_graph.py <load_boxes.json> <preload_boxes.json> <out.json>
"""
import json
import sys

TOL_MM = 0.1
PALETTE = [  # name, RGB 0-1, chosen to be far apart in hue/lightness
    ("red", (0.90, 0.10, 0.10)), ("blue", (0.10, 0.30, 0.90)), ("yellow", (0.98, 0.85, 0.10)),
    ("green", (0.10, 0.70, 0.20)), ("orange", (1.00, 0.50, 0.00)), ("purple", (0.55, 0.15, 0.75)),
    ("cyan", (0.00, 0.80, 0.85)), ("magenta", (0.95, 0.20, 0.65)), ("lime", (0.65, 0.95, 0.20)),
    ("brown", (0.55, 0.30, 0.10)), ("navy", (0.05, 0.10, 0.45)), ("pink", (1.00, 0.70, 0.75)),
    ("teal", (0.00, 0.45, 0.45)), ("olive", (0.50, 0.50, 0.00)), ("grey", (0.55, 0.55, 0.55)),
    ("white", (0.95, 0.95, 0.95)), ("maroon", (0.45, 0.00, 0.10)), ("sky", (0.55, 0.80, 1.00)),
]


def overlap(a, b, tol=TOL_MM):
    return all(a[i] - tol <= b[i + 3] and b[i] - tol <= a[i + 3] for i in range(3))


def main(load_p, pre_p, out_p):
    L = json.load(open(load_p))["comps"]
    P = json.load(open(pre_p))
    boxes = {"Load": {k: v["box"] for k, v in L.items() if v.get("box")},
             "Preload": {k: v["box"] for k, v in P.items() if v.get("box")}}
    names = sorted(set(boxes["Load"]) | set(boxes["Preload"]))
    adj = {n: set() for n in names}
    pairs = set()
    for cfg, bx in boxes.items():
        ks = sorted(bx)
        for i, a in enumerate(ks):
            for b in ks[i + 1:]:
                if overlap(bx[a], bx[b]):
                    adj[a].add(b); adj[b].add(a); pairs.add((a, b))
    col = {}
    while len(col) < len(names):  # DSATUR
        n = max((n for n in names if n not in col),
                key=lambda n: (len({col[m] for m in adj[n] if m in col}), len(adj[n]), n))
        used = {col[m] for m in adj[n] if m in col}
        col[n] = next(i for i in range(len(PALETTE)) if i not in used)
    bad = [(a, b) for a, b in pairs if col[a] == col[b]]
    out = dict(tol_mm=TOL_MM, n_components=len(names), n_pairs=len(pairs), max_degree=max(len(v) for v in adj.values()),
               n_colours_used=len(set(col.values())), same_colour_touching_pairs=bad,
               palette={p[0]: p[1] for p in PALETTE},
               colours={n: PALETTE[col[n]][0] for n in names},
               pairs=sorted([a, b, PALETTE[col[a]][0], PALETTE[col[b]][0]] for a, b in pairs))
    with open(out_p, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, indent=1)
    print(f"{len(names)} components, {len(pairs)} touching pairs (box overlap <= {TOL_MM} mm), max degree "
          f"{out['max_degree']}, colours used {out['n_colours_used']}, same-colour touching pairs {len(bad)}")


if __name__ == "__main__":
    main(*sys.argv[1:4])
