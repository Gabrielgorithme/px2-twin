"""run2/coord/winder_sw.py pure parts: the read-only guard, failure detection, job polling, the native entry.
No network, no SolidWorks."""
import importlib.util
import json
import sys
from pathlib import Path

import pytest

_P = Path(__file__).resolve().parents[1] / "run2" / "coord" / "winder_sw.py"
_spec = importlib.util.spec_from_file_location("winder_sw", _P)
ws = importlib.util.module_from_spec(_spec)
sys.modules["winder_sw"] = ws
_spec.loader.exec_module(ws)

READ_OK = [
    "d = open_doc(r'C:/PX2work/sw_jobs/T/Components/Sear.SLDPRT')\nprint(mass(d), bodies(d))",
    "print(d.GetSaveFlag())",
    "mv = d.ActiveView; d.ViewZoomtofit2(); d.SaveBMP('x.bmp', 0, 0)",
    "print(interference(asm, 'Sear-1'))\nprint(clearance(asm, 'Sear-1', 'Nut-1'))",
    "x = comp.Name2\nif comp.Name == 'a': pass",
    "# d.Save3(1, 0, 0) in a comment is fine\nprint(dim(d, 'D1@Sketch1'))",
    "r = sweep(asm, ('dim', 'D1@Angle3'), [0, 5, 10], [('clearance', 'Sear-1', 'Nut-1')])\nprint(r['restored'])",
    "print(inventory(d)); print(fillet_record(d))",
    "import json\nopen('C:/PX2work/sw_jobs/T/out/result.json', 'w').write(json.dumps({'a': 1}))",
]
READ_BAD = [
    "d.Save3(1, 0, 0)",
    "d.Extension.SaveAs3(p, 0, 1, None, None, 0, 0)",
    "save_verified(d)",
    "p = d.Parameter('D1@Sketch1'); p.SetSystemValue3(0.01, 1, None)",
    "p.SystemValue = 0.002",
    "d.EditRebuild3()",
    "d.ForceRebuild3(False)",
    "d.FeatureManager.FeatureExtrusion3(True, False)",
    "d.SketchManager.CreateLine(0, 0, 0, 1, 1, 0)",
    "comp.Transform2 = xf",
    "set_dim(d, 'D1@Sketch1', value_mm=2)",
    "f = getattr(d, 'Save3')",
    "asm.AddMate5(0, 0, False, 0, 0, 0, 0, 0, 0, 0, 0, False, False, 0)",
    "d.EditDelete()",
    "exec(open('x.py').read())",
    "feat.Name = 'NewName'",
    "rename(d, 'Fillet1', 'R1')",
    "export_step(d, 'x.step')",
]


@pytest.mark.parametrize("code", READ_OK)
def test_read_only_allows_reads(code):
    assert ws.read_only_violations(code) == []


@pytest.mark.parametrize("code", READ_BAD)
def test_read_only_refuses_saves_and_edits(code):
    assert ws.read_only_violations(code), code


def test_read_only_refused_before_any_network(monkeypatch):
    monkeypatch.setattr(ws, "tunnel_up", lambda: pytest.fail("network touched"))
    with pytest.raises(ws.WinderError) as e:
        ws.call("sw_run_script", {"code": "d.Save3(1, 0, 0)"}, read_only=True)
    assert e.value.code == 5 and "read-only" in str(e.value)
    monkeypatch.setenv(ws.ENV_READ_ONLY, "1")
    with pytest.raises(ws.WinderError):
        ws.call("sw_run_script", {"code": "save_verified(d)"})


def test_failed_script_exits_4(monkeypatch, capsys):
    out = "line 1\n\n--- ERREUR ---\nTraceback (most recent call last):\n  File \"<sw_script>\", line 2\nAttributeError: x"
    monkeypatch.setattr(ws, "tunnel_up", lambda: True)

    async def fake(tool, args, max_wait, out_png=""):
        return out, False
    monkeypatch.setattr(ws, "_acall", fake)
    assert ws.main(["sw_run_script", "--args", json.dumps({"code": "print(1)"})]) == 4
    assert "AttributeError: x" in capsys.readouterr().err


def test_script_error_forms():
    assert ws.script_error("ok\n(script terminé, aucune sortie)") == ""
    assert ws.script_error("ERREUR :\nTraceback ...\nRuntimeError: boom") == "RuntimeError: boom"
    assert "AttributeError" in ws.script_error("a\n--- ERREUR ---\nTraceback\nAttributeError: no")
    env = {"ok": False, "error": {"kind": "wrong_api_name", "message": "no FeatureByName", "hint": "use feature()"}}
    assert ws.script_error(json.dumps(env)).startswith("wrong_api_name")
    assert ws.script_error(json.dumps({"ok": True, "stdout": "--- not an error"})) == ""
    # a script that prints its own caught traceback is not a failure
    assert ws.script_error("Traceback (most recent call last):\n caught and handled") == ""


def test_job_detection():
    assert ws._job_of("[tâche 12] script : en cours. SolidWorks continue ; sw_job_result(12) pour la suite.") == 12
    assert ws._job_of(json.dumps({"ok": True, "state": "running", "job_id": 7})) == 7
    assert ws._job_of(json.dumps({"ok": True, "state": "done", "job_id": None})) is None
    assert ws._job_of("plain output") is None


def test_mcp_config_is_loopback_only():
    cfg = ws.mcp_config()["mcpServers"]["solidworks_winder"]
    assert cfg["type"] == "http" and cfg["url"].startswith("http://127.0.0.1:") and cfg["url"].endswith("/mcp")


