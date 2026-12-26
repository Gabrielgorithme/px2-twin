// Folding handle viewer. parts.json: one mesh per line; set: "before", "new" or none (the rest of the bow). motion.json: 361 solved positions of each, from down to folded.
// Lengths in mm; x points to the front of the bow, y to its left, z up.
import * as THREE from 'three';
import { OrbitControls } from './lib/OrbitControls.js';
import { RoomEnvironment } from './lib/RoomEnvironment.js';

const $ = id => document.getElementById(id), view = $('view'), calm = matchMedia('(prefers-reduced-motion: reduce)');
const LOOK = {
  al: { color: '#a9adb3', metalness: 1, roughness: 0.34 }, screw: { color: '#26282b', metalness: 0.85, roughness: 0.42 },
  pin: { color: '#c4c7cb', metalness: 1, roughness: 0.18 }, zinc: { color: '#b9bec4', metalness: 1, roughness: 0.3 },
  wood: { color: '#9a6234', metalness: 0, roughness: 0.55 }, limb: { color: '#0b0c0d', metalness: 0, roughness: 0.32 },
  rubber: { color: '#151515', metalness: 0, roughness: 0.9 }, yellow: { color: '#e3b51e', metalness: 0, roughness: 0.6 },
};

async function load(url, total, tick) {
  const r = await fetch(url);
  if (!r.ok) throw new Error(url + ' ' + r.status);
  if (!r.body) return r.json();
  const rd = r.body.getReader(), bits = [];
  for (let n = 0; ;) {
    const { done, value } = await rd.read();
    if (done) break;
    bits.push(value); n += value.length; tick(Math.min(1, n / total));
  }
  return JSON.parse(await new Blob(bits).text());
}
const bytes = s => { const b = atob(s), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u.buffer; };

function geometry(p) {
  const q = new Uint16Array(bytes(p.p)), a = new Float32Array(q.length);
  for (let i = 0; i < q.length; i++) a[i] = p.lo[i % 3] + q[i] * p.step[i % 3];
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(a, 3));
  g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(bytes(p.n)), 3, true));
  g.setIndex(new THREE.BufferAttribute(p.nv < 65536 ? new Uint16Array(bytes(p.i)) : new Uint32Array(bytes(p.i)), 1));
  return g;
}

