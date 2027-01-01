// Looks: realistic only since TWIN-CLEAN-UI (Gabriel 12-13: "remove the engineering display mode"). A look only
// changes appearance, never geometry.
import * as THREE from "three";
import { mergedOutlineGeometry, mergedOutlineMaterial, nearIdentity, sameMatrix, OUTLINE_LAYER } from "./outline_merge.js";

// Realistic appearances per material class. Aluminium colour and roughness come from Gabriel's
// SolidWorks appearance "PX2 brushed plate aluminum.p2m" (col1 0.624 0.655 0.720, roughness 0.4).
// The others are display choices (assumed), not material data.
export const REALISTIC = {
  aluminium: { color: [0.624, 0.655, 0.72], metalness: 1.0, roughness: 0.4, source: "PX2 brushed plate aluminum.p2m" },
  steel: { color: [0.56, 0.57, 0.58], metalness: 1.0, roughness: 0.28, source: "display choice" },
  gfrp: { color: [0.62, 0.66, 0.45], metalness: 0.0, roughness: 0.45, source: "display choice (pultruded E-glass)" },
  dyneema: { color: [0.93, 0.93, 0.9], metalness: 0.0, roughness: 0.85, source: "display choice" },
  wood: { hex: "#6b4630", color: [0.147, 0.061, 0.03], metalness: 0.0, roughness: 0.6, source: "display choice (walnut)" },
  iglidur: { color: [0.2, 0.2, 0.22], metalness: 0.0, roughness: 0.7, source: "sldmat shader: dark grey low gloss plastic" },
  tpu: { color: [0.08, 0.08, 0.08], metalness: 0.0, roughness: 0.9, source: "sldmat shader: black soft touch plastic" },
  unassigned: { color: [1.0, 0.0, 1.0], metalness: 0.0, roughness: 0.6, source: "no material class: shown magenta" },
};

