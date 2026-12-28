"""Names of features, sketches and dimensions in the four files, and the one old circle (HandleStock's Sketch16) the swivel handle still hangs on: pinned where it was, to go with the swivel (HANDLE-CAD-ASM)."""
exec(open(r"C:/PX2work/wt2/w2/docs/cad/HANDLE-CAD-BODY/lib.py").read())
HAD = "the place it had: "
NAMES = {
    "HandleStock": {"Sketch1": "Sketch_Outline", "Boss-Extrude1": "Boss_Half", "Sketch8": "Sketch_RiserHoles", "Cut-Extrude4": "Cut_RiserHoles", "Sketch12": "Sketch_FrontHole", "Sketch13": "Sketch_CrossHoles", "Sketch18": "Sketch_BowBore", "Cut-Extrude6": "Cut_BowBore"},
    "HandleLeft": {"Cut-Extrude1": "Cut_FrontHole", "Cut-Extrude2": "Cut_FrontHead", "Sketch2": "Sketch_CrossTaps", "Tap Drill for M4 Tap1": "Tap_CrossM4"},
    "HandleRight": {"Sketch12": "Sketch_FrontHole", "Cut-Extrude1": "Cut_FrontHole", "Mirror1": "Mirror_Half", "Sketch15": "Sketch_CrossHoles", "M4 Clearance Hole1": "Hole_CrossM4", "Sketch17": "Sketch_CrossHeads", "Ø7.5 (7.5) Diameter Hole1": "Hole_CrossHeads"},
    "HandleMiddle": {"Sketch1": "Sketch_Outline", "Boss-Extrude1": "Boss_Plate", "Sketch3": "Sketch_Groove", "Cut-Extrude2": "Cut_Groove", "Fillet1": "Fillet_Groove", "Sketch4": "Sketch_RiserHoles", "Cut-Extrude3": "Cut_RiserHoles", "Sketch6": "Sketch_CrossHoles", "Cut-Extrude4": "Cut_CrossHoles", "Sketch7": "Sketch_BowBore", "Cut-Extrude5": "Cut_BowBore"}}
DIMS = {
    "HandleStock": [("D1@Boss_Half", "Half_T"), ("D1@Cut_RiserHoles", "Riser_L"), ("D1@Cut_BowBore", "Bow_L"), ("D1@Sketch_BowBore", "Bow_From_Top"), ("D2@Sketch_BowBore", "Bow_X"), ("D3@Sketch_BowBore", "Bow_D")],
    "HandleLeft": [("D1@Cut_FrontHole", "Front_L"), ("D1@Cut_FrontHead", "Head_L"), ("D19@Cut_FrontHead", "Head_From"), ("D1@Cut_TensionerCornerRelief", "Relief_L"), ("D1@Sk_TensionerCornerRelief", "Relief_W"), ("D2@Sk_TensionerCornerRelief", "Relief_Y", HAD + "the Tensioner's corner")],
    "HandleRight": [("D1@Cut_FrontHole", "Front_L"), ("D1@Sketch_FrontHole", "Front_D"), ("D1@Cut_TensionerCornerRelief", "Relief_L"), ("D1@Sk_TensionerCornerRelief", "Relief_W"), ("D2@Sk_TensionerCornerRelief", "Relief_Y", HAD + "the Tensioner's corner"), ("Floor_X@Cut_NutPocket", "Floor_X", HAD + "the front nut's seat")],
    "HandleMiddle": [("D1@Boss_Plate", "Plate_T"), ("D1@Sketch_Groove", "Groove_A"), ("D2@Sketch_Groove", "Groove_H"), ("D3@Sketch_Groove", "Groove_R"), ("D1@Fillet_Groove", "Edge_R"), ("D1@Cut_RiserHoles", "Riser_L"), ("D1@Cut_BowBore", "Bow_L")]}
for part in NAMES:
    d = activate(open_doc(PARTS + "\\" + part + ".SLDPRT"))
    have = {f.Name for f in features(d)}
    with quiet():
        if part == "HandleStock" and d.Parameter("Swivel_D@Sketch16") is None:
            print(sketch_edit(d, "Sketch16", dims={"Swivel_D": ("dia", "Arc2", 4.1), "Swivel_Y": ("y", "O", "Arc2.center", 48.8116), "Swivel_Z": ("z", "O", "Arc2.center", 59.8929)}, why={"Swivel_Y": HAD + "old swivel handle's screw", "Swivel_Z": HAD + "old swivel handle's screw"})["status"])
        for a, b in NAMES[part].items():
            if a in have:
                r = rename(d, a, b)
                assert r["ok"], r
        pm = d.Extension.CustomPropertyManager("")
        for k in pm.GetNames() or ():                                # the reasons follow their sketch's new name
            own = k.split("@")[-1]
            if "@" in k and own in NAMES[part]:
                pm.Add3(k[:-len(own)] + NAMES[part][own], 30, pm.Get(k), 2)
                pm.Delete2(k)
        for row in DIMS[part]:
            if d.Parameter(row[0]) is not None:
                dim_rename(d, row[0], row[1], *row[2:])
    q = sketch_quality(d)
    report_state(d, part)
    print("   editable", q["editable"], q["why"], "| agent", q["agent_ok"], q["agent_why"])
