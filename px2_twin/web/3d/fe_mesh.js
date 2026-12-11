// VIEW-MESH (Gabriel 12-09): the "FE mesh" overlay, like Ansys "Show Mesh". Each part with an FE field shows the outer
// corner edges of its own solved CalculiX mesh (tools/fe/mesh_edges.py -> data/fe_fields/fe_mesh.json + fmesh_*),
// for the load case the FE colours use at this sample (FEStressView.pickSummary). Lazy: nothing is fetched until
// the overlay is turned on; then the index, then one mesh per part as it is needed (a mesh shared by several cases
// is fetched once). The lines are WebGL 1-pixel lines (crisp at any zoom), posed like the outlines of looks.js:
// their matrix is the part mesh's matrix, copied before every render, so they follow the part through the cycle.
import * as THREE from "three";

const PULL = 0.9985; // view-space pull toward the eye (0.15 % of the distance): no fighting with the part's own faces
export const FE_MESH_COLOURS = {
  dark: { color: 0xcfd6de, opacity: 0.55 }, // dark and black themes: light edges
  light: { color: 0x1b2129, opacity: 0.5 }, // light backgrounds: dark edges
  white: { color: 0xffffff, opacity: 0.6 }, // TWIN-GAB4: the user's choice, any theme
  black: { color: 0x000000, opacity: 0.55 },
};
// TWIN-GAB4 (Gabriel 12-11, "Mesh should be white or black selectable"): "auto" (the default) is light edges on the
// dark and black themes and dark edges on the light theme (VIEW-MESH's pick); "white" / "black" force one colour.
export const FE_MESH_EDGES = ["auto", "white", "black"];

function meshMaterial({ color, opacity }) {
  const m = new THREE.LineBasicMaterial({ color, opacity, transparent: true, depthWrite: false, toneMapped: false });
  m.onBeforeCompile = (sh) => {
    sh.vertexShader = sh.vertexShader.replace("#include <project_vertex>",
      `#include <project_vertex>\n  mvPosition.xyz *= ${PULL};\n  gl_Position = projectionMatrix * mvPosition;`);
  };
  m.customProgramCacheKey = () => "px2-femesh";
  return m;
}

const noRaycast = () => {};

export class FEMeshView {
  constructor(scene, { base = "/api/fe_fields", onReady = () => {} } = {}) {
    this.base = base;
    this.onReady = onReady;
    this.on = false;
    this.index = null;
    this.indexPromise = null;
    this.geoms = new Map(); // mesh id -> BufferGeometry
    this.loading = new Map(); // mesh id -> Promise
    this.lines = new Map(); // part node -> LineSegments
    this.bytesFetched = 0;
    this.requests = 0;
    this.group = new THREE.Group();
    this.group.name = "fe-mesh";
    this.group.visible = false;
    this.mat = {};
    for (const k of Object.keys(FE_MESH_COLOURS)) this.mat[k] = meshMaterial(FE_MESH_COLOURS[k]);
    this.theme = "light";
    this.edge = "auto"; // TWIN-GAB4
    this.drawnAs = "light"; // the material key the lines use now
    scene.add(this.group);
  }

  setEdge(e) {
    this.edge = FE_MESH_EDGES.includes(e) ? e : "auto";
  }

  setOn(on) {
    this.on = !!on;
    this.group.visible = this.on;
    if (this.on) this.ensureIndex();
  }

  ensureIndex() {
    if (this.index || this.indexPromise) return this.indexPromise;
    this.requests += 1;
    this.indexPromise = fetch(`${this.base}/fe_mesh.json`)
      .then((r) => (r.ok ? r.json() : null))
      .then((j) => {
        this.index = j && j.format === "px2.fe_mesh_edges" ? j : { parts: {}, meshes: {}, error: "no fe_mesh.json" };
        this.onReady();
      })
      .catch((e) => {
        this.index = { parts: {}, meshes: {}, error: String(e) };
      });
    return this.indexPromise;
  }

