"""KNOB-B-CAD: PX2 opened read-only, never saved: errors, every part's place, gaps and overlaps round both knobs, in Load and Preload, handle down and folded. Run in SolidWorks with ROOT, OUTFILE and nothing open.
cables: overlap in mm3 with knob, bar, screw and everything else near; gaps in mm."""
assert not docs(), len(docs())
A = open_doc(ROOT + "/Assemblies/PX2.SLDASM", readonly=True)
activate(A)
HOME = "C:/Users/gabri/OneDrive/PX2"
SHA = lambda p: __import__("hashlib").sha256(open(p, "rb").read()).hexdigest()  # noqa: E731
OUTSIDE = [x.GetPathName().replace("\\", "/") for x in docs() if not x.GetPathName().replace("\\", "/").lower().startswith(ROOT.lower())]
for p_ in OUTSIDE:                                                # derived parts keep the full path of their master: fine while it is byte for byte the one under ROOT
    assert p_.startswith(HOME) and SHA(p_) == SHA(ROOT + p_[len(HOME):]), p_
OUT = {"opened_with": whats_wrong(A)}
T0 = time.time()


def place(c):
    a = cast(c.Transform2, "IMathTransform").ArrayData
    return [*(round(v, 7) for v in a[:9]), *(round(v * 1e3, 5) for v in a[9:12])]


def leaf(pad_of, pad):
    b = [v * 1e3 for v in pad_of.GetBox(False, False)]
    o = []
    for q in comps(A):
        if q.Name2 == pad_of.Name2 or q.GetSuppression2() not in (2, 3) or q.GetChildren():
            continue
        g = q.GetBox(False, False)
        if g and all(b[i] - pad <= g[i + 3] * 1e3 and g[i] * 1e3 <= b[i + 3] + pad for i in range(3)):
            o.append(q)
    return o


def near(c, pad, n=8):
    r = []
    for q in leaf(c, pad):
        d = clearance(A, c, q)
        r.append([round(d["distance_mm"], 4), q.Name2.split("/")[-1], d["interferes"]])
    return sorted(r)[:n]


for cfg in ("Load", "Preload"):
    A.ShowConfiguration2(cfg)
    A.EditRebuild3()
    for pos in ("Down", "Folded"):
        h = comp("A. Handles-1")
        if h.ReferencedConfiguration != pos:
            h.ReferencedConfiguration = pos
            A.EditRebuild3()
        row = dict(wrong=whats_wrong(A), parts=len(comps(A, resolved_only=True)), places={c.Name2: place(c) for c in comps(A, resolved_only=True) if c.Transform2 is not None})
        ks = [c for c in comps(A, resolved_only=True) if re.search(r"/(CableKnob|M6x10 Countersunk|M8x12 Shoulder|M8 Washer|M8 Nut)-\d+$", c.Name2)]
        row["knob_gaps"] = {c.Name2.split("/")[-1]: near(c, 16) for c in ks}
        if pos == "Down":
            cab = [c for c in comps(A, resolved_only=True) if re.search(cfg + r"Cable[MP]_ext", c.Name2)]
            assert len(cab) == 2, [c.Name2 for c in cab]
            row["cable_gaps"] = {c.Name2.split("/")[-1]: near(c, 4, 12) for c in cab}
            row["cable_overlaps"] = {c.Name2.split("/")[-1]: [[x["a"].split("/")[-1], x["b"].split("/")[-1], round(x["volume_mm3"], 4)] for x in interference(A, c)["hits"]] for c in cab}
        OUT[cfg + "/" + pos] = row
        print(cfg, pos, round(time.time() - T0), row["wrong"], row["parts"])
        print("  ", json.dumps({k: v for k, v in row.items() if k not in ("places", "wrong", "parts")}))
json.dump(OUT, open(OUTFILE, "w", newline="\n"), indent=1)
