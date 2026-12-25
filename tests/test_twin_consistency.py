"""TWIN-8: the end-to-end consistency test, sims -> API (TWIN-PLAN 3.3, docs/handoffs/TWIN-8.md).

(a) Every scalar, force and contact force of a /api/twin/timeline answer with basis ``sim`` equals the output of the
    sim its ``source`` names, read here from that sim's own output (run_build's sims; for a shot setting that is not
    the run's own, ``shot_dynamics.sim.rerun_shot`` called here on the build's family): exactly at the sim's native
    samples, its linear interpolation between them (the contract's rule), 1e-9 relative. Mirrored values equal the
    sim's side; a load arrow's value equals the sim value it is drawn from. A ``sim`` value this test cannot place fails
    the test, so a new field cannot slip through unchecked. The shot row and the point results equal the sim's.
(b) The effort at the 154 gr peak, (c) in dry fire at EA 300 and 1200 kN (and 250 / 400 gr): each effort row of the
    answer, at the shot's run maxima, prints as AS-SIZE table 2 (stress and margin, printed precision) and the cam
    rows as CAD-A's R0.2 figures. The build whose shot carries AS-SIZE's loads is ``p2_pick_strbal`` (the frozen cam,
    BAL-04's run; AS-SIZE took its loads from it). ``p2_pick`` (cam D, TWIN-1C) has loads up to 5 % away from those, so
    its figures are reported in the handoff, not held to AS-SIZE's.
(d) No part has an effort value without a row: every value comes from an active row of that part, valid in that
    sample's phase, fed the sample's own load through the answer's name map; every modelled part with no value says
    why; the no-model groups never appear among the effort parts. The peaks are the maxima of what was sent.
"""

from __future__ import annotations

import bisect
import json
import math
import re
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from px2_twin.api.server import app
from px2_twin.core.cycle_adapters import CycleModel
from px2_twin.effort import all_rows, parts_without_model, row_value
from px2_twin.twin import service as svc
from px2_twin.twin.build import run_build

REPO = Path(__file__).resolve().parents[1]
EA_KN = (300.0, 1200.0)


# ---------------------------------------------------------------------------------------------------------------
# fixtures
# ---------------------------------------------------------------------------------------------------------------
@pytest.fixture(scope="module")
def service(tmp_path_factory):
    s = svc.TwinService(answer_dir=tmp_path_factory.mktemp("answers"))
    s.warm("p2_pick")
    s.warm("p2_pick_strbal")
    return s


@pytest.fixture(scope="module")
def client(service):
    mp = pytest.MonkeyPatch()
    mp.setattr(svc, "SERVICE", service)
    yield TestClient(app)  # no context manager: the lifespan warm-up thread is not started
    mp.undo()


def _post(client, **body) -> dict:
    # TWIN-FIX3: the default build is p2_sized now; these checks are on p2_pick (the warmed reference), named explicitly
    body.setdefault("build", "p2_pick")
    r = client.post("/api/twin/timeline", json=body)
    assert r.status_code == 200, r.text
    return r.json()


_ANS: dict = {}


def _answer(client, build: str, bolt_gr, ea: float, n=None) -> dict:
    key = (build, bolt_gr, ea, n)
    if key not in _ANS:
        body = {"build": build, "ea_kN": ea, "n": n, "include_shapes": False, "effort": True}
        body.update({"dry_fire": True} if bolt_gr is None else {"bolt_gr": bolt_gr})
        _ANS[key] = _post(client, **body)
    return _ANS[key]


_REF: dict = {}


def _reference(service, build: str, bolt_gr, ea: float) -> dict:
    """The sims' own outputs for this setting, computed here: run_build's sims, the shot from rerun_shot."""
    key = (build, bolt_gr, ea)
    if key in _REF:
        return _REF[key]
    from px2_twin.sims.shot_dynamics.sim import rerun_shot

    res = run_build(build)
    sd0 = res.sims["shot_dynamics"]
    if ea * 1e3 == float(sd0["ea_N"]) and (bolt_gr is None or bolt_gr == float(sd0["timeline_bolt_gr"])):
        sd = sd0
    else:
        f = service._builds[build].setup.fields(ea * 1e3)  # the build's static family (a sim object), fields solved here
        sd, _ = rerun_shot(sd0, f, bolt_gr, res.sims.get("shot_energy"), with_dry=ea * 1e3 != float(sd0["ea_N"]))
    b = service._builds[build]
    cm = CycleModel.from_result(res, cad=b.cad, engine=b.engine)  # only for its latch_contact frame grouping
    _REF[key] = {"res": res, "sd": sd, "lc": cm.lc, "dry": bolt_gr is None}
    return _REF[key]


