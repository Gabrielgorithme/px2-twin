"""TENSIONER-SLOT-NOSE: study copies, run inside SolidWorks (sw_run_script). Per shape: a byte copy of the part before the edit
(scratch/tn/probe.SLDPRT, SHA-256 b286aa92...) opened alone, Sketch10 value set, one rebuild, checked, STEP exported.
D2 = outer radius round the knob slot's end; D7 = where the forward leg starts, along X. His file is not opened."""
import shutil
OUT = r"C:\PX2work\wt2\w1\scratch\tn"
SHAPES = {"r85": {"D2": 8.5}, "r95": {"D2": 9.5}, "r100": {"D2": 10.0}, "leg2": {"D7": 53.987}}
result = {}
for name, dims in SHAPES.items():
    p = os.path.join(OUT, "copy_" + name + ".SLDPRT")
    shutil.copyfile(os.path.join(OUT, "probe.SLDPRT"), p)
    with opened(p) as d:
        d = as_specific(d)
        m = cast(d, "IModelDoc2")
        for k, v in dims.items():
            cast(m.Parameter(f"{k}@Sketch10"), "IDimension").SetSystemValue3(v / 1e3, 1, None)
        m.ForceRebuild3(False)
        c = part_check(d)
        result[name] = [c["volume_mm3"], c["clean"], c["feature_errors"]]
        step = os.path.join(OUT, name + ".step")
        if c["clean"] and not os.path.exists(step):      # the solved STEPs stay as they are
            export_step(d, step)
print(result)
