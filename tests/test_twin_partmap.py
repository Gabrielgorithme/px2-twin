"""TWIN-3: the part map (tools/twin_partmap.py) and the committed map of the 2026-11-15 mesh.

What is checked:
* the committed map equals a fresh run, and ``--check`` exits 1 on a stale or missing map;
* all 191 nodes are listed exactly once (moving parts, limbs, strings, static, unassigned);
* lever, midarm, carriage, both cams and both limb-tip groups are animated, every reference point within 0.5 mm;
* independently of the tool's feature finders: the contract reference points placed with ``cad_pose`` land on
  the bounding-box centres of the pins of ``parts.json`` (0.5 mm), and the limbs match their shape ids by side
  and height from the bounding boxes;
* a renamed export needs only an edit of ``NAME_TABLE`` (synthetic renamed GLB + manifest);
* the reference geometry the tool reads is the one ``CycleModel.parts()`` publishes.
"""
from __future__ import annotations

import copy
import json
import math
import re
from pathlib import Path

import numpy as np
import pytest

from tools import twin_partmap as tp

ROOT = Path(__file__).resolve().parents[1]
MESH_ID = "px2_2026-11-15"
MAP_PATH = ROOT / "px2_twin" / "web" / "3d" / "twin" / f"partmap_{MESH_ID}.json"
MANIFEST = ROOT / "data" / "meshes" / MESH_ID / "parts.json"
REQUIRED = ("lever", "midarm", "carriage", "cam_left", "cam_right", "limb_tip_left", "limb_tip_right")


@pytest.fixture(scope="module")
def fresh() -> dict:
    return tp.build_map(MESH_ID, "cad_baseline")