# ---------------------------------------------------------------------------------------------------------------
# (a) every sim value of the answer = the sim's output
# ---------------------------------------------------------------------------------------------------------------
class Track:
    """A sim's native rows on a key; exact at a native key, linear between (the contract's rule)."""

    def __init__(self, rows, keyf):
        pairs = sorted(((float(keyf(r)), r) for r in rows), key=lambda p: p[0])
        self.keys = [p[0] for p in pairs]
        self.rows = [p[1] for p in pairs]

    def at(self, k: float, get):
        """(value, exact) of ``get(row)`` at key k; None outside the track."""
        if not (self.keys[0] - 1e-9 <= k <= self.keys[-1] + 1e-9):
            return None
        i = bisect.bisect_left(self.keys, k)
        if i < len(self.keys) and self.keys[i] == k:
            return get(self.rows[i]), True
        i = max(1, min(i, len(self.keys) - 1))
        k0, k1 = self.keys[i - 1], self.keys[i]
        a, b = get(self.rows[i - 1]), get(self.rows[i])
        if isinstance(a, (bool, str)) or a is None or b is None:
            return (a if (k - k0) < (k1 - k) else b), False
        f = (k - k0) / (k1 - k0)
        return a + (b - a) * f, False


def _same(got, want, exact: bool) -> bool:
    if isinstance(want, (bool, str)) or want is None or isinstance(got, (bool, str)) or got is None:
        return got == want
    if exact:
        return float(got) == float(want)
    return abs(float(got) - float(want)) <= 1e-9 * max(1.0, abs(float(want)))


def _hyp(xy) -> float:
    return math.hypot(float(xy[0]), float(xy[1]))


DF_SCALARS = {"draw_mm": "draw_mm", "string_force_N": "hook_N", "Tp_N": "Tp_N", "Ts_N": "Ts_N",
              "limb_sigma_MPa": "sigma_MPa", "limb_strain_pct": "strain_pct", "limb_energy_J": "U_J",
              "limb_tip_deg": "tip_deg", "cam_phi_deg": "phi_deg"}
CS_SCALARS = {f"carriage_{k}": k for k in ("F_N", "hand_N", "C_N", "N1_N", "N2_N", "p1_MPa", "p2_MPa", "sb1_MPa",
                                           "sb2_MPa", "lever_angle_deg", "jam")}
CS_SCALARS.update({"carriage_string_x_B": "string_x_B", "string_x_B": "string_x_B"})
SK_SCALARS = {"front_pin_x_B": "front_pin_x_B", "front_pin_z_B": "front_pin_z_B", "closer_rod_x_B": "closer_rod_x_B",
              "closer_rod_z_B": "closer_rod_z_B", "carriage_to_string_clearance_mm": "plate_to_string_clr_mm"}
SD_SCALARS = {"time_s": "time_s", "Tp_N": "Tp_N", "Ts_N": "Ts_N", "beta_mm": "beta_mm", "limb_tip_deg": "tip_deg",
              "cam_phi_deg": "cam_phi_deg", "limb_sigma_MPa": "limb_sigma_MPa", "limb_strain_pct": "limb_strain_pct",
              "v_bolt_mps": "v_bolt_mps", "bolt_x_B": "bolt_x_B", "bolt_on_string": "contact"}
LC_SCALARS = {"latch_t_mm": "t_mm", "trigger_finger_force_N": "F_trigger_N", "trigger_breakaway_force_N": "F_trigger_N",
              "sear_trigger_engagement_mm": "corner_true_st_mm"}  # TWIN-CHK item 7
LATCH_SEGMENTS = ("close", "pull_away", "trigger_pull", "release")