// TWIN-UI4-B: the realistic look per CAD part, from the CAD materials (Gabriel 12-05: "effort colours off" is a
// render with the real materials, limbs black). STEP carries no material, so the mesh export's parts.json has a class
// per name rule (aluminium, steel, ...); the alloy comes from the CAD reads below, first matching rule wins:
//   data/cad_exports/2026-11-30_v1/mass_properties.json (every part's SolidWorks material), then the later changes:
//   CAD-A (cam 7075-T6), CAD-B / TIP-PIN (LimbClamp 7075-T6), CAD-C (PlateSliderV3, SliderSpacer 7075-T6),
//   CAD-D (TriggerLeft/Right 7075-T6, Sear 1.7225 = 4140), CAD-D4 (TriggerPivotPin alloy steel), CAD-D5 (trigger small
//   parts alloy steel, EccentricBush 7075-T6), CAD-A3 (Tensioner 7075-T6), CAD-GAB2 (LimbClampSpacer black PLA),
//   DESIGN_LOCK section 3 (NutV2 is D2 tool steel 58-61 HRC, frozen; the CAD still says 7075-T6),
//   section 4 (dowels: hardened ISO 8734), CAD-GAB3 (TriggerReleaseBlock 7075-T6), BOLT-VANES (bolt Ti-6Al-4V, fletch
//   black PLA), CAD-TOUCH 12-14 (RiserLeft/Right, ExtLimbClamp + mirror, CableKnob 7075-T6; strings Dyneema). iglidur W300 is igus' yellow grade (the CAD's material, parts.json says G).
// Colours and finishes are display choices (assumed): bare machined aluminium, black-oxide socket screws, bright
// zinc nuts and washers, ground dowels, natural POM. Strings keep the neutral Dyneema colour (no colour in the data).
export const REAL_MATERIALS = {
  al6061: { color: [0.624, 0.655, 0.72], metalness: 1.0, roughness: 0.4, cad: "6061-T6", source: "PX2 brushed plate aluminum.p2m" },
  al7075: { hex: "#a9adb3", metalness: 1.0, roughness: 0.34, cad: "7075-T6", source: "display choice, a shade warmer than 6061" },
  limb: { hex: "#0b0c0d", metalness: 0.0, roughness: 0.32, cad: "GFRP UD glass-epoxy (bow limb)", source: "Gabriel 12-05: limbs black (gloss black laminate)" },
  pla: { hex: "#141516", metalness: 0.0, roughness: 0.62, cad: "PLA black (3D printed)", source: "CAD-GAB2 shader: black satin plastic" },
  tpu: { hex: "#151515", metalness: 0.0, roughness: 0.9, cad: "TPU 95A", source: "sldmat shader: black soft touch plastic" },
  iglidur: { hex: "#e3b51e", metalness: 0.0, roughness: 0.6, cad: "iglidur W300", source: "igus W300 yellow" },
  pom: { hex: "#ecebe4", metalness: 0.0, roughness: 0.5, cad: "POM acetal copolymer", source: "natural POM" },
  screw: { hex: "#26282b", metalness: 0.85, roughness: 0.42, cad: "alloy steel", source: "display choice: black-oxide socket screw" },
  zinc: { hex: "#b9bec4", metalness: 1.0, roughness: 0.3, cad: "alloy steel", source: "display choice: bright zinc nut / washer" },
  dowel: { hex: "#c4c7cb", metalness: 1.0, roughness: 0.18, cad: "alloy steel, hardened ISO 8734 dowel", source: "display choice: ground steel" },
  spring: { hex: "#3a3d41", metalness: 0.9, roughness: 0.35, cad: "alloy steel (spring wire)", source: "display choice: oiled spring steel" },
  toolsteel: { hex: "#8e9399", metalness: 1.0, roughness: 0.24, cad: "D2 tool steel 58-61 HRC (DESIGN_LOCK 3, frozen nut)", source: "display choice: hardened, ground" },
  steel4140: { hex: "#7d8288", metalness: 1.0, roughness: 0.3, cad: "1.7225 (42CrMo4 = 4140)", source: "display choice: hardened steel" },
  steel: { hex: "#a3a8ae", metalness: 1.0, roughness: 0.28, cad: "alloy steel", source: "display choice" },
  ti64: { hex: "#8f9196", metalness: 1.0, roughness: 0.36, cad: "Ti-6Al-4V STA (Bolt_B250, CAD read 2026-12-12_sync2)", source: "display choice: bare titanium" },
  walnut: { hex: "#6b4630", metalness: 0.0, roughness: 0.6, cad: "Teak in the CAD file (walnut is planned)", source: "display choice: oiled walnut" }, // CAD-RESYNC-HANDLE
  dyneema: { color: [0.93, 0.93, 0.9], metalness: 0.0, roughness: 0.85, cad: "Dyneema (UHMWPE fibre)", source: "neutral (the data gives no string colour)" },
};
export const REAL_RULES = [
  [/String\^|Spring\^|^(Load|Preload)(PrimaryString|Cable[PM])_ext$/, "dyneema"],
  [/^25mm Limb|Limb$/, "limb"],
  [/LimbClampSpacer/, "pla"],
  [/LimbCushion/, "tpu"],
  [/^HandleSeal$/, "tpu"], // CAD-RESYNC-REAR: the folding handle's printed soft strip, black soft touch in the CAD
  [/^StopBlock98A$/, "tpu"], // TWIN-SEAR-1219: the printed Flexfill 98A sear-stop block takes the existing TPU look
  [/^BackerBar7075$/, "al7075"], // TWIN-SEAR-1219: the 2.5 mm 7075-T6 backer bar takes the existing 7075 look
  [/^BackerFlatHSS2x4$/, "steel"], // HSS-FATIGUE: the bought hardened HSS flat that replaces BackerBar7075 (SEAR-BACKER) takes the existing steel look; mapped by name, applies when the part reaches the mesh set (CAD-RESYNC-1220)
  [/IgliCoating|Oblong Slider/, "iglidur"],
  [/Thick Spacer/, "pom"],
  [/^NutV2$/, "toolsteel"],
  [/^BoltFletch$/, "pla"],
  [/^Bolt_B\d+/, "ti64"],
  [/^Sear$/, "al7075"], // HSS-FATIGUE: the Sear is all-7075-T6 (DESIGN_LOCK, Gabriel 12-17); takes the existing 7075 look
  [/^SearRoller$/, "steel4140"],
  [/^(Trigger|Sear|BoltHold)Spring$|^(Safety)?DetentWire$/, "spring"],
  [/^Handle(Wood|Cheek)(Left|Middle|Right)$/, "walnut"], // CAD-RESYNC-HANDLE: the folding handle's parts, their CAD materials
  [/^Handle(Bone(Left|Right)|BowPiece|Key|LinkLong|LinkShort|Lever|Spacer)$/, "al7075"],
  [/^HandlePin(Long|Short)$/, "dowel"],
  [/^HandleSpring$/, "spring"],
  [/Dowel|^(Mirror)?6X25$|^StopPin|PivotPin$|Axle$|Needle$/, "dowel"],
  [/Nut$|Washer$/, "zinc"],
  [/^(Mirror)?M\d|^Safety(Stop)?Bolt$|^TriggerPlunger$/, "screw"],
  [/^(Mirror)?LeftCam$|^PlateMidarmV2|^PlateSliderV3|^SliderSpacer$|^(Mirror)?LimbClamp|^Tensioner$|^Trigger(Left|Right)$|^EccentricBush$|^BoltHoldArm$|^TriggerReleaseBlock$|^(Mirror)?SliderBody_MidPlateV2$|^Riser(Left|Right)$|^(Mirror)?ExtLimbClamp$|^CableKnob$/, "al7075"],
];
const CLASS_REAL = { aluminium: "al6061", steel: "steel", gfrp: "limb", dyneema: "dyneema", iglidur: "iglidur", tpu: "tpu", wood: "walnut" };
const _realKeyCache = new Map();
// The realistic appearance key of one CAD part: its product's rule, else its material class's, else "unassigned".
export function realKey(product, cls) {
  const ck = `${product || ""}\0${cls || ""}`;
  let hit = _realKeyCache.get(ck);
  if (hit !== undefined) return hit;
  for (const [rx, k] of REAL_RULES) {
    if (rx.test(product || "")) {
      _realKeyCache.set(ck, k);
      return k;
    }
  }
  hit = CLASS_REAL[cls] || "unassigned";
  _realKeyCache.set(ck, hit);
  return hit;
}
export const realAppearance = (product, cls) => {
  const k = realKey(product, cls);
  return { key: k, ...(REAL_MATERIALS[k] || { ...REALISTIC.unassigned, cad: "none" }) };
};

