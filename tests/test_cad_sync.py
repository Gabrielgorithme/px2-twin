"""CAD-SYNC: the cosmetic guard (a changed sim input is refused, a cosmetic change passes) and the dependency
registry (data/cad_sim_deps.json: every part a sim or check uses, with its re-validation recipe)."""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from tools import cad_sync as C  # noqa: E402

REG = C.load_registry()


def _part(mass=44.25, material="7075-T6 (SN)", cyl=None, box=None, T=None, dims=None, name="A. Handles-1/Tensioner-1"):
    T = T or [1, 0, 0, 0, 1, 0, 0, 0, 1, -247.487, -0.05, 23.0]
    p = dict(file="Components/X.SLDPRT", config="Default", material=material, mass_g=mass, volume_mm3=mass / 2.81e-3,
             com_mm=[32.5, -5.4, 0.0], box_mm=box or [[-3.2, -10.1, -47.49], [64.96, 0.0, 47.49]],
             cylinders=cyl if cyl is not None else [[3.05, 57.5, 0.0, -38.4, 0.0, 1.0, 0.0],
                                                     [2.04, 21.1, -5.33, 0.0, 0.0, 0.0, 1.0]],
             instances=[dict(name=name, transform=T)])
    if dims is not None:
        p["dims"] = dims
    return p


def _ref(parts):
    return dict(parts=copy.deepcopy(parts))


# ------------------------------------------------------------------------------------------------- guard
def test_unchanged_cad_passes():
    parts = {"Tensioner": _part()}
    g = C.guard(parts, _ref(parts), REG)
    assert g["verdict"] == "PASS" and not g["findings"]


def test_fake_changed_part_is_refused_in_plain_words():
    ref = {"Tensioner": _part(44.25)}
    new = {"Tensioner": _part(46.10)}
    g = C.guard(new, _ref(ref), REG)
    assert g["verdict"] == "REFUSE"
    f = [x for x in g["findings"] if x["refuse"]][0]
    assert f["kind"] == "mass" and f["part"] == "Tensioner"
    assert "44.250 g -> 46.100 g" in f["message"] and "+4.18 %" in f["message"]
    assert "python -m tools.cad_sync sim Tensioner" in f["message"]
    assert any("TENS-ROOT2" in s for s in f["sims"])


def test_mass_within_one_percent_passes_and_is_reported():
    g = C.guard({"Tensioner": _part(44.25 * 1.009)}, _ref({"Tensioner": _part(44.25)}), REG)
    assert g["verdict"] == "PASS"
    assert [f["kind"] for f in g["findings"]] == ["mass_small"]


def test_material_change_is_refused():
    ref = {"LimbClampSpacer": _part(1.696, "6061-T6 (SS)", cyl=[], name="A. Cam-1/LimbClampSpacer-1")}
    new = {"LimbClampSpacer": _part(0.779, "PLA black", cyl=[], name="A. Cam-1/LimbClampSpacer-1")}
    g = C.guard(new, _ref(ref), REG)
    assert g["verdict"] == "REFUSE" and g["findings"][0]["kind"] == "material"
    assert "sim LimbClampSpacer" in g["findings"][0]["message"]


def test_moved_bore_is_a_drift_read_value_out_of_tolerance():
    ref = {"Tensioner": _part()}
    moved = _part(cyl=[[3.05, 57.5, 0.0, -38.42, 0.0, 1.0, 0.0], [2.04, 21.1, -5.33, 0.0, 0.0, 0.0, 1.0]])
    g = C.guard({"Tensioner": moved}, _ref(ref), REG)
    assert g["verdict"] == "REFUSE" and g["findings"][0]["kind"] == "cylinders"
    # within drift's LEN_TOL (0.01 mm): passes
    near = _part(cyl=[[3.05, 57.5, 0.0, -38.405, 0.0, 1.0, 0.0], [2.04, 21.1, -5.33, 0.0, 0.0, 0.0, 1.0]])
    assert C.guard({"Tensioner": near}, _ref(ref), REG)["verdict"] == "PASS"


def test_new_fillet_is_cosmetic():
    ref = {"Tensioner": _part()}
    more = _part(cyl=_part()["cylinders"] + [[3.0, 10.0, -2.0, 4.0, 0.0, 1.0, 0.0]])
    assert C.guard({"Tensioner": more}, _ref(ref), REG)["verdict"] == "PASS"