def _check_answer(p: dict, ref: dict) -> dict:
    """Walk the answer; return counts per (sim, kind) of values checked, and the list of failures."""
    res, sd = ref["res"], ref["sd"]
    df, cs = res.sims["draw_force"], res.sims["carriage_statics"]
    brace = df["brace"]
    brace_row = {"string_x_B": brace["x_B"], "draw_mm": 0.0, "hook_N": 0.0,
                 **{k: brace[k] for k in ("Tp_N", "Ts_N", "Fx_N", "Fy_N", "sigma_MPa", "strain_pct", "U_J", "tip_deg",
                                          "phi_deg")}}
    t_df = Track([brace_row] + df["points"], lambda r: r["string_x_B"])
    t_ot = Track([r for r in df.get("overtravel_points") or [] if r.get("strain_pct") is not None],
                 lambda r: r["string_x_B"])
    t_cs = Track(cs["points"], lambda r: r["xR_B"])
    t_cs_ot = Track(cs.get("overtravel_points") or [], lambda r: r["string_x_B"])
    t_sk = Track(res.sims["stow_kinematics"]["samples"], lambda r: r["progress"])
    tl = sd["dry_fire_timeline"] if ref["dry"] else sd["timeline"]
    t_sd = Track(tl, lambda r: r["time_s"])
    lc = {name: Track(list(enumerate(getattr(ref["lc"], name).rows)), lambda r: r[0]) for name in LATCH_SEGMENTS}
    mu = float(res.design.plates_sliders.mu)
    counts: dict = {}
    fails: list = []

    def check(what, got, track, key, get, sim, post=None):
        r = track.at(key, get)
        if r is None:
            fails.append((what, "outside the sim's range", key))
            return
        want, exact = r
        if post is not None:
            want = post(want)
        if not _same(got, want, exact):
            fails.append((what, got, want, exact))
        counts[sim] = counts.get(sim, 0) + 1

    for i, s in enumerate(p["samples"]):
        seg, S = s["segment"], s["scalars"]
        tag = f"{i} {seg}"
        sx = S.get("string_x_B", {}).get("value")
        car = s["poses"].get("carriage", {}).get("origin_B", [None])[0]
        c = s["coord_value"] if seg != "rest" else t_sk.keys[-1]  # rest: the lever stowed (stow progress 1)
        lcf = (lambda g: (lambda r: g(r[1]))) if seg in LATCH_SEGMENTS else None
        for name, sc in S.items():
            src, basis, v = sc["source"], sc["basis"], sc["value"]
            if basis != "sim":
                continue
            w = f"{tag} scalar {name} [{src}]"
            if src.startswith("draw_force") and name in DF_SCALARS:
                check(w, v, t_df, sx, lambda r, k=DF_SCALARS[name]: r[k], "draw_force")
            elif src.startswith("draw_force overtravel_points") and name == "limb_strain_overtravel_pct":
                # TWIN-GAB5: over-travel limb strain on the rear-stop samples, checked against draw_force's overtravel table
                check(w, v, t_ot, sx, lambda r: r["strain_pct"], "draw_force")
            elif src.startswith("draw_force overtravel_points") and name in ("draw_mm_overtravel", "string_force_overtravel_N"):
                # TWIN-REVIEW-FIX: the draw and the string force of the same over-travel states (the curves' cocking peak)
                check(w, v, t_ot, sx, lambda r, k="draw_mm" if name == "draw_mm_overtravel" else "hook_N": r[k], "draw_force")
            elif src.startswith("carriage_statics overtravel_points") and name == "carriage_hand_overtravel_N":
                # TWIN-REVIEW-FIX: the hand force there, against carriage_statics' own over-travel table
                check(w, v, t_cs_ot, sx, lambda r: r["hand_N"], "carriage_statics")
            elif src.startswith("draw_force") and name in ("string_x_B", "string_z_B", "string_holder"):
                assert seg in ("rest", "unstow") and sc["source"] == "draw_force (brace)"
                want = {"string_x_B": brace["x_B"], "string_z_B": float(res.design.carriage.zs), "string_holder": "brace"}
                fails.extend([] if v == want[name] else [(w, v, want[name])])
                counts["draw_force"] = counts.get("draw_force", 0) + 1
            elif src.startswith("carriage_statics") and name in CS_SCALARS:
                check(w, v, t_cs, car, lambda r, k=CS_SCALARS[name]: r[k], "carriage_statics")
            elif src.startswith("carriage_statics") and name in ("string_z_B", "string_holder"):
                want = float(res.design.carriage.zs) if name == "string_z_B" else "carriage"
                fails.extend([] if v == want else [(w, v, want)])
                counts["carriage_statics"] = counts.get("carriage_statics", 0) + 1
            elif src.startswith("carriage_statics") and name in ("lever_joint_x_B", "lever_joint_z_B"):
                check(w, v, t_cs, car, lambda r, j=name.endswith("z_B"): r["lever_joint_B"][j], "carriage_statics")
            elif src.startswith("stow_kinematics") and name in SK_SCALARS:
                check(w, v, t_sk, c, lambda r, k=SK_SCALARS[name]: r[k], "stow_kinematics")
            elif src.startswith("stow_kinematics") and name in ("lever_joint_x_B", "lever_joint_z_B"):
                check(w, v, t_sk, c, lambda r, j=name.endswith("z_B"): r["lever_joint_B"][j], "stow_kinematics")
            elif src.startswith("latch_contact") and seg in LATCH_SEGMENTS and name in LC_SCALARS:
                check(w, v, lc[seg], c, lcf(lambda r, k=LC_SCALARS[name]: r[k]), "latch_contact")
            elif src.startswith("latch_contact") and seg in LATCH_SEGMENTS and name in ("string_x_B", "string_z_B"):
                check(w, v, lc[seg], c, lcf(lambda r, j=name.endswith("z_B"): r["string_B"][j]), "latch_contact")
            elif src.startswith("latch_contact") and seg in LATCH_SEGMENTS and name == "string_holder":
                # latch_contact calls the carriage 'slider'; the contract's holder vocabulary says 'carriage'
                check(w, v, lc[seg], c, lcf(lambda r: r["holder"]), "latch_contact",
                      post=lambda h: {"slider": "carriage"}.get(h, h))
            elif src.startswith("shot_dynamics") and name in SD_SCALARS:
                check(w, v, t_sd, c, lambda r, k=SD_SCALARS[name]: r[k], "shot_dynamics")
            elif src.startswith("shot_dynamics") and name in ("string_x_B", "string_z_B"):
                check(w, v, t_sd, c, lambda r, j=0 if name == "string_x_B" else 2: r["nock_B"][j], "shot_dynamics")
            elif src.startswith("shot_dynamics") and name == "v_nock_mps":
                # TWIN-CHK item 5: the sim's own nock speed (shot_dynamics 1.2.1 exports v_nock_mps); it was the dry-fire
                # timeline's v_bolt_mps, 0.0 with no bolt
                check(w, v, t_sd, c, lambda r: r["v_nock_mps"], "shot_dynamics")
            elif src.startswith("shot_dynamics") and name == "bolt_gr":
                fails.extend([] if v == sd["timeline_bolt_gr"] else [(w, v, sd["timeline_bolt_gr"])])
            elif src.startswith("shot_dynamics") and name in ("bolt", "string_holder"):
                pass  # labels: 'rigid' while the bolt exists; the holder is the nock
            else:
                fails.append((w, "no sim output placed for this value"))
        forces = {f["id"]: f for f in s["forces"]}
        for fid, f in forces.items():
            src, basis, v = f["source"], f["basis"], f["value_N"]
            w = f"{tag} force {fid} [{src}]"
            if basis == "mirrored":
                twin = forces.get(fid.replace("_right", "_left"))
                fails.extend([] if (twin is not None and twin["value_N"] == v) else [(w, "mirror differs")])
                counts["mirrored"] = counts.get("mirrored", 0) + 1
                continue
            if basis == "held":
                continue  # a sim value shown where that sim did not solve: provenance 'assumed', not a sim output
            if src.startswith("draw_force") and fid in ("strings_on_axle_left", "pin_load_left", "tip_on_limb_left"):
                r = t_df.at(sx, lambda r: r["Fx_N"]), t_df.at(sx, lambda r: r["Fy_N"])
                want = math.hypot(r[0][0], r[1][0])
                fails.extend([] if _same(v, want, False) else [(w, v, want)])
                counts["draw_force"] = counts.get("draw_force", 0) + 1
            elif src.startswith("draw_force") and fid in ("string_on_hooks", "string_on_nut"):
                check(w, v, t_df, sx, lambda r: r["hook_N"], "draw_force")
            elif src.startswith("draw_force") and fid in ("string_tension_left", "cable_tension_left"):
                check(w, v, t_df, sx, lambda r, k="Tp_N" if fid.startswith("string") else "Ts_N": r[k], "draw_force")
            elif src.startswith("carriage_statics") and fid in ("string_on_hooks", "midarm_on_carriage", "hand_on_lever"):
                k = {"string_on_hooks": "F_N", "midarm_on_carriage": "C_N", "hand_on_lever": "hand_N"}[fid]
                check(w, v, t_cs, car, lambda r, k=k: r[k], "carriage_statics")
            elif src.startswith("carriage_statics") and fid.endswith("_slot_normal"):
                k = "N1_N" if fid.startswith("front") else "N2_N"
                check(w, v, t_cs, car, lambda r, k=k: r[k], "carriage_statics", post=abs)
            elif src.startswith("carriage_statics") and fid.endswith("_slot_friction"):
                k = "N1_N" if fid.startswith("front") else "N2_N"  # Coulomb mu |N|, mu the sim's input
                check(w, v, t_cs, car, lambda r, k=k: r[k], "carriage_statics", post=lambda x: mu * abs(x))
            elif src.startswith("latch_contact") and fid == "trigger_finger":
                check(w, v, lc[seg], c, lcf(lambda r: r["F_trigger_N"]), "latch_contact")
            elif src.startswith("shot_dynamics") and fid in ("string_tension_left", "cable_tension_left"):
                check(w, v, t_sd, c, lambda r, k="Tp_N" if fid.startswith("string") else "Ts_N": r[k], "shot_dynamics")
            elif src.startswith("shot_dynamics") and fid in ("pin_load_left", "tip_on_limb_left"):
                k = "pin_load_xy_N" if fid.startswith("pin") else "clamp_load_xy_N"
                r = t_sd.at(c, lambda r, k=k: r[k][0]), t_sd.at(c, lambda r, k=k: r[k][1])
                want = math.hypot(r[0][0], r[1][0])
                fails.extend([] if _same(v, want, r[0][1]) else [(w, v, want)])
                counts["shot_dynamics"] = counts.get("shot_dynamics", 0) + 1
            else:
                fails.append((w, "no sim output placed for this force"))
        for ct in s["contacts"]:
            if ct["basis"] != "sim" or not ct.get("evaluated", True):
                continue
            w = f"{tag} contact {ct['id']} [{ct['source']}]"
            v = ct["normal_force_N"]
            if ct["id"] in ("nut_sear", "sear_trigger") and seg in LATCH_SEGMENTS:
                k = "N_ns_N" if ct["id"] == "nut_sear" else "N_st_N"
                check(w, v, lc[seg], c, lcf(lambda r, k=k: r[k]), "latch_contact")
            elif ct["id"] in ("front_pin_slot", "rear_pin_slot"):
                k = "N1_N" if ct["id"].startswith("front") else "N2_N"
                check(w, v, t_cs, car, lambda r, k=k: r[k], "carriage_statics", post=abs)
            elif ct["id"] in ("hook_string", "nut_string") or ct["normal_force_N"] is None:
                pass  # geometric contacts: no force carried in the contact (the force is the arrow above)
            else:
                fails.append((w, "no sim output placed for this contact"))
    return {"counts": counts, "fails": fails}


