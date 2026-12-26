"""tools/cad_rehearse.py with a mocked SolidWorks: the edit-script check, the refusals, the result comparison, and both
halves end to end on JSON files that stand for parts. No SolidWorks, no network."""
import hashlib
import json
import os
import sys
import time
import zipfile
from contextlib import nullcontext
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools import cad_rehearse as cr  # noqa: E402

ws = cr.ws
REAL_JOB_COPY = ws.job_copy
PART, OTHER = "Components/Pin.SLDPRT", "Components/Slots.SLDPRT"
EDIT = f'''"""Pin 2 mm longer."""
EDITS = ["{PART}"]
NEEDS = ["{OTHER}"]


def edit(root):
    d = open_doc(root + "/{PART}")
    set_dim(d, "D1@Sketch1", value_mm=12)
    return "done"
'''


class Doc:
    """A part whose file is {"dims": {name: mm}}; also what the server's casts return (cast is the identity)."""
    Name, FullName = "Default", ""

    def __init__(self, sw, path, readonly):
        self.sw, self.path, self.readonly, self.dirty = sw, path, readonly, False
        self.dims = json.loads(Path(path).read_text())["dims"]
        self.ConfigurationManager = self.ActiveConfiguration = self

    def GetType(self):
        return 1

    def GetTitle(self):
        return os.path.basename(self.path)

    def GetPathName(self):
        return self.path

    def GetSaveFlag(self):
        return self.dirty

    def ForceRebuild3(self, top):
        self.sw.rebuilds += 1


class Dim:
    def __init__(self, name, mm):
        self.FullName, self.SystemValue = name, mm / 1e3

    def GetType(self):
        return 0

    def GetDimension2(self, i):
        return self


class Feat:
    Name = "Sketch1"

    def __init__(self, dims):
        self.dims = [Dim(k, v) for k, v in dims.items()]

    def GetTypeName2(self):
        return "ProfileFeature"

    def IsSuppressed(self):
        return False

    def GetFirstDisplayDimension(self):
        return self.dims[0] if self.dims else None

    def GetNextDisplayDimension(self, d):
        i = self.dims.index(d) + 1
        return self.dims[i] if i < len(self.dims) else None


class Body:
    def __init__(self, length):
        self.v = length / 1e3

    def GetExtremePoint(self, x, y, z):
        return (True, x * 0.001, y * 0.001, self.v if z > 0 else 0.0)


class FakeSW:
    """The names sw_run_script gives a script. `drift` adds that many mm to every value an edit sets (a PC that does
    not reproduce the rehearsal); `errors` are What's Wrong rows after an edit; `on_edit` runs during it."""

    def __init__(self, drift=0.0, errors=(), on_edit=None):
        self.open, self.drift, self.errors, self.on_edit = {}, drift, list(errors), on_edit
        self.rebuilds = self.saves = self.runs = 0

    def RevisionNumber(self):
        return "33.5.0"

    def CloseDoc(self, title):
        self.open = {k: d for k, d in self.open.items() if d.GetTitle() != title}

    def open_doc(self, path, readonly=False):
        k = os.path.normcase(os.path.realpath(path))
        return self.open.setdefault(k, None) or self.open.__setitem__(k, Doc(self, path, readonly)) or self.open[k]

    def set_dim(self, d, name, value_mm):
        d.dims[name], d.dirty = value_mm + self.drift, True
        if self.on_edit:
            self.on_edit(self)

    def save_verified(self, d):
        assert not d.readonly
        Path(d.path).write_text(json.dumps({"dims": d.dims}))
        d.dirty, self.saves = False, self.saves + 1
        return {"ok": True}

    def mass(self, d):
        v = 10.0 * sum(d.dims.values())
        return {"volume_mm3": v, "mass_g": v * 0.00785, "com_mm": [0, 0, v / 20], "material": "Steel"}

    def run(self, code, task=""):
        self.runs += 1
        ns = {"swApp": self, "cast": lambda o, i: o, "json": json, "docs": lambda: list(self.open.values()),
              "open_doc": self.open_doc, "set_dim": self.set_dim, "save_verified": self.save_verified, "mass": self.mass,
              "features": lambda d, sub=False: [Feat(d.dims)], "bodies": lambda d: [Body(sum(d.dims.values()))],
              "whats_wrong": lambda d: self.errors if d.dirty else [], "dialogs": lambda modal_only=False: [],
              "quiet": lambda check_dialogs=True: nullcontext()}
        exec(compile(code, "<sw_script>", "exec"), ns)
        return json.dumps({"ok": True, "state": "done", "data": ns["result"]})


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