async function start() {
  const scene = new THREE.Scene();
  const gl = new THREE.WebGLRenderer({ antialias: true });
  gl.setPixelRatio(Math.min(devicePixelRatio, 2));
  gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 0.8;
  gl.shadowMap.enabled = true; gl.shadowMap.type = THREE.PCFSoftShadowMap; gl.shadowMap.autoUpdate = false;
  view.prepend(gl.domElement);
  const canvas = gl.domElement;
  canvas.tabIndex = 0; canvas.setAttribute('role', 'img'); canvas.setAttribute('aria-label', '3D model of the folding handle. Drag to turn, pinch or scroll to zoom.');
  scene.environment = new THREE.PMREMGenerator(gl).fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = 0.75;
  const sun = new THREE.DirectionalLight(0xffffff, 1.8);
  sun.position.set(-420, 640, 760); sun.target.position.set(-320, 0, -30); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -230, right: 230, top: 230, bottom: -230, near: 200, far: 1800 }); sun.shadow.bias = -0.0006; sun.shadow.normalBias = 0.25;
  scene.add(sun, sun.target);

  const cam = new THREE.PerspectiveCamera(25, 1, 10, 6000); cam.up.set(0, 0, 1);
  const orbit = new OrbitControls(cam, canvas);
  orbit.minDistance = 60; orbit.maxDistance = 2600; orbit.enableDamping = !calm.matches; orbit.dampingFactor = 0.12; orbit.zoomToCursor = true;

  const get = { parts: 0 };
  const MO = await load('./motion.json', 1, () => {});
  let which = 'new', mo = MO[which];
  const list = await load('./parts.json', MO.bytes, v => { $('bar').value = get.parts = v; });
  $('msg').textContent = 'Building the 3D model';
  await new Promise(r => setTimeout(r, 0));

  const mats = {}, meshes = [];
  const mat = k => mats[k] ??= new THREE.MeshStandardMaterial(LOOK[k]);
  for (const p of list) {
    const m = new THREE.Mesh(geometry(p), mat(p.mat));
    m.matrixAutoUpdate = false; m.castShadow = m.receiveShadow = true;
    m.userData = { label: p.name, id: p.id, group: p.group, apart: p.apart, around: !!p.around, wood: p.mat === 'wood', mat: p.mat, set: p.set, body: !!p.body, cheek: p.name === 'wood cheek' };
    p.p = p.n = p.i = null;
    scene.add(m); meshes.push(m);
  }

  // ---- the motion: every slider step is one solved position
  const M4 = THREE.Matrix4;
  const turn = (c, s, px, pz, dx, dz) => new M4().set(c, 0, -s, px - c * px + s * pz + dx, 0, 1, 0, 0, s, 0, c, pz - s * px - c * pz + dz, 0, 0, 0, 1);
  const about = (a, p, dx = 0, dz = 0) => turn(Math.cos(a), Math.sin(a), p[0], p[1], dx, dz);
  let step = 0, open = 0;
  const place = {};
  function pose() {
    const [x, z, th, a, b, pull, lev] = mo.rows[step], [Ax, Az] = mo.A;
    place.bow = new M4(); place.handle = about(th, mo.A, x - Ax, z - Az);
    place.short = about(a, mo.A0); place.long = about(b, mo.B0);
    place.key = place.handle.clone().multiply(new M4().makeTranslation(mo.U[0] * pull, 0, mo.U[1] * pull));
    place.lever = place.handle.clone().multiply(about(lev, mo.PV));
    for (const m of meshes) {
      m.matrix.copy(place[m.userData.group]);
      if (open) m.matrix.premultiply(new M4().makeTranslation(0, m.userData.apart * open, 0));
      m.matrixWorldNeedsUpdate = true;
    }
    rule.matrix.copy(place.handle); rule.matrixWorldNeedsUpdate = true;
    gl.shadowMap.needsUpdate = true; draw();
  }

  // ---- what is shown: before or new, the bow or not, wood or metal above the grip
  let showBow = true, woodTop = true, glass = false;
  function dress() {
    for (const m of meshes) {
      const d = m.userData;
      m.visible = (!d.set || d.set === which) && (showBow || !d.around);
      if (d.cheek) {
        d.wood = woodTop; d.mat = woodTop ? 'wood' : 'al'; d.label = woodTop ? 'wood cheek' : 'bow body';
        if (m !== lit) m.material = mat(d.mat);
        m.castShadow = !(glass && d.wood); m.renderOrder = glass && d.wood ? 2 : 0;
      }
    }
    if (hit && !hit.m.visible) name(null);
    gl.shadowMap.needsUpdate = true; draw();
  }

  // ---- size lines on the grip: ends in the handle's own place, x y z
  const W = [-288.5754, -30], dn = [-0.309017, -0.9510565], fw = [0.9510565, -0.309017];
  const on = (u, v, y) => new THREE.Vector3(W[0] + dn[0] * u + fw[0] * v, y, W[1] + dn[1] * u + fw[1] * v);
  const DIMS = [{ t: '140 mm', a: on(-18.7, 50, 0), b: on(120.8, 50, 0), k: fw3(fw) }, { t: '29.6 mm', a: on(128, 20, -14.8), b: on(128, 20, 14.8), k: new THREE.Vector3(dn[0], 0, dn[1]) }];
  function fw3(f) { return new THREE.Vector3(f[0], 0, f[1]); }
  const pts = [];
  for (const d of DIMS) {
    pts.push(d.a, d.b);
    for (const e of [d.a, d.b]) pts.push(e.clone().addScaledVector(d.k, -5), e.clone().addScaledVector(d.k, 5));
    d.mid = d.a.clone().add(d.b).multiplyScalar(0.5); d.el = document.createElement('div'); d.el.className = 'dim'; d.el.textContent = d.t; d.el.hidden = true; view.append(d.el);
  }
  const rule = new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(pts), new THREE.LineBasicMaterial({ color: '#000', toneMapped: false }));
  rule.matrixAutoUpdate = false; rule.visible = false; scene.add(rule);

  // ---- drawing only when something changed
  let asked = false, width = 0, height = 0;
  const v3 = new THREE.Vector3();
  function draw() { if (!asked) { asked = true; requestAnimationFrame(frame); } }
  function pin(el, p, dy) {
    v3.copy(p).project(cam);
    const w = el.offsetWidth, h = el.offsetHeight, x = (v3.x + 1) / 2 * width, y = (1 - v3.y) / 2 * height;
    el.style.transform = `translate(${Math.max(4, Math.min(width - w - 4, x - w / 2)).toFixed(1)}px,${Math.max(4, Math.min(height - h - 4, y - h * dy - (dy === 1 ? 12 : 0))).toFixed(1)}px)`;
  }
  let before = 0, slow = 0;
  function frame(t = 0) {
    asked = false;
    const gap = t - before; before = t;                 // a slow phone gets fewer pixels, never fewer parts
    if (gap > 45 && gap < 300) slow++; else if (gap < 45) slow = Math.max(0, slow - 1);
    if (slow > 14 && gl.getPixelRatio() > 1) { slow = 0; gl.setPixelRatio(Math.max(1, gl.getPixelRatio() - 0.5)); }
    if (orbit.update()) draw();
    gl.render(scene, cam);
    if (hit) pin($('tag'), v.copy(hit.at).applyMatrix4(hit.m.matrix), 1);
    if (rule.visible) for (const d of DIMS) pin(d.el, v.copy(d.mid).applyMatrix4(rule.matrix), 0.5);
  }
  const v = new THREE.Vector3();
  orbit.addEventListener('change', draw);

  const HOME = new THREE.Vector3(-0.62, 0.70, 0.35).normalize();
  let moved = false;
  function home() {
    const r = open ? 150 : 128, f = Math.tan(cam.fov * Math.PI / 360) * Math.min(1, cam.aspect * 1.03);
    const soft = orbit.enableDamping; orbit.enableDamping = false; orbit.update();      // drop what is left of a swipe
    orbit.target.set(-338, 6, -30);
    cam.position.copy(orbit.target).addScaledVector(HOME, r / f); cam.lookAt(orbit.target);
    orbit.update(); orbit.enableDamping = soft; moved = false; draw();
  }
  orbit.addEventListener('start', () => { moved = true; });
  const sized = new ResizeObserver(() => {
    width = view.clientWidth; height = view.clientHeight;
    if (!width || !height) return;
    gl.setSize(width, height, false); cam.aspect = width / height; cam.updateProjectionMatrix();
    if (moved) draw(); else home();
    if (gl.domElement.width) { asked = false; frame(); }
  });

  // ---- names
  let hit = null, lit = null;
  const ray = new THREE.Raycaster();
  function name(m, at) {
    if (lit) { lit.material.dispose(); lit.material = mat(lit.userData.mat); lit = null; }
    hit = m ? { m, at } : null; $('tag').hidden = !m;
    if (m) { $('tag').textContent = m.userData.label; lit = m; m.material = mat(m.userData.mat).clone(); m.material.emissive.set('#c2560c'); m.material.emissiveIntensity = 0.55; }
    draw();
  }
  let down = null, fingers = 0;
  canvas.addEventListener('pointerdown', e => { fingers++; down = fingers === 1 ? [e.clientX, e.clientY, e.timeStamp] : null; });
  for (const k of ['pointerup', 'pointercancel']) canvas.addEventListener(k, e => {
    fingers = Math.max(0, fingers - 1);
    if (k !== 'pointerup' || !down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 8 || e.timeStamp - down[2] > 600) return;
    const b = canvas.getBoundingClientRect();
    ray.setFromCamera(new THREE.Vector2((e.clientX - b.left) / b.width * 2 - 1, 1 - (e.clientY - b.top) / b.height * 2), cam);
    const all = ray.intersectObjects(meshes.filter(m => m.visible), false);
    const h = (glass && all.find(q => !q.object.userData.wood && !q.object.userData.around)) || all[0];
    if (h) name(h.object, h.point.clone().applyMatrix4(h.object.matrix.clone().invert())); else name(null);
  });

  // ---- controls
  let run = 0;
  const way = $('way'), last = mo.rows.length - 1;
  const words = () => { $('play').textContent = run ? 'Stop' : step >= last ? 'Lower' : 'Fold'; };
  function go(k) { step = Math.max(0, Math.min(last, Math.round(k))); way.value = step; way.setAttribute('aria-valuetext', step === 0 ? 'down' : step === last ? 'folded' : Math.round(-mo.rows[step][2] * 180 / Math.PI) + ' degrees'); pose(); }
  way.addEventListener('input', () => { run = 0; go(+way.value); words(); });
  $('play').addEventListener('click', () => {
    if (run) { run = 0; words(); return; }
    const from = step >= last ? last : step, to = step >= last ? 0 : last, me = run = Math.random() + 1, t0 = performance.now(), ms = 4500 * Math.abs(to - from) / last;
    const tick = t => {
      if (run !== me) return;
      const k = Math.min(1, Math.max(0, (t - t0) / ms)); go(from + (to - from) * k);
      if (k < 1) requestAnimationFrame(tick); else { run = 0; words(); }
    };
    words(); requestAnimationFrame(tick);
  });
  const flip = (id, fn) => $(id).addEventListener('click', () => { const on = $(id).getAttribute('aria-pressed') !== 'true'; $(id).setAttribute('aria-pressed', on); fn(on); });
  let opening = 0;
  flip('bow', on => { showBow = on; dress(); });
  flip('top', on => { woodTop = on; name(null); dress(); });
  for (const k of ['before', 'new']) $(k).addEventListener('click', () => {
    which = k; mo = MO[k]; name(null);
    for (const q of ['before', 'new']) $(q).setAttribute('aria-pressed', q === k);
    $('top').disabled = k === 'before';
    for (const e of document.querySelectorAll('#sizes dd')) e.textContent = e.dataset[k];
    dress(); pose();
  });
  flip('glass', on => {
    glass = on; name(null);
    Object.assign(mat('wood'), { transparent: on, opacity: on ? 0.22 : 1, depthWrite: !on, needsUpdate: true });
    for (const m of meshes) if (m.userData.wood) { m.castShadow = !on; m.renderOrder = on ? 2 : 0; }
    gl.shadowMap.needsUpdate = true; draw();
  });
  flip('apart', on => {
    const from = open, to = on ? 1 : 0, me = ++opening, t0 = performance.now(), ms = calm.matches ? 1 : 600;
    const tick = t => { if (opening !== me) return; const k = Math.min(1, Math.max(0, (t - t0) / ms)); open = from + (to - from) * k * k * (3 - 2 * k); pose(); if (k < 1) requestAnimationFrame(tick); else if (!moved) home(); };
    requestAnimationFrame(tick);
  });
  flip('size', on => { rule.visible = on; $('sizes').hidden = !on; for (const d of DIMS) d.el.hidden = !on; draw(); });
  $('reset').addEventListener('click', home);

  function theme() { const s = getComputedStyle(document.body); scene.background = new THREE.Color(s.backgroundColor); rule.material.color.set(s.color); draw(); }
  const themed = new MutationObserver(theme); themed.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
  matchMedia('(prefers-color-scheme: dark)').addEventListener('change', theme);

  dress(); theme(); go(0); sized.observe(view); $('wait').remove();
  window.handleView = { show: k => $(k).click(), meshes, go, cam, orbit, gl, scene, ready: performance.now() };
}
start().catch(e => { console.error(e); const m = $('msg'); if (m) { m.textContent = 'The 3D model did not load. Reload the page to try again.'; $('bar').remove(); } });