def test_plate_level_moved_is_refused_and_names_the_drift_keys():
    T = [1, 0, 0, 0, 1, 0, 0, 0, 1, 0.0, 0.0, 0.0]
    ref = {"SliderBody_MidPlateV2": _part(10.0, "7075-T6 (SN)", cyl=[], box=[[-265.67, 3.5, -10.65], [14.0, 7.5, 23.0]],
                                          T=T, name="A. Slider-1/SliderBody_MidPlateV2-1")}
    new = copy.deepcopy(ref)
    new["SliderBody_MidPlateV2"]["box_mm"] = [[-265.67, 3.5, -10.65], [14.0, 7.5, 23.05]]
    g = C.guard(new, _ref(ref), REG)
    assert g["verdict"] == "REFUSE"
    f = g["findings"][0]
    assert f["kind"] == "box" and "zmax 23.000 -> 23.050" in f["after"] and "plates_top_z" in f["message"]
    # a change along x (not an axis drift reads from this part) passes
    new2 = copy.deepcopy(ref)
    new2["SliderBody_MidPlateV2"]["box_mm"] = [[-263.0, 3.5, -10.65], [14.0, 7.5, 23.0]]
    assert C.guard(new2, _ref(ref), REG)["verdict"] == "PASS"


def test_moved_instance_and_changed_dimension_are_refused():
    ref = {"PlateArm": _part(5.0, "7075-T6 (SN)", cyl=[], dims={"D6@Sketch1": 25.0}, name="A. Arm-1/PlateArm-1")}
    new = copy.deepcopy(ref)
    new["PlateArm"]["dims"]["D6@Sketch1"] = 25.5
    g = C.guard(new, _ref(ref), REG)
    assert g["verdict"] == "REFUSE" and g["findings"][0]["kind"] == "dim" and "crank_R" in g["findings"][0]["message"]
    new = copy.deepcopy(ref)
    new["PlateArm"]["instances"][0]["transform"][9] += 0.02
    g = C.guard(new, _ref(ref), REG)
    assert g["verdict"] == "REFUSE" and "position" in {f["kind"] for f in g["findings"] if f["refuse"]}


def test_unregistered_new_part_is_refused_known_new_part_is_not():
    ref = {"Tensioner": _part()}
    new = dict(ref, Gizmo=_part(1.0, cyl=[], name="A. Slider-1/Gizmo-1"))
    g = C.guard(new, _ref(ref), REG)
    assert g["verdict"] == "REFUSE" and "Not in data/cad_sim_deps.json" in g["findings"][0]["message"]
    nsu = REG["no_sim_use"]["parts"]
    if nsu:
        new = dict(ref, **{nsu[0]: _part(1.0, cyl=[], name=f"X-1/{nsu[0]}-1")})
        assert C.guard(new, _ref(ref), REG)["verdict"] == "PASS"


def test_accept_takes_only_parts_no_sim_reads():
    ref = {"IgliCoating": _part(3.0, "iglidur W300", cyl=[], name="A. Slider-1/IgliCoating-1"),
           "Tensioner": _part()}
    new = copy.deepcopy(ref)
    new["IgliCoating"]["mass_g"] = 2.8
    new["Tensioner"]["mass_g"] = 46.1
    g = C.guard(new, _ref(ref), REG, accept=("IgliCoating", "Tensioner"))
    refused = {f["part"] for f in g["findings"] if f["refuse"]}
    assert refused == {"Tensioner"}


def test_new_rebuild_error_is_detected():
    known = C.KNOWN_ISSUES_TWIN13
    assert C.new_issues([dict(feature="LoadPrimaryString^PX2-1", kind="error")], known) == []
    assert C.new_issues([dict(feature="Fillet7", kind="error")], known)
    assert C.new_issues([dict(feature="Fillet7", kind="warning")], known) == []


def test_world_box_is_exact_for_square_placements_only():
    box = [[0, 0, 0], [1, 2, 3]]
    T = [0, 1, 0, -1, 0, 0, 0, 0, 1, 10, 20, 30]  # part x -> B y, part y -> B -x
    assert C._world_box(box, T) == [[8, 20, 30], [10, 21, 33]]
    assert C._world_box(box, [0.6, 0.8, 0, -0.8, 0.6, 0, 0, 0, 1, 0, 0, 0]) is None