@pytest.fixture
def px2(tmp_path, monkeypatch):
    """His CAD folder, Winder's job folder, an edit script and a fitting backup, all under tmp_path."""
    cad, jobs = tmp_path / "PX2", tmp_path / "jobs"
    for r, d in ((PART, {"D1@Sketch1": 10.0}), (OTHER, {"D1@Sketch1": 3.0})):
        (cad / r).parent.mkdir(parents=True, exist_ok=True)
        (cad / r).write_text(json.dumps({"dims": d}))
    (cad / "_archive").mkdir()
    with zipfile.ZipFile(cad / "_archive" / "T-1_before_2026-12-22.zip", "w") as z:
        z.write(cad / PART, PART)
    script = tmp_path / "edit_pin.py"
    script.write_bytes(EDIT.encode())
    for v in (ws.ENV_DRAFT, ws.ENV_READ_ONLY):      # set first, so that monkeypatch also undoes what rehearse sets
        monkeypatch.setenv(v, "")
        monkeypatch.delenv(v)
    monkeypatch.setattr(ws, "LOCAL_CAD", str(cad))
    monkeypatch.setattr(cr, "AWAY", tmp_path / "winder_away.json")
    monkeypatch.setattr(cr, "LOCAL_JOBS", tmp_path / "jobs_here")

    def job_copy(task, rels, sub=""):
        root = jobs / task / sub
        for r in rels:
            (root / r).parent.mkdir(parents=True, exist_ok=True)
            (root / r).write_bytes((cad / r).read_bytes())
        return {"files": [{"rel": r, "here": sha(cad / r)} for r in rels], "job_dir": root.as_posix()}
    monkeypatch.setattr(ws, "job_copy", job_copy)

    class P:
        pass
    p = P()
    p.cad, p.script, p.winder, p.msi = cad, script, FakeSW(), FakeSW()
    monkeypatch.setattr(ws, "run_script", lambda code: p.winder.run(code))
    monkeypatch.setattr(cr, "run_local", lambda code, task: p.msi.run(code, task))

    def rehearsed():
        rec = cr.rehearse("T-1", script)
        monkeypatch.delenv(ws.ENV_DRAFT)
        return rec
    p.rehearsed = rehearsed
    return p


# ---------------------------------------------------------------- the edit script
def test_a_good_edit_script_passes():
    assert cr.edit_problems(EDIT) == ([], {"EDITS": [PART], "NEEDS": [OTHER]})


@pytest.mark.parametrize("line", [
    "d.Save3(1, 0, 0)", "save_verified(d)", "getattr(d, 'x')", "d = active_doc()", "swApp.CloseDoc('x')", "import os",
    "from pathlib import Path", "state['a'] = 1", "open_doc('C:/Users/x/a.SLDPRT')", "open_doc(root + '/../a.SLDPRT')",
    "open_doc('//server/share/a.SLDPRT')", "p = 'OneDrive'", "p = '~/x'", "d.SelectByRay(1)", "px2_state = 1",
    "open('x', 'w')", "h.sys.modules"])
def test_what_an_edit_script_may_not_do(line):
    assert cr.edit_problems(EDIT.replace("    return \"done\"", "    " + line))[0], line


@pytest.mark.parametrize("src", [
    EDIT.replace("def edit(root)", "def edit(root, x)"), EDIT + "\nd = open_doc('a')\n", EDIT + "\nedit('a')\n", "x = (",
    EDIT.replace(f'EDITS = ["{PART}"]', "EDITS = []"), EDIT.replace(PART, "Assemblies/Plan.SLDDRW")])
def test_shape_of_an_edit_script(src):
    assert cr.edit_problems(src)[0]


@pytest.mark.parametrize("rel", ["../x.SLDPRT", "Components/../../x.SLDPRT", "C:/x.SLDPRT"])
def test_no_file_outside_the_cad_folder(px2, rel):
    px2.script.write_text(EDIT.replace(f'EDITS = ["{PART}"]', f'EDITS = ["{rel}"]'))
    with pytest.raises((cr.Refused, ws.WinderError)):
        cr.read_edit(px2.script)


