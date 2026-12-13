// TWIN-CLEAN-UI (Gabriel 12-13): ?bootcheck=... reads, by numbers, what the scene shows against what the controls say.
//   read          : no clicks. Each kept setting's control (the "on" button) and the scene's own value: the 3D
//                   background colour (the gradient's middle pixel), the FE mesh line colour actually drawn, the
//                   effort / FE / outline state, the FE picture options. `match` says, per setting, whether they agree.
//   set:k=v,...   : click those controls (as Gabriel does: the choice is remembered), then read. A second visit with
//                   ?bootcheck=read on the same browser profile proves the settings are applied at load.
//   fp            : colour fingerprint: for Light and Dark, Materials / Effort / FE stress, a fixed sample and the iso
//                   view, the mean drawn RGB of the 3D canvas, a hash of a 48x30 downsample, and every part's material
//                   colour. Run before and after a change: equal numbers = the picture did not change.
// Imported by a.js only when ?bootcheck is in the URL; writes <pre id="va-boot-check">.
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
const hex = (c) => (c && c.getHexString ? `#${c.getHexString()}` : null);

function onOf(key) {
  const b = document.querySelector(`#va-${key} button.on`);
  return b ? b.dataset[key] : null;
}

function bgColour(S) {
  const bg = S.looks.scene.background;
  if (!bg) return null;
  if (bg.isColor) return hex(bg);
  const img = bg.image;
  if (img && img.getContext) {
    const d = img.getContext("2d").getImageData(1, Math.floor(img.height / 2), 1, 1).data;
    return `#${[d[0], d[1], d[2]].map((x) => x.toString(16).padStart(2, "0")).join("")}`;
  }
  return "texture";
}

export function readBoot() {
  const V = window.PX2V;
  const S = V.S;
  V.draw?.(); // a render now: the FE mesh picks its line colour before every render
  const m = S.feMesh;
  const out = {
    controls: { theme: onOf("theme"), colour: onOf("colour"), mesh: onOf("mesh"), outlines: onOf("outlines"), feedge: onOf("feedge"),
      fetrue: onOf("fetrue"), fescale: onOf("fescale") },
    scene: {
      bg: bgColour(S),
      body_dark: document.body.classList.contains("va-dark"), body_black: document.body.classList.contains("va-black"),
      effort_on: !!S.effortOn, fe_on: !!S.feStressOn,
      mesh_on: !!m?.on, mesh_edge: m?.edge ?? null, mesh_drawn: m?.drawnAs ?? null, mesh_line: m ? hex(m.mat[m.drawnAs]?.color) : null,
      outlines: !!S.looks.outlines, edge_aa: !!S.feStress?.edgeAA, legend_true: !!S.feStress?.legendTrue,
      look: S.look, ready: !!V.ready, ws_ready: document.body.dataset.wsReady || null,
    },
    viewport: [innerWidth, innerHeight],
    controls_present: Object.fromEntries(["build-3d", "cam-presets", "va-feheld", "va-viewcube", "va-cube-home"].map((id) => [id, !!document.getElementById(id)])),
    look_buttons: document.querySelectorAll("[data-look]").length,
    cam_buttons: [...document.querySelectorAll("[data-cam]")].map((b) => b.dataset.cam),
  };
  const c = out.controls, s = out.scene;
  const lum = (h) => { if (!h || h[0] !== "#") return -1; const n = parseInt(h.slice(1), 16); return (0.2126 * (n >> 16) + 0.7152 * ((n >> 8) & 255) + 0.0722 * (n & 255)) / 255; };
  const L = lum(s.bg);
  const meshWant = c.mesh === "black" ? "#000000" : c.mesh === "white" ? "#ffffff" : c.mesh === "on" ? (c.theme === "light" ? "#1b2129" : "#cfd6de") : null;
  out.match = {
    theme: c.theme === "light" ? L > 0.8 && !s.body_dark : c.theme === "dark" ? L > 0.03 && L < 0.25 && s.body_dark && !s.body_black : c.theme === "black" ? s.bg === "#000000" && s.body_black : false,
    colour: c.colour === "effort" ? s.effort_on && !s.fe_on : c.colour === "fe" ? s.fe_on : c.colour === "materials" ? !s.effort_on && !s.fe_on : false,
    mesh: c.mesh === "off" ? !s.mesh_on : s.mesh_on && s.mesh_line === meshWant,
    outlines: (c.outlines === "on") === s.outlines,
    feedge: (c.feedge === "on") === s.edge_aa,
    fetrue: (c.fetrue === "on") === s.legend_true,
  };
  out.pass = Object.values(out.match).every(Boolean);
  return out;
}

async function clickSet(spec) {
  for (const kv of spec.split(",").filter(Boolean)) {
    const [k, v] = kv.split("=");
    const b = document.querySelector(`#va-${k} [data-${k}="${v}"]`);
    if (!b) throw new Error(`no control ${k}=${v}`);
    b.click();
    await wait(400);
  }
}

async function fingerprint() {
  const V = window.PX2V;
  const S = V.S;
  const r = S.looks.renderer;
  const cv = document.createElement("canvas");
  cv.width = 48; cv.height = 30;
  const g = cv.getContext("2d", { willReadFrequently: true });
  const out = {};
  for (const theme of ["light", "dark"]) {
    for (const colour of ["materials", "effort", "fe"]) {
      await clickSet(`theme=${theme},colour=${colour}`);
      V.setSample?.(100);
      V.setView("iso");
      await wait(1500);
      V.draw(); // drawNow: render, then read the canvas in the same task
      g.drawImage(r.domElement, 0, 0, 48, 30);
      const d = g.getImageData(0, 0, 48, 30).data;
      let sr = 0, sg = 0, sb = 0, h = 2166136261;
      for (let i = 0; i < d.length; i += 4) {
        sr += d[i]; sg += d[i + 1]; sb += d[i + 2];
        h = Math.imul(h ^ ((d[i] >> 2) << 16 | (d[i + 1] >> 2) << 8 | (d[i + 2] >> 2)), 16777619) >>> 0;
      }
      const n = d.length / 4;
      const mats = {};
      for (const p of S.parts) mats[p.node] = `${p.mesh.material.type}:${hex(p.mesh.material.color)}:${p.mesh.material.userData?.colour ?? ""}`;
      out[`${theme}/${colour}`] = { mean: [sr / n, sg / n, sb / n].map((x) => +x.toFixed(2)), hash: h, bg: bgColour(S), effort_on: !!S.effortOn, fe_on: !!S.feStressOn,
        tone: r.toneMapping, exposure: r.toneMappingExposure, mats };
    }
  }
  return out;
}

export async function bootCheck(mode) {
  let res;
  try {
    for (let k = 0; k < 600 && !(window.PX2V?.ready && document.body.dataset.wsReady); k++) await wait(100);
    await wait(1500);
    if (mode === "fp") res = { mode, fp: await fingerprint() };
    else {
      if (mode.startsWith("set:")) await clickSet(mode.slice(4));
      await wait(1500);
      res = { mode, ...readBoot() };
    }
  } catch (e) {
    res = { mode, error: String(e && e.stack ? e.stack : e), pass: false };
  }
  let pre = document.getElementById("va-boot-check");
  if (!pre) { pre = document.createElement("pre"); pre.id = "va-boot-check"; pre.hidden = true; document.body.append(pre); }
  pre.textContent = JSON.stringify(res);
}
