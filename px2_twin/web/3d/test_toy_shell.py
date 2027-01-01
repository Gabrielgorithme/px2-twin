"""TOY-SHELL (Play mode, step 2, Gabriel 12-14): the mode's shell.

- toy/core.js has no DOM and no three.js, advances only by step(n), replays its event list bit for bit; the bare page
  toy/core_test.html runs it headless in under 30 s.
- Without ?play=1 nothing changes: no toy file requested, no toy element, PX2V's API the same (Play only adds).
- With ?play=1 the timeline row is replaced by a strip of the same height; the lever is dragged with mouse and touch
  (orbit suspended during the drag, restored after); lever, midarm and carriage follow the linkage; the bow does not
  move; the live sample validates against the cycle contract's JSON schema; the drawn lever, midarm and carriage at 10
  angles equal cycle.place_rigid of the live poses within 1e-6 mm, and those poses equal the sims' own closure
  (toy_pack.lever_joint / the stow table) computed here; leaving Play restores the timeline at its u.
Every reference is computed in the test from the page's own inputs (the build's toy pack): no number pinned.
"""

from __future__ import annotations

import json
import math
import os
import re
import sys
import time
import urllib.request
from pathlib import Path

import pytest

V3D = Path(__file__).resolve().parent
REPO = V3D.parents[2]
TOY = V3D / "toy"
sys.path.insert(0, str(V3D / "checks"))
from browser_flags import gpu_flags  # noqa: E402
from browser_life import Headless  # noqa: E402
from render_checks import BROWSERS, QUIET_FLAGS  # noqa: E402

BROWSER = os.environ.get("PX2_BROWSER") or next((b for b in BROWSERS if Path(b).exists()), None)
GPU = gpu_flags("--no-proxy-server")  # PX2_WEBGL: the graphics card, SwiftShader where there is none
PAGE = "/web/3d/ws_v/a/index.html?build=p2_sized&nodense=1&shadows=0"
PAGE_BUILDS = ("p2_sized",)  # conftest: the page's answer is solved first; without it the first-use test's server bakes cocking itself
READY = "document.body && document.body.dataset.vaReady === '1' && window.PX2V && PX2V.ready"
TOL_MM = 1e-6


def _browser(tag: str) -> Headless:
    return Headless(BROWSER, 1600, 1000, GPU, QUIET_FLAGS, tag=tag)


# ---------------------------------------------------------------------------------------------- static
def test_core_has_no_dom_or_three():
    src = (TOY / "core.js").read_text(encoding="utf-8")
    code = "\n".join(re.sub(r"//.*", "", ln) for ln in src.splitlines())
    assert not re.search(r"^\s*import\b|\bimport\(", code, re.M), "core.js imports nothing"
    for word in ("document", "window", "THREE", "requestAnimationFrame", "performance", "Date", "Math.random"):
        assert not re.search(rf"\b{re.escape(word)}\b", code), f"core.js uses {word}"
    # the linkage and the live sample are pure too (no DOM, no three.js)
    for f in ("linkage.js", "live_sample.js"):
        s = (TOY / f).read_text(encoding="utf-8")
        assert "three" not in re.sub(r"//.*", "", s) and "document" not in re.sub(r"//.*", "", s), f


def test_default_page_names_no_toy_file():
    """The default page's own files import no toy module statically (the only way in is a dynamic import in Play)."""
    for f in ("viewer.js", "ws/workstation.js", "ws_v/a/a.js"):
        s = (V3D / f).read_text(encoding="utf-8")
        assert not re.search(r"""^\s*import\s[^;]*["'][^"']*toy/""", s, re.M), f
    v = (V3D / "viewer.js").read_text(encoding="utf-8")
    assert v.count('import("./toy/mode.js")') == 1
    assert "play" not in v[v.index("const PRESERVE_BUFFER_FLAGS"):v.index("const PRESERVE_BUFFER =")]


# ---------------------------------------------------------------------------------------------- browser
@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless test")
def test_core_test_page_headless(twin_server):
    hb = _browser("px2toy_")
    try:
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        t0 = time.time()
        c.goto(f"{twin_server}/web/3d/toy/core_test.html")
        c.wait("document.body && document.body.dataset.done === '1'", 30)
        wall = time.time() - t0
        r = json.loads(c.js("document.getElementById('result').textContent"))
        mods = c.js("performance.getEntriesByType('resource').map(e => e.name)")
    finally:
        hb.close()
    assert wall < 30, wall
    assert not any("three" in m or "viewer" in m for m in mods), mods  # the page loads the core alone
    assert r["checks"]["chunking"] is None, r["checks"]
    assert r["checks"]["replay"] is None and r["checks"]["replay_happened"] is None, r["checks"]
    assert r["checks"]["perturbed_differs"] is True
    assert r["t_exact"] and r["inside_stops"] and r["past_refused"], r
    assert r["ramp"]["lands"] and r["ramp"]["monotone"], r["ramp"]
    assert r["reached"]["max"] == pytest.approx(139.68853810244684, abs=0) or r["reached"]["max"] <= 139.68853810244684
    assert "rear" in ",".join(r["stop_events"]) and "stow" in ",".join(r["stop_events"]), r["stop_events"]
    assert r["pass"] is True


def _place_rigid(pose: dict, pts):
    from px2_twin.core.cycle import RigidPose, place_rigid

    rp = RigidPose(origin_B=pose["origin_B"], axis_B=pose["axis_B"], angle_deg=pose["angle_deg"], source=pose["source"])
    return place_rigid(rp, pts, "XZ")


def _apply(m16, p):
    """three.js Matrix4.elements (column-major) applied to point p."""
    e = m16
    x, y, z = p
    return (e[0] * x + e[4] * y + e[8] * z + e[12], e[1] * x + e[5] * y + e[9] * z + e[13], e[2] * x + e[6] * y + e[10] * z + e[14])


