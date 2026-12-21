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
from pathlib import Path

import pytest

V3D = Path(__file__).resolve().parent
REPO = V3D.parents[2]
TOY = V3D / "toy"
sys.path.insert(0, str(V3D / "checks"))
from browser_life import Headless  # noqa: E402
from render_checks import BROWSERS, QUIET_FLAGS  # noqa: E402

BROWSER = os.environ.get("PX2_BROWSER") or next((b for b in BROWSERS if Path(b).exists()), None)
GPU = ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--no-proxy-server"]
if os.environ.get("PX2_BROWSER_NO_SANDBOX") == "1":
    GPU.append("--no-sandbox")
PAGE = "/web/3d/ws_v/a/index.html?build=p2_sized&nodense=1&shadows=0"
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