def test_what_is_sent_to_winder_passes_the_draft_guard():
    spec = {"root": f"{ws.WINDER_JOBS}/T-1/r_1", "edits": [PART], "files": [PART], "start": {}, "expect": None}
    code = cr.compose(EDIT, spec)
    assert ws.draft_violations(code, "T-1") == [] and ws.draft_violations(code, "T-2")
    assert ws.read_only_violations(code)            # so call() wraps it in the guard
    assert code.startswith(EDIT.rstrip())           # an error's line number is the edit script's


def test_each_rehearsal_gets_a_fresh_folder_inside_the_tasks_own(px2, monkeypatch):
    seen = []

    def call(tool, args, max_wait=0):
        seen.append(args["code"])
        return "WINDER_JSON " + json.dumps({"files": [{"rel": PART, "same": True}], "copied": []})
    monkeypatch.setattr(ws, "call", call)
    REAL_JOB_COPY("T-1", [PART], sub="r_1")
    assert '"task": "T-1/r_1"' in seen[0]
    with pytest.raises(ws.WinderError):
        REAL_JOB_COPY("T-1", [PART], sub="../T-2")


# ---------------------------------------------------------------- rehearsal
def test_rehearsal_records_the_change_and_leaves_his_file(px2):
    before = sha(px2.cad / PART)
    rec = px2.rehearsed()
    assert rec["ok"], rec["why"]
    ch = rec["files"][PART]["changes"]
    assert ch["dims"] == {"D1@Sketch1": [10.0, 12.0]} and ch["volume_mm3"] == [100.0, 120.0]
    assert rec["start"][PART] == before == sha(px2.cad / PART) and rec["end"][PART] != before
    assert px2.winder.open == {} and px2.winder.saves == 1
    assert json.loads(cr.beside(px2.script, "rehearsal").read_text())["files"][PART]["state"]["box_mm"][5] == 12.0


@pytest.mark.parametrize("sw, text", [
    (FakeSW(errors=[{"fonction": "Fillet1", "code": 7, "avertissement": False}]), "new rebuild errors"),
    (FakeSW(drift=-2.0), "changed nothing"),
    (FakeSW(on_edit=lambda s: 1 / 0), "ZeroDivisionError")])
def test_a_bad_rehearsal_does_not_pass_and_saves_nothing(px2, sw, text):
    px2.winder = sw
    rec = px2.rehearsed()
    assert not rec["ok"] and text in " ".join(rec["why"]) and sw.saves == 0 and sw.open == {}


def test_a_file_loaded_from_elsewhere_stops_the_save(px2, tmp_path):
    stray = tmp_path / "stray.SLDPRT"
    stray.write_text('{"dims": {}}')
    px2.winder = FakeSW(on_edit=lambda s: s.open_doc(str(stray)))
    rec = px2.rehearsed()
    assert "outside the listed files" in " ".join(rec["why"]) and px2.winder.saves == 0


# ---------------------------------------------------------------- Winder away: copies on this PC
def away(px2, when="2026-12-01T00:00:00"):
    cr.AWAY.write_text(json.dumps({"from": when}))


def test_winder_away_rehearses_on_copies_here_then_replays(px2):
    away(px2)
    before = sha(px2.cad / PART)
    rec = cr.rehearse("T-1", px2.script)
    assert rec["ok"], rec["why"]
    assert px2.winder.runs == 0 and px2.msi.saves == 1 and px2.msi.open == {}
    assert rec["start"][PART] == before == sha(px2.cad / PART) and "this PC" in rec["where"]
    assert json.loads(next(cr.LOCAL_JOBS.glob(f"T-1/r_*/{PART}")).read_text()) == {"dims": {"D1@Sketch1": 12.0}}
    assert cr.replay("T-1", px2.script)["state"] == "saved"


def test_an_away_window_that_has_not_begun_or_a_bad_file_still_means_winder(px2):
    for text in ('{"from": "2099-01-01T00:00:00"}', "{", "{}"):
        cr.AWAY.write_text(text)
        assert not cr.winder_away()
    assert px2.rehearsed()["where"] == "Winder" and px2.msi.runs == 0