@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless test")
def test_default_unchanged_and_play_mode(twin_server):
    import jsonschema
    from px2_twin.twin import toy_pack

    hb = _browser("px2toy_")
    try:
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.keep_visible()
        # ------------------------------------------------------------ 1. without the flag nothing changes
        c.goto(f"{twin_server}{PAGE}")
        c.wait(READY, 300)
        off = c.js("""(() => ({
            res: performance.getEntriesByType('resource').map(e => e.name),
            toyEls: document.querySelectorAll('[id^="toy"], [class*="toy"]').length,
            keys: Object.keys(PX2V).sort(),
            rowShown: getComputedStyle(document.querySelector('footer.timeline .ws-tl-row')).display !== 'none',
            link: !!document.getElementById('va-play-link'),
            animPayloadIsTimeline: PX2V.anim.payload === PX2V.S.payload,
            play: document.body.dataset.play || null }))()""")
        # Gabriel 12-20 ~21:00 ("Can't it start calculating the play mode in the background before I activate it"): the
        # idle warm-up may import Play's code and ask for its table packs; nothing else of Play (no shot pack, no DOM)
        assert not [u for u in off["res"] if "toy_pack" in u and "part=shot" in u], off["res"]
        assert off["toyEls"] == 0 and off["play"] is None and off["rowShown"] and off["link"]
        assert off["animPayloadIsTimeline"]
        assert not [k for k in off["keys"] if re.search(r"toy|live|^play$", k, re.I)], off["keys"]
        for k in ("setU", "setSample", "sampleIndex", "uOfFrame", "playback", "anim", "draw"):
            assert k in off["keys"], k

        # ------------------------------------------------------------ 2. Play from the More > Modes link, in place
        u_before = c.js("PX2V.setU(0.3), PX2V.S.u")
        c.js("document.getElementById('va-play-link').click()")
        c.wait("window.PX2V.toy && PX2V.toy.on", 120)
        on = c.js("""(() => ({
            keys: Object.keys(PX2V).sort(),
            rowShown: getComputedStyle(document.querySelector('footer.timeline .ws-tl-row')).display !== 'none',
            strip: !!document.getElementById('toy-strip'), stripH: PX2V.toy.stripHeight(), rowH: PX2V.toy.rowHeight,
            text: document.getElementById('toy-strip').textContent,
            res: performance.getEntriesByType('resource').map(e => e.name) }))()""")
        assert sorted(set(on["keys"]) - {"toy", "applyLive"}) == off["keys"], "Play only adds PX2V.toy and applyLive"
        assert on["strip"] and not on["rowShown"]
        assert abs(on["stripH"] - on["rowH"]) < 0.5 and on["rowH"] > 20, (on["stripH"], on["rowH"])
        # TOY-LEVER (step 3): the bow and the forces are live now; the strip names the string's holder and the latch
        # (TOY-LATCH: the latch is live, open at rest)
        assert "string: brace" in on["text"] and "latch: open" in on["text"]
        assert [u for u in on["res"] if "/toy/mode.js" in u] and [u for u in on["res"] if "toy_pack" in u]

        # ------------------------------------------------------------ 3. drag the lever: mouse, then touch
        def grip_screen():
            # the drawn lever lags the core by up to a frame (200-400 ms under load): pick only once the drawn angle is
            # the state's and two frames have rendered it, so the point found is still on the lever at the press
            c.wait("PX2V.toy.placement() && Math.abs(PX2V.toy.placement().theta - PX2V.toy.state().parts.lever.x) < 1e-9", 20)
            c.js("new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => r(1))))")
            return c.js("""(() => {
                const t = PX2V.toy, L = t.linkage, s = t.state().parts.lever.x, a = -s * Math.PI / 180;
                const meshes = PX2V.anim.rigid.lever.nodes.map(p => p.mesh), cam = PX2V.camera;
                const r = PX2V.S.looks.renderer.domElement.getBoundingClientRect();
                // walk out along the lever's own line: the first radius whose screen point picks a lever node
                for (let R = L.grip; R > 20; R -= 4) for (const y of [0, 8, -8, 14, -14]) {
                  const v = meshes[0].position.clone().set(L.pivot[0] + R * Math.cos(a), y, L.pivot[1] + R * Math.sin(a)).project(cam);
                  const x = r.left + (v.x + 1) / 2 * r.width, yy = r.top + (1 - v.y) / 2 * r.height;
                  const hit = PX2V.pickAt(x, yy);
                  // and a pointer there reaches the view (no page element over it takes the press)
                  const el = document.elementFromPoint(x, yy), view = document.getElementById("view");
                  if (hit && PX2V.anim.rigid.lever.nodes.some(p => p.node === hit) && el && view.contains(el)) return [x, yy];
                }
                return null; })()""")

        def wait_moved(th, g, what):
            # on a miss, say what the toy saw: the grip point, the lever, the last events it logged
            # TOY-LEVER: a released lever flies on (snap-back, slow motion), so the test reads how far the hand took it
            # (PX2V.toy.reach(): extreme angles since the grab) instead of where it is after the release
            try:
                c.wait(f"PX2V.toy.state().parts.lever.held === false && PX2V.toy.reach().start === {th} && "
                       f"Math.max(PX2V.toy.reach().max - {th}, {th} - PX2V.toy.reach().min) > 1", 20)
            except TimeoutError:
                diag = c.js("({ lever: PX2V.toy.state().parts.lever, step: PX2V.toy.state().step, "
                            "log: PX2V.toy.events().log.slice(-12), vw: innerWidth, vh: innerHeight, "
                            f"at: (e => e && (e.id || e.tagName + '.' + e.className))(document.elementFromPoint({g[0]}, {g[1]})) }})")
                raise AssertionError(f"{what}: lever did not move from {th}; grip {g}; {json.dumps(diag)}") from None

        cam0 = c.js("PX2V.camera.position.toArray()")
        # TOY-LEVER: every gesture starts from rest (a released lever flies back on its own and may coast for a while in
        # slow motion; Reset is the strip's own teleport)
        rest = "(PX2V.toy.reset('rest'), PX2V.toy.state().parts.lever.x)"
        th0 = c.js(rest)
        g = grip_screen()
        assert g, "no screen point on the lever"
        print("TOY-SHELL mouse grip px:", g, "lever deg:", th0)
        c.mouse("mouseMoved", g[0], g[1])
        c.mouse("mousePressed", g[0], g[1], 1, "left")
        held = c.js("({ orbit: PX2V.controls.enabled })")
        for k in range(1, 13):
            c.mouse("mouseMoved", g[0] - 18 * k, g[1] + 10 * k, 1, "left")
            time.sleep(0.03)
        c.mouse("mouseReleased", g[0] - 216, g[1] + 120, 0, "left")
        wait_moved(th0, g, "mouse")
        after_mouse = c.js("({ x: PX2V.toy.state().parts.lever.x, orbit: PX2V.controls.enabled, cam: PX2V.camera.position.toArray(), sel: PX2V.S.selected || null })")
        assert held["orbit"] is False, "orbit suspended during the drag"
        assert after_mouse["orbit"] is True, "orbit restored after"
        assert max(abs(a - b) for a, b in zip(after_mouse["cam"], cam0)) < 1e-9, "the drag did not orbit the camera"
        assert after_mouse["sel"] is None, "the drag did not select"

        th1 = c.js(rest)
        g = grip_screen()
        assert g
        c.call("Input.dispatchTouchEvent", type="touchStart", touchPoints=[{"x": g[0], "y": g[1]}])
        for k in range(1, 13):
            # TOY-LEVER: from rest the lever can only go towards the rear stop (the other way is the stow stop)
            c.call("Input.dispatchTouchEvent", type="touchMove", touchPoints=[{"x": g[0] - 15 * k, "y": g[1] + 8 * k}])
            time.sleep(0.03)
        c.call("Input.dispatchTouchEvent", type="touchEnd", touchPoints=[])
        wait_moved(th1, g, "touch")
        after_touch = c.js("({ x: PX2V.toy.reach().max, orbit: PX2V.controls.enabled })")
        assert after_touch["orbit"] is True

        # a quick flick (press, one move, release with no wait: likely inside one frame) still moves the lever
        th2 = c.js(rest)
        g = grip_screen()
        assert g
        c.call("Input.dispatchTouchEvent", type="touchStart", touchPoints=[{"x": g[0], "y": g[1]}])
        c.call("Input.dispatchTouchEvent", type="touchMove", touchPoints=[{"x": g[0] - 120, "y": g[1] + 64}])
        c.call("Input.dispatchTouchEvent", type="touchEnd", touchPoints=[])
        c.wait("PX2V.toy.state().parts.lever.held === false", 20)
        flick = c.js("PX2V.toy.reach()")
        assert max(flick["max"] - th2, th2 - flick["min"]) > 1, ("flick lost", th2, flick)

        # a whole gesture inside one task (press, moves, release: no frame between them, so the grab is still queued
        # at the release) is not lost: the hand acts for its one substep toward its last point (TOY-LEVER: then lets go,
        # and the lever moves on with the speed it was given)
        th3 = c.js(rest)
        g = grip_screen()
        assert g
        one = c.js(f"""(() => {{
            const h = PX2V.toy.state().parts.lever.x, el = document.elementFromPoint({g[0]}, {g[1]});
            const ev = (type, x, y) => el.dispatchEvent(new PointerEvent(type, {{ pointerId: 7, pointerType: "touch",
                isPrimary: true, button: 0, buttons: type === "pointerup" ? 0 : 1, clientX: x, clientY: y, bubbles: true }}));
            ev("pointerdown", {g[0]}, {g[1]});
            for (let k = 1; k <= 6; k++) ev("pointermove", {g[0]} - 20 * k, {g[1]} + 10 * k);
            ev("pointerup", {g[0]} - 120, {g[1]} + 60);
            const lv = PX2V.toy.state().parts.lever, log = PX2V.toy.events().log.slice(-3).map(e => e.kind);
            return {{ before: h, after: lv.x, w: lv.w, held: lv.held, log, orbit: PX2V.controls.enabled }};
        }})()""")
        assert one["before"] == th3 and one["orbit"] is True, one
        assert one["log"] == ["grab", "target", "release"] and one["w"] > 0 and one["after"] > th3, ("one-task gesture lost", one)
        c.wait("PX2V.toy.state().parts.lever.held === false", 20)  # the release is taken at the next step

        # the recorded session (mouse and touch events, step-stamped) replays to a bit-identical state
        assert c.js("PX2V.toy.replayCheck()") is None

        # ------------------------------------------------------------ 4. poses at 10 angles
        lever_m = c.js("JSON.parse(JSON.stringify(PX2V.toy.linkage))")
        base_shapes = c.js("JSON.parse(JSON.stringify(PX2V.S.payload.samples[0].shapes))")
        base_poses = c.js("JSON.parse(JSON.stringify(PX2V.S.payload.samples[0].poses))")
        base_tag = c.js("[PX2V.S.payload.samples[0].phase, PX2V.S.payload.samples[0].segment]")
        rows = c.js("""(() => {
            const L = PX2V.toy.linkage, out = [];
            const angles = [L.lo, 12.5, 20, 28.75, L.catchDeg + 0.5, 50, 75.25, 100, 125.5, L.hi];
            const node0 = (id) => PX2V.anim.rigid[id].nodes[0].mesh.matrix.elements.slice();
            for (const th of angles) {
              // TOY-LEVER: the lever is not where the hand's target is any more (it lags through the virtual hand):
              // toy.pose(th) puts it at th, held there, and draws it without a step
              PX2V.toy.pose(th);
              const st = PX2V.toy.state();
              const s = PX2V.toy.sample();
              out.push({ th, x: st.parts.lever.x, pl: PX2V.toy.placement(), poses: { lever: s.poses.lever, midarm: s.poses.midarm, carriage: s.poses.carriage },
                         cad: { lever: PX2V.anim.rigid.lever.cad, midarm: PX2V.anim.rigid.midarm.cad, carriage: PX2V.anim.rigid.carriage.cad },
                         M: { lever: node0('lever'), midarm: node0('midarm'), carriage: node0('carriage') },
                         animIdx: PX2V.anim.state.idx, sample: s });
            }
            return out; })()""")
        schema = json.loads((REPO / "docs" / "core" / "cycle_contract.schema.json").read_text(encoding="utf-8"))["sample"]
        pack = json.loads(c.js(f"fetch('/api/twin/toy_pack?build=p2_sized&part=cocking').then(r => r.text())"))

        # a timeline call while in Play (a key stepping the timeline) is drawn over by the live sample at the next frame
        c.js("PX2V.setU(0.6)")
        c.wait("PX2V.anim.state.idx === 0 && PX2V.anim.payload === PX2V.toy.live.payload", 20)

        # ------------------------------------------------------------ 5. leave: the timeline at its u
        c.js("PX2V.toy.leave()")
        back = c.js("""(() => ({ u: PX2V.S.u, strip: !!document.getElementById('toy-strip'),
            rowShown: getComputedStyle(document.querySelector('footer.timeline .ws-tl-row')).display !== 'none',
            animPayloadIsTimeline: PX2V.anim.payload === PX2V.S.payload, orbit: PX2V.controls.enabled }))()""")
        errors = c.js("PX2V.S.consoleErrors.slice()")
    finally:
        hb.close()

    assert back["u"] == u_before and not back["strip"] and back["rowShown"] and back["animPayloadIsTimeline"] and back["orbit"]
    assert errors == [], errors

    lv = pack["manifest"]["lever"]
    assert lever_m["lo"] == lv["stowed_deg"] and lever_m["hi"] == lv["rear_stop_deg"]
    stow = pack["tables"]["stow"]
    st_x, st_th, st_tilt = stow["x"]["values"], stow["columns"]["lever_deg"]["values"], stow["columns"]["carriage_tilt_deg"]["values"]
    order = sorted(range(len(st_th)), key=lambda i: st_th[i])
    piv = lv["pivot_B"]
    R, L, grip = lv["crank_mm"], lv["midarm_mm"], lv["grip_radius_mm"]
    worst = {"lever": 0.0, "midarm": 0.0, "carriage": 0.0, "closure": 0.0, "drawn": 0.0}
    ranges = set()
    for r in rows:
        assert r["x"] == r["th"], "the lever is where toy.pose put it"
        assert r["animIdx"] == 0, "the Animator drew the live sample (index 0)"
        jsonschema.validate(r["sample"], schema)
        if r["pl"]["range"] == "stow":  # TOY-LEVER: on the hooks the bow follows the cocking table (test_toy_lever.py)
            assert r["sample"]["shapes"] == {k: {**v, "basis": "held", "source": r["sample"]["shapes"][k]["source"]} for k, v in base_shapes.items() if not k.startswith("carriage_bushing_")}, "the bow does not move off the hooks"
        th = r["th"]
        P = r["poses"]
        # lever: place_rigid of the live pose at the crank and grip radii = pivot + radius at contract angle -theta
        a = math.radians(-th)
        got = _place_rigid(P["lever"], [(R, 0.0), (grip, 0.0)])
        want = [(piv[0] + R * math.cos(a), 0.0, piv[1] + R * math.sin(a)), (piv[0] + grip * math.cos(a), 0.0, piv[1] + grip * math.sin(a))]
        worst["lever"] = max(worst["lever"], *(math.dist(g_, w_) for g_, w_ in zip(got, want)))
        J = want[0]
        # carriage / midarm against the sims' closure, computed here
        if r["pl"]["range"] == "straight":
            xR = r["pl"]["xR"]
            cl = toy_pack.lever_closure(lv, xR)  # the sims' closure from the rear pin the page found
            worst["closure"] = max(worst["closure"], abs(cl["lever_deg"] - th) * math.radians(1) * R, math.dist((cl["J"][0], 0, cl["J"][1]), J))
            tilt, q = 0.0, (xR + lv["qx_mm"], lv["zR_mm"] + lv["qz_mm"])
        else:
            xs = [st_x[i] for i in order]
            ts = [st_th[i] for i in order]
            tl = [st_tilt[i] for i in order]
            k = max(i for i in range(len(ts) - 1) if ts[i] <= th) if th > ts[0] else 0
            f = (th - ts[k]) / (ts[k + 1] - ts[k])
            xR, tilt = xs[k] + f * (xs[k + 1] - xs[k]), tl[k] + f * (tl[k + 1] - tl[k])
            c_, s_ = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
            q = (xR + lv["qx_mm"] * c_ - lv["qz_mm"] * s_, lv["zR_mm"] + lv["qx_mm"] * s_ + lv["qz_mm"] * c_)
        ranges.add(r["pl"]["range"])
        got_m = _place_rigid(P["midarm"], [(0.0, 0.0), (math.dist((J[0], J[2]), q), 0.0)])
        worst["midarm"] = max(worst["midarm"], math.dist(got_m[0], J), math.dist(got_m[1], (q[0], 0.0, q[1])))
        got_c = _place_rigid(P["carriage"], [(0.0, 0.0), (30.0, 10.0)])
        cc, ss = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
        want_c = [(xR, 0.0, lv["zR_mm"]), (xR + 30 * cc - 10 * ss, 0.0, lv["zR_mm"] + 30 * ss + 10 * cc)]
        worst["carriage"] = max(worst["carriage"], *(math.dist(g_, w_) for g_, w_ in zip(got_c, want_c)))
        # what is drawn: the mesh matrix moves a CAD-pose point to place_rigid of the live pose
        for pid, ref in (("lever", [(R, 0.0), (grip, 0.0)]), ("midarm", [(0.0, 0.0), (L, 0.0)]), ("carriage", [(0.0, 0.0), (30.0, 10.0)])):
            at_cad = _place_rigid({**r["cad"][pid], "source": "cad"}, ref)
            drawn = [_apply(r["M"][pid], p) for p in at_cad]
            live = _place_rigid(P[pid], ref)
            worst["drawn"] = max(worst["drawn"], *(math.dist(d_, l_) for d_, l_ in zip(drawn, live)))
    assert ranges == {"straight", "stow"}, ranges
    # at the stow stop Play's linkage puts lever, midarm and carriage where the timeline's rest sample has them
    # (stow_kinematics' stowed pose, the same convention and sign): model against model, at the same state
    assert base_tag == ["return", "rest"], base_tag
    r0 = rows[0]
    assert r0["th"] == lever_m["lo"]
    for pid, ref in (("lever", [(R, 0.0), (grip, 0.0)]), ("midarm", [(0.0, 0.0), (L, 0.0)]), ("carriage", [(0.0, 0.0), (30.0, 10.0)])):
        a_ = _place_rigid(r0["poses"][pid], ref)
        b_ = _place_rigid(base_poses[pid], ref)
        worst["rest_vs_timeline"] = max(worst.get("rest_vs_timeline", 0.0), *(math.dist(x_, y_) for x_, y_ in zip(a_, b_)))
    print("TOY-SHELL worst (mm):", json.dumps(worst), "| strip/row px:", on["stripH"], on["rowH"],
          "| lever deg: start", th0, "mouse", th1, "touch", after_touch["x"], "flick", th3, "one-task", one["after"])
    assert all(v < TOL_MM for v in worst.values()), worst  # rest_vs_timeline: far inside T-state (0.1 %, floor 0.02 mm)


