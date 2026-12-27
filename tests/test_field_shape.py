"""TRIGGER-FIELD: every registered FE field was solved on the shape the twin shows (tools/fe/field_shape.py)."""

from __future__ import annotations

import copy
import hashlib

import pytest

from px2_twin.twin.fe_fields import registry_accuracy
from tools.fe import field_shape as F
from tools.fe.case import REPO, FEError

# fields still of an older shape -> the task that ends each; the page marks them "older shape"
OLDER: dict[str, str] = {
    "RiserLeft#1": "RISER-FLAT", "RiserRight#1": "RISER-FLAT",      # the rear holder's pin holes, 12-27
}
SOLVED_1225 = {"LeftCam#1", "MirrorLeftCam#1", "LimbClamp#1", "MirrorLimbClamp#1", "LimbClamp_Lower#1", "MirrorLimbClamp1_Lower#1",
               "RearLimbHolder#1", "RearLimbHolder#2", "Sear#1", "TriggerLeft#1"}      # the last four: FIELDS-TODAY
# CAD-RESYNC-MOUNT: the new cable mount and the inner plates of 12-26 (the rear holders too, already above)
SOLVED_1227 = {"Tensioner#1", "CableKnob#1", "CableKnob#2", "SliderBody_MidPlateV2#1", "MirrorSliderBody_MidPlateV2#1"}


def test_every_field_is_a_solve_of_the_part_shown():
    assert F.check() == []


def test_the_exceptions_are_todays_and_marked_on_the_page():
    older = {k: r["older"] for k, r in F.rows().items() if r.get("older")}
    assert {p: OLDER.get(p) for p, _ in older} == OLDER
    assert all(o["note"] and OLDER[p] in o["until"] for (p, _), o in older.items())
    marked = {k for k, a in registry_accuracy().items() if a["level"] == "older shape"}
    assert marked == set(older)


@pytest.mark.parametrize("mesh_set, changed, marks_due", [
    ("px2_2026-12-22", SOLVED_1225 | SOLVED_1227, set(OLDER)),
    ("px2_2026-12-21", SOLVED_1225 | SOLVED_1227 | {"TriggerRight#1", "TriggerReleaseBlock#1", "PlateSliderV3_M#1"}, set(OLDER)),
])
def test_a_resync_that_changes_a_part_is_caught(mesh_set, changed, marks_due):
    """An earlier mesh set stands in for a changed CAD: exactly the parts edited since are named, and no part the CAD left
    alone. 12-22: the parts re-solved on the shapes of 12-25 and 12-27; 12-21: also those edited 12-22, the right trigger half
    among them (0.13 mm off one slot end). A field marked older is back on its own shape there, so its mark is refused."""
    bad = F.check(mesh_set)
    named = {b.split(" / ")[0] for b in bad if "is of an older shape" in b}
    refused = {b.split(" / ")[0] for b in bad if "drop the mark" in b}
    assert named == changed and refused == marks_due
    assert all("is of an older shape" in b or "drop the mark" in b for b in bad)


def test_a_new_solve_needs_its_own_row_and_a_stale_mark_is_refused():
    got = copy.deepcopy(F.rows())
    k, a = ("TriggerLeft#1", "latched_600N_mu030_saved_1224"), ("NutV2#1", "L2_latched_600N_mu030_D2")
    got[k]["fe_key"] = "fee6cff77ef5c0de"
    got[a]["older"] = {"note": "x", "until": "y"}
    bad = F.check(got=got)
    assert len(bad) == 2 and any("has no row" in b for b in bad) and any("drop the mark" in b for b in bad)


def test_confirm_refuses_the_part_before_its_edit():
    e = next(e for e, p in F.targets() if p == "TriggerLeft#1")
    with pytest.raises(FEError, match="not today's shape"):
        F.make_row(e, "TriggerLeft#1", step="docs/cad/TRIG-STOP-TRIM/TriggerLeft_before.step")


def test_confirmed_steps_are_the_files_on_disk_and_the_cad_volume():
    for r in F.rows().values():
        s = r["source"]
        if "step" in s:
            assert hashlib.sha256((REPO / s["step"]).read_bytes()).hexdigest()[:16] == s["sha256"], r["part"]
            assert abs(s["volume_mm3"] / s["cad_mm3"] - 1.0) <= F.STEP_TOL, r["part"]
