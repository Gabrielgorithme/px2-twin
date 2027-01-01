"""run2/coord/blocked.py: which window an agent's helper may close by itself, and that it does (Windows message boxes of a helper process)."""
import importlib.util
import os
import subprocess
import sys
import time

import pytest

if sys.platform != "win32":
    pytest.skip("Windows only", allow_module_level=True)
SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "run2", "coord", "blocked.py")
spec = importlib.util.spec_from_file_location("blocked", SRC)
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)


def win(title="", text="", buttons=(), cls="#32770", fields=0, progress=False):
    return dict(title=title, text=text, buttons=list(buttons), cls=cls, fields=fields, progress=progress)


@pytest.mark.parametrize("w", [win("Recovered Documents", cls="Qt653QWindowIcon"), win("SOLIDWORKS", "The view was rebuilt.", ["OK"]), win("Info", "Done.", ["&Fermer"])])
def test_harmless_windows_are_closed(w):
    assert B.judge(w) == "close"


@pytest.mark.parametrize("w", [
    win("SOLIDWORKS", "Save changes to Part1?", ["&Yes", "&No", "Cancel"]), win("SOLIDWORKS", "Rebuild the model?", ["Yes", "No"]),
    win("Autodesk", "This job costs 11 tokens.", ["OK"]), win("Autodesk", "Your license has ended.", ["OK"]), win("Terms", "New terms of use.", ["OK"]),
    win("Autodesk", "The unsaved document was closed.", ["OK"]), win("SOLIDWORKS", "Calculating", ["Cancel"], progress=True), win("SOLIDWORKS", "Working", ["Cancel"]),
    win("Name", "New name", ["OK"], fields=1), win("SOLIDWORKS", "", ["OK"]), win("Something", "Text", [], cls="Qt653QWindowIcon")])
def test_a_choice_money_terms_saving_or_an_unknown_window_is_only_reported(w):
    assert B.judge(w) == "tell"


def test_a_known_question_gets_its_harmless_answer_and_no_other_question_does():
    ask = "Voulez-vous poursuivre la reconnaissance de fonctions?"
    assert B.judge(win("FeatureWorks", ask, ["&Oui", "&Non", "Options...", "Ne plus me le demander"])) == ("press", "&Non")
    assert B.judge(win("FeatureWorks", "Save the features?", ["&Yes", "&No"])) == "tell"
    assert B.judge(win("SOLIDWORKS", ask, ["&Oui", "&Non"])) == "tell"


def test_fusions_conversion_box_is_accepted_only_for_an_agents_test_file():
    w = dict(win("Convert to configured design", cls="Qt653QWindowIcon"), main="PX2_ARM_Two_positions* (GAB) - Autodesk Fusion (Education License) ")
    assert B.judge(w) == "enter"
    assert B.judge(dict(w, main="PX2_BOW_Riser* - Autodesk Fusion (Education License)")) == "enter"
    assert B.judge(dict(w, main="PX2_Riser - Autodesk Fusion")) == "tell"
    assert B.judge(dict(w, main="Hybrid card revA - CAM - Autodesk Fusion")) == "tell"
    assert B.judge(dict(w, title="Purchase an extension")) == "tell"


def test_fusions_recovered_list_is_closed_only_right_after_the_start():
    w = dict(win("Fusion360", cls="Qt653QWindowIcon"), main="Untitled - Autodesk Fusion (Education License)", age_min=1.5)
    assert B.judge(w) == "close"
    assert B.judge(dict(w, age_min=45)) == "tell"
    assert B.judge(dict(w, main="PX2_BOW_Riser* - Autodesk Fusion (Education License)")) == "tell"
    assert B.judge(dict(w, title="Purchase an extension")) == "tell"


def test_a_programs_age_is_read():
    assert 0 <= B.age_min(os.getpid()) < 60 and B.age_min(0) > 1e6


def box(text, title, flags):
    code = f"import ctypes; ctypes.windll.user32.MessageBoxW(None, {text!r}, {title!r}, {flags})"
    return subprocess.Popen([sys.executable, "-I", "-c", code], creationflags=0x08000000)


def real_pid(p, t=10):
    """the box's own process: the venv's python.exe starts another one"""
    import psutil
    end = time.time() + t
    while time.time() < end:
        for q in [psutil.Process(p.pid), *psutil.Process(p.pid).children(recursive=True)]:
            if B.blocking(q.pid):
                return q.pid
        time.sleep(.2)
    raise AssertionError("no window came")


@pytest.mark.parametrize("flags, title, text, goes", [(0, "PX2 test", "A plain notice.", True), (4, "PX2 test", "Yes or no?", False),
                                                      (4, "FeatureWorks", "Go on with feature recognition?", True)])
def test_on_real_message_boxes(monkeypatch, tmp_path, flags, title, text, goes):
    monkeypatch.setattr(B, "LOG", str(tmp_path / "log"))
    p = box(text, title, flags)
    try:
        pid = real_pid(p)
        monkeypatch.setattr(B, "pids", lambda names: {pid: "toy.exe"})
        h = B.blocking(pid)[0]["hwnd"]
        assert B.clear(["toy.exe"], idle=0)[0] == [], "never while somebody is at the PC"
        assert B.u.IsWindow(h), "still there"
        closed, left = B.clear(["toy.exe"], idle=999)
        if B.u.IsWindow(h) and not B.u.IsWindowVisible(h):
            pytest.skip("an agent's screen control hides every other window just now")     # seen 2027-01-01, 17:00
        assert (len(closed), len(left)) == ((1, 0) if goes else (0, 1)), (closed, left)
        assert text in (closed or left)[0]
        assert bool(B.blocking(pid)) is not goes
    finally:
        import psutil
        for q in [*psutil.Process(p.pid).children(recursive=True)] if p.poll() is None else []:
            q.kill()
        p.kill()