# ---------------------------------------------------------------------------------------------- TOY-PLAY-FIX
# The lever pack (~14 min cold) is baked once per build in a child process (px2_twin/api/toy_bake.py); the requests
# get 202 meanwhile. The real bake does not fit a test: its stand-in (checks/fake_toy_bake.py) keeps one core busy for
# FAKE_BAKE_S seconds, as the real one does, then writes a pack the real bake wrote.
FAKE = V3D / "checks" / "fake_toy_bake.py"


def _real_lever_pack(build: str = "p2_sized", part: str = "lever"):
    """The current build's pack (lever by default) if the real bake wrote it, else the newest one of this build; only
    a pack of the part's current model version (toy_pack.PART_VERSIONS: an older one is re-baked when read, so a fake
    bake serving it would never be served)."""
    import px2_twin.toy.toy_trigger  # noqa: F401  (registers the trigger's part version)
    from px2_twin.twin.build import CACHE_DIR
    from px2_twin.twin.toy_pack import PART_VERSIONS, pack_path

    def current(q: Path) -> bool:
        pv = PART_VERSIONS.get(part)
        return pv is None or json.loads(q.read_text(encoding="utf-8"))["manifest"].get(f"{part}_part_version") == pv

    p, _ = pack_path(build, part)
    if p.exists() and current(p):
        return p
    olds = sorted(CACHE_DIR.glob(f"{build}_*_toy_{part}_*.json"), key=lambda q: q.stat().st_mtime, reverse=True)
    return next((q for q in olds if current(q)), None)


