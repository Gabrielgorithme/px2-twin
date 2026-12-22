"""TENSIONER-SLOT-NOSE: study copies, run inside SolidWorks (sw_run_script), one shape per call (`state["shape"]`). A copy of
Components/Tensioner.SLDPRT in the worktree's scratch/tn gets the shape's Sketch10 values (edit.py) and a STEP; his file is not opened."""
import shutil
exec(open(r"C:\PX2work\wt2\w1\docs\cad\TENSIONER-SLOT-NOSE\edit.py", encoding="utf-8").read())
SRC = r"C:\Users\gabri\OneDrive\PX2\Components\Tensioner.SLDPRT"
OUT = r"C:\PX2work\wt2\w1\scratch\tn"
SHAPES = {"r85": {"D2": 8.5}, "r90": {"D2": 9.0}, "r95": {"D2": 9.5}, "leg2": {"D7": 53.987}}
name = state["shape"]
p = os.path.join(OUT, name + ".SLDPRT")
shutil.copyfile(SRC, p)
with opened(p) as d:
    d = as_specific(d)
    inv = inventory(d)
    print(drive(d, SHAPES[name]))
    c = part_check(d)
    print(name, c["volume_mm3"], "clean", c["clean"], c["bodies"], c["feature_errors"], c["whats_wrong"], edge_counts(d), inventory_diff(inv, inventory(d)))
    cast(d, "IModelDoc2").Save3(1, 0, 0)
    print(export_step(d, os.path.join(OUT, name + ".step")))
