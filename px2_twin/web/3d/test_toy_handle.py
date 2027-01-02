"""TOY-HANDLE (Play mode, Gabriel 2027-01-02): the folding handle grabbed by its grip.

In the page (headless), with real mouse events: dragged both ways, every handle part on the fold rule (twin/fold_rule_<mesh>.json) at 0.01 mm, settled at the nearer
end when let go; kept off the cocking arm, measured on the meshes at the places the page draws over a grid of both angles; folded by the arm without a jump when left
down; kept folded when folded by hand; saved with the session; gone with Reset and with Play."""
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
BROWSER = next((b for b in BROWSERS if Path(b).exists()), None)
MESH = json.loads((V3D / "meshes/index.json").read_text(encoding="utf-8"))["builds"]["p2_sized"]
RULE = json.loads((V3D / "twin" / f"fold_rule_{MESH}.json").read_text(encoding="utf-8"))
DOWN = RULE["down_from_lever_deg"]
FOLDED = DOWN - RULE["folded_below_lever_deg"]
pytestmark = pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless test")

LIB = r"""(() => {
  const t = PX2V.toy, A = PX2V.S.anim, D = Object.values(A.rules), G = A.rules['Handle grip'], down = PX2V.S.foldRule.down_from_lever_deg;
  const el = (m) => { m.updateWorldMatrix(true, false); return Array.from(m.matrixWorld.elements); };
  const H = window.HT = {
    shot: () => ({ arm: -A.rigid.lever.angle, fold: t.handle.state().fold, held: t.handle.state().hand, mark: !document.getElementById('toy-handle-mark').hidden,
      lever: el(A.rigid.lever.nodes[0].mesh), m: Object.fromEntries(D.map((d) => [d.id, d.nodes.map((q) => el(q.mesh))])) }),
    frames: (n, dt = 1 / 60) => { const o = []; for (let k = 0; k < n; k++) { t.frame(dt); o.push(t.handle.state().fold); } return o; },
    // where the grip's point p (given with the handle down) is on screen at fold f
    at: (p, f) => { const q = p.clone().applyMatrix4(A.ruleMatrix(G, down - f)).project(PX2V.camera);
      const r = PX2V.S.looks.renderer.domElement.getBoundingClientRect(); return [r.left + (q.x + 1) / 2 * r.width, r.top + (1 - q.y) / 2 * r.height]; },
    // a grip pixel the page gives to the handle, and its point on the grip
    find: () => { const r = PX2V.S.looks.renderer.domElement.getBoundingClientRect(), view = document.getElementById('view');
      for (const n of G.nodes) { n.mesh.geometry.computeBoundingBox(); const b = n.mesh.geometry.boundingBox;
        for (let i = 1; i < 10; i++) for (let j = 1; j < 10; j++) { const p = b.min.clone().set(b.min.x + (b.max.x - b.min.x) * i / 10, (b.min.y + b.max.y) / 2, b.min.z + (b.max.z - b.min.z) * j / 10).applyMatrix4(n.mesh.matrixWorld);
          const q = p.clone().project(PX2V.camera), x = r.left + (q.x + 1) / 2 * r.width, y = r.top + (1 - q.y) / 2 * r.height, e = document.elementFromPoint(x, y);
          if (e && view.contains(e) && t.handle.isGrip(PX2V.pickAt(x, y)) && t.hitTest(x, y) === 'handle') { H.p = t.handle.hit(x, y).applyMatrix4(A.ruleMatrix(G, down - t.handle.state().fold).invert()); return [x, y]; } } }
      return null; },
    path: (folds) => folds.map((f) => H.at(H.p, f)),
  };
  return true; })()"""


@pytest.fixture(scope="module")
def page(twin_server):
    hb = Headless(BROWSER, 1600, 1000, gpu_flags("--no-proxy-server"), QUIET_FLAGS, tag="px2hand_")
    try:
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.keep_visible()
        c.goto(f"{twin_server}/web/3d/ws_v/a/index.html?build=p2_sized&nodense=1&shadows=0&play=1")
        c.wait("document.body && document.body.dataset.vaReady === '1' && window.PX2V && PX2V.ready && PX2V.toy && PX2V.toy.on", 900)
        c.js("PX2V.toy.pause(true)")
        c.js(LIB)
        yield c
    finally:
        hb.close()


@pytest.fixture
def play(page):
    page.js("PX2V.toy.handle.cancel(), PX2V.toy.reset('rest'), PX2V.toy.frame(0.2), true")
    return page


def on_rule(s, f):
    """every handle part where the fold rule puts it at fold f"""
    for b in RULE["bodies"]:
        want = HF.at(b, DOWN - f)
        for m in s["m"][b["part"]]:
            assert np.abs(np.array(m).reshape(4, 4).T - want).max() < 0.01, (b["part"], f)