@pytest.fixture(scope="module")
def committed() -> dict:
    return json.loads(MAP_PATH.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def manifest() -> dict:
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


def _all_nodes(m: dict) -> list[str]:
    out = []
    for p in tp.RIGID_PARTS:
        out += m["parts"][p]["nodes"]
    for g in ("limbs", "string", "static", "unassigned"):
        out += m[g]["nodes"]
    return out


def _place(pose: dict, local: tuple[float, float]) -> np.ndarray:
    """Contract pose convention, written out here independently of the tool."""
    o, a = pose["origin_B"], math.radians(pose["angle_deg"])
    c, s = math.cos(a), math.sin(a)
    x, y = local
    if pose["axis_B"] == [0.0, -1.0, 0.0]:          # XZ part: (x, z), +X toward +Z
        return np.array([o[0] + c * x - s * y, o[2] + s * x + c * y])
    assert pose["axis_B"] == [0.0, 0.0, 1.0]        # XY part
    return np.array([o[0] + c * x - s * y, o[1] + s * x + c * y])


def test_committed_map_is_fresh(fresh, committed):
    assert tp.diff(committed, fresh) == []
    assert MAP_PATH.read_bytes().count(b"\r") == 0


def test_every_node_exactly_once(committed, manifest):
    nodes = _all_nodes(committed)
    assert len(manifest["parts"]) == 191
    assert len(nodes) == len(set(nodes)) == 191
    assert set(nodes) == {p["node"] for p in manifest["parts"]}
    assert committed["coverage"]["complete"] is True
    assert sum(committed["coverage"]["per_group"].values()) == 191


def test_required_parts_animated_within_half_mm(committed):
    for p in REQUIRED:
        q = committed["parts"][p]
        assert q["animated"] is True, (p, q["reason"])
        assert q["reference_points"], p
        assert max(r["residual_mm"] for r in q["reference_points"]) <= 0.5, p
        assert q["residual_mm"] <= 0.5
    for p, q in committed["parts"].items():
        assert q["animated"] or q["reason"], p          # not animated -> a reason is written
        assert q["n_nodes"] == len(q["nodes"]) > 0


def test_reference_points_land_on_pins_from_bboxes(committed, manifest):
    """Independent of the tool's ring fits: parts.json bounding-box centres of the pins."""
    bb = {p["node"]: np.asarray(p["bbox_B"], float).mean(0) for p in manifest["parts"]}
    ref = tp.reference_geometry("cad_baseline", "2026-11-29_baseline")
    P = committed["parts"]
    xz = lambda n: bb[n][[0, 2]]  # noqa: E731
    xy = lambda n: bb[n][[0, 1]]  # noqa: E731
    checks = [
        (P["lever"]["cad_pose"], (0.0, 0.0), xz("3x33 Dowel#1")),
        (P["lever"]["cad_pose"], (ref["lever"]["crank_radius_mm"], 0.0), xz("3x27 Dowel#3")),
        (P["midarm"]["cad_pose"], (0.0, 0.0), xz("3x27 Dowel#3")),
        (P["midarm"]["cad_pose"], (ref["midarm"]["length_mm"], 0.0), xz("3x27 Dowel#2")),
        (P["carriage"]["cad_pose"], (0.0, 0.0), xz("3x27 Dowel#2")),
        (P["carriage"]["cad_pose"], ref["carriage"]["front_pin_C"], xz("3x27 Dowel#1")),
        (P["nut"]["cad_pose"], (0.0, 0.0), xz("M3x35-23#1")),
        (P["sear"]["cad_pose"], (0.0, 0.0), xz("M3x35-23#2")),
        (P["trigger"]["cad_pose"], (0.0, 0.0), xz("M3x35-23#3")),
        (P["cam_left"]["cad_pose"], (0.0, 0.0), xy("6X25#1")),
        (P["cam_right"]["cad_pose"], (0.0, 0.0), xy("Mirror6X25#1")),
        (P["limb_tip_left"]["cad_pose"], tuple(ref["limb"]["axle_offset_local"]), xy("6X25#1")),
        (P["limb_tip_right"]["cad_pose"], (ref["limb"]["axle_offset_local"][0], -ref["limb"]["axle_offset_local"][1]),
         xy("Mirror6X25#1")),
    ]
    for pose, local, feat in checks:
        assert np.linalg.norm(_place(pose, local) - feat) <= 0.5, (pose, local, feat)
    # cam angle vs the snapshot's Load-pose phi (1 deg = 0.4 mm at the post holes)
    assert abs(P["cam_left"]["cad_pose"]["angle_deg"] - ref["cam"]["phi_deg"]) < 0.1
    assert abs(P["cam_right"]["cad_pose"]["angle_deg"] + ref["cam"]["phi_deg"]) < 0.1
    # the Load pose holds the carriage at the rear stop
    assert abs(P["carriage"]["cad_pose"]["origin_B"][0] - (-184.12)) < 0.05


def test_limbs_matched_by_side_and_height_from_bboxes(committed, manifest):
    bb = {p["node"]: np.asarray(p["bbox_B"], float).mean(0) for p in manifest["parts"]}
    zc = tp.reference_geometry("cad_baseline", "2026-11-29_baseline")["limb"]["z_centres_B"]  # [upper, lower]
    shapes = committed["limbs"]["shapes"]
    assert sorted(shapes) == ["limb_left_lower", "limb_left_upper", "limb_right_lower", "limb_right_upper"]
    assert sorted(shapes.values()) == sorted(committed["limbs"]["nodes"])
    for sid, node in shapes.items():
        c = bb[node]
        assert (c[1] > 0) == ("_left_" in sid)                      # +Y = left
        z_want = zc[0] if sid.endswith("upper") else zc[1]
        assert abs(c[2] - z_want) < 1.0 and abs(c[2] - z_want) < abs(c[2] - (zc[1] if sid.endswith("upper") else zc[0]))


def test_strings_hidden_with_diameters(committed):
    s = committed["string"]
    assert s["hide"] is True and s["n_nodes"] == 2
    roles = {b["role"]: b for b in s["bodies"]}
    assert set(roles) == {"string_primary", "cable_secondary"}
    for b in s["bodies"]:
        assert abs(b["diameter_mm"] - 3.0) < 0.1          # CAD cords are Ø3 (CAD-11 groove width 3.0)
        assert b["contract_shapes"]


def test_check_flags_stale_and_missing(tmp_path, monkeypatch, fresh):
    monkeypatch.setattr(tp, "build_map", lambda *a, **k: copy.deepcopy(fresh))
    args = ["--mesh", MESH_ID, "--out-dir", str(tmp_path)]
    assert tp.main(args + ["--check"]) == 1                         # missing
    assert tp.main(args) == 0                                       # write
    assert tp.main(args + ["--check"]) == 0                         # fresh
    stale = copy.deepcopy(fresh)
    stale["parts"]["lever"]["cad_pose"]["angle_deg"] += 0.01
    (tmp_path / f"partmap_{MESH_ID}.json").write_text(tp._dumps(stale), encoding="utf-8", newline="\n")
    assert tp.main(args + ["--check"]) == 1                         # stale
    stale = copy.deepcopy(fresh)
    stale["mesh"]["glb_sha256"] = "0" * 64
    (tmp_path / f"partmap_{MESH_ID}.json").write_text(tp._dumps(stale), encoding="utf-8", newline="\n")
    assert tp.main(args + ["--check"]) == 1                         # other export


# --- a renamed export needs only the name table --------------------------------------------------------------
RENAME_ASM = {"A. Arm": "SUB-Lever", "A. Cam": "SUB-TipL", "MirrorA. Cam": "SUB-TipR", "A. Slider": "SUB-Carriage"}
RENAME_PROD = {
    "PlateArm": "LeverPlate", "PlateArm_ M": "LeverPlate-M", "PlateMidarmV2": "Midarm-R3", "PlateMidarmV2_M": "Midarm-R3-M",
    "3x27 Dowel": "DIN6325 3x27", "3x33 Dowel": "DIN6325 3x33", "LeftCam": "CamD-Left", "MirrorLeftCam": "CamD-Right",
    "6X25": "Axle 6x25", "Mirror6X25": "Axle 6x25 R", "25mm Limb": "30mm Limb", "NutV2": "NutSteel",
    "PlateSliderV3": "SliderPlate4", "M3x20 Countersunk": "ISO10642 M3x20", "LoadPrimaryString^PX2": "String-Primary",
    "LoadSecondarySpring^PX2": "Cable-Secondary",
}
# The edit a person makes to NAME_TABLE for that export (old name -> new name inside the regexes).
TABLE_EDITS = [
    (r"A\. Arm", r"SUB-Lever"), (r"MirrorA\. Cam", r"SUB-TipR"), (r"A\. Cam", r"SUB-TipL"),
    (r"A\. Slider", r"SUB-Carriage"),
    (r"^LoadPrimaryString\^", r"^String-Primary$"), (r"^LoadSecondarySpring\^", r"^Cable-Secondary$"),
    (r"^25mm Limb$", r"^30mm Limb$"), (r"^LeftCam$", r"^CamD-Left$"), (r"^MirrorLeftCam$", r"^CamD-Right$"),
    (r"^6X25$", r"^Axle 6x25$"), (r"^Mirror6X25$", r"^Axle 6x25 R$"), (r"^(3x33 Dowel|3x31\.4 Dowel)$", r"^DIN6325 3x33$"),
    (r"PlateArm|PlateArm_ ?M", r"LeverPlate|LeverPlate-M"), (r"^3x27 Dowel$", r"^DIN6325 3x27$"),
    (r"PlateMidarmV2|PlateMidarmV2_M", r"Midarm-R3|Midarm-R3-M"), (r"^M3x20 Countersunk$", r"^ISO10642 M3x20$"),
    (r"PlateSliderV3|PlateSliderV3_M", r"SliderPlate4|PlateSliderV3_M"), (r"^NutV2$", r"^NutSteel$"),
]


def _edited_table() -> list:
    out = []
    for a, p, g, r in tp.NAME_TABLE:
        for old, new in TABLE_EDITS:
            if old in a:
                a = a.replace(old, new)
            if old in p:
                p = p.replace(old, new)
        out.append((a, p, g, r))
    return out


def _new_node(node: str, prod: str) -> str:
    occ = node.rsplit("#", 1)[1]
    return f"{RENAME_PROD.get(prod, prod)}#{occ}"


@pytest.fixture(scope="module")
def renamed_export(tmp_path_factory, manifest):
    import trimesh

    d = tmp_path_factory.mktemp("meshes") / "renamed_export"
    d.mkdir()
    src = trimesh.load(str(MANIFEST.parent / "px2.glb"), force="scene", process=False)
    out = trimesh.Scene()
    man = copy.deepcopy(manifest)
    man["id"] = "renamed_export"
    names = {}
    for p in man["parts"]:
        new = _new_node(p["node"], p["product"])
        names[p["node"]] = new
        tf, g = src.graph[p["node"]]
        out.add_geometry(src.geometry[g], node_name=new, geom_name=new, transform=tf)
        p["node"], p["product"] = new, RENAME_PROD.get(p["product"], p["product"])
        p["assembly"] = RENAME_ASM.get(p["assembly"], p["assembly"])
    out.export(str(d / "px2.glb"))
    (d / "parts.json").write_text(json.dumps(man, indent=1), encoding="utf-8", newline="\n")
    return d.parent, names


def test_renamed_export_needs_only_the_table(renamed_export, fresh):
    root, names = renamed_export
    # only the table changes: same code, same preset, same snapshot
    new = tp.build_map("renamed_export", "cad_baseline", table=_edited_table(), mesh_root=root)
    assert new["coverage"]["complete"] and new["coverage"]["per_group"] == fresh["coverage"]["per_group"]
    for p in tp.RIGID_PARTS:
        a, b = fresh["parts"][p], new["parts"][p]
        assert sorted(names[n] for n in a["nodes"]) == b["nodes"], p
        assert b["animated"] == a["animated"], p
        assert tp.diff(a["cad_pose"], b["cad_pose"], tol=1e-6) == [], p
        assert abs(a["residual_mm"] - b["residual_mm"]) < 1e-6, p
    for g in ("static", "unassigned", "string"):
        assert sorted(names[n] for n in fresh[g]["nodes"]) == new[g]["nodes"], g
    assert {k: names[v] for k, v in fresh["limbs"]["shapes"].items()} == new["limbs"]["shapes"]
    # and the old table does not understand the renamed export: the edit is needed
    old = tp.classify(json.loads((root / "renamed_export" / "parts.json").read_text(encoding="utf-8"))["parts"])
    assert not any(c["group"] in ("lever", "cam_left", "limbs") for c in old.values())


def test_name_table_rows_are_valid():
    for a, p, g, r in tp.NAME_TABLE:
        re.compile(a), re.compile(p)
        assert g in tp.GROUPS
    with pytest.raises(ValueError):
        tp.classify([{"node": "x#1", "product": "x", "assembly": "A"}], [(".", ".", "nonsense", None)])


def test_reference_geometry_is_the_contracts_parts():
    """The tool reads preset + snapshot fields directly (fast); they must be what CycleModel.parts() publishes."""
    from px2_twin.core.cycle_adapters import CycleModel
    from px2_twin.core.engine import TwinEngine, load_preset

    eng = TwinEngine()
    model = CycleModel.from_result(eng.run(load_preset("cad_baseline")), engine=eng)
    parts = {p.id: p.geometry_ref for p in model.parts()}
    ref = tp.reference_geometry("cad_baseline", "2026-11-29_baseline")
    assert tuple(parts["lever"]["pivot_B"]) == tuple(ref["lever"]["pivot_B"])
    assert parts["lever"]["crank_radius_mm"] == ref["lever"]["crank_radius_mm"]
    assert parts["midarm"]["length_mm"] == ref["midarm"]["length_mm"]
    assert tuple(parts["carriage"]["front_pin_C"]) == tuple(ref["carriage"]["front_pin_C"])
    for k in ("nut", "sear", "trigger"):
        assert tuple(parts[k]["pivot_B"]) == tuple(ref[k]["pivot_B"]), k
        assert np.allclose(np.asarray(parts[k]["poly_rel_B"], float), np.asarray(ref[k]["poly_rel_B"], float)), k
    assert tuple(parts["limb_tip_left"]["axle_offset_local"]) == tuple(ref["limb"]["axle_offset_local"])
    assert list(parts["limbs"]["z_centres_B"]) == list(ref["limb"]["z_centres_B"])
    assert sorted(set(parts) - {"limbs", "string", "bolt"}) == sorted(tp.RIGID_PARTS)


# --- TWIN-CAM-STILL: no part that must move may stand still on the page ----------------------------------------
INDEX = json.loads((ROOT / "px2_twin/web/3d/meshes/index.json").read_text(encoding="utf-8"))
SHOWN = sorted(set(INDEX["builds"].values()) | {INDEX["default"]})
# The one part left still in a shown set, older than this check: the page turns it by the simulated trigger angle instead
# (viewer.js useDisplayDrivers), because the build's trigger outline differs from the drawn halves (TWIN-13).
KNOWN_STILL = {"px2_2026-12-14": {"trigger"}}


@pytest.mark.parametrize("mesh_id", SHOWN)
def test_every_part_that_must_move_moves_in_the_shown_sets(mesh_id):
    pm = json.loads(tp.out_path(mesh_id).read_text(encoding="utf-8"))
    still = {line.split(":")[0] for line in tp.still_parts(pm)}
    assert still == KNOWN_STILL.get(mesh_id, set()), tp.still_parts(pm)
    for p in ("cam_left", "cam_right"):
        assert pm["parts"][p]["residual_mm"] < 0.01, p


def test_default_cam_faces_are_the_current_cad_cam():
    """The holes the map fits are those of the last accepted CAD read: a cam redrawn with other holes needs a new export."""
    ref = json.loads((ROOT / "data/cad_sync/reference.json").read_text(encoding="utf-8"))["parts"]["LeftCam"]
    cad = sorted((x, y, r) for r, x, y, _z, _ax, _ay, az in ref["cylinders"] if abs(az) == 1.0 and r in (3.5, 5.0))
    holes = tp.reference_geometry("cad_baseline", "2026-11-29_baseline", tp.CAM_FACES_DEFAULT)["cam"]["holes_local"]
    assert len(holes) == len(cad) == 2
    assert np.allclose(holes, cad, atol=0.005)


def test_a_part_left_still_stops_the_tool(tmp_path, capsys, monkeypatch):
    """The mistake of CAD-RESYNC-REAR: the shown set mapped with the two post holes of the cam of 1 December."""
    from px2_twin.twin import build as tb

    mesh_id = INDEX["builds"]["p2_sized"]
    # to stay quick: the design solved once, and the trigger group's outline fit (10 s, not what is tested) from the map
    monkeypatch.setattr(tb, "build_design", lambda defn, _d=tb.build_design(tb.load_definition("p2_sized")): _d)
    done = json.loads(tp.out_path(mesh_id).read_text(encoding="utf-8"))["parts"]
    monkeypatch.setattr(tp, "pose_latch", lambda *a: {p: copy.deepcopy(done[p]) for p in ("nut", "sear", "trigger")})
    args = ["--mesh", mesh_id, "--build", "p2_sized", "--out-dir", str(tmp_path)]
    out = tmp_path / f"partmap_{mesh_id}.json"
    old = ["--cam-faces", str(tp.CAM_FACES_PRESET)]
    assert tp.main(args + old) == 1 and not out.exists()
    said = capsys.readouterr().out
    assert "cam_left: residual" in said and "cam_right: residual" in said and "no circle of its own" in said
    # allowed by name, with a reason that lands in the map; a check then takes the map's own reasons
    why = [x for p in ("cam_left", "cam_right") for x in ("--allow-still", p, "test")]
    assert tp.main(args + old + why) == 0
    m = json.loads(out.read_text(encoding="utf-8"))
    assert m["parts"]["cam_left"]["still_allowed"] == "test" and m["parts"]["cam_left"]["animated"] is False
    assert tp.main(args + old + ["--check"]) == 0
    with pytest.raises(ValueError):
        tp.build_map(mesh_id, build="p2_sized", allow_still={"cam_left": " "})
    # and the default cam faces make the committed map
    capsys.readouterr()
    assert tp.main(["--mesh", mesh_id, "--build", "p2_sized", "--check"]) == 0


def test_a_residual_over_the_tolerance_is_named():
    pm = {"parts": {p: {"animated": True} for p in tp.RIGID_PARTS}}
    assert tp.still_parts(pm) == []
    pm["parts"]["nut"] = {"animated": False, "residual_mm": 21.163, "reason": "worst reference point off"}
    assert tp.still_parts(pm) == ["nut: residual 21.163 mm, worst reference point off"]
    del pm["parts"]["sear"]
    assert len(tp.still_parts(pm)) == 2
