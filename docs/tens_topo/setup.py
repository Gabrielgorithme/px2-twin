"""TENS-TOPO-SETUP: writes setup.json, what each STEP file is for and the loads that go with it, from build.py's own numbers.

    python -m docs.tens_topo.setup"""
import json

from docs.dryfire.knob_look import model as M
from docs.tens_topo import build as B

D = M.D
LOADS = {                                                        # N a hand: pull along the cable, push up (negative: down) at the same place
    "dry_level": (5050, 0, "dry fire, cable level", "460 MPa yield"),
    "dry_up": (5050, 44, "dry fire, cable 0.5 degree up", "460 MPa yield"),
    "dry_down": (5050, -44, "dry fire, cable 0.5 degree down", "460 MPa yield"),
    "ring_up": (5050, 160, "dry fire with the arm swinging: reads the low rear edge like the ringing study (405 MPa there, 418 here)", "460 MPa yield"),
    "ring_down": (5050, -60, "same, the other way: the rear corner's top (346 MPa there, 355 here)", "460 MPa yield"),
    "shot": (2069, 191, "ordinary shot, 1520 N with its ringing (140 N up), both times 460/338 so that Fusion's one strength, yield, stands for the fatigue limit", "338 MPa fatigue at 25 000 cycles, through the scaling"),
}


def main():
    v = lambda p, u, h: [round(float(p * D[0]), 1), round(float(h * p * D[1]), 1), float(u)]  # noqa: E731
    fixed = {"side_faces": "recommended. keep_mount's two flat side faces, y 10.5 and y -10.6 (x -250.7 to -229.6, z 13.5 to 22), Fixed in x, y, z",
             "top_face": "gives the same within 1.5 %, 4 % in the middle (simulated). keep_mount's top, z 23, from x -250.7 to -235.6 only: the face must be split at x -235.6"}
    b = {"keep_mount": dict(role="keep", what="today's mount, untouched: block, two M4 holes, cross screw's hole, rear face, and a 7 mm strip with the bolt holder's two M3 holes", fixing="side_faces"),
         "outer_box": dict(role="reference", what="the room the shape may fill, 14.0 tall; Fusion has no such input: nogo_frame closes it"),
         "bar_today": dict(role="reference", what="his bar as saved on 1 January (knob_b/Tensioner_B.step), 78.8 g; can serve as starting shape"),
         "nogo_frame": dict(role="no-go", what="closed shell round outer_box: height, stock, hex key's way to the knob's screw from below", gap_mm=0),
         "nogo_bow_body": dict(role="no-go", what="body plates, pins, trigger, sear, nut, bolt holder's screw end, carriage over the cycle", gap_mm={"fixed": B.FIXED, "moving": B.MOVING}),
         "nogo_hole_cross": dict(role="no-go", what="cross screw's hole, filled"), **{f"nogo_hole_{k}": dict(role="no-go", what="screw hole of the mount, filled") for k in B.HOLES}}
    for h, n in ((1, "left"), (-1, "right")):
        b[f"keep_knob_{n}"] = dict(role="keep", what="D22 x 10 seat with the knob's hole filled, and a D16.6 post that stands for knob and screw", load_face="the post's round wall, D16.6, z 20 to 22: its middle is the cable's height, z 21")
        b[f"nogo_rear_{n}"] = dict(role="no-go", what="side handle, lever's arm over the cycle, riser; all of the space outboard of the mount behind x -224", gap_mm={"fixed": B.FIXED, "moving": B.MOVING})
        b[f"nogo_cable_{n}"] = dict(role="no-go", what="cable over the cycle, its eye, and 15 mm round the knob to slip the eye over the largest rim", gap_mm={"to the side": B.MOVING, "under the cable": "0.5 as today: the cable rides on the knob and moves with the arm"})
    for n, q in b.items():
        q["file"] = f"step/{n}.step"
        assert (B.HERE / q["file"]).exists(), n
    o = dict(task="TENS-TOPO-SETUP", label="loads and stresses simulated on assumed inputs", units=dict(length="mm", force="N", stress="MPa", mass="g"),
             frame="B: x forward, y to the left, z up. The bar's middle is y -0.05. left = +y. All files share it", material=dict(name="7075-T6", E_MPa=71700, nu=0.33, density_g_cm3=2.81, yield_MPa=460, fatigue_MPa_25000_cycles=338),
             safety_factor=dict(value=1.25, on="yield 460 MPa", why="design target u 0.85 is 1.18; the rest, 6 %, covers the plain loads (1.4 % off at most on the recommended set). It does not cover a shape that rings harder than today's"),
             bodies=b, fixings=fixed, load_cases={k: dict(what=w, judged_against=j, fixing="side_faces", force_N={"keep_knob_left": v(p, u, 1), "keep_knob_right": v(p, u, -1)}) for k, (p, u, w, j) in LOADS.items()},
             sources=dict(pull="run2/lock/2_build.md, 5050 N a side", shot="1520 N, TENSIONER-EDGE-CAD", ringing="docs/dryfire/knob_b/ring.json, Bown_fine, 2 % damping", shot_ringing="docs/dryfire/knob_b/shot.json, 0.5 degree down, u 0.66 to 0.67", plain_loads="docs/tens_topo/simple.json", room="docs/tens_topo/check.json"))
    (B.HERE / "setup.json").write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(len([n for n in b if n.startswith("nogo")]), "no-go bodies;", {k: q["force_N"]["keep_knob_left"] for k, q in o["load_cases"].items()})


if __name__ == "__main__":
    main()
