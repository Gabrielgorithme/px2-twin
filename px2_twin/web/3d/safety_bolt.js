// TOY-SAFE: the cross-bolt safety's own part, slid along its axis (y). The CAD draws it on Fire; Safe is SLIDE_MM toward
// -y (CAD-SAFE: the distance between its two detent grooves; the toy trigger pack measures it on the mesh, and
// test_toy_safety.py holds the two together). No sim moves it: a display rule. The detent wire stays where it is drawn.
//
// The part belongs to the static set (outline_merge.js): away from its CAD pose looks.js draws its own outline.
export const SAFETY_NODE = "SafetyBolt#1";
export const SLIDE_MM = 3.0;
export const SLIDE_S = 0.15; // Play: the time the drawn slide takes (assumed)

// Draw the bolt `mm` toward Safe (0: Fire, the CAD pose). True when it moved.
export function placeSafetyBolt(S, mm) {
  const m = S.byNode?.[SAFETY_NODE]?.mesh;
  if (!m || m.matrix.elements[13] === -mm || (mm === 0 && m.matrix.elements[13] === 0)) return false;
  m.matrixAutoUpdate = false;
  m.matrix.makeTranslation(0, -mm, 0);
  m.matrixWorld.copy(m.matrix); // partsRoot is the identity
  return true;
}

// The timeline's safety step (an option, off by default): Safe while the lever is stowed with the string on the nut,
// Fire again before the trigger is pulled. 0..1 over the stow phase: on in its first fifth, off in its last.
export function stowStep(payload, u) {
  const st = payload?.samples?.filter((s) => s.phase === "stow");
  if (!st?.length) return 0;
  const p = (u - st[0].u) / (st.at(-1).u - st[0].u || 1);
  const ramp = (x) => { const t = Math.min(1, Math.max(0, x / 0.2)); return t * t * (3 - 2 * t); };
  return p <= 0 || p >= 1 ? 0 : Math.min(ramp(p), ramp(1 - p));
}