const SELECT_EMISSIVE = new THREE.Color(0xff6a00);

// TWIN-EDGE (Gabriel 12-05): thin part outlines, on by default in both looks, so touching parts of one colour can be
// told apart. Method: each part's own feature edges (faces meeting at EDGE_ANGLE_DEG or more, plus open mesh edges),
// not a screen-space pass: two flush plates of one colour have the same depth and normal at their joint, so a
// depth / normal pass cannot see it, and a part-id pass would draw all the geometry a second time (a phone). The lines
// index the mesh's own position buffer: no copy, and a bent limb's edges follow it with nothing rebuilt.
export const EDGE_ANGLE_DEG = 28; // in the gap of this export's face angles: tessellation below ~20 deg, CAD edges 35+
// Line colour by the part's own colour (linear luminance), so it shows on black limbs and the 0.0 blue as well as on
// bare aluminium and yellow. Display choices (assumed).
export const EDGE_SPLIT_LUM = 0.12;
export const EDGE_ON_DARK = { color: 0xb4bdc7, opacity: 0.55 };
export const EDGE_ON_LIGHT = { color: 0x0d1014, opacity: 0.6 };
const EDGE_PULL = 0.999; // lines drawn 0.1 % of the view distance toward the camera (no z-fight, no screen shift)

