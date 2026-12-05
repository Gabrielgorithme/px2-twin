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

// TWIN-UI4-B: the realistic look per CAD part, from the CAD materials (Gabriel 12-05: "effort colours off" is a
// render with the real materials, limbs black). STEP carries no material, so the mesh export's parts.json has a class
// per name rule (aluminium, steel, ...); the alloy comes from the CAD reads below, first matching rule wins:
//   data/cad_exports/2026-11-30_v1/mass_properties.json (every part's SolidWorks material), then the later changes:
//   CAD-A (cam 7075-T6), CAD-B / TIP-PIN (LimbClamp 7075-T6), CAD-C (PlateSliderV3, SliderSpacer 7075-T6),
//   CAD-D (TriggerLeft/Right 7075-T6, Sear 1.7225 = 4140), CAD-D4 (TriggerPivotPin alloy steel), CAD-D5 (trigger small
//   parts alloy steel, EccentricBush 7075-T6), CAD-A3 (Tensioner 7075-T6), CAD-GAB2 (LimbClampSpacer black PLA),
//   DESIGN_LOCK section 3 (NutV2 is D2 tool steel 58-61 HRC, frozen; the CAD still says 7075-T6),
//   section 4 (dowels: hardened ISO 8734). iglidur W300 is igus' yellow grade (the CAD's material, parts.json says G).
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
  dyneema: { color: [0.93, 0.93, 0.9], metalness: 0.0, roughness: 0.85, cad: "Dyneema (UHMWPE fibre)", source: "neutral (the data gives no string colour)" },
};
export const REAL_RULES = [
  [/String\^|Spring\^/, "dyneema"],
  [/^25mm Limb|Limb$/, "limb"],
  [/LimbClampSpacer/, "pla"],
  [/LimbCushion/, "tpu"],
  [/IgliCoating|Oblong Slider/, "iglidur"],
  [/Thick Spacer/, "pom"],
  [/^NutV2$/, "toolsteel"],
  [/^TriggerReleaseBlock$/, "toolsteel"],
  [/^Sear(Roller)?$/, "steel4140"],
  [/^(Trigger|Sear)Spring$|^DetentWire$/, "spring"],
  [/Dowel|^(Mirror)?6X25$|^StopPin|PivotPin$|Axle$|Needle$/, "dowel"],
  [/Nut$|Washer$/, "zinc"],
  [/^(Mirror)?M\d|^SafetyStopBolt$|^TriggerPlunger$/, "screw"],
  [/^(Mirror)?LeftCam$|^PlateMidarmV2|^PlateSliderV3|^SliderSpacer$|^(Mirror)?LimbClamp|^Tensioner$|^Trigger(Left|Right)$|^EccentricBush$/, "al7075"],
];
const CLASS_REAL = { aluminium: "al6061", steel: "steel", gfrp: "limb", dyneema: "dyneema", iglidur: "iglidur", tpu: "tpu" };
// The realistic appearance key of one CAD part: its product's rule, else its material class's, else "unassigned".
export function realKey(product, cls) {
  for (const [rx, k] of REAL_RULES) if (rx.test(product || "")) return k;
  return CLASS_REAL[cls] || "unassigned";
}
export const realAppearance = (product, cls) => {
  const k = realKey(product, cls);
  return { key: k, ...(REAL_MATERIALS[k] || { ...REALISTIC.unassigned, cad: "none" }) };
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

  // realistic: one material per CAD appearance (realKey of the product); engineering: one per material class
  material(look, cls, product) {
    const key = look === "realistic" ? realKey(product, cls) : cls in REALISTIC ? cls : "unassigned";
    if (this.cache[look][key]) return this.cache[look][key];
    let m;
    if (look === "realistic") {
      const r = REAL_MATERIALS[key] || REALISTIC.unassigned;
      m = new THREE.MeshStandardMaterial({
        color: r.hex ? new THREE.Color(r.hex) : new THREE.Color(...r.color),
        metalness: r.metalness,
        roughness: r.roughness,
        envMapIntensity: 0.55,
        side: THREE.DoubleSide,
      });
    } else {
      m = new THREE.MeshLambertMaterial({ color: ENGINEERING[key], side: THREE.DoubleSide });
    }
    m.userData = { look, cls: look === "realistic" ? cls : key, real: look === "realistic" ? key : null };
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
      const base = this.material(look, p.materialClass, p.product);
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