# ---------------------------------------------------------------------------------------------- registry
def test_registry_entries_are_complete():
    kinds = {"auto", "none", "needs a task"}
    probes = {"cylinders", "box", "position", "dims"}
    seen = set()
    for name, e in REG["parts"].items():
        assert e["used_by"], name
        assert set(e["probes"]) <= probes, name
        if "box" in e["probes"]:
            assert set(e["box_axes"]) <= set("xyz") and e["box_axes"], name
        if "dims" in e["probes"]:
            assert e["dims"], name
        r = e["recipe"]
        assert r["kind"] in kinds, name
        if r["kind"] == "auto":
            assert r["run"] in C.RECIPES and r["how"], name
        elif r["kind"] == "needs a task":
            assert r["todo"], name
        else:
            assert r["why"], name
        for p in [name] + e.get("also", []):
            assert p not in seen, f"{p} listed twice"
            seen.add(p)
    for p in REG["no_sim_use"]["parts"]:
        assert p not in seen, f"{p} is in both lists"


def test_registry_drift_keys_are_real_drift_readings():
    from px2_twin.core.drift import read_cad
    known = set(read_cad().keys())
    for name, e in REG["parts"].items():
        unknown = [k for k in e.get("drift_keys", []) if k not in known]
        assert not unknown, f"{name}: {unknown} are not values drift reads"


def test_the_parts_the_spec_names_have_their_recipes():
    assert REG["parts"]["Tensioner"]["recipe"]["run"] == "tensioner_fe"
    assert REG["parts"]["IgliCoating"]["recipe"]["kind"] == "none"
    assert C.registry_entry(REG, "PlateSliderV3_M")[0] == "PlateSliderV3"
    assert C.registry_entry(REG, "MirrorSliderBody_MidPlateV2")[0] == "SliderBody_MidPlateV2"
    assert C.registry_entry(REG, "LimbClampSpacer")[1]["recipe"]["run"] == "tip_mass"


def test_registry_covers_every_part_of_the_newest_cad_read():
    recs = sorted(C.RECORDS.glob("*.json"))
    if not recs:
        pytest.skip("no CAD read recorded yet")
    rec = json.loads(recs[-1].read_text(encoding="utf-8"))
    assert C.coverage(REG, rec["parts"])["missing"] == []


def test_rear_pads_turned_end_for_end_stop_the_sync():
    """PAD-TURN: PX2 keeps one carriage pose per configuration; the pads stood turned in Preload for two weeks while the read looked at Load."""
    rec = json.loads(sorted(C.RECORDS.glob("*.json"))[-1].read_text(encoding="utf-8"))
    assert [m for m in C.turned_pads(rec) if "in Preload" not in m] == []
    places = {i["name"]: list(i["transform"]) for k in C.REAR_PADS for i in rec["parts"][k]["instances"]}
    assert C.turned_pads({**rec, "preload_pads": places}) == []
    for name, T in places.items():
        half_turn = [-T[0], T[1], -T[2], -T[3], T[4], -T[5], -T[6], T[7], -T[8], *T[9:]]      # about the pin, B's y
        assert C.turned_pads({**rec, "preload_pads": {**places, name: half_turn}}) == [f"{name} in Preload: long end to the rear"]
    assert C.turned_pads({**rec, "preload_pads": {}})                                          # not read is not a pass
    assert C.turned_pads({**rec, "parts": {}})


def test_reference_holds_every_part_of_the_newest_read():
    if not C.REFERENCE.exists():
        pytest.skip("no reference yet")
    ref = json.loads(C.REFERENCE.read_text(encoding="utf-8"))
    recs = sorted(C.RECORDS.glob("*.json"))
    rec = json.loads(recs[-1].read_text(encoding="utf-8"))
    assert set(rec["parts"]) <= set(ref["parts"])
    for k, v in ref["parts"].items():
        assert v.get("source"), k


