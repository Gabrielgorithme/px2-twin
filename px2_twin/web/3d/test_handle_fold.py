"""CAD-RESYNC-HANDLE: the folding handle as the page draws it, in the timeline and in Play.

The rule file is this mesh set's and up to date, its ends are the CAD's Down and Folded, and the arm keeps clear of it. In the page (headless): every handle part
sits where the rule puts it at each lever angle, down at rest and in the shot, folded before the arm comes near, in both modes."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pytest

V3D = Path(__file__).resolve().parent
REPO = V3D.parents[2]
sys.path[:0] = [str(REPO), str(V3D / "checks")]
import handle_fold as HF  # noqa: E402
from browser_flags import gpu_flags  # noqa: E402
from browser_life import Headless  # noqa: E402
from render_checks import BROWSERS, QUIET_FLAGS  # noqa: E402

USES_TOY_PACKS = True
PAGE_BUILDS = ("p2_sized",)
INDEX = json.loads((V3D / "meshes/index.json").read_text(encoding="utf-8"))
nodes_of = lambda mesh: {p["node"] for p in json.loads((V3D / "meshes" / mesh / "parts.json").read_text(encoding="utf-8"))["parts"]}  # noqa: E731
FOLDING = [m for m in sorted(set(INDEX["builds"].values())) if "HandleKey#1" in nodes_of(m)]
BROWSER = next((b for b in BROWSERS if Path(b).exists()), None)


def rule(mesh):
    return json.loads((V3D / "twin" / f"fold_rule_{mesh}.json").read_text(encoding="utf-8"))


def test_the_design_build_has_the_folding_handle():
    assert INDEX["builds"]["p2_sized"] in FOLDING


@pytest.mark.parametrize("mesh", FOLDING)
def test_rule_is_stated_up_to_date_and_ends_on_the_cad(mesh):
    assert HF.main(["--mesh", mesh, "--check"]) == 0, "run checks/handle_fold.py --mesh"
    R = rule(mesh)                                                    # its writer refuses an end more than 0.05 mm off the CAD's Folded
    assert R["mesh"] == mesh and "display rule" in R["provenance"] and "not a simulation" in R["provenance"]
    assert max(R["off_the_cad_folded_mm"].values()) < 0.05
    listed = [n for b in R["bodies"] for n in b["nodes"]]
    assert len(listed) == len(set(listed)) and set(listed) <= nodes_of(mesh)
    for b in R["bodies"]:
        first = b["table"][0]
        assert max(abs(first[k]) for k in ("turn_deg", "dx_mm", "dz_mm")) < 1e-6, "down is the CAD's own place"
    # the hinge pins stay on both of their parts all along the fold
    by, fold = {b["part"]: b for b in R["bodies"]}, HF.Fold()
    for lev in np.arange(R["folded_below_lever_deg"], R["down_from_lever_deg"], 0.31):
        put = lambda part, p: (HF.at(by[part], lev) @ [p[0], 0, p[1], 1])[[0, 2]]  # noqa: E731
        assert np.linalg.norm(put("Handle grip", fold.B) - put("Handle long links", fold.B)) < 0.05
        assert np.linalg.norm(put("Handle grip", fold.A) - put("Handle short link", fold.A)) < 0.05


@pytest.mark.parametrize("mesh", FOLDING)
def test_the_arm_never_reaches_the_handle(mesh):
    """Surface points of arm and handle at a few arm angles over its whole swing; without the fold the arm goes through it."""
    import trimesh
    from scipy.spatial import cKDTree
    R = rule(mesh)
    pm = json.loads((V3D / "twin" / f"partmap_{mesh}.json").read_text(encoding="utf-8"))["parts"]["lever"]
    sc = trimesh.load(V3D / "meshes" / mesh / "px2.glb", force="scene", process=False)
    pts = lambda n: trimesh.sample.sample_surface(sc.geometry[sc.graph[n][1]], 4000, seed=1)[0]  # noqa: E731
    arm = cKDTree(np.vstack([pts(n) for n in pm["nodes"]]))
    H = {b["part"]: np.vstack([pts(n) for n in b["nodes"]]) for b in R["bodies"]}
    o, rest = pm["cad_pose"]["origin_B"], pm["cad_pose"]["angle_deg"]
    gap = {}
    for a in (rest, -25.0, -32.0, -40.0, -55.0, -70.0, -90.0, -110.0, -125.0, -139.7):
        back = np.linalg.inv(HF.move((o[0], o[2]), (a - rest, 0, 0)))
        for tag, T in (("fold", lambda b: HF.at(b, a)), ("down", lambda b: np.eye(4))):  # noqa: B023
            q = np.vstack([H[b["part"]] @ (back @ T(b))[:3, :3].T + (back @ T(b))[:3, 3] for b in R["bodies"]])
            gap.setdefault(tag, []).append(float(arm.query(q, distance_upper_bound=30.0)[0].min()))
    assert min(gap["fold"]) > HF.MARGIN + 3.0, gap                    # points about 2 mm apart read up to 3 mm high
    assert min(gap["down"]) < 1.0, "the check sees an arm that goes through the handle"


JS = r"""(async () => {
  const S = PX2V.S, A = S.anim, rows = [], out = { mesh: S.partmap.mesh.id };
  const row = (m) => [0, 1, 2, 3].flatMap((i) => [0, 1, 2, 3].map((j) => m.elements[4 * j + i]));
  const grab = (tag) => {
    const o = { tag, lever: A.rigid.lever.angle, m: {}, state: PX2V.motion().fold.state, line: document.getElementById('anim-status')?.innerText ?? '' };
    for (const d of Object.values(A.rules)) for (const q of d.nodes) { q.mesh.updateWorldMatrix(true, false); o.m[q.node] = row(q.mesh.matrixWorld); }
    rows.push(o);
  };
  if (%PLAY%) {
    const t = PX2V.toy; t.pause(true); t.queueDraw(true); t.reset('rest'); t.frame(0); grab('rest');
    const L = S.payload.samples.map((s) => (s.poses?.lever ? -s.poses.lever.angle_deg : null)).filter((x) => x !== null), a = Math.min(...L), b = Math.max(...L);
    for (let th = a; th <= b; th += 3) { t.pose(th); t.frame(0); grab('pull'); }
    for (let th = b; th >= a; th -= 3) { t.pose(th); t.frame(0); grab('return'); }
  } else {
    const s = S.payload.samples;
    for (let i = 0; i < s.length; i++) { PX2V.setU(s[i].u); grab(s[i].phase); }
    PX2V.select('HandleKey#1');
    out.mark = document.querySelector('#tree li[data-node="HandleKey#1"] .amark')?.textContent ?? null;
    PX2V.select(null);
  }
  return Object.assign(out, { rows, errors: S.errors });
})()"""


@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless test")
def test_the_page_folds_it_in_both_modes(twin_server):
    hb, got = Headless(BROWSER, 1600, 1000, gpu_flags("--no-proxy-server"), QUIET_FLAGS, tag="px2fold_"), {}
    try:
        for mode, q in (("timeline", ""), ("Play", "&play=1")):
            c = hb.page()
            c.call("Page.enable")
            c.call("Runtime.enable")
            c.keep_visible()
            c.goto(f"{twin_server}/web/3d/ws_v/a/index.html?build=p2_sized&nodense=1&shadows=0{q}")
            c.wait("document.body && document.body.dataset.vaReady === '1' && window.PX2V && PX2V.ready" + (" && PX2V.toy && PX2V.toy.on" if q else ""), 900)
            c.js_drained("PX2V.toy?.pause(true)")
            got[mode] = c.js_drained(JS.replace("%PLAY%", "true" if q else "false"))
    finally:
        hb.close()
    R = rule(INDEX["builds"]["p2_sized"])
    for mode, d in got.items():
        assert d["mesh"] == R["mesh"] and not d["errors"], d["errors"]
        seen = set()
        for r in d["rows"]:
            a = r["lever"]
            seen.add(r["state"])
            want = "down" if a >= R["down_from_lever_deg"] else "folded" if a <= R["folded_below_lever_deg"] else "folding"
            assert r["state"] == want, (mode, r["tag"], a)
            if r["tag"] in ("launch", "release", "trigger_pull", "after_shot", "rest"):
                assert want == "down", (mode, r["tag"], a)
            for b in R["bodies"]:
                for n in b["nodes"]:
                    assert np.abs(np.array(r["m"][n]).reshape(4, 4) - HF.at(b, a)).max() < 0.01, (mode, r["tag"], n)
        assert seen == {"down", "folding", "folded"}, (mode, seen)
    assert got["timeline"]["mark"] == "display rule"
    assert all("handle" in r["line"] and "display rule" in r["line"] for r in got["timeline"]["rows"])