  ensureMesh(id) {
    if (this.geoms.has(id)) return Promise.resolve(this.geoms.get(id));
    if (this.loading.has(id)) return this.loading.get(id);
    const m = this.index?.meshes?.[id];
    if (!m) return Promise.resolve(null);
    const get = (f) => {
      this.requests += 1;
      return fetch(`${this.base}/${f}`).then((r) => (r.ok ? r.arrayBuffer() : null));
    };
    const p = Promise.all([get(m.pos), get(m.edge)])
      .then(([pb, eb]) => {
        if (!pb || !eb) return null;
        this.bytesFetched += pb.byteLength + eb.byteLength;
        const pos = new Float32Array(pb);
        const idx = m.edge_dtype === "u16" ? new Uint16Array(eb) : new Uint32Array(eb);
        if (pos.length !== 3 * m.n_nodes || idx.length !== 2 * m.n_edges) return null;
        const g = new THREE.BufferGeometry();
        g.setAttribute("position", new THREE.BufferAttribute(pos, 3));
        g.setIndex(new THREE.BufferAttribute(idx, 1));
        g.computeBoundingSphere();
        this.geoms.set(id, g);
        this.onReady();
        return g;
      })
      .finally(() => this.loading.delete(id));
    this.loading.set(id, p);
    return p;
  }

  // The mesh id a part shows now: the case the FE colours pick at this sample, else the part's first case.
  meshFor(node, feStress, payload, sampleIdx) {
    const cases = this.index?.parts?.[node];
    if (!cases) return null;
    const sum = feStress?.pickSummary?.(node, payload, sampleIdx);
    return (sum && cases[sum.load_case]) || cases[Object.keys(cases).sort()[0]] || null;
  }

  // Which mesh each part shows (sample or case changed). Cheap: a lookup per FE part.
  update(parts, feStress, payload, sampleIdx) {
    if (!this.on || !this.index) return;
    for (const p of parts) {
      const id = this.meshFor(p.node, feStress, payload, sampleIdx);
      let line = this.lines.get(p.node);
      if (!id) {
        if (line) line.visible = false;
        continue;
      }
      const g = this.geoms.get(id);
      if (!g) {
        this.ensureMesh(id);
        if (line) line.visible = false;
        continue;
      }
      if (!line) {
        line = new THREE.LineSegments(g, this.mat[this.drawnAs]);
        line.name = `femesh:${p.node}`;
        line.matrixAutoUpdate = false;
        line.raycast = noRaycast; // picking stays on the parts
        line.userData.partNode = p.node;
        this.lines.set(p.node, line);
        this.group.add(line);
      }
      line.geometry = g;
      line.userData.meshId = id;
      line.userData.part = p;
    }
  }

  // Before every render (only while on): pose and visibility follow the part, colour follows the theme.
  sync(darkBg) {
    if (!this.on) return;
    const theme = darkBg ? "dark" : "light";
    this.theme = theme;
    this.drawnAs = this.edge === "auto" ? theme : this.edge;
    const mat = this.mat[this.drawnAs];
    for (const line of this.lines.values()) {
      const p = line.userData.part;
      if (!p || !line.userData.meshId || !this.geoms.has(line.userData.meshId)) {
        line.visible = false;
        continue;
      }
      line.visible = p.mesh.visible && !p.hiddenFor;
      line.matrix.copy(p.mesh.matrix); // partsRoot is the identity (looks.js syncOutlines)
      line.matrixWorldNeedsUpdate = true;
      if (line.material !== mat) line.material = mat;
    }
  }

  state() {
    const parts = {};
    for (const [node, line] of this.lines) {
      parts[node] = { mesh: line.userData.meshId || null, visible: !!line.visible, n_edges: line.geometry?.index ? line.geometry.index.count / 2 : 0 };
    }
    return { on: this.on, indexLoaded: !!this.index, requests: this.requests, bytesFetched: this.bytesFetched, theme: this.theme, edge: this.edge, drawnAs: this.drawnAs, parts };
  }
}