# -------------------------------------------------------------------------------------- FE geometry path
def test_step_part_lands_in_frame_b():
    gmsh = pytest.importorskip("gmsh")
    step = REPO / "data" / "cad_exports" / "2026-12-05_CAD-SYNC_raw" / "Tensioner_2026-12-04_CAD-A3.step"
    if not step.exists():
        pytest.skip("CAD-A3 Tensioner STEP not in the checkout")
    sys.path.insert(0, str(REPO / "docs" / "tens_root"))
    import sync_fe
    box, vol = sync_fe.placed_half(step)
    # the half part: rear face x -250.687 (HandleMiddle face), plate z 12.9..23.0, mirror plane y -0.05
    assert box[0] == pytest.approx(-250.687, abs=0.01) and box[3] == pytest.approx(-182.53, abs=0.01)
    assert box[1] == pytest.approx(-0.05, abs=2e-3) and box[4] == pytest.approx(47.44, abs=0.01)
    assert box[2] == pytest.approx(12.9, abs=0.01) and box[5] == pytest.approx(23.0, abs=0.01)
    assert vol == pytest.approx(15747.1 / 2, rel=2e-3)
    import os
    import subprocess
    probe = "import os; print(os.environ.get('PATH', '')); print(os.environ.get('PYTHONPATH', '<unset>'))"
    out = subprocess.run([sys.executable, "-c", probe], capture_output=True, text=True, check=True).stdout
    path, pypath = out.splitlines()[:2]
    assert path == os.environ.get("PATH", "")
    assert pypath == os.environ.get("PYTHONPATH", "<unset>")


def test_placed_half_restores_process_env_after_gmsh(monkeypatch):
    import ctypes
    import os
    import subprocess
    import types

    sys.path.insert(0, str(REPO / "docs" / "tens_root"))
    import sync_fe

    env0 = dict(os.environ)
    state = {"initialized": False, "fail_import": False}

    def initialize():
        state["initialized"] = True
        if os.name == "nt":
            setenv = ctypes.windll.kernel32.SetEnvironmentVariableW
            setenv(ctypes.c_wchar_p("PATH"), ctypes.c_wchar_p(r"C:\nonexistent_gmsh_dir"))
            setenv(ctypes.c_wchar_p("PYTHONPATH"), ctypes.c_wchar_p(r"C:\fake_gmsh_py"))
        else:
            os.putenv("PATH", "/nonexistent_gmsh_dir")
            os.putenv("PYTHONPATH", "/fake_gmsh_py")

    def finalize():
        state["initialized"] = False

    def import_shapes(_path):
        if state["fail_import"]:
            raise RuntimeError("boom")
        return [(3, 1)]

    fake = types.ModuleType("gmsh")
    fake.initialize = initialize
    fake.isInitialized = lambda: state["initialized"]
    fake.finalize = finalize
    fake.option = types.SimpleNamespace(setNumber=lambda *_a: None)
    fake.model = types.SimpleNamespace(
        add=lambda *_a: None,
        getEntities=lambda *_a: [(3, 1)],
        occ=types.SimpleNamespace(
            importShapes=import_shapes,
            rotate=lambda *_a: None,
            translate=lambda *_a: None,
            synchronize=lambda: None,
            getBoundingBox=lambda *_a: (0.0, 0.0, 0.0, 1.0, 2.0, 3.0),
            addBox=lambda *_a: 2,
            intersect=lambda *_a: ([(3, 1)], []),
            getMass=lambda *_a: 6.0,
        ),
    )
    monkeypatch.setitem(sys.modules, "gmsh", fake)
    probe = "import os; print(os.environ.get('PATH', '')); print(os.environ.get('PYTHONPATH', '<unset>'))"
    try:
        box, vol = sync_fe.placed_half("dummy.step")
        assert box == [0.0, 0.0, 0.0, 1.0, 2.0, 3.0] and vol == 6.0 and not state["initialized"]
        out = subprocess.run([sys.executable, "-c", probe], capture_output=True, text=True, check=True).stdout
        path, pypath = out.splitlines()[:2]
        assert path == os.environ.get("PATH", "")
        assert pypath == os.environ.get("PYTHONPATH", "<unset>")

        state["fail_import"] = True
        with pytest.raises(RuntimeError, match="boom"):
            sync_fe.placed_half("dummy.step")
        assert not state["initialized"]
        out2 = subprocess.run([sys.executable, "-c", probe], capture_output=True, text=True, check=True).stdout
        path2, pypath2 = out2.splitlines()[:2]
        assert path2 == os.environ.get("PATH", "")
        assert pypath2 == os.environ.get("PYTHONPATH", "<unset>")
    finally:
        sync_fe._restore_process_env(env0)


