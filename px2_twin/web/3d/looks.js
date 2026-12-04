// Looks: realistic and engineering. A look only changes appearance, never geometry.
import * as THREE from "three";

// Realistic appearances per material class. Aluminium colour and roughness come from Gabriel's
// SolidWorks appearance "PX2 brushed plate aluminum.p2m" (col1 0.624 0.655 0.720, roughness 0.4).
// The others are display choices (assumed), not material data.
export const REALISTIC = {
  aluminium: { color: [0.624, 0.655, 0.72], metalness: 1.0, roughness: 0.4, source: "PX2 brushed plate aluminum.p2m" },
  steel: { color: [0.56, 0.57, 0.58], metalness: 1.0, roughness: 0.28, source: "display choice" },
  gfrp: { color: [0.62, 0.66, 0.45], metalness: 0.0, roughness: 0.45, source: "display choice (pultruded E-glass)" },
  dyneema: { color: [0.93, 0.93, 0.9], metalness: 0.0, roughness: 0.85, source: "display choice" },
  iglidur: { color: [0.2, 0.2, 0.22], metalness: 0.0, roughness: 0.7, source: "sldmat shader: dark grey low gloss plastic" },
  tpu: { color: [0.08, 0.08, 0.08], metalness: 0.0, roughness: 0.9, source: "sldmat shader: black soft touch plastic" },
  unassigned: { color: [1.0, 0.0, 1.0], metalness: 0.0, roughness: 0.6, source: "no material class: shown magenta" },
};

// Engineering look: flat, light, colour by material class, feature edges on.
export const ENGINEERING = {
  aluminium: 0xb9c3cf,
  steel: 0x7d8590,
  gfrp: 0x9fd18b,
  dyneema: 0xf2a33a,
  iglidur: 0x5b6bd6,
  tpu: 0x444444,
  unassigned: 0xff00ff,
};

const SELECT_EMISSIVE = new THREE.Color(0xff6a00);

export class LookManager {
  constructor(scene, renderer) {
    this.scene = scene;
    this.renderer = renderer;
    this.look = "realistic";
    this.cache = { realistic: {}, engineering: {} };
    this.envTex = null;
    this.edgeGroup = new THREE.Group();
    this.edgeGroup.name = "edges";
    this.edgeGroup.visible = false;
    scene.add(this.edgeGroup);
  }

  setEnvironment(tex) {
    this.envTex = tex;
  }

  material(look, cls) {
    const key = cls in REALISTIC ? cls : "unassigned";
    if (this.cache[look][key]) return this.cache[look][key];
    let m;
    if (look === "realistic") {
      const r = REALISTIC[key];
      m = new THREE.MeshStandardMaterial({
        color: new THREE.Color(...r.color),
        metalness: r.metalness,
        roughness: r.roughness,
        envMapIntensity: 0.55,
        side: THREE.DoubleSide,
      });
    } else {
      m = new THREE.MeshLambertMaterial({ color: ENGINEERING[key], side: THREE.DoubleSide });
    }
    m.userData = { look, cls: key };
    this.cache[look][key] = m;
    return m;
  }

  buildEdges(parts) {
    for (const p of parts) {
      const eg = new THREE.EdgesGeometry(p.mesh.geometry, 28);
      const line = new THREE.LineSegments(eg, new THREE.LineBasicMaterial({ color: 0x1b1f24 }));
      line.matrixAutoUpdate = false;
      line.matrix.copy(p.mesh.matrixWorld);
      line.userData.partNode = p.node;
      p.edges = line;
      this.edgeGroup.add(line);
    }
  }

  apply(look, parts, selected) {
    this.look = look;
    for (const p of parts) {
      const base = this.material(look, p.materialClass);
      if (p.node === selected) {
        const m = base.clone();
        m.emissive = SELECT_EMISSIVE.clone();
        m.emissiveIntensity = look === "realistic" ? 0.55 : 0.6;
        m.userData = { ...base.userData, selected: true };
        p.mesh.material = m;
      } else {
        p.mesh.material = base;
      }
    }
    const realistic = look === "realistic";
    this.scene.environment = realistic ? this.envTex : null;
    const bg = (this.bg || {})[realistic ? "realistic" : "engineering"]; // TWIN-UI: optional page override
    this.scene.background = bg ? (bg.isTexture ? bg : new THREE.Color(bg)) : new THREE.Color(realistic ? 0x15181c : 0xf4f5f7);
    this.renderer.toneMapping = realistic ? THREE.ACESFilmicToneMapping : THREE.NoToneMapping;
    this.renderer.toneMappingExposure = realistic ? 0.75 : 1.0;
    this.edgeGroup.visible = !realistic;
    for (const p of parts) if (p.edges) p.edges.visible = !realistic && p.mesh.visible;
  }
}