// Index pairs (into the geometry's own position attribute) of its feature edges.
export function featureEdgeIndex(geometry, angleDeg = EDGE_ANGLE_DEG) {
  const pos = geometry.attributes.position;
  const idx = geometry.index;
  const n = idx ? idx.count : pos.count;
  const at = idx ? (k) => idx.getX(k) : (k) => k;
  const weld = new Map();
  const id = new Int32Array(pos.count);
  for (let v = 0; v < pos.count; v++) {
    const key = `${Math.round(pos.getX(v) * 1e4)},${Math.round(pos.getY(v) * 1e4)},${Math.round(pos.getZ(v) * 1e4)}`;
    let w = weld.get(key);
    if (w === undefined) weld.set(key, (w = weld.size));
    id[v] = w;
  }
  const N = weld.size;
  const cosT = Math.cos((angleDeg * Math.PI) / 180);
  const open = new Map(); // edge key -> {a, b, nx, ny, nz} of its first face
  const out = [];
  const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), nm = new THREE.Vector3(), e = new THREE.Vector3();
  for (let t = 0; t + 2 < n; t += 3) {
    const v = [at(t), at(t + 1), at(t + 2)];
    if (id[v[0]] === id[v[1]] || id[v[1]] === id[v[2]] || id[v[0]] === id[v[2]]) continue;
    a.fromBufferAttribute(pos, v[0]); b.fromBufferAttribute(pos, v[1]); c.fromBufferAttribute(pos, v[2]);
    nm.subVectors(b, a).cross(e.subVectors(c, a));
    if (nm.lengthSq() < 1e-20) continue;
    nm.normalize();
    for (let k = 0; k < 3; k++) {
      const p = v[k], q = v[(k + 1) % 3];
      const key = id[p] < id[q] ? id[p] * N + id[q] : id[q] * N + id[p];
      const first = open.get(key);
      if (first === undefined) open.set(key, { a: p, b: q, x: nm.x, y: nm.y, z: nm.z });
      else if (first) {
        const d = first.x * nm.x + first.y * nm.y + first.z * nm.z;
        // d near -1 is a triangle wound the wrong way in the tessellation (Sear), not an edge of the part
        if (d <= cosT && d > -0.99) out.push(first.a, first.b);
        open.set(key, null);
      }
    }
  }
  for (const f of open.values()) if (f) out.push(f.a, f.b); // open mesh edges
  return new Uint32Array(out);
}

function edgeMaterial({ color, opacity }) {
  const m = new THREE.LineBasicMaterial({ color, opacity, transparent: true, depthWrite: false, toneMapped: false });
  m.onBeforeCompile = (sh) => {
    sh.vertexShader = sh.vertexShader.replace("#include <project_vertex>",
      `#include <project_vertex>\n  mvPosition.xyz *= ${EDGE_PULL};\n  gl_Position = projectionMatrix * mvPosition;`);
  };
  m.customProgramCacheKey = () => "px2-outline";
  return m;
}

export class LookManager {
  constructor(scene, renderer) {
    this.scene = scene;
    this.renderer = renderer;
    this.look = "realistic";
    this.cache = { realistic: {} };
    this.envTex = null;
    this.edgeGroup = new THREE.Group();
    this.edgeGroup.name = "edges";
    this.outlines = true; // TWIN-EDGE: on by default (?outlines=0, or More -> Outlines on the workstation)
    this.edgeGroup.visible = true;
    this.edgeMat = { onDark: edgeMaterial(EDGE_ON_DARK), onLight: edgeMaterial(EDGE_ON_LIGHT) };
    // TOY-OUTLINE: the static parts' outlines in one draw (outline_merge.js); ?outlines=parts keeps one draw per part
    this.outlineMerge = true;
    this.merged = null; // { line, nodes: Set, key } of the current payload, or null
    this._mergedMat = null;
    this.materialsCreated = 0;
    this._bgColor = new THREE.Color();
    this._selMat = null;
    this._selBase = null;
    this._selLook = null;
    scene.add(this.edgeGroup);
  }

