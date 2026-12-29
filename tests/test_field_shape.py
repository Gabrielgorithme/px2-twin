"""TRIGGER-FIELD: every registered FE field was solved on the shape the twin shows (tools/fe/field_shape.py)."""

from __future__ import annotations

import copy
import hashlib

import pytest

from px2_twin.twin.fe_fields import registry_accuracy
from tools.fe import field_shape as F
from tools.fe.case import REPO, FEError

# fields still of an older shape -> the task that ends each; the page marks them "older shape"
OLDER: dict[str, str] = {p: "BOW-FIELDS" for p in (      # CAD-RESYNC-BOW 12-29: redrawn 12-27 to 12-29, their fields still to be solved again
    "LeftCam#1", "MirrorLeftCam#1", "SliderBody_OutPlateV2#1", "MirrorSliderBody_OutPlateV2#1", "PlateArm#1", "PlateArm_ M#1", "PlateMidarmV2#1",
    "PlateMidarmV2_M#1", "ArmSpacer#1", "Sear#1", "TriggerLeft#1", "TriggerRight#1")}
# CAD-RESYNC-BOW: every part whose field shows its shape of 12-29 and not the one of 12-27 (nor any earlier set's)
SOLVED_1229 = {f"{p}#{i}" for p in ("TopCylLimbRetainer", "BottomCylLimbRetainer", "FrontLimbHolder", "RearLimbHolder", "CableKnob", "EccentricBush") for i in (1, 2)} | {
    "SliderBody_OutPlateV2#1", "MirrorSliderBody_OutPlateV2#1"} | {      # the outer plates: two of their three pictures are new, the latched one is older
    f"{p}#1" for p in ("RiserLeft", "RiserRight", "LimbClamp", "MirrorLimbClamp", "LimbClamp_Lower", "MirrorLimbClamp1_Lower", "Tensioner", "SliderBody_MidPlateV2",
                       "MirrorSliderBody_MidPlateV2", "PlateSliderV3", "PlateSliderV3_M")}
# a field marked older that was solved on 12-25 or later is on no shape of the sets before that: no mark to drop there
SINCE_1225 = {"LeftCam#1", "MirrorLeftCam#1", "Sear#1", "TriggerLeft#1"}


def test_every_field_is_a_solve_of_the_part_shown():
    assert F.check() == []


def test_the_exceptions_are_todays_and_marked_on_the_page():
    older = {k: r["older"] for k, r in F.rows().items() if r.get("older")}
    assert {p: OLDER.get(p) for p, _ in older} == OLDER
    assert all(o["note"] and OLDER[p] in o["until"] for (p, _), o in older.items())
    marked = {k for k, a in registry_accuracy().items() if a["level"] == "older shape"}
    assert marked == set(older)


@pytest.mark.parametrize("mesh_set, changed, marks_due", [
    ("px2_2026-12-27", SOLVED_1229, set(OLDER)),
    ("px2_2026-12-22", SOLVED_1229, set(OLDER) - SINCE_1225),
    ("px2_2026-12-21", SOLVED_1229 | {"TriggerReleaseBlock#1"}, set(OLDER) - SINCE_1225 - {"TriggerRight#1"}),
])
def test_a_resync_that_changes_a_part_is_caught(mesh_set, changed, marks_due):
    """An earlier mesh set stands in for a changed CAD: exactly the parts solved again since are named, and no part the CAD left
    alone. 12-27 and 12-22: the bow of 12-29; 12-21: also the release block, edited 12-22 (the right trigger half too, 0.13 mm
    off one slot end, but its field is marked older). A field marked older is back on its own shape in the set it was solved on,
    so its mark is refused there."""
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
