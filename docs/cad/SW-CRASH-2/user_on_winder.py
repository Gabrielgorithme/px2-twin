"""cad_sync_sw.py on the COPIES of PX2 on Winder: what close_doc leaves open when somebody opens documents during a hidden read.
Runs there as a subprocess: user_on_winder.py <job folder> (which holds cad_sync_sw.py). Saves nothing."""
import os
import sys
from pathlib import Path

job = sys.argv[1].replace("\\", "/").rstrip("/")
assert "/sw_jobs/" in job, "copies only"
os.environ["PX2_ONEDRIVE"] = job
os.environ["PX2_SW_HIDDEN_OPEN"] = "1"
sys.path.insert(0, job)
import cad_sync_sw as S  # noqa: E402

sw = S.connect()
assert not S.open_documents(sw), "a document is open: not mine, stop"
files = S.cad_file_list()


def state():
    return {t: dict(window=bool(d.Visible), unsaved=bool(d.GetSaveFlag())) for t, d in S._docs(sw).items()}


def shown():
    return {t: v for t, v in state().items() if v["window"]}


def user_opens(rel):
    """As from the File menu: a window, not read-only."""
    doc, err, warn = sw.OpenDoc6(f"{job}/{rel}", 1, 1, "", 0, 0)
    sw.ActivateDoc3(doc.GetTitle(), False, 0, 0)
    return S.cast(doc, "IModelDoc2")


for case in ("alone", "user"):
    his = []
    with S.no_redraw(sw):
        asm, err, warn, ok = S.open_px2(sw)
        brought = dict(S._BROUGHT[asm.GetTitle()])
        print(case, "open", err, ok, "brought in", len(brought), "with a window", [t for t, v in brought.items() if v], flush=True)
        S.read_parts(asm, log=lambda *a: None)
        part = S.open_part(sw, Path(job) / "Components" / "Tensioner.SLDPRT")     # as cad_sync's part_steps
        print(case, "Tensioner export", S.export_step(sw, part, f"{job}/out/user_{case}_{os.getpid()}.step"))
        late = sorted(set(S._docs(sw)) - set(brought))
        print(case, "came after the open", late, "windows before the close", shown(), flush=True)
        if case == "user":
            for rel in sys.argv[2:]:
                d = user_opens(rel)
                d.SetSaveFlag()                       # unsaved, as after an edit
                his.append(d.GetTitle())
            print(case, "his", his, "part of PX2:", [t in brought for t in his], shown(), flush=True)
        left = S.close_doc(sw, asm)
    print(case, "close_doc left", left, "open now", state(), flush=True)
    for t in his:                                     # this check's own documents
        sw.CloseDoc(t)
    print(case, "after closing the check's own", list(state()), flush=True)
print("CAD copies untouched:", S.cad_file_list() == files)