  setEnvironment(tex) {
    this.envTex = tex;
  }

  // one material per CAD appearance (realKey of the product)
  material(look, cls, product) {
    look = "realistic";
    const key = realKey(product, cls);
    if (this.cache[look][key]) return this.cache[look][key];
    const r = REAL_MATERIALS[key] || REALISTIC.unassigned;
    const m = new THREE.MeshStandardMaterial({
      color: r.hex ? new THREE.Color(r.hex) : new THREE.Color(...r.color),
      metalness: r.metalness,
      roughness: r.roughness,
      envMapIntensity: 0.55,
      side: THREE.DoubleSide,
    });
    this.materialsCreated += 1;
    m.userData = { look, cls, real: key };
    this.cache[look][key] = m;
    return m;
  }

  buildEdges(parts) {
    for (let k = 0; k < parts.length; k++) {
      const p = parts[k];
      const g = p.mesh.geometry;
      if (!g.boundingSphere) g.computeBoundingSphere();
      const eg = new THREE.BufferGeometry();
      eg.setAttribute("position", g.attributes.position);
      eg.setIndex(new THREE.BufferAttribute(featureEdgeIndex(g), 1));
      eg.boundingSphere = g.boundingSphere; // the same object: a bent limb's recompute updates both
      const line = new THREE.LineSegments(eg, this.edgeMat.onLight);
      line.matrixAutoUpdate = false;
      line.matrix.copy(p.mesh.matrixWorld);
      line.userData.partNode = p.node;
      line.userData.slot = k; // TOY-OUTLINE: the part's index in the merged outlines' state array
      p.edges = line;
      this.edgeGroup.add(line);
    }
  }

  setOutlines(on) {
    this.outlines = !!on;
    this.edgeGroup.visible = this.outlines;
  }

  // TOY-OUTLINE: draw the outlines of each group (outline_merge.js outlineGroups: the parts static over the payload,
  // and each moving rigid body's parts) from one merged geometry, built once per payload (kept when the next payload
  // has the same groups). The parts' own LineSegments stay (state, checks) on a layer the camera does not draw.
  // Returns true when the geometry was rebuilt.
  mergeOutlines(parts, groups) {
    const want = [{ key: "static", nodes: groups.static, body: false }, ...groups.bodies.map((g) => ({ ...g, body: true }))].filter((g) => g.nodes.size);
    const key = want.map((g) => `${g.key}:${[...g.nodes].sort().join("|")}`).join("\n");
    if (this.merged && this.merged.key === key && this.merged.parts === parts) return false;
    for (const g of this.merged?.groups || []) {
      this.edgeGroup.remove(g.line);
      g.line.geometry.dispose();
    }
    this.merged = null;
    for (const p of parts) if (p.edges) p.edges.userData.merged = null;
    if (want.length) {
      if (!this._mergedMat || this._mergedMat.userData.outlineState.length < 4 * Math.ceil(parts.length / 4)) {
        this._mergedMat?.dispose();
        this._mergedMat = mergedOutlineMaterial(parts.length, this.edgeMat.onDark, this.edgeMat.onLight, EDGE_PULL);
      }
      const out = [];
      for (const g of want) {
        const line = new THREE.LineSegments(mergedOutlineGeometry(parts, g.nodes), this._mergedMat);
        line.name = `edges-merged:${g.key}`;
        line.matrixAutoUpdate = false;
        line.userData.mergedOutlines = g.key;
        const members = parts.filter((p) => g.nodes.has(p.node));
        const entry = { key: g.key, line, nodes: g.nodes, body: g.body, src: g.body ? members[0].mesh : null };
        for (const p of members) p.edges.userData.merged = entry;
        out.push(entry);
      }
      this.merged = { groups: out, key, parts, nodes: new Set(want.flatMap((g) => [...g.nodes])) };
    }
    this._placeMerged();
    return true;
  }