def drag(c, folds, release=True):
    """press the grip and move along the screen path of the pressed point; the fold drawn after each move"""
    c.js("PX2V.toy.renderNow(), true")
    x, y = c.js("HT.find()")
    pts = c.js(f"HT.path({json.dumps(list(folds))})")
    c.mouse("mouseMoved", x, y)
    c.mouse("mousePressed", x, y, 1, "left")
    assert c.js("[PX2V.toy.handle.dragging(), PX2V.controls.enabled]") == [True, False]
    out = []
    for px, py in pts:
        c.mouse("mouseMoved", px, py, 1, "left")
        c.js("HT.frames(12)")
        out.append(c.js("HT.shot()"))
        out[-1]["off_px"] = float(np.hypot(*(np.array(c.js(f"HT.at(HT.p, {out[-1]['fold']})")) - [px, py])))
    if release:
        c.mouse("mouseReleased", *pts[-1], 0, "left")
        assert c.js("[PX2V.toy.handle.dragging(), PX2V.controls.enabled]") == [False, True]
    return out


def test_dragged_both_ways_on_the_rule(play):
    c = play
    cam = c.js("PX2V.camera.position.toArray()")
    for folds, end in ((range(8, 51, 3), FOLDED), (range(42, -1, -3), 0)):
        got = drag(c, [*folds, end])
        for f, s in zip([*folds, end], got):
            on_rule(s, s["fold"])
            assert (abs(s["fold"] - f) < 1.0 or not 10 < f < 40) and s["off_px"] < 2.0, (f, s["fold"], s["off_px"])   # the pressed point stays under the pointer
        print("drag, farthest from the pointer", round(max(s["off_px"] for s in got), 2), "px")
        c.js("HT.frames(5)")
        s = c.js("HT.shot()")
        assert s["fold"] == end and s["mark"] == (end != 0)
        on_rule(s, end)
    assert s["held"] is None, "down with the arm home: as if never touched"
    assert c.js("PX2V.camera.position.toArray()") == cam and c.js("PX2V.S.selected ?? null") is None


@pytest.mark.parametrize("to,end", [(20, 0), (30, FOLDED)])
def test_let_go_between_the_ends_it_goes_to_the_nearer(play, to, end):
    drag(play, [10, to])
    f = play.js("HT.frames(60)")
    assert f[-1] == end and max(abs(a - b) for a, b in zip(f, f[1:])) < 2.0, f    # a motion, not a jump
    on_rule(play.js("HT.shot()"), end)


def test_it_folds_from_the_front_view_too(play):
    """Seen along the arm's plane, where the grip's path is a line on the screen that runs back over itself."""
    play.js("PX2V.setView('front'), true")
    try:
        for to, end in ((range(2, 51, 3), FOLDED), (range(48, -1, -3), 0)):
            drag(play, to)
            assert play.js("HT.frames(60)")[-1] == end
    finally:
        play.js("PX2V.setView('iso'), true")


def test_a_click_and_escape(play):
    c = play
    x, y = c.js("PX2V.toy.renderNow(), HT.find()")
    c.mouse("mousePressed", x, y, 1, "left")
    c.mouse("mouseReleased", x, y, 0, "left")
    assert c.js("PX2V.toy.handle.state().hand") is None, "a click moves nothing"
    drag(c, [20, 40], release=False)
    c.js("window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true, cancelable: true })), true")
    assert c.js("[PX2V.toy.handle.dragging(), PX2V.controls.enabled]") == [False, True]
    c.mouse("mouseReleased", x, y, 0, "left")
    assert c.js("HT.frames(30)")[-1] == FOLDED


def gaps(shots):
    import trimesh
    from scipy.spatial import cKDTree
    sc = trimesh.load(V3D / "meshes" / MESH / "px2.glb", force="scene", process=False)

    def pts(n):
        m = sc.geometry[sc.graph[n][1]]
        return np.vstack([m.vertices, trimesh.sample.sample_surface(m, int(min(40000, max(300, m.area))), seed=1)[0]])
    pm = json.loads((V3D / "twin" / f"partmap_{MESH}.json").read_text(encoding="utf-8"))["parts"]["lever"]
    arm = cKDTree(np.vstack([pts(n) for n in pm["nodes"]]))
    H = {b["part"]: np.vstack([pts(n) for n in b["nodes"]]) for b in RULE["bodies"]}
    out = []
    for s in shots:
        back = np.linalg.inv(np.array(s["lever"]).reshape(4, 4).T)
        q = np.vstack([p @ (back @ T)[:3, :3].T + (back @ T)[:3, 3] for k, p in H.items() for T in [np.array(s["m"][k][0]).reshape(4, 4).T]])
        up = float(arm.query(q[::50])[0].min()) + 1e-6
        out.append(float(arm.query(q, distance_upper_bound=up, workers=4)[0].min()))
    return out