SETTINGS_A = [("p2_pick", 250.0, 300.0, None), ("p2_pick", 154.0, 300.0, None), ("p2_pick", None, 1200.0, None),
              ("p2_pick", 400.0, 300.0, 241)]


@pytest.mark.parametrize("build,gr,ea,n", SETTINGS_A, ids=[f"{b}-{g or 'dry'}-{e:g}-{n}" for b, g, e, n in SETTINGS_A])
def test_a_every_sim_value_equals_its_sim_output(client, service, build, gr, ea, n):
    p = _answer(client, build, gr, ea, n)
    ref = _reference(service, build, gr, ea)
    out = _check_answer(p, ref)
    assert not out["fails"], out["fails"][:10]
    c = out["counts"]
    for sim in ("draw_force", "carriage_statics", "stow_kinematics", "latch_contact", "shot_dynamics", "mirrored"):
        assert c.get(sim, 0) > (40 if n else 300), (sim, c)
    # the shot row and the shot's run maxima are the sim's
    sd = ref["sd"]
    row = sd["dry_fire"] if gr is None else next(r for r in sd["rows"] if r["bolt_gr"] == gr)
    assert p["shot"]["row"] == json.loads(json.dumps(row))
    assert p["shot"]["E_shot_J"] == sd["E_shot_J"] and p["shot"]["latched_string_x_B"] == sd["latched_string_x_B"]
    pr = next(x for x in p["point_results"] if x["sim"] == "shot_dynamics")
    for k, sc in pr["values"].items():
        if k.startswith("at_brace_"):
            assert sc["value"] == row["at_brace"][k[len("at_brace_"):]], k
        elif k == "E_shot_J":
            assert sc["value"] == sd["E_shot_J"]
        else:
            assert sc["value"] == row[k], k
    sb = ref["res"].sims["slider_beam"]
    pr = next(x for x in p["point_results"] if x["sim"] == "slider_beam")
    for k, sc in pr["values"].items():
        m = re.match(r"(D[12])_(.+)", k)
        want = sb[m.group(1)][m.group(2)] if m else sb[k]
        assert sc["value"] == want, k


