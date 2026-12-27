"""CUSHIONS-BACK: the carriage's plastic sliders lie along their slots in every mesh set the app serves for a twin build,
and the map step of a CAD resync cannot lose them again (the sets of 12-20 to 12-22 had: up to 55 deg crooked).

The 2026-11-15 set is not covered: its map is the cad_baseline preset's, no twin build draws it.
"""

from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest
from test_twin_motion_check import _cock_payload

from tools import pad_room
from tools import twin_cushions as tc
from tools import twin_motion_check as tmc
from tools import twin_partmap as tp

ROOT = Path(__file__).resolve().parents[1]
INDEX = json.loads((ROOT / "px2_twin/web/3d/meshes/index.json").read_text(encoding="utf-8"))
MAPS = {m: json.loads(tp.out_path(m).read_text(encoding="utf-8")) for m in INDEX["ids"] if tp.out_path(m).exists()}
BUILD_SETS = sorted(m for m, pm in MAPS.items() if tc.map_build(pm))
DRAWN = sorted(set(INDEX["builds"].values()))


def _nodes(mesh_id: str) -> list[str]:
    man = json.loads((ROOT / "data/meshes" / mesh_id / "parts.json").read_text(encoding="utf-8"))
    return [p["node"] for p in man["parts"]]


def _rigid_again(pm: dict) -> dict:
    """The map as the resyncs of 12-20 to 12-22 left it: the sliders among the carriage's own nodes."""
    old = copy.deepcopy(pm)
    for p in tc.PARTS:
        old["parts"]["carriage"]["nodes"] += old["parts"].pop(p)["nodes"]
    return old


def test_every_build_draws_a_set_checked_here():
    assert set(DRAWN) <= set(BUILD_SETS)


@pytest.mark.parametrize("mesh_id", BUILD_SETS)
def test_served_map_has_every_slider_as_its_own_part(mesh_id):
    nodes = _nodes(mesh_id)
    assert tc.faults(MAPS[mesh_id], nodes) == []
    assert tc.faults(_rigid_again(MAPS[mesh_id]), nodes)  # and the lost map is seen


@pytest.mark.parametrize("mesh_id", DRAWN)
def test_drawn_sliders_stay_along_their_slots_through_the_cocking(mesh_id, monkeypatch):
    pm = MAPS[mesh_id]
    # the map's slider angles and pins are those of the flanks in the mesh
    assert tp.diff(pm, tc.patch(pm, mesh_id, tc.map_build(pm))) == []
    c = tmc.cock(_cock_payload(), mesh_id)
    assert c["cushions_in_map"] == sorted(tc.PARTS) and c["axis_pass"] and c["pins_pass"], tmc.cock_summary(c)
    for p in tc.PARTS:  # each slider, not only the mean of its part
        q = pm["parts"][p]
        spread = max(abs(r["angle_deg"] - q["cad_pose"]["angle_deg"]) for r in q["reference_points"])
        assert c["worst_axis"][p]["deg"] + spread <= tmc.AXIS_DEG, p
    # a slider 2 deg off in the map leaves its slot: the check sees it
    bent = copy.deepcopy(pm)
    bent["parts"]["cushion_front"]["cad_pose"]["angle_deg"] += 2.0
    assert tp.diff(bent, tc.patch(pm, mesh_id, tc.map_build(pm)))
    # the lost map fails the drawn check too
    files = tmc._mesh_files(mesh_id, None)
    monkeypatch.setattr(tmc, "_mesh_files", lambda *a, **k: (_rigid_again(pm), *files[1:]))
    assert not tmc.cock(_cock_payload(), mesh_id)["axis_pass"]


def test_the_resync_map_step_makes_the_slider_parts():
    """cad_sync and a map made by hand both write what build_map returns."""
    mesh_id = INDEX["builds"]["p2_sized"]
    fresh = tp.build_map(mesh_id, build="p2_sized")
    assert tc.faults(fresh, _nodes(mesh_id)) == []
    for p in (*tc.PARTS, "carriage"):
        assert tp.diff(MAPS[mesh_id]["parts"][p], fresh["parts"][p]) == [], p
    assert fresh["coverage"]["n_listed"] == sum(fresh["coverage"]["per_group"].values())


def test_renamed_sliders_stop_the_map_instead_of_going_back_to_the_carriage(monkeypatch):
    mesh_id = INDEX["builds"]["p2_sized"]
    monkeypatch.setattr(tc, "NODE_NAME", "No Such Part")
    with pytest.raises(ValueError, match="drawn crooked"):
        tc.patch(MAPS[mesh_id], mesh_id, "p2_sized")


@pytest.mark.parametrize("mesh_id", DRAWN)
def test_sliders_clear_the_bolt_guide_over_the_whole_travel(mesh_id):
    """GUIDE-PAD: the room checks left the plastic sliders out, and a deeper guide ran 0.1 mm into the front pair unseen."""
    parts = {n: t for n, t in pad_room.mesh_parts(mesh_id).items() if "Oblong Slider" in n or "BoltGuide" in n}
    ps = pad_room.poses(4.0)
    rows = pad_room.room(parts, ps)
    assert len({r["pad"] for r in rows}) >= 4, rows  # the front and the closer pair pass under the guide
    assert rows[0]["gap"] >= pad_room.GUIDE_ROOM, rows[0]
    # a guide low enough to touch is seen, with the depth it was lowered by
    low = {n: t - [0.0, 0.0, rows[0]["gap"] + 0.1] if "BoltGuide" in n else t for n, t in parts.items()}
    assert pad_room.room(low, ps[:6])[0]["gap"] == pytest.approx(-0.1, abs=0.03)


@pytest.mark.parametrize("mesh_id", DRAWN)
def test_rear_pads_stand_the_right_way_round(mesh_id):
    """PAD-TURN: turned end for end, their long end meets the slot's end 2 mm before the rear stop."""
    parts = {n: t for n, t in pad_room.mesh_parts(mesh_id).items() if "Oblong Slider" in n}
    assert pad_room.turned(parts) == []
    name = next(n for n in parts if "4.3x0" in n)
    x, z = pad_room.pad(parts[name])["pin"]
    parts[name] = parts[name] * [-1.0, 1.0, -1.0] + [2 * x, 0.0, 2 * z]      # half a turn about its pin
    assert [m.split(":")[0] for m in pad_room.turned(parts)] == [name]