def test_handle_and_arm_keep_apart_over_both_angles(play):
    """The arm over its whole swing, the handle asked for every fold (drawn where the page lets it go), then left down while the arm swings."""
    asked = [0, 5, 10, 15, 20, 30, 40, 50]
    held = play.js(f"""(() => {{ const t = PX2V.toy, L = t.linkage, o = [];
      for (let k = 0; k <= 44; k++) {{ t.pose(L.lo + (L.hi - L.lo) * k / 44); for (const f of {asked}) {{ t.handle.hold(f); t.frame(0); o.push(HT.shot()); }} }}
      t.handle.reset(); return o; }})()""")
    left = play.js("""(() => { const t = PX2V.toy, L = t.linkage, o = []; t.pose(L.lo + 40); t.handle.hold(5); t.handle.hold(null); HT.frames(30);
      for (const s of [1, -1]) for (let k = 0; k <= 176; k++) { const a = L.lo + (L.hi - L.lo) * k / 176; if (s > 0 && a < L.lo + 40) continue; t.pose(s > 0 ? a : L.hi - (a - L.lo)); t.frame(0); o.push(HT.shot()); }
      return o; })()""")
    g, gl = np.array(gaps(held)).reshape(45, len(asked)), np.array(gaps(left[::4]))
    i = np.unravel_index(g.argmin(), g.shape)
    print(f"least gap held {g.min():.2f} mm at arm {held[i[0] * len(asked)]['arm']:.1f}, asked {asked[i[1]]}; left down {gl.min():.2f} mm")
    assert g.min() > HF.MARGIN + 0.5 and gl.min() > HF.MARGIN + 0.5                 # surface points 1 mm apart read up to 0.5 mm high
    for s in held[:: 7]:
        on_rule(s, s["fold"])
    f = [s["fold"] for s in left]
    assert f[0] == 0 and max(f) == FOLDED and f[-1] == 0 and left[-1]["held"] is None
    assert max(abs(a - b) for a, b in zip(f, f[1:])) < 1.0, "it folds with the arm (0.75 deg a row), no jump"
    # with the arm far out an opened handle stops before it and, let go, folds again
    assert 15 < held[40 * len(asked)]["fold"] < 30


def test_folded_by_hand_it_stays_folded_and_goes_with_the_session(play):
    c = play
    drag(c, [20, 35, 50])
    c.js("HT.frames(5)")
    f = c.js("(() => { const t = PX2V.toy, L = t.linkage, o = []; for (const a of [L.lo, 40, 90, L.hi, 90, 40, L.lo]) { t.pose(a); t.frame(0); o.push(t.handle.state().fold); } return o; })()")
    assert f == [FOLDED] * 7
    c.js("PX2V.toy.reset('rest'), PX2V.toy.frame(0), true")
    assert c.js("PX2V.toy.handle.state()")["hand"] is None and c.js("HT.shot().fold") == 0
    assert "handle" not in json.loads(c.js("PX2V.toy.session()")), "an untouched handle adds nothing to the file"
    c.js("PX2V.toy.handle.hold(50), PX2V.toy.handle.hold(null), HT.frames(3)")
    r = c.js("""(() => { const t = PX2V.toy, a = t.session(); t.reset('rest'); const d = t.replaySession(a, { apply: true }); return { d, same: t.session() === a, fold: HT.shot().fold }; })()""")
    assert r["d"]["lever"] is None and r["d"]["trigger"] is None and r["same"] and r["fold"] == FOLDED


def test_the_drag_costs_no_more_than_the_arms(play):
    """Script time of a frame while the handle is dragged, against the arm's drag on the same page."""
    r = play.js("""(() => { const t = PX2V.toy, med = (a) => a.sort((x, y) => x - y)[a.length >> 1], a = [], h = [];
      t.grab('lever'); for (let k = 0; k < 90; k++) { const s = performance.now(); t.frame(1 / 60, 10 + k); a.push(performance.now() - s); } t.release('lever'); t.reset('rest');
      for (let k = 0; k < 90; k++) { const s = performance.now(); t.handle.hold(k / 2); t.frame(1 / 60); h.push(performance.now() - s); }
      return { arm_ms: med(a), handle_ms: med(h) }; })()""")
    print(r)
    assert r["handle_ms"] <= r["arm_ms"] + 2.0, r


def test_leaving_play_gives_the_timeline_back(play):                              # last: it ends Play
    dump = "[0, 0.1, 0.2, 0.3, 0.5, 0.8].map((u) => { PX2V.setU(u); return Object.values(PX2V.S.anim.rules).map((d) => [d.driverDeg, Array.from(d.M.elements)]); })"
    play.js("PX2V.toy.handle.hold(50), PX2V.toy.handle.hold(null), HT.frames(3), PX2V.toy.leave(), true")
    after = play.js(dump)
    assert play.js("Object.values(PX2V.S.anim.rules).every((d) => !('over' in d) && !('overNote' in d))")
    assert play.js("PX2V.S.consoleErrors.slice()") == []
    for row in after:
        for b, (a, m) in zip(RULE["bodies"], row):
            assert np.abs(np.array(m).reshape(4, 4).T - HF.at(b, a)).max() < 0.01