def test_a_slider_line_contacts_are_slider_beam_per_slider(client, service):
    """SLIDE-CHK: every sample with carriage forces carries the 8 sliders, and each value is slider_beam's per_slider
    on carriage_statics `points` at the sample's rear-pin x (exact at a native point, linear between)."""
    p = _answer(client, "p2_pick", 250.0, 300.0)
    res = _reference(service, "p2_pick", 250.0, 300.0)["res"]
    path = next(x for x in res.sims["slider_beam"]["per_slider"]["paths"] if x["path"] == "points")
    speed = res.sims["slider_beam"]["per_slider"]["speed_mps"]
    idx = list(range(len(path["xR_B"])))
    t = Track(idx, lambda i: path["xR_B"][i])
    n = 0
    for s in p["samples"]:
        lcs = s.get("line_contacts") or []
        has_cs = "carriage_N1_N" in s["scalars"]
        assert bool(lcs) == has_cs, (s["u"], s["phase"])
        if not lcs:
            continue
        assert len(lcs) == 8 and {c["on_pin"] for c in lcs} == {"front_pin", "rear_pin"}
        x = s["poses"]["carriage"]["origin_B"][0]
        for c in lcs:
            sl = next(q for q in path["sliders"] if q["id"] == c["id"])
            for f in ("p_peak_MPa", "p_mean_MPa", "load_N", "net_N"):
                want, exact = t.at(x, lambda i, f=f: sl[f][i])
                assert _same(c[f], want, exact), (c["id"], f, x)
            assert c["pv_MPa_mps"] == pytest.approx(c["p_mean_MPa"] * speed, rel=1e-12)
            assert "assumed" in c["source"]
            n += 1
    assert n > 8 * 30