def _fake_env(tmp: Path, src: Path, bake_s: float) -> dict[str, str]:
    return {"PX2_TOY_BAKE_CHILD": json.dumps([sys.executable, str(FAKE)]), "FAKE_BAKE_S": str(bake_s),
            "FAKE_BAKE_SRC": str(src), "FAKE_BAKE_COUNT": str(tmp / "bakes.txt")}


def test_lever_pack_baked_once_in_background(tmp_path, monkeypatch):
    """From an empty cache: the first request answers 202 'baking' at once and starts the bake; six more (Play clicks)
    during the bake start nothing; once the child has written the pack it is served, byte for byte the baked one."""
    from concurrent.futures import ThreadPoolExecutor

    from fastapi.testclient import TestClient

    from px2_twin.api import server, toy_bake
    from px2_twin.twin import toy_pack

    src = _real_lever_pack()
    if src is None:
        pytest.skip("no lever pack baked on this machine yet")
    target = tmp_path / "p2_sized_test_toy_lever_1.0.0.json"
    real_pp = toy_pack.pack_path
    monkeypatch.setattr(toy_pack, "pack_path", lambda n, p: (target, "test-key") if p == "lever" else real_pp(n, p))
    for k, v in _fake_env(tmp_path, src, 8.0).items():
        monkeypatch.setenv(k, v)
    baker = toy_bake.ToyBaker()
    monkeypatch.setattr(toy_bake, "BAKER", baker)
    client = TestClient(server.app)  # no lifespan: nothing warms by itself
    url = "/api/twin/toy_pack?build=p2_sized&part=lever"
    try:
        t0 = time.perf_counter()
        r1 = client.get(url)
        first_s = time.perf_counter() - t0
        assert r1.status_code == 202 and r1.json()["status"] == "baking", r1.text
        assert first_s < 5.0, first_s
        with ThreadPoolExecutor(6) as ex:
            more = list(ex.map(lambda _: client.get(url), range(6)))
        assert all(r.status_code == 202 and r.json()["status"] == "baking" for r in more), [r.text for r in more]
        t_end = time.time() + 120
        while True:
            r = client.get(url)
            if r.status_code != 202 or time.time() > t_end:
                break
            time.sleep(0.5)
        assert r.status_code == 200, r.text
        assert r.json() == json.loads(src.read_text(encoding="utf-8"))
        assert baker.started == 1
        assert len((tmp_path / "bakes.txt").read_text(encoding="utf-8").splitlines()) == 1
        assert not target.with_name(target.name + ".baking").exists()  # the lock went with the bake
        print(f"TOY-PLAY-FIX first answer {first_s * 1e3:.0f} ms, 1 bake for 7 requests")
    finally:
        baker.stop()


def test_dependent_pack_waits_for_its_dependency(tmp_path, monkeypatch):
    """Merge with TOY-TRIG (12-18): the latch pack's bake reads the cocking pack. A latch request on an empty cache
    starts the cocking bake only (202, waiting_for cocking), more requests start nothing, then the latch's own bake
    runs once: two bakes in all, each pack served as baked."""
    from fastapi.testclient import TestClient

    from px2_twin.api import server, toy_bake
    from px2_twin.twin import toy_pack

    srcs = {p: _real_lever_pack(part=p) for p in ("cocking", "latch")}
    if None in srcs.values():
        pytest.skip("no cocking/latch pack baked on this machine yet")
    monkeypatch.setattr(toy_pack, "pack_path", lambda n, p: (tmp_path / f"p2_sized_dep_toy_{p}_1.0.0.json", "test-key"))
    for k, v in _fake_env(tmp_path, srcs["cocking"], 3.0).items():
        monkeypatch.setenv(k, v)
    monkeypatch.setenv("FAKE_BAKE_SRCS", json.dumps({p: str(q) for p, q in srcs.items()}))
    baker = toy_bake.ToyBaker()
    monkeypatch.setattr(toy_bake, "BAKER", baker)
    client = TestClient(server.app)
    url = "/api/twin/toy_pack?build=p2_sized&part=latch"
    try:
        r1 = client.get(url)
        assert r1.status_code == 202 and r1.json().get("waiting_for") == "cocking", r1.text
        assert [client.get(url).status_code for _ in range(3)] == [202] * 3 and baker.started == 1
        t_end = time.time() + 120
        while (r := client.get(url)).status_code == 202 and time.time() < t_end:
            time.sleep(0.5)
        assert r.status_code == 200 and r.json() == json.loads(srcs["latch"].read_text(encoding="utf-8")), r.text[:300]
        lines = (tmp_path / "bakes.txt").read_text(encoding="utf-8").splitlines()
        assert [ln.split()[1] for ln in lines] == ["cocking", "latch"] and baker.started == 2, lines
    finally:
        baker.stop()


def test_toy_warm_starts_the_lever_bake_once(tmp_path, monkeypatch):
    """At server start the lever pack is baked once the twin build is warm (BAKER.warm_after), once."""
    from px2_twin.api import toy_bake
    from px2_twin.twin import toy_pack

    src = _real_lever_pack()
    if src is None:
        pytest.skip("no lever pack baked on this machine yet")
    target = tmp_path / "p2_sized_warm_toy_lever_1.0.0.json"
    monkeypatch.setattr(toy_pack, "pack_path", lambda n, p: (target, "test-key"))
    monkeypatch.setattr(toy_bake, "BACKGROUND_PARTS", ("lever",))  # the lever's bake alone (the others: first-use test)
    for k, v in _fake_env(tmp_path, src, 1.0).items():
        monkeypatch.setenv(k, v)

    class Svc:
        n = 0

        def state(self, name):
            self.n += 1
            return "warming" if self.n < 3 else "ready"

    baker = toy_bake.ToyBaker()
    try:
        baker.warm_after(Svc(), "p2_sized", poll_s=0.05)
        t_end = time.time() + 60
        while not target.exists() and time.time() < t_end:
            time.sleep(0.2)
        assert target.exists() and baker.started == 1
        assert baker.ensure("p2_sized", "lever")["status"] == "ready" and baker.started == 1
    finally:
        baker.stop()


