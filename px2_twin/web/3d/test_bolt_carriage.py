"""BOLT-CARRIAGE: the bolt and the carriage never go through each other, in the timeline and in Play, from one rule.

The rule (px2_twin/core/bolt_carriage.py) uses hulls cut from the CAD export. The page test does not use it: it takes the
matrices the page draws the carriage and the bolt with, and measures the overlap of their CAD sections (small_movers.depth).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import pytest
from shapely import affinity
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

V3D = Path(__file__).resolve().parent
REPO = V3D.parents[2]
sys.path[:0] = [str(REPO), str(V3D), str(V3D / "checks")]
import bolt_carriage as bc  # noqa: E402
import small_movers as sm  # noqa: E402
from browser_flags import gpu_flags  # noqa: E402
from browser_life import Headless  # noqa: E402
from render_checks import BROWSERS, QUIET_FLAGS  # noqa: E402

from px2_twin.core import bolt_carriage as rule  # noqa: E402

USES_TOY_PACKS = True
PAGE_BUILDS = ("p2_sized",)
MESH = json.loads((V3D / "meshes" / "index.json").read_text(encoding="utf-8"))["builds"]["p2_sized"]
BROWSER = next((b for b in BROWSERS if Path(b).exists()), None)
YS = (-2.4, -1.5, 0.0, 1.5, 2.4)
TOUCH_MM = 0.03  # the page's tables are good to 0.02 mm


def whole_bolt(xr: float):
    """Side view of the 250 gr bolt with its rear face at xr, on the drawn rest line (small_movers' own stops at 120 mm)."""
    d = json.loads((REPO / "px2_twin/sims/bolt/bolts_v1.json").read_text(encoding="utf-8"))
    n = next(b["length_mm"] for b in d["designs"] if b["id"] == "B250")
    h, t, r, p = d["tang"]["height_mm"] / 2, d["tang"]["length_mm"], d["shaft"]["od_mm"] / 2, d["point"]["length_mm"]
    g = unary_union([box(0, -h, t, h), box(t, -r, n - p, r), Polygon([(n - p, -r), (n, 0), (n - p, r)])])
    a, b = sm.BOLT_LINE
    return affinity.translate(affinity.rotate(g, math.degrees(math.atan(b)), origin=(0, 0)), xr, a + b * xr)


def overlap(G: sm.Geo, nodes, xz, bolt_x: float) -> float:
    """Deepest overlap of the carriage's sections, moved by the drawn matrix, and the drawn 250 gr bolt's, nock to tip."""
    b = whole_bolt(bolt_x)
    return max((sm.depth(affinity.affine_transform(G.section(n, y), xz), b) for n in nodes for y in YS
                if not G.section(n, y).is_empty), default=0.0)


def test_the_outline_is_the_served_meshs():
    assert json.loads(rule.DATA.read_text(encoding="utf-8"))["mesh"] == MESH, "checks/bolt_carriage.py --mesh " + MESH
    assert bc.same(bc.build(MESH), json.loads(rule.DATA.read_text(encoding="utf-8")))


def test_the_bolts_line_and_width_are_the_drawn_ones():
    from px2_twin.sims.bolt.design import load_designs

    d = load_designs()
    v = d["vanes"]
    assert (rule.AXIS_Z0, rule.AXIS_SLOPE) == sm.BOLT_LINE
    reach = (d["shaft"]["od_mm"] / 2 + v["height_mm"]) * 0.8660254 + v["thickness_mm"] / 4
    assert rule.HALF_WIDTH_MM == pytest.approx(reach, abs=0.06)


JS = r"""(async () => {
  const S = PX2V.S, A = S.anim, rows = [], n0 = A.rigid.carriage.nodes[0].mesh;
  const row = (m) => [0, 1, 2, 3].flatMap((i) => [0, 1, 2, 3].map((j) => m.elements[4 * j + i]));
  const grab = (o) => { n0.updateWorldMatrix(true, false); rows.push({ ...o, m: row(n0.matrixWorld), bolt: S.shot?.drawnBoltX() ?? null }); };
  const s = S.payload.samples;
  for (let i = 0; i < s.length; i++) if (['draw', 'latch', 'stow', 'trigger_pull', 'release'].includes(s[i].phase))
    for (const w of [0, 0.25, 0.5, 0.75]) if (i + 1 < s.length) {
      PX2V.setU(s[i].u + w * (s[i + 1].u - s[i].u)); grab({ tag: `${s[i].phase}.${s[i].segment}`, lever: -s[i].poses.lever.angle_deg });
    }
  return rows; })()"""

PLAY_JS = r"""(async () => {
  const t = PX2V.toy, S = PX2V.S, rows = [], out = {}, n0 = S.anim.rigid.carriage.nodes[0].mesh; t.pause(true); t.queueDraw(true);
  const row = (m) => [0, 1, 2, 3].flatMap((i) => [0, 1, 2, 3].map((j) => m.elements[4 * j + i]));
  const x = () => t.state().parts.lever.x;
  const grab = (tag) => { n0.updateWorldMatrix(true, false); rows.push({ tag, lever: x(), m: row(n0.matrixWorld), bolt: S.shot?.drawnBoltX() ?? null }); };
  const go = (deg, tag) => { const a = x(); for (let k = 1; k <= 60; k++) { t.target('lever', a + (deg - a) * k / 60); t.step(100); if (k % 4 === 0) { t.frame(1 / 60); grab(tag); } } t.step(2000); t.frame(1 / 60); t.frame(0.2); grab(tag); };
  const see = () => ({ lever: x(), say: t.say ? t.say() : null, F: t.state().parts.lever.tau });
  t.reset('cocked'); t.frame(0); t.selectBolt(250); out.on = t.loadBolt(true);   // slid in, as the button does
  t.grab('lever'); t.step(1); go(60, 'pull, bolt on'); out.stopped = see();
  t.release('lever'); t.step(200); t.frame(1 / 60); t.frame(0.2); out.released = see();
  t.grab('lever'); t.step(1); go(60, 'pull again'); out.off = t.loadBolt(); t.step(1);
  go(60, 'pull, bolt off'); out.free = see(); out.refused = t.loadBolt(); out.rule = t.loadRule();
  go(20, 'at 20'); out.at20 = { ok: t.loadBolt(), rule: t.loadRule() };
  document.getElementById('toy-load-mark').click(); out.note = t.note().text;
  go(5, 'home'); t.release('lever'); t.step(100); out.home = t.loadBolt(); t.frame(1 / 60); grab('home, bolt on');
  out.replay = t.replaySession ? t.replaySession(t.session()) : null;
  t.reset('rest'); t.frame(0); return Object.assign(out, { rows }); })()"""


@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless test")
def test_bolt_and_carriage_never_overlap_on_the_page(twin_server):
    G = sm.Geo(MESH)
    nodes = G.map["parts"]["carriage"]["nodes"]
    hb, got = Headless(BROWSER, 1600, 1000, gpu_flags("--no-proxy-server"), QUIET_FLAGS, tag="px2boltcar_"), {}
    try:
        for mode, q, js in (("timeline", "", JS), ("Play", "&play=1", PLAY_JS)):
            c = hb.page()
            c.call("Page.enable")
            c.call("Runtime.enable")
            c.keep_visible()
            c.goto(f"{twin_server}/web/3d/ws_v/a/index.html?build=p2_sized&nodense=1&shadows=0{q}")
            c.wait("document.body && document.body.dataset.vaReady === '1' && window.PX2V && PX2V.ready" + (" && PX2V.toy && PX2V.toy.on" if q else ""), 900)
            got[mode] = c.js_drained(js)
    finally:
        hb.close()
    out = REPO / "audit_out"
    out.mkdir(exist_ok=True)
    (out / "bolt_carriage_page.json").write_text(json.dumps(got), encoding="utf-8", newline="\n")
    for mode, rows in (("timeline", got["timeline"]), ("Play", got["Play"]["rows"])):
        on = [r for r in rows if r["bolt"] is not None]
        assert len(on) >= 10, mode
        bad = [(r["tag"], round(r["lever"], 2), round(d, 3)) for r in on if (d := overlap(G, nodes, sm._xz(r["m"]), r["bolt"])) > TOUCH_MM]
        assert not bad, (mode, bad[:5])
    t = got["timeline"]
    first = next(i for i, r in enumerate(t) if r["bolt"] is not None)
    assert t[first]["tag"] == "stow.tilt" and t[first]["lever"] < 11, t[first]["lever"]  # it was 28 deg
    assert overlap(G, nodes, sm._xz(t[first - 20]["m"]), t[first]["bolt"]) > 2  # the check sees the carriage there
    p = got["Play"]
    assert p["on"] and p["stopped"]["lever"] == pytest.approx(p["rule"]["boltDeg"], abs=1e-6)
    assert 10 < p["rule"]["boltDeg"] < 11
    assert "The bolt is in the carriage's way" in p["stopped"]["say"] and p["released"]["say"] is None
    assert p["off"] and p["free"]["lever"] > 55 and p["refused"] is False and p["at20"]["ok"] is False and p["home"]
    assert "bolt's place" in p["note"]
    assert p["replay"]["lever"] is None and p["replay"]["trigger"] is None, p["replay"]