# ---------------------------------------------------------------------------------------------------------------
# (b), (c): effort at the shot peaks = AS-SIZE table 2 (and CAD-A's R0.2 cam figures)
# ---------------------------------------------------------------------------------------------------------------
AS_SIZE_CASES = {"154 gr": (154.0, 300.0), "250 gr": (250.0, 300.0), "400 gr": (400.0, 300.0),
                 "dry fire EA 300": (None, 300.0), "dry fire EA 1200": (None, 1200.0)}
CASE_COL = {c: 2 + i for i, c in enumerate(AS_SIZE_CASES)}


def _as_size_table2() -> list[list[str]]:
    text = (REPO / "docs/handoffs/AS-SIZE.md").read_text(encoding="utf-8")
    sec = text.split("## 2. Table")[1].split("### 2.1")[0]
    return [[c.strip() for c in ln.strip().strip("|").split("|")] for ln in sec.splitlines()
            if ln.startswith("|") and not ln.startswith("|---") and "part, check" not in ln]


def _decimals(s: str) -> int:
    return len(s.split(".")[1]) if "." in s else 0


def _prints_as(value: float, printed: str) -> bool:
    """Printed to its own precision: half a unit of its last digit. AS-SIZE printed its table from hand_checks.json's
    0.1-rounded values with Python's round (half to even): that chain is accepted too (TWIN-4 test_effort)."""
    half = 0.5 * 10 ** (-_decimals(printed))
    return abs(value - float(printed)) <= half * (1 + 1e-9) + 1e-9 or \
        round(round(value, 1), _decimals(printed)) == float(printed)


# AS-SIZE's loads are BAL-04's of its day; the shot model has been corrected since (DRYFIRE-SIGN, SHOT-SEAM), so the page's
# peaks are other loads. A row's stress is a constant times its load (load^0.5 for the one row below, Hertz contact):
# the page's stress is taken back to AS-SIZE's load that way and must still print AS-SIZE's figure.
NOT_LINEAR = {"limbclamp_exit_edge": 0.5}
AS_LOAD = {"Tp_N": "Tp", "Ts_N": "Ts", "axle_N": "axle", "clamp_N": "clamp"}


def _as_size_loads() -> dict:
    return json.loads((REPO / "docs/as_size/hand_checks.json").read_text(encoding="utf-8"))["loads"]


def _at_as_size_load(got: dict, pt: dict, case: str) -> float:
    """The page's stress of this row, scaled from the page's own load to AS-SIZE's load of that case."""
    load = pt["loads"][got["load"]]["value"]
    assert got["load_value"] == load, (got["id"], got["load_value"], load)
    return got["stress"] * (_as_size_loads()[case][AS_LOAD[got["load"]]] / load) ** NOT_LINEAR.get(got["id"], 1.0)


def _shot_point(p: dict) -> dict:
    return next(x for x in p["effort"]["points"] if x["sim"] == "shot_dynamics")