@pytest.mark.parametrize("var", [ws.ENV_READ_ONLY, ws.ENV_DRAFT])
def test_the_winder_lanes_never_rehearse_here(px2, monkeypatch, var):
    away(px2)
    monkeypatch.setenv(var, "T-1")
    with pytest.raises(cr.Refused, match="Winder is away"):
        cr.rehearse("T-1", px2.script)
    assert px2.msi.runs == px2.winder.runs == 0 and not cr.LOCAL_JOBS.exists()


def test_a_rehearsal_here_that_reaches_his_files_does_not_pass(px2):
    away(px2)
    px2.msi = FakeSW(on_edit=lambda s: s.open_doc(str(px2.cad / OTHER)))
    rec = cr.rehearse("T-1", px2.script)
    assert not rec["ok"] and "outside the listed files" in " ".join(rec["why"]) and px2.msi.saves == 0
    px2.msi = FakeSW(on_edit=lambda s: (px2.cad / OTHER).write_text('{"dims": {}}'))
    time.sleep(1.1)         # a fresh r_<time> folder
    rec = cr.rehearse("T-1", px2.script)
    assert not rec["ok"] and "his own CAD files changed" in " ".join(rec["why"])


# ---------------------------------------------------------------- replay
def test_replay_does_the_same_edit_once(px2):
    reh = px2.rehearsed()
    rec = cr.replay("T-1", px2.script)
    assert rec["ok"] and rec["state"] == "saved", rec["why"]
    assert json.loads((px2.cad / PART).read_text()) == {"dims": {"D1@Sketch1": 12.0}}
    assert sha(px2.cad / OTHER) == reh["start"][OTHER] and px2.msi.open == {} and px2.msi.runs == 1
    with pytest.raises(cr.Refused, match="already ran"):
        cr.replay("T-1", px2.script)
    assert px2.msi.runs == 1


def refused(px2, text):
    before = sha(px2.cad / PART)
    with pytest.raises(cr.Refused, match=text):
        cr.replay("T-1", px2.script)
    assert px2.msi.runs == 0 and sha(px2.cad / PART) == before


def test_replay_needs_a_rehearsal_that_passed(px2):
    refused(px2, "no rehearsal")
    px2.winder = FakeSW(drift=-2.0)
    px2.rehearsed()
    refused(px2, "did not pass")


@pytest.mark.parametrize("rel", [PART, OTHER])
def test_replay_refuses_a_file_that_changed_since(px2, rel):
    px2.rehearsed()
    (px2.cad / rel).write_text('{"dims": {"D1@Sketch1": 10.0001}}')
    with pytest.raises(cr.Refused, match="SHA-256 differs"):
        cr.replay("T-1", px2.script)
    assert px2.msi.runs == 0


def test_replay_refuses_another_script_even_by_one_byte(px2):
    px2.rehearsed()
    px2.script.write_bytes(EDIT.encode() + b"\n")
    refused(px2, "byte for byte")


