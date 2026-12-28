"""The hinge pins (long ones 30 long with a pull-out thread, notches 3.1), the lever's neck round, and the two stock screws the new links need (new files, never over an old one)."""
exec(open(r"C:/PX2work/wt2/w3/docs/cad/HANDLE-EASY-CAD/lib.py").read())
do = state.get("small_do", ("pin", "lever", "screws"))
if "pin" in do:
    d = begin("HandlePinLong")
    with quiet():
        print([(f.Name, f.GetTypeName2()) for f in features(d)][-8:])
        for n, v in (("Half_L@Boss_Pin", 15), ("Half_L_Back@Boss_Pin", 15), ("FlatHalf_L@Cut_Flat", 1.55), ("FlatHalf_L_Back@Cut_Flat", 1.55)):
            print(set_dim(d, n, value_mm=v))
        END = plane_named(d, "Plane_End", plane_facing(d, "y"), offset_mm=15, offset_name="End_Y")
        SK("Sketch_PullThread", "Plane_End", {"C": (0, 15, 0)}, {"Tap": ("circle", "C", 4.2)}, [("same_x", "O", "C"), ("same_z", "O", "C")], {"TapDrill_D": ("dia", "Tap", 4.2)})
        done(extrude_named(d, "Sketch_PullThread", "Cut_PullThread_M5", 12, "Thread_L", cut=True, toward="-y"))
        prop("Description", "Folding handle: long hinge pin, dowel 8x30 with M5 thread in one end and two notches")
        save(d, "Two needed (B0, B). Bought dowel 8 m6 x 30, hardened, M5 thread in one end to pull it (ISO 8735; the drawn thread hole is 12 deep, assumed: measure the bought pin; 8 x 32 if its chamfer is longer than 1.6). Grind both notches by hand in line, 3.1 long and 0.5 deep (0.4 to 0.6 is fine), 11.9 from the middle, for the M2.5 set screws in the long links.")
if "lever" in do:
    d = begin("HandleLever")
    with quiet():
        n = next(k for k in ("Neck_R@Sketch_Arm",))
        print(set_dim(d, n, value_mm=2.2))
        save(d)
if "screws" in do:
    print(os.listdir(FAST), [f for f in os.listdir(FAST + r"\M3") if "Set" in f])