@pytest.mark.parametrize("case", list(AS_SIZE_CASES))
def test_bc_effort_at_the_shot_peak_is_as_size_table2(client, case):
    gr, ea = AS_SIZE_CASES[case]
    p = _answer(client, "p2_pick_strbal", gr, ea, 241)
    pt = _shot_point(p)
    t2 = _as_size_table2()
    by_id = {r["id"]: r for r in pt["rows"]}
    checked = 0
    for row in all_rows():
        if "as_size_table2_row" not in row:
            continue
        got = by_id[row["id"]]
        line = t2[row["as_size_table2_row"]]
        assert row["as_size_table2_match"] in line[0]
        m = re.match(r"\**\s*([\d.]+)\s*/\s*([\d.]+)", line[CASE_COL[case]])
        assert (row["n"], row.get("offset", 0.0)) == (NOT_LINEAR.get(row["id"], 1.0), 0.0), row["id"]
        stress = _at_as_size_load(got, pt, case)
        assert _prints_as(stress, m.group(1)), (row["id"], case, stress, m.group(1))
        # ALLOWABLE-7075: the row is judged at the build's one 7075 value; AS-SIZE's margin is on its own allowable
        assert got["allowable"] == row["allowable"]
        as_size = row.get("source_allowable", row["allowable"]) / stress
        assert _prints_as(as_size, m.group(2)), (row["id"], case, as_size, m.group(2))
        checked += 1
    assert checked == 27
    # the part colours at the peak are those rows' maxima (active rows only)
    for part, e in pt["effort"].items():
        act = [r for r in pt["rows"] if r["part"] == part and r["active"] and r["u"] is not None]
        best = max(act, key=lambda r: r["u"])
        assert e["row"] == best["id"] and e["u"] == best["u"] and e["stress"] == best["stress"]


def test_bc_cam_rows_as_drawn_are_the_edited_cam_figures(client):
    """TWIN-REVIEW-FIX (was CAD-A's R0.2 figures 410 / 1.23, 388 / 1.30, 518 / 0.97, the cam before Gabriel's 12-13 edit):
    the rows come from the solve the twin's cam FE field shows (FE-1212 trial 13): post root 340 / 1.35 and H1 boss root
    312 / 1.47 at 154 gr (yield 460 MPa, ALLOWABLE-7075; 1.48 and 1.61 on 503); post root 430 MPa (margin 1.07) at the nominal dry fire EA 300 (AS-SIZE hand-check Tp 858.4 N; at DRY-PAST (b)
    Tp 1757 N the edited cam yields: FE-1212 plastic solve 35d7c685, post root 559.8 MPa, PEEQ 1.2 %). All at AS-SIZE's
    loads, to which the page's own stress is scaled. These are the cams' colours at the peaks."""
    want = {(154.0, 300.0): {"cam_post_root": ("340", "1.35"), "cam_h1_boss_root": ("312", "1.47")},
            (250.0, 300.0): {"cam_post_root": (None, "2.05"), "cam_h1_boss_root": (None, "2.22")},
            (400.0, 300.0): {"cam_post_root": (None, "3.40"), "cam_h1_boss_root": (None, "3.53")},
            (None, 300.0): {"cam_post_root": ("430", "1.07")}}
    for (gr, ea), rows in want.items():
        pt = _shot_point(_answer(client, "p2_pick_strbal", gr, ea, 241))
        by_id = {r["id"]: r for r in pt["rows"]}
        for rid, (s, m) in rows.items():
            r = by_id[rid]
            stress = _at_as_size_load(r, pt, next(c for c, v in AS_SIZE_CASES.items() if v == (gr, ea)))
            assert s is None or _prints_as(stress, s), (gr, rid, stress)
            assert r["margin"] == pytest.approx(r["allowable"] / r["stress"], rel=1e-9), (gr, rid)
            assert _prints_as(r["allowable"] / stress, m), (gr, rid, r["allowable"] / stress)
        # CAD-RESYNC-LAST: those rows are the older cam's, kept as references (never colours); the colour is the saved cam's own
        # (with a bolt TWIN-HONEST's fatigue row, 338 MPa at 25 000 cycles, is the worse one)
        assert pt["effort"]["cams"]["row"] in (("cam_post_neck", "cam_cable_foot") if gr is None else ("cam_post_neck_fatigue", "cam_cable_foot_fatigue"))


def test_bc_peak_loads_are_bal04_loads(client):
    """The loads the effort is fed at the peak are BAL-04's present record (after_shot_pick.json, the run AS-SIZE took its
    loads from), to the 0.05 N (0.5 N at EA 1200) this check had against AS-SIZE's printed loads."""
    runs = json.loads((REPO / "docs/ballistics/after_shot_pick.json").read_text(encoding="utf-8"))["runs"]
    rec = {(r["gr"] or None, r.get("ea", 300.0)): r["peaks"] for r in runs if r["kind"] == "bal03"}
    for case, (gr, ea) in AS_SIZE_CASES.items():
        loads = _shot_point(_answer(client, "p2_pick_strbal", gr, ea, 241))["loads"]
        for name, key in (("Tp_N", "Tp"), ("Ts_N", "Ts"), ("axle_N", "axle"), ("clamp_N", "clamp")):
            tol = 0.5 if case.endswith("1200") else 0.05
            want = rec[gr, ea][key]
            assert abs(loads[name]["value"] - want) <= tol, (case, name, loads[name]["value"], want)