def test_material_change_of_a_clamped_spacer_leaves_a_todo():
    """LimbClampSpacer -> PLA: the tip-mass recipe can pass, but the clamp stack's preload is not checked by any
    model, so the material change must add a TO DO row (and the reference is not updated)."""
    assert REG["parts"]["LimbClampSpacer"]["recipe"].get("todo_on_material")
    sp = _part(mass=1.696, material="6061-T6 (SS)", name="A. Cam-1/LimbClampSpacer-1")
    ref = _ref({"LimbClampSpacer": sp})
    same = {"LimbClampSpacer": copy.deepcopy(sp)}
    pla = {"LimbClampSpacer": dict(copy.deepcopy(sp), material="PLA black (3D printed)", mass_g=0.779)}
    assert not C.material_changed(dict(parts=same), ref, REG, "LimbClampSpacer")
    assert C.material_changed(dict(parts=pla), ref, REG, "LimbClampSpacer")


def test_part_box_uses_exact_extreme_points_not_the_loose_body_box():
    """2026-12-05: IBody2.GetBodyBox read SliderBody_MidPlateV2 inside PX2 as x -60..60 (a false 'plate moved'
    refusal); the box comes from GetExtremePoint, GetBodyBox only when that fails."""
    from tools import cad_sync_sw as S

    class Body:
        def __init__(self, lo, hi, extreme=True):
            self.lo, self.hi, self.extreme = lo, hi, extreme

        def GetExtremePoint(self, x, y, z):
            if not self.extreme:
                raise RuntimeError
            d = (x, y, z)
            return (True,) + tuple((self.hi if d[i] > 0 else self.lo)[i] if d[i] else 0.0 for i in range(3))

        def GetBodyBox(self):
            return [-0.06, -0.0926, -0.06, 0.06, 0.25, 0.06]

    orig = S._bodies
    try:
        S._bodies = lambda doc: [Body((-0.023, -0.0298, 0.0), (0.0106, 0.2499, 0.004))]
        assert S._box(None) == [[-23.0, -29.8, 0.0], [10.6, 249.9, 4.0]]
        S._bodies = lambda doc: [Body((0, 0, 0), (0, 0, 0), extreme=False)]
        assert S._box(None) == [[-60.0, -92.6, -60.0], [60.0, 250.0, 60.0]]
    finally:
        S._bodies = orig


def _fe_row(**kw):
    r = dict(case="L1", part="c leg2 brace root", tens_root2=1.4, margin_7075=1.09, MPa=460.0, at="brace root",
             change_pct=33.0, converged=False, **{"pass": True})
    r.update(kw)
    return r


def test_fewer_than_three_fe_levels_is_never_a_pass():
    # Gabriel's reshape: margin 1.09 passes the limit, +31..36 % per halving. A 1- or 2-level run has no convergence
    # check, so it must not read PASS (a PASS would rewrite data/cad_sync/reference.json).
    for levels in (1, 2):
        for conv in (True, False):
            assert C.tensioner_row(_fe_row(converged=conv), levels)["verdict"] == "NOT CONVERGED"
        assert C.tensioner_row(_fe_row(**{"pass": False}), levels)["verdict"] == "FAIL"
    assert C.tensioner_row(_fe_row(converged=False), 3)["verdict"] == "NOT CONVERGED"
    assert C.tensioner_row(_fe_row(converged=True, change_pct=2.0), 3)["verdict"] == "PASS"


def test_short_fe_run_through_the_recipe_does_not_pass(monkeypatch):
    import types
    fake = types.ModuleType("sync_fe")
    fake.run_series = lambda step, tag, levels: []
    fake.verdict = lambda recs: dict(rows=[_fe_row(converged=True, change_pct=None)])
    fake.print_table = lambda v, title: None
    monkeypatch.setitem(sys.modules, "sync_fe", fake)
    args = types.SimpleNamespace(levels=2, step_part="scratch/Tensioner.STEP")
    rows = C.recipe_tensioner_fe({}, {}, args)
    assert [r["verdict"] for r in rows] == ["NOT CONVERGED"]
    # run_sync updates the reference only when every row is PASS or INFO
    assert not all(r["verdict"] in ("PASS", "INFO") for r in rows)


# ------------------------------------------------------------------------------- no redraw during the SolidWorks read
class _Doc:
    """A fake document that is its own Extension, FeatureManager and only view."""

    def __init__(self, visible=True):
        self.Visible = visible
        self.EnableGraphicsUpdate = self.EnableFeatureTree = True
        self.Extension = self.FeatureManager = self

    def GetModelViews(self):
        return (self,)

    def GetTitle(self):
        return "part"

    def flags(self):
        return self.EnableGraphicsUpdate, self.EnableFeatureTree