def test_bake_yields_to_twin_warm_ups(tmp_path, monkeypatch):
    """Rework 12-17: the twin's build warm-ups come first. The warm-up bake waits until no build has warmed for
    quiet_s; a bake running when a build starts to warm is suspended (its whole process tree) and resumed after."""
    from px2_twin.api import toy_bake
    from px2_twin.twin import toy_pack

    src = _real_lever_pack()
    if src is None:
        pytest.skip("no lever pack baked on this machine yet")
    target = tmp_path / "p2_sized_pause_toy_lever_1.0.0.json"
    monkeypatch.setattr(toy_pack, "pack_path", lambda n, p: (target, "test-key"))
    monkeypatch.setattr(toy_bake, "BACKGROUND_PARTS", ("lever",))
    for k, v in _fake_env(tmp_path, src, 6.0).items():
        monkeypatch.setenv(k, v)

    class Svc:  # p2_sized ready; p2_pick warming while ``busy`` is set
        busy = True
        _threads = {"p2_sized": None, "p2_pick": None}

        def state(self, name):
            return "warming" if (name == "p2_pick" and self.busy) else "ready"

    svc = Svc()
    baker = toy_bake.ToyBaker()
    try:
        baker.warm_after(svc, "p2_sized", poll_s=0.05, quiet_s=0.5)
        time.sleep(2.0)
        assert baker.started == 0, "no warm-up bake while a build warms"
        svc.busy = False
        t_end = time.time() + 30
        while baker.started == 0 and time.time() < t_end:
            time.sleep(0.05)
        assert baker.started == 1
        time.sleep(1.0)
        svc.busy = True  # a page asks for another build while the bake runs
        t_end = time.time() + 10
        while not baker.ensure("p2_sized", "lever").get("paused") and time.time() < t_end:
            time.sleep(0.1)
        st = baker.ensure("p2_sized", "lever")
        assert st["status"] == "baking" and "p2_pick" in st.get("paused", ""), st
        assert toy_bake._tree(baker._jobs[("p2_sized", "lever")]["proc"].pid)  # (Windows reports a suspended
        time.sleep(8.0)  # process as running: the proof is that in 8 s, longer than the 6 s bake, it writes nothing)
        assert not target.exists()
        svc.busy = False
        t_end = time.time() + 60
        while not target.exists() and time.time() < t_end:
            time.sleep(0.2)
        assert target.exists() and baker.started == 1 and baker.pauses == 1
        print("TOY-PLAY-FIX bake paused once for a build warm-up, resumed, pack written")
    finally:
        baker.stop()


@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless test")
def test_play_first_use_from_empty_toy_cache(twin_server, tmp_path):
    """The real first-use path: a server whose toy cache is empty (its build cache holds the build, no toy pack).
    A Play click shows 'Play: preparing…' at once, a second click starts nothing more, the other twin endpoints keep
    answering during the bake (timed), Play is on after the one bake, and the lever angle is finite."""
    import socket
    import shutil
    import subprocess
    import urllib.request

    from headless_dump import kill_tree, wait_build

    from px2_twin.twin.build import CACHE_DIR
    from px2_twin.twin.toy_pack import pack_path

    src = _real_lever_pack()
    if src is None:
        pytest.skip("no lever pack baked on this machine yet")
    _, key = pack_path("p2_sized", "lever")
    cache = tmp_path / "cache"
    cache.mkdir()
    for f in CACHE_DIR.glob(f"p2_sized_{key[:24]}*"):  # the build (warmed by the shared server), not its toy packs
        if "_toy_" not in f.name and f.is_file():
            shutil.copy2(f, cache / f.name)
    built = [f for f in CACHE_DIR.glob(f"p2_sized_{key[:24]}*") if f.suffix == ".json"]
    if built and (CACHE_DIR / "answers").is_dir():  # the build's timeline answers (computed since the build was)
        (cache / "answers").mkdir()
        t_build = min(f.stat().st_mtime for f in built)
        for f in (CACHE_DIR / "answers").glob("p2_sized_*.json"):
            if f.stat().st_mtime >= t_build:
                shutil.copy2(f, cache / "answers" / f.name)
    assert not list(cache.glob("*_toy_*")), "the toy cache starts empty"
    bake_s = 25.0
    parts = ("cocking", "lever", "latch", "trigger", "trigger_loads")  # every pack Play loads bakes in the background
    srcs = {p: _real_lever_pack(part=p) for p in parts}
    if None in srcs.values():
        pytest.skip(f"no real pack of {[p for p, q in srcs.items() if q is None]} on this machine yet")
    env = {**os.environ, "PX2_TWIN_CACHE_DIR": str(cache), "PX2_TOY_WARM": "0", **_fake_env(tmp_path, src, bake_s),
           "FAKE_BAKE_SRCS": json.dumps({p: str(q) for p, q in srcs.items()})}
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    base = f"http://127.0.0.1:{port}"
    srv = subprocess.Popen([sys.executable, "-m", "uvicorn", "px2_twin.api.server:app", "--host", "127.0.0.1",
                            "--port", str(port)], cwd=str(REPO), env=env, stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL)

    def timed(path):
        t0 = time.perf_counter()
        with urllib.request.urlopen(f"{base}{path}", timeout=60) as r:
            r.read()
            return r.status, time.perf_counter() - t0

    hb = None
    try:
        wait_build(base, "p2_sized", 600, srv)
        hb = _browser("px2toyfu_")
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.keep_visible()
        c.goto(f"{base}{PAGE}")
        c.wait(READY, 300)
        assert c.js("document.getElementById('toy-preparing') === null")  # nothing before a click
        link = c.js("(() => { const a = document.getElementById('va-play-link'); return { text: a.textContent, title: a.title }; })()")
        assert link["text"] == "Play: drag the lever" and "drag the cocking lever" in link["title"], link
        assert "step 2" not in link["title"]
        # the endpoints once before the bake (a first call computes and keeps the answer): the baseline
        base_t = {name: timed(f"/api/twin/{name}?build=p2_sized")[1] for name in ("mechanism_geometry", "latch_geometry")}
        t_click = time.time()
        msg0 = c.js("""(() => { const a = document.getElementById('va-play-link'); a.click(); a.click();
            const m = document.getElementById('toy-preparing'); return m ? m.textContent : null; })()""")
        assert msg0 == "Play: preparing…", msg0
        c.wait("(document.getElementById('toy-preparing')?.textContent || '').includes('baking the') && (document.getElementById('toy-preparing')?.textContent || '').includes('lever')", 120)
        # during the bake: a third request starts nothing, and the other endpoints answer
        with urllib.request.urlopen(f"{base}/api/twin/toy_pack?build=p2_sized&part=lever", timeout=30) as r:
            assert r.status == 202 and json.loads(r.read())["status"] == "baking"
        times = {}
        for name in ("mechanism_geometry", "latch_geometry"):
            st, dt = timed(f"/api/twin/{name}?build=p2_sized")
            assert st == 200, (name, st)
            times[name] = dt
        baking_still = c.js("!(window.PX2V.toy && PX2V.toy.on)")
        c.wait("window.PX2V.toy && PX2V.toy.on", 180)
        t_on = time.time() - t_click
        lines = (tmp_path / "bakes.txt").read_text(encoding="utf-8").splitlines()
        assert sorted(ln.split()[1] for ln in lines) == sorted(parts), lines  # each pack baked once, for 2 clicks
        st = c.js("""(() => ({ strips: document.querySelectorAll('#toy-strip').length,
            msg: document.getElementById('toy-preparing') ? document.getElementById('toy-preparing').textContent : null,
            x: PX2V.toy.state().parts.lever.x, placed: PX2V.toy.placement() && PX2V.toy.placement().theta,
            text: PX2V.toy.strip() }))()""")
        assert st["strips"] == 1 and st["msg"] is None, st
        assert math.isfinite(st["x"]) and st["placed"] is not None and math.isfinite(st["placed"]), st
        # the first frames after entering: the lever drawn and stepped stays finite (the one-off NaN, 12-16)
        c.js("PX2V.toy.pause(true)")
        xs = c.js("""(() => { const t = PX2V.toy, out = []; t.grab('lever'); for (let k = 0; k < 20; k++) {
            t.frame(1 / 60, t.state().parts.lever.x + 2 * k); out.push(t.state().parts.lever.x); }
            t.release('lever'); for (let k = 0; k < 20; k++) { t.frame(1 / 60); out.push(t.state().parts.lever.x); }
            return out; })()""")
        assert all(math.isfinite(v) for v in xs), xs
        assert "NaN" not in c.js("PX2V.toy.strip()")
        print(f"TOY-PLAY-FIX first use: preparing shown at the click; Play on after {t_on:.1f} s (fake bake {bake_s} s, "
              f"{len(lines)} bakes (one per pack) for 2 clicks + 1 request; still baking at the endpoint check: {baking_still}); during the bake "
              f"mechanism_geometry {times['mechanism_geometry']:.2f} s, latch_geometry {times['latch_geometry']:.2f} s "
              f"(before the bake: {base_t['mechanism_geometry']:.2f} s, {base_t['latch_geometry']:.2f} s)")
        assert baking_still, "the endpoints were timed during the bake"
        for name, dt in times.items():
            # not slowed by the bake: within twice its own pre-bake time, plus 10 s of slack for a loaded PC (measured
            # 12-16: mechanism_geometry 30.6 s before and 25.0 s during; before TOY-PLAY-FIX: pending 240 s+)
            assert dt < 2.0 * base_t[name] + 10.0, (name, dt, base_t[name])
    finally:
        if hb is not None:
            hb.close()
        kill_tree(srv)


