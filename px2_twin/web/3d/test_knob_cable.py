"""CAD-RESYNC-KNOB: the cable the page draws lies in the groove of the knob it draws, both sides, at every sample of the answer and
half way between: never more than 0.1 mm inside the knob (acceptance), on the groove's floor and at its height."""
import sys
from pathlib import Path

import pytest

V3D = Path(__file__).resolve().parent
sys.path[:0] = [str(V3D.parents[2]), str(V3D), str(V3D / "checks")]
import knob_cable as kc  # noqa: E402
from render_checks import BROWSERS  # noqa: E402

PAGE_BUILDS = (kc.BUILD,)  # conftest: the page's answer is solved before the browser's clock starts
LIMIT_MM = 0.1


@pytest.mark.skipif(not any(Path(b).exists() for b in BROWSERS), reason="no Edge/Chrome for the headless test")
def test_the_drawn_cable_lies_in_the_knobs_groove(twin_server):
    got = kc.judge(kc.dump(twin_server, modes=("timeline",))["timeline"])
    assert set(got["sides"]) == {"left", "right"}
    for side, s in got["sides"].items():
        assert s["drawn"] == got["samples"] > 200 and "no eye drawn" not in s["deepest_mm"], side
        assert all(mm <= LIMIT_MM for mm, *_ in s["deepest_mm"].values()), (side, s["deepest_mm"])      # knob, bar, screw: nothing entered
        on_floor = s["deepest_mm"][f"eye | {s['knob']}"][0]
        assert on_floor >= -LIMIT_MM, (side, on_floor)                                                  # it touches the floor, not a loop in the air
        assert s["z"] == [21.0, 21.0] and s["off_axis"][1] <= 0.01 and s["join"][1] <= 0.01, (side, s)


def test_a_cable_drawn_to_the_knobs_centre_is_caught():
    """The check itself: the old path, a straight line to the knob's centre, must fail it."""
    mesh = __import__("json").loads((V3D / "meshes/index.json").read_text(encoding="utf-8"))["builds"][kc.BUILD]
    parts = kc.Parts(mesh)
    for n, K in parts.knobs.items():
        line = kc.rings([[*K[:2], 21.0, 1.4785], [K[0] + 25.0, K[1] + 10.0, 21.0, 1.4785]], 0.5)
        assert parts.depth(line)[n][0] > 2.0, n
