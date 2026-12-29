"""tools/sw/save_watch.py: a save of PX2 stops when a cam is, or ends up, somewhere else in any configuration. A small stand-in plays SolidWorks."""
import math
import types

import pytest

from tools.sw import save_watch as W


def spot(deg=0.0, x=0.0):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [c, s, 0, -s, c, 0, 0, 0, 1, x, 0, 0, 1, 0, 0, 0]


class Doc:
    def __init__(self):
        self.at = {c: {n: spot() for n in W.CAMS} for c in ("Preload", "Load")}
        self.config, self.saves, self.on_save = "Preload", 0, None
        self.ConfigurationManager = self

    @property
    def ActiveConfiguration(self):
        return types.SimpleNamespace(Name=self.config)

    def GetConfigurationNames(self):
        return tuple(self.at)

    def ShowConfiguration2(self, c):
        self.config = c

    def EditRebuild3(self):
        pass


def components(d):
    return [types.SimpleNamespace(Name2=n, Transform2=types.SimpleNamespace(ArrayData=v), GetSuppression2=lambda: 2) for n, v in d.at[d.config].items()]


def save_verified(d):
    d.saves += 1
    if d.on_save:
        d.on_save()
    return {"ok": True}


H = types.SimpleNamespace(components=components, cast=lambda o, _: o, save_verified=save_verified)
RIGHT = W.CAMS[1]


def test_saves_and_comes_back_to_the_same_configuration():
    d = Doc()
    r = W.save(d, H, W.places(d, H))
    assert r["ok"] and d.saves == 1 and d.config == "Preload"


@pytest.mark.parametrize("where", ["Preload", "Load"])
@pytest.mark.parametrize("new", [spot(85.5), spot(0.0, 2e-6), spot(0.002)])
def test_a_cam_moved_by_the_edit_is_not_saved(where, new):
    d = Doc()
    ref = W.places(d, H)
    d.at[where][RIGHT] = new
    with pytest.raises(W.CamMoved, match="NOT SAVED.*" + where):
        W.save(d, H, ref)
    assert d.saves == 0 and d.config == "Preload"


def test_a_cam_moved_by_the_save_in_the_other_configuration_stops_the_script():
    d = Doc()
    d.on_save = lambda: d.at["Load"].update({RIGHT: spot(-85.5)})
    with pytest.raises(W.CamMoved, match="SAVED, and a cam moved.*Load.*85.5"):
        W.save(d, H)
    assert d.saves == 1


def test_noise_passes_and_a_missing_cam_does_not():
    d = Doc()
    ref = W.places(d, H)
    d.at["Load"][RIGHT] = spot(0.0005, 5e-7)
    assert W.save(d, H, ref)["ok"]
    del d.at["Load"][RIGHT]
    with pytest.raises(W.CamMoved, match="not found"):
        W.save(d, H, ref)


def test_half_a_turn_and_nan_count_as_moved():
    assert W.far(spot(), spot(180.0))[1] == pytest.approx(180.0)
    assert W.moved({"Load": {RIGHT: spot()}}, {"Load": {RIGHT: spot(0.0, float("nan"))}})