class _SW:
    def __init__(self):
        self.CommandInProgress = False
        self.docs = [_Doc(), _Doc(visible=False)]

    def GetDocuments(self):
        return tuple(self.docs)

    def OpenDoc6(self, *a):
        self.docs.append(_Doc())
        return self.docs[-1], 0, 0


@pytest.fixture
def fake_sw(monkeypatch):
    from tools import cad_sync_sw as S
    monkeypatch.setattr(S, "cast", lambda obj, iface: obj)
    return S, _SW()


def test_no_redraw_freezes_and_restores(fake_sw):
    S, sw = fake_sw
    with S.no_redraw(sw):
        assert sw.CommandInProgress is True and sw.docs[0].flags() == (False, False)
        assert sw.docs[1].flags() == (True, True)              # no window: left alone
        S.open_part(sw, Path("x.SLDPRT"))
        assert sw.docs[2].flags() == (False, False)            # opened inside: frozen too
    assert sw.CommandInProgress is False and all(d.flags() == (True, True) for d in sw.docs)
    S.open_part(sw, Path("y.SLDPRT"))
    assert sw.docs[3].flags() == (True, True)                  # outside: draws as usual


def test_no_redraw_restores_after_an_error_and_never_hides_it(fake_sw):
    S, sw = fake_sw
    with pytest.raises(ValueError, match="the read failed"):
        with S.no_redraw(sw):
            raise ValueError("the read failed")
    assert sw.CommandInProgress is False and sw.docs[0].flags() == (True, True)

    class Stuck(_Doc):                                         # one flag cannot be set: the other still is
        EnableGraphicsUpdate = property(lambda self: False, lambda self, v: (_ for _ in ()).throw(OSError("stuck")))

        def __init__(self):
            self.Visible, self.EnableFeatureTree = True, True
            self.Extension = self.FeatureManager = self

    sw.docs = [Stuck()]
    with S.no_redraw(sw):
        assert sw.docs[0].EnableFeatureTree is False
    assert sw.docs[0].EnableFeatureTree is True

    class Dead:                                                # SolidWorks gone in the middle of the read
        def __getattr__(self, name):
            raise OSError("The RPC server is unavailable.")

        def __setattr__(self, name, value):
            raise OSError("The RPC server is unavailable.")

    with pytest.raises(ValueError, match="real cause"):
        with S.no_redraw(Dead()):
            raise ValueError("real cause")


# ------------------------------------------------------------------------------- opened without a window (SW-CRASH-2)
class _HidingSW(_SW):
    """OpenDoc6 honours DocumentVisible; an assembly brings its master part, which stays when the assembly closes."""

    def __init__(self):
        super().__init__()
        self.docs, self.vis, self.activated = [], {1: True, 2: True}, []

    def DocumentVisible(self, on, kind):
        self.vis[kind] = on

    def _add(self, title, kind):
        d = _Doc(self.vis[kind])
        d.GetTitle = lambda: title
        d.ConfigurationManager = d.ActiveConfiguration = d
        d.Name, d.EditRebuild3 = "Load", lambda: True
        d.dirty = False
        d.GetSaveFlag = lambda: d.dirty
        self.docs.append(d)
        return d

    def OpenDoc6(self, path, kind, *a):
        if kind == 2:
            self._add("master", 1)
        return self._add(Path(path).stem, kind), 0, 0

    def ActivateDoc3(self, title, *a):
        self.activated.append(title)

    def CloseDoc(self, title):
        self.docs = [d for d in self.docs if d.GetTitle() != title]


def test_cad_sync_opens_without_a_window_and_leaves_nothing_open(monkeypatch):
    from tools import cad_sync_sw as S
    monkeypatch.setattr(S, "cast", lambda obj, iface: obj)
    monkeypatch.delenv("PX2_SW_HIDDEN_OPEN", raising=False)
    sw = _HidingSW()
    his = sw._add("his", 1)
    with S.no_redraw(sw):
        asm, *_ = S.open_px2(sw)
        assert [d.Visible for d in sw.docs] == [True, False, False] and sw.activated == []
        assert sw.vis == {1: True, 2: True}
        S.close_doc(sw, asm)
    assert sw.docs == [his]
    assert S.open_part(sw, Path("y.SLDPRT")).Visible           # outside the read: as usual
    monkeypatch.setenv("PX2_SW_HIDDEN_OPEN", "0")
    with S.no_redraw(sw):
        assert S.open_px2(sw)[0].Visible and sw.activated == ["PX2"]