# ---------------------------------------------------------------------------------------------------------------
# (d) no effort without a row; the no-model parts have none; rows only where valid_for places them
# ---------------------------------------------------------------------------------------------------------------
SETTINGS_D = [("p2_pick", 154.0, 300.0, 241), ("p2_pick", 250.0, 300.0, None), ("p2_pick", None, 300.0, 241),
              ("p2_pick", None, 1200.0, None)]


def _loads_from_map(sample: dict, name_map: list[dict]) -> dict:
    forces = {f["id"]: f for f in sample["forces"]}
    contacts = {c["id"]: c for c in sample["contacts"] if c.get("evaluated", True)}
    out = {}
    for m in name_map:
        src = {"scalar": sample["scalars"], "force": forces, "contact": contacts}[m["kind"]]
        item = src.get(m["id"])
        if item is not None and item.get(m["field"]) is not None and not isinstance(item.get(m["field"]), bool):
            out[m["load"]] = float(item[m["field"]])
    return out


@pytest.mark.parametrize("build,gr,ea,n", SETTINGS_D, ids=[f"{b}-{g or 'dry'}-{e:g}-{n}" for b, g, e, n in SETTINGS_D])
def test_d_no_effort_without_a_row(client, build, gr, ea, n):
    p = _answer(client, build, gr, ea, n)
    eff = p["effort"]
    rows = {r["id"]: r for r in eff["rows"]}
    assert {r["id"] for r in all_rows()} == set(rows)
    parts = set(eff["parts"])
    assert parts == {r["part"] for r in rows.values() if r["active"]}
    no_model = {g["part"] for g in eff["no_model"]}
    assert no_model and not (no_model & parts)
    assert {"Riser and limb pocket, limb retainers and their screws", "BoltGuide", "Bolt"} <= no_model
    assert eff["no_model"] == parts_without_model(include_hand_rows=True)
    assert len(eff["samples"]) == len(p["samples"])
    n_val = 0
    peaks: dict = {}
    for i, (s, e) in enumerate(zip(p["samples"], eff["samples"])):
        assert set(e) == parts, i
        loads = _loads_from_map(s, eff["name_map"])
        for part, v in e.items():
            valid = [r for r in rows.values() if r["part"] == part and r["active"] and s["phase"] in r["phases"]
                     and not (gr is None and r.get("bolt_only"))]  # TWIN-HONEST: fatigue rows judge shots, not a dry fire
            fed = [r for r in valid if r["mode"] == "scaled" and r["load"] in loads]
            if v["u"] is None:
                assert not fed, (i, part)
                assert v["why"] == ("load" if valid else "phase")
                continue
            n_val += 1
            r = rows[v["row"]]
            assert r["part"] == part and r["active"] and s["phase"] in r["phases"], (i, part, v["row"])
            assert r["load"] in loads and v["load_value"] == loads[r["load"]]
            want = max(row_value(x, loads)["u"] for x in fed)
            assert v["u"] == want and v["stress"] == row_value(r, loads)["stress"] and v["allowable"] == r["allowable"]
            assert v["tag"] == r["tag"]
            if part not in peaks or v["u"] > peaks[part]:
                peaks[part] = v["u"]
    assert n_val > 1000 if n is None else n_val > 200
    # rows placed nowhere on the timeline never colour a sample
    nowhere = {rid for rid, r in rows.items() if not r["phases"]}
    assert {"limb_root_crown_pressure", "r9a_nut_sear_1p3mrad", "carriage_flank", "rear_pin"} <= nowhere
    assert not any(v["row"] in nowhere for e in eff["samples"] for v in e.values())
    # the peaks are the maxima of what was sent (samples and point results)
    for pt in eff["points"]:
        for part, v in pt["effort"].items():
            peaks[part] = max(peaks.get(part, -1.0), v["u"])
    assert {k: v["u"] for k, v in eff["peaks"].items()} == peaks
    g = eff["governing"]
    assert g["u"] == max(peaks.values()) and eff["peaks"][g["part"]]["u"] == g["u"]


def test_effort_is_opt_in_and_changes_nothing_else(client):
    """Without effort: TWIN-6's answer, unchanged. With it: the same answer plus the effort block."""
    a = _post(client, bolt_gr=154, n=241, include_shapes=False)
    b = _answer(client, "p2_pick", 154.0, 300.0, 241)
    assert "effort" not in a
    strip = lambda d: {k: v for k, v in d.items() if k not in ("cache", "effort")}  # noqa: E731
    assert strip(a) == strip(b)