JOB = "C:/PX2work/sw_jobs/CAM-X"
DRAFT_OK = [
    f"d = open_doc(r'{JOB}/Components/LeftCam.SLDPRT')\nset_dim(d, 'D1@Sketch1', value_mm=2)\nsave_verified(d)",
    "d = open_doc('C:\\\\PX2work\\\\sw_jobs\\\\CAM-X\\\\Components\\\\LeftCam.SLDPRT')\nd.Save3(1, 0, 0)",
    "print(open(r'C:/elsewhere/notes.txt').read())",         # reads are not limited
]
DRAFT_BAD = [
    "d = open_doc(r'C:/PX2work/sw_jobs/OTHER/Components/LeftCam.SLDPRT')\nd.Save3(1, 0, 0)",
    f"d.Extension.SaveAs3(r'{JOB}/../OTHER/x.SLDPRT', 0, 1, None, None, 0, 0)",
    "d = open_doc(r'D:/cad/LeftCam.SLDPRT')\nd.EditRebuild3()",
    "d = open_doc(r'C:/PX2work/sw_jobs/CAM-XY/a.SLDPRT')\nd.Save3(1, 0, 0)",
    "import os\np = os.path.expanduser('~')\nd.Save3(1, 0, 0)",
    "exec(open('x.py').read())",
    r"d.Extension.SaveAs3('\\\\server\\share\\x.SLDPRT', 0, 1, None, None, 0, 0)",
]


@pytest.mark.parametrize("code", DRAFT_OK)
def test_draft_lane_allows_edits_on_the_tasks_own_copies(code):
    assert ws.draft_violations(code, "CAM-X") == []


@pytest.mark.parametrize("code", DRAFT_BAD)
def test_draft_lane_refuses_edits_anywhere_else(code):
    assert ws.draft_violations(code, "CAM-X"), code


def test_draft_lane_wraps_edits_and_refuses_before_any_network(monkeypatch):
    """Gabriel 12-22: Winder edits copies only; his CAD is changed on this PC."""
    monkeypatch.setenv(ws.ENV_DRAFT, "CAM-X")
    monkeypatch.setattr(ws, "tunnel_up", lambda: pytest.fail("network touched"))
    for code in (DRAFT_BAD[0], "d = open_doc(r'C:/Users/x/OneDrive/PX2/a.SLDPRT')\nd.Save3(1, 0, 0)"):
        with pytest.raises(ws.WinderError) as e:
            ws.call("sw_run_script", {"code": code})
        assert e.value.code == 5
    sent = []

    async def fake(tool, args, max_wait, out_png=""):
        sent.append(args["code"])
        return "ok", False
    monkeypatch.setattr(ws, "tunnel_up", lambda: True)
    monkeypatch.setattr(ws, "_acall", fake)
    ws.call("sw_run_script", {"code": DRAFT_OK[0]})
    ws.call("sw_run_script", {"code": "print(1)"})
    assert "SWMCP_DENY_PATHS" in sent[0] and repr(DRAFT_OK[0]) in sent[0]
    assert "SWMCP_DENY_PATHS" in sent[1] and repr("print(1)") in sent[1], "a script without a known edit call is checked too"


@pytest.mark.parametrize("code, error", [
    ("open(CAD + '/a.SLDPRT', 'w').write('changed')", "DRAFT CHANGED"),
    ("import os\nos.remove(CAD + '/a.SLDPRT')", "DRAFT CHANGED"),
    ("import shutil\nshutil.copy(CAD + '/a.SLDPRT', CAD + '/b.SLDPRT')\n1/0", "DRAFT CHANGED"),
    ("swApp.docs.append(CAD + '/a.SLDPRT')", "loaded a.SLDPRT"),
    ("print(open(CAD + '/a.SLDPRT').read())", ""),
])
def test_draft_wrapper_catches_any_change_of_his_folder(monkeypatch, tmp_path, code, error):
    """Run as Winder's server runs it, with a stand-in home folder and SolidWorks."""
    class App:
        docs = []

        def GetDocuments(self):
            return [type("D", (), {"GetPathName": p})() for p in self.docs]
    cad = tmp_path / "OneDrive" / "PX2"
    cad.mkdir(parents=True)
    (cad / "a.SLDPRT").write_text("his")
    monkeypatch.setenv("USERPROFILE", str(tmp_path))
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.delenv("SWMCP_DENY_PATHS", raising=False)
    app = App()
    app.docs = []
    ns = {"swApp": app, "CAD": str(cad)}
    src = compile(ws._DRAFT_WRAP % {"code": code}, "wrapped", "exec")
    if error:
        with pytest.raises(RuntimeError, match=error):
            exec(src, ns)
    else:
        exec(src, ns)
    assert "SWMCP_DENY_PATHS" not in ws.os.environ
    if app.docs:        # still open: the next script is refused before it runs
        with pytest.raises(RuntimeError, match="draft refused"):
            exec(src, ns)


@pytest.mark.parametrize("wrap", [lambda t: t, lambda t: json.dumps({"ok": True, "state": "done", "stdout": t})])
def test_job_copy_reads_both_server_answer_formats(monkeypatch, tmp_path, wrap):
    """12-22: the updated server on Winder answers in JSON; job-copy could not read its own result."""
    (tmp_path / "a.SLDPRT").write_bytes(b"x")
    h = ws._sha(str(tmp_path / "a.SLDPRT"))
    res = {"files": [{"rel": "a.SLDPRT", "winder": h, "here": h, "same": True}], "copied": ["c/a.SLDPRT"], "skipped": []}
    monkeypatch.setattr(ws, "LOCAL_CAD", str(tmp_path))
    monkeypatch.setattr(ws, "call", lambda *a, **k: wrap("WINDER_JSON " + json.dumps(res) + "\n"))
    assert ws.job_copy("T1", ["a.SLDPRT"])["copied"] == ["c/a.SLDPRT"]
