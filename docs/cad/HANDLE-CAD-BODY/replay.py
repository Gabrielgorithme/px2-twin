"""The whole edit in order, on the folder state["body_root"]: the four parts, then (each in its own call) A. Handles and PX2. state["replay"]: "parts" | "asm" | "px2".
state["replay_from"]: the script to start with, for a stopped rehearsal. Refuses to go on with under 2 GB of Windows' commit left on copies, 5 GB on his own files (coordinator, 12-27): SolidWorks warned at 1.9 GB and then died (12-27)."""
import ctypes
HERE = "C:/PX2work/wt2/w2/docs/cad/HANDLE-CAD-BODY/"
exec(open(HERE + "lib.py").read())


class MEM(ctypes.Structure):
    _fields_ = [("n", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [(k, ctypes.c_ulonglong) for k in ("tp", "ap", "tpf", "apf", "tv", "av", "ae")]


def room():
    m = MEM()
    m.n = ctypes.sizeof(m)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.apf / 2**30


def go(name):
    print("==", name, "| free commit %.1f GB" % room())
    assert room() > (2.0 if "sw_jobs" in ROOT else 5.0), "too little memory left"
    exec(compile(open(HERE + name).read(), name, "exec"), globals())


print("ROOT", ROOT)
if state["replay"] == "parts":
    state["sides_do"] = ("left", "right", "nut", "relief")
    state["middle_do"] = ("drop", "outline", "boss", "holes", "tongue", "material")
    ORDER = ["stock.py", "stock2.py", "stock3.py", "stock4.py", "stock5.py", "stock6.py", "stock7.py", "sides.py", "middle.py", "tidy.py"]
    for s in ORDER[ORDER.index(state.pop("replay_from", "stock.py")):]:
        go(s)
elif state["replay"] == "asm":
    state.pop("asm_places", None)
    go("asm.py")
elif state["replay"] == "px2":
    go("px2.py")
print("free commit %.1f GB" % room())