def test_replay_refuses_another_solidworks_half(px2, monkeypatch, tmp_path):
    px2.rehearsed()
    other = tmp_path / "cad_rehearse_sw.py"
    other.write_text(cr.SW_HALF.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    monkeypatch.setattr(cr, "SW_HALF", other)
    refused(px2, "changed since the rehearsal")


def test_the_runs_own_backup_folder_counts_and_other_folders_do_not(px2):
    old = next((px2.cad / "_archive").glob("*.zip"))
    start = {PART: sha(px2.cad / PART)}
    for folder, ok in (("_backups", True), ("elsewhere", False)):
        (px2.cad / folder).mkdir()
        z = old.rename(px2.cad / folder / old.name)
        assert (cr.find_backup(start, [PART]) == str(z)) is ok
        assert (cr.find_backup(start, [PART], str(z)) == str(z)) is ok
        old = z


def test_replay_needs_a_dated_backup_of_these_very_files(px2):
    px2.rehearsed()
    z = next((px2.cad / "_archive").glob("*.zip"))
    undated = z.rename(z.with_name("before.zip"))
    refused(px2, "no zip with a date")
    undated.unlink()
    with zipfile.ZipFile(z, "w") as f:
        f.writestr(PART, "another state")
    refused(px2, "no zip with a date")


@pytest.mark.parametrize("var", [ws.ENV_READ_ONLY, ws.ENV_DRAFT])
def test_the_winder_lanes_never_replay(px2, monkeypatch, var):
    px2.rehearsed()
    monkeypatch.setenv(var, "1")
    refused(px2, "never touches his CAD")


def test_replay_that_comes_out_different_is_closed_unsaved(px2):
    px2.rehearsed()
    before = sha(px2.cad / PART)
    px2.msi = FakeSW(drift=0.01)
    rec = cr.replay("T-1", px2.script)
    assert not rec["ok"] and rec["state"] == "not_saved" and "12.0 expected, 12.01 found" in " ".join(rec["why"])
    assert px2.msi.saves == 0 and px2.msi.open == {} and sha(px2.cad / PART) == before


@pytest.mark.parametrize("dirty, text", [(True, "unsaved changes"), (False, "already open")])
def test_replay_leaves_open_documents_alone(px2, dirty, text):
    px2.rehearsed()
    d = px2.msi.open_doc(str(px2.cad / PART))
    d.dirty = dirty
    rec = cr.replay("T-1", px2.script)
    assert rec["state"] == "not_saved" and text in " ".join(rec["why"])
    assert list(px2.msi.open.values()) == [d] and d.dirty is dirty and px2.msi.saves == 0


def test_a_replay_that_dies_is_not_run_again(px2, monkeypatch):
    px2.rehearsed()

    def dies(code, task):
        raise OSError("SolidWorks gone")
    monkeypatch.setattr(cr, "run_local", dies)
    assert cr.replay("T-1", px2.script)["state"] == "check_by_hand"
    refused(px2, "already ran")


# ---------------------------------------------------------------- comparison
def sw_half():
    ns = {}
    exec(compile(cr.SW_HALF.read_text(encoding="utf-8"), "sw_half", "exec"), ns)
    return ns


STATE = {"config": "Default", "material": "Steel", "errors": [], "mates": [["Mate1", "swMateCONCENTRIC", False, 0]],
         "features": {"Cut1": ["Cut", False]}, "dims": {"D1@S@P": 10.0}, "volume_mm3": 1000.0, "mass_g": 7.85,
         "com_mm": [0.0, 0.0, 5.0], "box_mm": [0.0, 0.0, 0.0, 1.0, 1.0, 10.0], "positions": {"Pin-1": [1.0] * 9 + [5.0, 0.0, 0.0]}}


def test_comparison_forgives_rounding_only():
    cmp_ = sw_half()["px2_compare"]
    assert cmp_(STATE, json.loads(json.dumps(STATE))) == []
    assert cmp_(STATE, dict(STATE, volume_mm3=1000.005, dims={"D1@S@P": 10.000001}, box_mm=[0, 0, 0, 1, 1, 10.001])) == []


@pytest.mark.parametrize("key, value", [
    ("config", "Load"), ("material", "6061"), ("errors", [["Cut1", 7, False]]), ("mates", [["Mate1", "swMateCONCENTRIC", False, 47]]),
    ("features", {"Cut1": ["Cut", True]}), ("features", {}), ("dims", {"D1@S@P": 10.001}), ("dims", {}), ("volume_mm3", 1000.02),
    ("mass_g", 7.86), ("com_mm", [0.0, 0.0, 5.01]), ("box_mm", [0.0, 0.0, 0.0, 1.0, 1.0, 10.01]),
    ("positions", {"Pin-1": [1.0] * 9 + [5.01, 0.0, 0.0]}), ("positions", {"Pin-1": [1.001] * 9 + [5.0, 0.0, 0.0]})])
def test_comparison_catches_each_difference(key, value):
    out = sw_half()["px2_compare"](STATE, dict(STATE, **{key: value}))
    assert len(out) == 1 and out[0].startswith(key)


def test_no_user_folder_in_a_public_record():
    assert cr.scrub({"why": ["can't open C:\\Users\\someone\\OneDrive\\a"]}) == {"why": ["can't open ~\\OneDrive\\a"]}


def test_a_result_over_the_servers_output_cap_is_read_from_its_file(tmp_path):
    f = tmp_path / "data.txt"
    f.write_text(json.dumps({"ok": True, "why": []}), encoding="utf-8")
    cut = {"ok": True, "data": {"truncated": True, "chars": 59388, "file": str(f)}}
    assert cr.outcome(json.dumps(cut)) == {"ok": True, "why": []}
    f.unlink()
    assert not cr.outcome(json.dumps(cut))["ok"]