# ---------------------------------------------------------------------------------------------- PLAY-EDGES
# Going into and out of Play, and a failed download (docs/twin/REVIEW_TWINCODE_2026-12-22.md findings 1, 2, 4 to 7). One
# browser for all of them; the page's own fetch is wrapped before any page script runs, so a test can fail, hold or
# answer the one request a finding names. Nothing else is replaced: real server, real page, real clicks.
NET_JS = r"""(() => {
  const real = window.fetch.bind(window), N = window.__net = { rules: %RULES%, sent: [], held: [] };
  // rule: { re, mode: fail (n times, null: always) | hold (until free()) | pack (a shot pack of the asked weight, held) }
  window.fetch = async (u, o) => {
    const url = String(u?.url ?? u), r = N.rules.find((q) => new RegExp(q.re).test(url) && q.n !== 0);
    N.sent.push(url);
    if (!r) return real(u, o);
    if (typeof r.n === 'number') r.n--;
    if (r.mode === 'fail') throw new TypeError('Failed to fetch');
    if (r.mode === '500') return new Response('{}', { status: 500 });
    await new Promise((ok) => N.held.push({ url, ok }));
    if (r.mode !== 'pack') return real(u, o);
    const gr = Number(/bolt_gr=(\d+)/.exec(url)[1]);
    const j = await (await real(url.replace(/bolt_gr=\d+/, 'bolt_gr=250'))).json();
    j.manifest.bolt_gr = gr; // the 250 gr run under the asked weight: the page's requests are tested, not a number
    return new Response(JSON.stringify(j), { status: 200, headers: { 'X-Toy-Shot-Cache': 'baked' } });
  };
  N.free = (re = '.') => { const q = N.held.filter((h) => new RegExp(re).test(h.url)); N.held = N.held.filter((h) => !q.includes(h)); q.forEach((h) => h.ok()); return q.length; };
  N.bolts = (from = 0) => N.sent.slice(from).map((s) => /part=shot&bolt_gr=(\d+)/.exec(s)?.[1]).filter(Boolean).map(Number);
})()"""
# the same check after each fault: the lever, the string, the trigger and the bolt are DRAWN moving (mesh matrices and the
# string's drawn vertices, not Play's numbers), on the test clock
HANDS_JS = r"""(async () => {
  const t = PX2V.toy, A = PX2V.anim, S = PX2V.S, nap = (ms) => new Promise((r) => setTimeout(r, ms));
  t.pause(true); t.queueDraw(true);
  const M = (id) => A.rigid[id].nodes[0].mesh.matrix.elements.slice();
  // the drawn string's first vertex, at the nock (the tube is rebuilt with another vertex count as its shape changes)
  const str = () => Array.from(A.tubes[Object.keys(A.tubes).find((k) => /string_primary_left/.test(k))].mesh.geometry.attributes.position.array.slice(0, 3));
  const far = (a, b) => a.reduce((m, x, i) => Math.max(m, Math.abs(x - b[i])), a.length === b.length ? 0 : Infinity);
  const out = { live: A.payload === t.live.payload };
  t.reset('rest'); t.frame(0);
  const l0 = M('lever'), s0 = str();
  t.grab('lever'); for (let j = 1; j <= 40; j++) { t.target('lever', t.linkage.lo + (110 - t.linkage.lo) * j / 40); t.step(100); } t.step(2000); t.frame(0);
  out.lever = far(M('lever'), l0); out.string_draw_mm = far(str(), s0); out.holder = t.sample().string_holder;
  t.release('lever'); t.reset('cocked'); t.frame(0); t.selectBolt(250); t.loadBolt();
  const w = t.shotWait(t.shot().loaded.key); if (w) await w; t.frame(1 / 60);
  const g = S.shot.bolt.group, b0 = g.matrix.elements[12], t0 = M('trigger'), s1 = str(); out.bolt_shown = g.visible;
  t.grab('trigger'); for (let k = 1; k <= 40; k++) { t.frame(1 / 60, null, 4.2 * k / 40); if (k === 20) out.trigger = far(M('trigger'), t0); } t.release('trigger');
  for (let k = 0; k < 90; k++) t.frame(1 / 60);
  out.phase = t.shot().run?.phase ?? null; out.bolt_mm = Math.abs(S.shot.bolt.group.matrix.elements[12] - b0); out.string_shot_mm = far(str(), s1);
  t.reset('rest'); t.frame(0); out.back = far(M('lever'), l0) + far(str(), s0);
  t.queueDraw(false); t.pause(false); return out; })()"""


def _hands(c, what: str) -> dict:
    h = c.js(HANDS_JS)
    print(f"PLAY-EDGES {what}: {json.dumps(h)}")
    assert h["live"] and h["lever"] > 0.1 and h["holder"] == "carriage" and h["string_draw_mm"] > 5, (what, h)
    assert h["trigger"] > 1e-3 and h["phase"] == "run" and h["bolt_shown"], (what, h)
    assert h["bolt_mm"] > 1 and h["string_shot_mm"] > 1 and h["back"] < 1e-3, (what, h)
    return h


class _Edges:
    """One browser; open(rules) loads the page with these fetch rules in force from its first request."""

    def __init__(self, base: str):
        self.base, self.hb, self.script = base, _browser("px2edges_"), None
        self.c = self.hb.page()
        self.c.call("Page.enable")
        self.c.call("Runtime.enable")
        self.c.keep_visible()

    def open(self, rules=(), extra: str = ""):
        if self.script:
            self.c.call("Page.removeScriptToEvaluateOnNewDocument", identifier=self.script)
        self.script = self.c.call("Page.addScriptToEvaluateOnNewDocument", source=NET_JS.replace("%RULES%", json.dumps(list(rules))))["identifier"]
        self.c.goto("about:blank")
        self.c.goto(f"{self.base}{PAGE}{extra}")
        self.c.wait("window.PX2V && PX2V.ready", 300)
        return self.c

    def timeline(self):
        """The page, ready, on the timeline with no rule in force (loaded once, kept between the tests)."""
        if not self.script or not self.c.js("!!(window.PX2V && PX2V.ready && window.__net)"):
            self.open()
        self.c.js("(__net.rules = [], __net.free(), PX2V.toy?.on && PX2V.toy.leave(), PX2V.playback.pause())")
        self.c.wait("!PX2V.S.shot.pending", 120)
        return self.c

    def play(self):
        c = self.timeline()
        c.js("document.getElementById('va-play-link').click()")
        c.wait("PX2V.toy && PX2V.toy.on", 120)
        return c


@pytest.fixture(scope="module")
def edges(twin_server):
    if BROWSER is None:
        pytest.skip("no Edge/Chrome for the headless test")
    e = _Edges(twin_server)
    try:
        yield e
    finally:
        e.hb.close()


NOTICES = "[...document.querySelectorAll('.page-notice')].map((e) => e.textContent)"