@pytest.mark.parametrize("hidden", ["1", "0"])
def test_close_doc_leaves_what_the_user_opened_during_the_read(monkeypatch, hidden):
    from tools import cad_sync_sw as S
    monkeypatch.setattr(S, "cast", lambda obj, iface: obj)
    monkeypatch.setenv("PX2_SW_HIDDEN_OPEN", hidden)
    sw = _HidingSW()
    with S.no_redraw(sw):
        asm, *_ = S.open_px2(sw)
        his, clean = sw._add("his", 1), sw._add("just looking", 1)      # opened while the read runs
        his.dirty = True
        assert S.close_doc(sw, asm) == []
    assert sw.docs == [his, clean]                                      # the master part is closed, his are not


def test_close_doc_leaves_a_document_the_user_took_over(monkeypatch):
    from tools import cad_sync_sw as S
    monkeypatch.setattr(S, "cast", lambda obj, iface: obj)
    monkeypatch.delenv("PX2_SW_HIDDEN_OPEN", raising=False)
    with S.no_redraw(sw := _HidingSW()):                                # hidden: the master part got a window
        asm, *_ = S.open_px2(sw)
        S._docs(sw)["master"].Visible = True
        assert S.close_doc(sw, asm) == ["master"] and list(S._docs(sw)) == ["master"]
    with S.no_redraw(sw := _HidingSW()):                                # hidden: PX2 itself got a window
        asm, *_ = S.open_px2(sw)
        asm.Visible = True
        assert S.close_doc(sw, asm) == ["PX2"] and set(S._docs(sw)) == {"master", "PX2"}
    monkeypatch.setenv("PX2_SW_HIDDEN_OPEN", "0")
    with S.no_redraw(sw := _HidingSW()):                                # with windows: edited, by him or not
        asm, *_ = S.open_px2(sw)
        S._docs(sw)["master"].dirty = True
        assert S.close_doc(sw, asm) == ["master"] and list(S._docs(sw)) == ["master"]


def test_an_internal_fault_in_the_read_is_recorded_for_the_restart(fake_sw, monkeypatch):
    import types
    S, sw = fake_sw
    rows, fault = [], type("com_error", (Exception,), {})(-2147417851, "The server threw an exception.")
    monkeypatch.setitem(sys.modules, "sw_fault", types.SimpleNamespace(
        is_fault=lambda e: e is fault, enabled=lambda: True, record=lambda pid, why, **k: rows.append(pid)))
    sw.GetProcessID = lambda: 42
    with pytest.raises(ValueError), S.no_redraw(sw):
        raise ValueError("any other error")
    assert rows == []
    with pytest.raises(RuntimeError), S.no_redraw(sw):
        try:
            raise fault
        finally:
            raise RuntimeError("closing failed too")
    assert rows == [42]


def test_connect_with_2025_and_2027_installed(monkeypatch):
    """12-31: the plain COM name means 2027 only; a running 2025 is found by its own name, two open ones are refused."""
    import types

    import pytest
    client = pytest.importorskip("win32com.client")
    from win32com.client import gencache

    from tools import cad_sync_sw as S
    open_now = {}

    def active(name):
        if name not in open_now:
            raise OSError("Operation unavailable")
        return types.SimpleNamespace(RevisionNumber=open_now[name])
    libs = []
    monkeypatch.setattr(client, "GetActiveObject", active)
    monkeypatch.setattr(gencache, "EnsureModule", lambda _id, _l, major, _m: libs.append(major) or types.SimpleNamespace(ISldWorks=lambda o: o))
    monkeypatch.setattr(S, "_MOD", None, raising=False)
    with pytest.raises(RuntimeError, match="not running"):
        S.connect()
    open_now["SldWorks.Application.33"] = "33.5.0"
    assert S.connect().RevisionNumber == "33.5.0"
    open_now.update({"SldWorks.Application.35": "35.0.0", "SldWorks.Application": "35.0.0"})
    with pytest.raises(RuntimeError, match="two SolidWorks"):
        S.connect()
    del open_now["SldWorks.Application.33"]
    assert S.connect().RevisionNumber == "35.0.0" and libs == [33, 35]
