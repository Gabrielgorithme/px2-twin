"""TRIGGER-TOUCH: the cocking lever's mid arms stay off the trigger at the rear stop and over the last 5 mm before it.

Every mesh set a twin build draws is read. The sets in OLDER hold the shapes from before the change and are known to fall short; BOW-EDITS-CAD draws
the new ones, so the next resync's set isn't listed and must pass. Don't add a set here to get a resync through: the lever can then press the trigger."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

from tools import pad_room, trigger_room

ROOT = Path(__file__).resolve().parents[1]
DRAWN = sorted(set(json.loads((ROOT / "px2_twin/web/3d/meshes/index.json").read_text(encoding="utf-8"))["builds"].values()))
OLDER = {"px2_2026-12-14", "px2_2026-12-27"}
STUDY = ROOT / "docs/cad/TRIGGER-TOUCH"


@pytest.mark.parametrize("mesh_id", DRAWN)
def test_drawn_arms_keep_off_the_trigger(mesh_id):
    bad = trigger_room.faults(trigger_room.room(pad_room.mesh_parts(mesh_id)))
    if mesh_id in OLDER:
        assert bad, f"{mesh_id} is clear now: take it out of OLDER"
    else:
        assert bad == []


def test_new_shapes_pass_and_the_limit_is_the_study_s():
    parts = {n: t for n, t in pad_room.mesh_parts("px2_2026-12-27").items() if "TriggerReleaseBlock" in n}
    parts |= dict(np.load(STUDY / "new_parts.npz"))
    r = trigger_room.room(parts)
    assert trigger_room.faults(r) == []
    study = json.loads((STUDY / "touch.json").read_text(encoding="utf-8"))
    assert min(study["new"]["worst case"]["150 N"].values()) >= 0.5
    for z, need in study["least nominal gap for 0.5 in the worst case"].items():
        assert trigger_room.NEED[z] == pytest.approx(need, abs=0.051) and trigger_room.NEED[z] >= need - 0.005
        assert r[z][0.0] == pytest.approx(study["new"]["as drawn, by mm before the stop"]["0"][z], abs=0.05)     # two separate computations