def test_edges_one_failed_request_is_asked_again(edges):
    """Finding 2: the FE catalogue, a 2D geometry file and the string's wrap geometry each fail once at page load; all
    three arrive a little later on their own, the FE colours that were asked for come on, and nothing is said."""
    c = edges.open([{"re": r"/api/fe_fields(\?|$)", "mode": "fail", "n": 1}, {"re": "latch_geometry", "mode": "500", "n": 1},
                    {"re": "mechanism_geometry", "mode": "fail", "n": 2}], "&fe=1")
    try:
        c.wait("PX2V.S.feStressOn && PX2V.S.feStress.hasFields() && !!PX2V.S.feStress.scales && PX2V.anim.wrapGeo && window.PX2WS.extra.geo && document.body.dataset.wsReady === '1'", 45)
    except TimeoutError:
        raise AssertionError(c.js("({ fe: PX2V.S.feStressOn, fields: PX2V.S.feStress.hasFields(), wraps: !!PX2V.anim.wrapGeo, geo: !!PX2WS.extra.geo, ws: document.body.dataset.wsReady })")) from None
    c.wait("Object.values(PX2V.S.feStress.state).some((s) => s.kind === 'fe')", 60)
    assert c.js("Object.values(PX2V.anim.wraps).some((w) => w.n > 0)"), "the wrapped string is drawn"
    assert c.js("PX2WS.sec.trigger.geo && PX2WS.sec.carriage.M") and c.js(NOTICES) == []
    edges.play()
    _hands(c, "after files that failed once")


def test_edges_a_request_that_keeps_failing_says_so(edges):
    """Finding 2: the same three requests fail for good: after the retries the page says each in plain words, no window
    goes on 'waiting', and once the server is back Play works."""
    c = edges.open([{"re": r"/api/fe_fields(\?|$)|latch_geometry|mechanism_geometry", "mode": "fail", "n": None}], "&fe=1")
    try:
        c.wait(f"{NOTICES}.length >= 3", 60)
    except TimeoutError:
        raise AssertionError(f"notices: {c.js(NOTICES)}") from None
    said = c.js(NOTICES)
    assert len(said) == 3 and all("did not load" in s and "reload the page" in s.lower() for s in said), said
    why = c.js("PX2V.overlays.state.fe_stress.reason")
    assert "did not load" in why and "discovered" not in why, why
    assert c.js("[PX2WS.sec.trigger, PX2WS.sec.carriage, PX2WS.sec.cam].every((s) => s.geoFailed)")
    assert c.js("(() => { const e = document.querySelector('.page-notice'); e.click(); return document.querySelectorAll('.page-notice').length; })()") == 2
    edges.play()
    _hands(c, "after files that never came")
    c.js("PX2V.toy.leave()")


def test_edges_late_answer_leaves_play_its_parts(edges):
    """Finding 1: a new bolt's answer is on its way when Play opens and lands after: the drawn parts still follow the
    hand, the outlines' groups are the timeline's, and leaving Play shows the NEW answer's motion."""
    c = edges.timeline()
    # the cursor on a sample whose bolt is drawn: the timeline's bolt must not come back into Play with the answer
    c.js("PX2V.setSample(PX2V.S.payload.samples.findIndex((s) => s.phase === 'trigger_pull' && s.poses.bolt))")
    assert c.js("PX2V.S.shot.bolt.group.visible")
    c.js("(__net.rules = [{ re: '/api/twin/timeline', mode: 'hold', n: 1 }], window.__p0 = PX2V.S.payload, window.__m0 = JSON.stringify(PX2V.S.outlineMerge.bodies), PX2V.S.shot.request({ bolt_gr: PX2V.S.shot.req.bolt_gr === 190 ? 250 : 190 }), 1)")
    c.wait("__net.held.length === 1", 10)
    c.js("document.getElementById('va-play-link').click()")
    c.wait("PX2V.toy && PX2V.toy.on", 120)
    assert c.js("PX2V.S.payload === __p0 && PX2V.anim.payload === PX2V.toy.live.payload")
    c.js("__net.free()")
    c.wait("PX2V.S.payload !== __p0 && !PX2V.S.shot.pending", 120)
    assert c.js("PX2V.S.outlineMerge.samples === PX2V.S.payload.samples.length && JSON.stringify(PX2V.S.outlineMerge.bodies) === __m0")
    c.js("new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(() => r(1))))")
    assert c.js("PX2V.S.shot.bolt ? PX2V.S.shot.bolt.group.visible : false") is False, "no bolt on the rail at rest in Play"
    _hands(c, "after a late answer")
    c.js("PX2V.toy.leave()")
    assert c.js("PX2V.anim.payload === PX2V.S.payload && PX2V.anim.payload !== __p0")


def test_edges_leaving_play_ends_light_drawing(edges):
    """Finding 4: Play's light drawing ends with Play, and a hidden tab does not count towards turning it on."""
    c = edges.play()
    r = c.js("""(async () => { const t = PX2V.toy, raf = () => new Promise((r) => requestAnimationFrame(r));
        for (let k = 0; k < 30 && t.lite().slowSince === null && !t.lite().on; k++) { const e = performance.now() + 40; while (performance.now() < e); await raf(); }
        const before = t.lite(); document.dispatchEvent(new Event('visibilitychange')); return { before, after: t.lite() }; })()""")
    if not c.js("/swiftshader|software|basic render/i.test((() => { const g = PX2V.S.looks.renderer.getContext(), e = g.getExtension('WEBGL_debug_renderer_info'); return e ? g.getParameter(e.UNMASKED_RENDERER_WEBGL) : ''; })())"):
        assert r["before"]["slowSince"] is not None and r["after"]["slowSince"] is None, r
    c.js("PX2V.toy.setLite(true)")
    assert c.js("PX2V.S.feStress.detailOverride") == "lite"
    c.js("PX2V.toy.leave()")
    assert c.js("PX2V.S.feStress.detailOverride") is None
    edges.play()
    _hands(c, "after light drawing")


def test_edges_only_the_last_bolt_weight_is_asked(edges):
    """Finding 5: passing over several weights asks the server for the last one only; while one is computed the latest
    waits and the ones between are never asked; a weight of the server's own grid and a pulled trigger do not wait."""
    c = edges.play()
    c.js("(async () => { const t = PX2V.toy; t.reset('cocked'); t.frame(0); t.selectBolt(250); t.loadBolt(); const w = t.shotWait(t.shot().loaded.key); if (w) await w; __net.rules = [{ re: 'part=shot&bolt_gr=\\\\d', mode: 'pack', n: null }]; window.__n0 = __net.sent.length; })()")
    c.js("(async () => { for (const g of [207, 213, 217, 223]) { PX2V.toy.selectBolt(g); await new Promise((r) => setTimeout(r, 100)); } })()")
    time.sleep(1.2)
    assert c.js("__net.bolts(__n0)") == [223]
    for g in (227, 233):
        c.js(f"PX2V.toy.selectBolt({g})")
        time.sleep(0.9)
    assert c.js("__net.bolts(__n0)") == [223], "one computing, the latest waits"
    c.js("PX2V.toy.selectBolt(260)")
    time.sleep(0.9)
    assert c.js("PX2V.toy.shot().grid.bolts.includes('260gr')") and c.js("__net.bolts(__n0)") == [223, 260], "the grid's own weight does not wait"
    c.js("PX2V.toy.selectBolt(233)")
    time.sleep(0.9)
    c.js("__net.free()")
    c.wait("__net.bolts(__n0).length === 3 && __net.held.length === 1", 20)
    assert c.js("__net.bolts(__n0)") == [223, 260, 233]
    c.js("__net.free()")
    c.wait("PX2V.toy.shotCtl.packs.has(PX2V.toy.shot().loaded.key)", 20)
    # the trigger pulled right after a change: asked at once, and it shoots when the run comes
    sent = c.js("""(() => { const t = PX2V.toy; t.pause(true); t.frame(1 / 60); t.selectBolt(237);
        t.grab('trigger'); for (let k = 1; k <= 40 && !t.fired(); k++) t.frame(1 / 60, null, 4.2 * k / 40); t.release('trigger');
        return { bolts: __net.bolts(__n0), run: t.shot().run }; })()""")
    assert sent["run"]["phase"] == "wait" and sent["bolts"] == [223, 260, 233, 237], sent
    c.wait("__net.held.length === 1", 10)
    c.js("(PX2V.toy.pause(false), __net.free())")
    c.wait("PX2V.toy.shot().run?.phase === 'run'", 20)
    c.js("(__net.rules = [], PX2V.toy.reset('rest'))")
    _hands(c, "after several weights and a Reset")


