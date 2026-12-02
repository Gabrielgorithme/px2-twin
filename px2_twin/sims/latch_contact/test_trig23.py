"""TRIG-23: the cad_seat string arm is taken from the nut's own pivot (Gabriel, option b): CAD NutV2 groove z 25.0831
minus the pivot z of the design, 9.0831 mm about the CAD bore (z 16.0), 8.0831 mm about z 17 (v3c17, as-built z 17).
Never refused. The TRIG-12 tests keep the 9.0831 constant; on z 16 designs nothing moves."""
from __future__ import annotations

import json

import pytest

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.core.paths import SNAPSHOTS_DIR
from px2_twin.sims.latch_contact import sim as S
from px2_twin.sims.latch_contact.test_trig01 import _latched_sim

CAD_BORE_16 = (-185.9867, 16.0)


def _sim_for(preset: str, pivot=None, tmp_path=None) -> S._LatchSim:
    """The nut outline drawn about `pivot` (the spec's own nut pivot moved with the design's), as the v3 generator's
    cad_nutv2 base does for v3b16 / v3c17; the outline itself is irrelevant to the arm."""
    d = load_preset(preset)
    if pivot is not None:
        d.latch.nut_pivot_B = tuple(pivot)
        if d.latch.profile_spec_file:
            spec = json.loads((SNAPSHOTS_DIR / d.latch.profile_spec_file).read_text())
            spec["pivots_B"]["nut"] = list(pivot)
            f = tmp_path / f"spec_{pivot[1]}.json"
            f.write_text(json.dumps(spec))
            d.latch.profile_spec_file = str(f)
    return S._LatchSim(S._build_latch_cfg(d, load_snapshot()))


def test_groove_z_is_the_cad_snapshot_groove_centre():
    nut = json.loads((SNAPSHOTS_DIR / "2026-12-01_asbuilt.json").read_text())["latch_polygons"]["parts"]["NutV2-1"]
    cz = {round(sg["c"][1], 4) for layer in nut["layers"] for lo in layer["loops"] for sg in lo["segments"]
          if sg.get("type") == "arc" and any(abs(sg["r"] - r) < 1e-6 for r in (2.75, 2.25))}
    assert cz == {S.CAD_STRING_GROOVE_Z_B}
    assert nut["pivot_B"][1] == pytest.approx(S.CAD_BORE_Z_B, abs=1e-4)


def test_nutv2_about_the_z16_bore_arm_is_9_0831(tmp_path):
    assert S.cad_seat_arm_mm(16.0) == pytest.approx(9.0831, abs=1e-3)
    sim = _sim_for("trigger_v3_candidate", CAD_BORE_16, tmp_path)             # v3b16: NutV2 about the CAD bore B(-185.9867, 16)
    assert sim.cad_seat_arm() == pytest.approx(9.0831, abs=1e-3)
    assert _sim_for("trigger_v3_candidate").cad_seat_arm() == pytest.approx(9.0831, abs=1e-3)   # v3a16 (z 16.0)


@pytest.mark.parametrize("preset,pivot", [("trigger_v3_candidate", (CAD_BORE_16[0], 17.0)),   # v3c17
                                          ("asbuilt_2026_12_01", None)])                       # as-built z 17
def test_bore_at_z17_arm_is_the_geometric_8_083(preset, pivot, tmp_path):
    assert _sim_for(preset, pivot, tmp_path).cad_seat_arm() == pytest.approx(8.083, abs=0.01)


def test_string_torque_uses_the_design_arm_at_the_latched_pose():
    sim, d = _latched_sim(0.15)                                       # trigger_v3_candidate, pivot z 16.0
    f = 517.0
    tau, s = sim._string_torque(f, "cad_seat")
    assert s["arm_cad_seat"] == pytest.approx(9.0831, abs=1e-3)
    assert tau == pytest.approx(f * s["arm_cad_seat"], rel=1e-12)
    assert s["tau_cad_seat"] == pytest.approx(f * S.CAD_STRING_SEAT_ARM_MM, rel=1e-9)   # TRIG-12 numbers unchanged


def test_seat_is_cad_compares_with_the_design_arm():
    tol, G = S.SEAT_MATCH_TOL_MM, S._LatchSim.seat_is_cad
    assert G({"arm_contact": 8.0831, "arm_cad_seat": 8.0831, "floor_on": False})
    assert not G({"arm_contact": 8.0831, "arm_cad_seat": 9.0831, "floor_on": False})
    assert G({"arm_contact": 9.0831 + 0.5 * tol, "floor_on": False})            # no design arm: the z 16 constant
    assert not G({"arm_contact": 8.0831, "arm_cad_seat": 8.0831, "floor_on": True})


def test_pivot_play_moves_the_groove_with_the_nut():
    # tolerance samples shift the design pivot on top of the spec's (gate3 `_piv`): the outline, groove included, is
    # placed relative to the design pivot, so the arm stays the outline's own (9.0831 about the z 16.0 bore)
    d = load_preset("trigger_v3_candidate")
    d.latch.nut_pivot_B = (d.latch.nut_pivot_B[0] + 0.01, d.latch.nut_pivot_B[1] + 0.03)
    sim = S._LatchSim(S._build_latch_cfg(d, load_snapshot()))
    assert sim.cad_seat_arm() == pytest.approx(9.0831, abs=1e-12)