  setOutlineMerge(on) {
    this.outlineMerge = !!on;
    this._placeMerged();
  }

  _placeMerged() {
    const m = this.merged;
    const active = !!(m && this.outlineMerge);
    for (const g of m?.groups || []) {
      if (active && g.line.parent !== this.edgeGroup) this.edgeGroup.add(g.line);
      if (!active && g.line.parent) this.edgeGroup.remove(g.line);
    }
    for (const p of m ? m.parts : []) if (p.edges && (!active || !p.edges.userData.merged)) p.edges.layers.set(0);
  }

  // Before every render: an outline shows with its part (hidden parts, cut-aways, parts replaced by a string tube) and
  // takes the line colour that contrasts with the colour the part has now (the effort colours change per sample).
  // TOY-OUTLINE: a merged part's visible + dark / light becomes its value in the merged state array (a uniform: no
  // upload); a merged part that is not where its group draws it (a static part away from its CAD pose, a body part
  // away from its body's matrix: a later mode moved it) falls back to its own outline.
  syncOutlines(parts) {
    if (!this.outlines) return;
    const st = this.merged && this.outlineMerge ? this._mergedMat.userData.outlineState : null;
    if (st) for (const g of this.merged.groups) if (g.body) g.line.matrix.copy(g.src.matrix); // a body: its parts' matrix
    for (const p of parts) {
      const e = p.edges;
      if (!e) continue;
      e.visible = p.mesh.visible && !p.hiddenFor;
      e.matrix.copy(p.mesh.matrix); // partsRoot is the identity
      const uLum = p.mesh.material.userData?.outlineLum;
      const c = p.mesh.material.color;
      const lum = typeof uLum === "number" ? uLum : 0.2126 * c.r + 0.7152 * c.g + 0.0722 * c.b;
      e.material = lum < EDGE_SPLIT_LUM ? this.edgeMat.onDark : this.edgeMat.onLight;
      const g = e.userData.merged;
      if (st && g) {
        const inMerge = g.body ? sameMatrix(p.mesh.matrix, g.line.matrix) : nearIdentity(p.mesh.matrix);
        st[e.userData.slot] = inMerge && e.visible ? (e.material === this.edgeMat.onDark ? 1 : 2) : 0;
        const mask = inMerge ? 1 << OUTLINE_LAYER : 1;
        if (e.layers.mask !== mask) e.layers.mask = mask;
      }
    }
  }

  apply(look, parts, selected) {
    look = "realistic"; // TWIN-CLEAN-UI: the only look
    this.look = look;
    let usedSel = false;
    for (const p of parts) {
      let key = p._lookKey?.[look];
      if (key === undefined) {
        key = realKey(p.product, p.materialClass);
        (p._lookKey ||= {})[look] = key;
      }
      const base = this.cache[look][key] || this.material(look, p.materialClass, p.product);
      if (p.node === selected) {
        usedSel = true;
        if (!this._selMat || this._selBase !== base || this._selLook !== look) {
          if (this._selMat) this._selMat.dispose();
          const m = base.clone();
          this.materialsCreated += 1;
          m.emissive.copy(SELECT_EMISSIVE);
          m.emissiveIntensity = 0.55;
          m.userData = { ...base.userData, selected: true };
          this._selMat = m;
          this._selBase = base;
          this._selLook = look;
        }
        p.mesh.material = this._selMat;
      } else {
        p.mesh.material = base;
      }
    }
    if (!usedSel && this._selMat) {
      this._selMat.dispose();
      this._selMat = null;
      this._selBase = null;
      this._selLook = null;
    }
    this.scene.environment = this.envTex;
    const bg = (this.bg || {}).realistic; // TWIN-UI: optional page override
    if (bg && bg.isTexture) {
      this.scene.background = bg;
    } else {
      this._bgColor.set(bg != null ? bg : 0x15181c);
      this.scene.background = this._bgColor;
    }
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
    this.renderer.toneMappingExposure = 0.75;
    this.edgeGroup.visible = this.outlines;
  }
}