def test_edges_playback_started_while_play_prepares(edges):
    """Finding 6: the timeline's Play button pressed while 'Play: preparing' shows: Play opens with the timeline still,
    and leaving Play lets it run on."""
    c = edges.timeline()
    c.js("(__net.rules = [{ re: 'toy_pack.*part=lever', mode: 'hold', n: 1 }], document.getElementById('va-play-link').click())")
    c.wait("__net.held.length === 1", 30)
    c.js("document.getElementById('tl-play').click()")
    c.wait("PX2V.playback.playing", 10)
    c.js("(__net.rules = [], __net.free())")
    c.wait("PX2V.toy && PX2V.toy.on", 120)
    a = c.js("({ playing: PX2V.playback.playing, u: PX2V.S.u })")
    time.sleep(1.0)
    b = c.js("({ playing: PX2V.playback.playing, u: PX2V.S.u })")
    assert a["playing"] is False and b == a, (a, b)
    _hands(c, "after a playback started while preparing")
    c.js("PX2V.toy.leave()")
    assert c.js("PX2V.playback.playing") is True
    c.js("PX2V.playback.pause()")


def test_edges_reset_while_the_mouse_holds_the_lever(edges):
    """Finding 7: R while the mouse holds the lever lets go of it: the view can be turned again, the moving mouse sends
    nothing more to the lever, and the next press takes it."""
    c = edges.play()
    grip = """(async () => { const t = PX2V.toy, L = t.linkage, r = PX2V.S.looks.renderer.domElement.getBoundingClientRect();
        t.reset('rest'); for (let k = 0; k < 3; k++) await new Promise((ok) => requestAnimationFrame(ok));
        const a = -t.state().parts.lever.x * Math.PI / 180, V = PX2V.camera.position;
        for (let R = L.grip; R > 20; R -= 4) for (const y of [0, 8, -8, 14, -14]) {
          const v = V.clone().set(L.pivot[0] + R * Math.cos(a), y, L.pivot[1] + R * Math.sin(a)).project(PX2V.camera);
          const x = r.left + (v.x + 1) / 2 * r.width, yy = r.top + (1 - v.y) / 2 * r.height, el = document.elementFromPoint(x, yy);
          if (t.hitTest(x, yy) === 'lever' && el && document.getElementById('view').contains(el)) return [x, yy]; }
        return null; })()"""

    def pull(g, n0, n1):
        for k in range(n0, n1):
            c.mouse("mouseMoved", g[0] - 18 * k, g[1] + 10 * k, 1, "left")
            time.sleep(0.03)

    g = c.js(grip)
    assert g, "no screen point on the lever"
    c.mouse("mouseMoved", *g)
    c.mouse("mousePressed", *g, 1, "left")
    pull(g, 1, 7)
    c.wait("PX2V.toy.state().parts.lever.held", 10)
    c.call("Input.dispatchKeyEvent", type="keyDown", key="r", code="KeyR")
    c.call("Input.dispatchKeyEvent", type="keyUp", key="r", code="KeyR")
    after = c.js("({ held: PX2V.toy.state().parts.lever.held, orbit: PX2V.controls.enabled })")
    n = c.js("PX2V.toy.events().log.length")
    pull(g, 7, 12)
    more = c.js("PX2V.toy.events().log.length")
    c.mouse("mouseReleased", g[0] - 200, g[1] + 110, 0, "left")
    assert after == {"held": False, "orbit": True}, after
    assert more == n and c.js("PX2V.toy.events().log.length") == n, "nothing reaches the lever after the reset"
    g = c.js(grip)
    c.mouse("mouseMoved", *g)
    c.mouse("mousePressed", *g, 1, "left")
    pull(g, 1, 7)
    c.wait("PX2V.toy.state().parts.lever.held && PX2V.toy.reach().max - PX2V.toy.reach().start > 1", 10)
    c.mouse("mouseReleased", g[0] - 108, g[1] + 60, 0, "left")
    assert c.js("PX2V.toy.replayCheck()") is None
    _hands(c, "after a Reset with the lever held")


# ---------------------------------------------------------------------------------------------- OLD-BOW-MARK
# p2_pick's page gets its own cocking pack (the one the mark is read from); Play's other packs are answered with
# p2_sized's, which are baked for the other tests: p2_pick's own would add some 15 min of cold bakes and carry no mark
OTHER_PACKS_JS = r"""(() => { const real = window.fetch.bind(window);
  window.fetch = (u, o) => real(typeof u === 'string' && /toy_pack\?build=p2_pick&part=(?!cocking)/.test(u) ? u.replace('build=p2_pick', 'build=p2_sized') : u, o); })()"""
MARKS_JS = """(() => { const ro = document.getElementById('ws-readouts'), cell = (k) => ro.querySelector(`.ro[data-k="${k}"]`);
  const h = () => ['F', 'hand'].map((k) => cell(k).getBoundingClientRect().height), m = [...ro.querySelectorAll('.acc-mark')], withMark = h();
  m.forEach((x) => (x.style.display = 'none')); const without = h(); m.forEach((x) => (x.style.display = ''));
  return { at: m.map((x) => x.closest('.ro').dataset.k), text: m.map((x) => x.textContent), seen: m.every((x) => x.getBoundingClientRect().width > 0),
    withMark, without, labels: ['F', 'hand'].map((k) => cell(k).querySelector('.k').textContent), note: document.querySelector('.rg-note')?.textContent ?? null }; })()"""


@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless test")
@pytest.mark.parametrize("build", ["p2_sized", "p2_pick"])
def test_out_of_date_cocking_forces_are_marked(twin_server, build):
    """Where the cocking pack's own check says its two force tables do not meet, Play puts the quiet mark on the draw
    and hand force read-outs, explained on click; where they meet there is no mark. p2_pick fails it, p2_sized passes."""
    from headless_dump import wait_toy_pack

    wait_toy_pack(twin_server, build, "cocking")
    with urllib.request.urlopen(f"{twin_server}/api/twin/toy_pack?build={build}&part=cocking", timeout=60) as r:
        gate = json.loads(r.read())["handover_bow"]
    assert gate["joined"] is (build == "p2_sized"), gate["why"]
    hb = _browser("px2oldbow_")
    try:
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.keep_visible()
        c.call("Page.addScriptToEvaluateOnNewDocument", source=OTHER_PACKS_JS)
        c.goto(f"{twin_server}{PAGE.replace('p2_sized', build)}")
        c.wait(READY, 300)
        before = c.js("document.querySelectorAll('#ws-readouts .acc-mark').length")
        c.js("document.getElementById('va-play-link').click()")
        c.wait("PX2V.toy && PX2V.toy.on && document.querySelector('#ws-readouts .ro[data-k=\"phase\"] .v')?.textContent === 'live'", 120)
        m = c.js(MARKS_JS)
        notes = []
        for k in m["at"]:
            for _ in range(2):  # open, close
                c.js(f"document.querySelector('#ws-readouts .ro[data-k=\"{k}\"] .acc-mark').click()")
                notes.append(c.js("document.querySelector('.rg-note')?.textContent ?? null"))
        # the marks stay while the numbers beside them change
        c.js("(PX2V.toy.reset('half_draw'), 1)")
        c.wait("/\\d/.test(document.querySelector('#ws-readouts .ro[data-k=\"hand\"] .v').textContent)", 30)
        moved = c.js(MARKS_JS)
        c.js("PX2V.toy.leave()")
        after = c.js("document.querySelectorAll('#ws-readouts .acc-mark').length")
        errors = c.js("PX2V.S.consoleErrors.slice()")
    finally:
        hb.close()
    print(f"OLD-BOW-MARK {build}: {json.dumps([m, notes, moved])}")
    want = [] if gate["joined"] else ["F", "hand"]
    assert m["at"] == want and moved["at"] == want and m["seen"], (m, moved)
    assert before == 0 and after == 0 and errors == [], (before, after, errors)
    assert m["note"] is None, "nothing is said before a click"
    assert m["withMark"] == m["without"], "the mark takes no height"
    if gate["joined"]:
        assert m["labels"] == ["draw force", "hand force"], m["labels"]
        return
    assert m["text"] == ["≈", "≈"] and [n is None for n in notes] == [False, True] * 2, notes
    text = " ".join(notes[0].split())
    assert f"differ by {100 * gate['off_by']:.1f} %" in text and "older bow version" in text and "current bow is p2_sized" in text, text
