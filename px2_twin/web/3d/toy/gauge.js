// TOY-LEVER (Play mode, step 3): the force gauge at the grip. DOM only (no three.js import): the caller gives the
// grip's screen point. Numbers refresh at about 10 Hz (update(..., now)); the position every frame (place()).
//
// It shows, each with its provenance:
//   - the hand force now: the lever model's hand torque / grip radius (simulated, reduced model; + = pulling);
//   - the sims' quasi-static hand force at this angle, pulling and letting back (simulated, carriage_statics through
//     the toy pack's cocking table);
//   - the 120 N limit at the ArmSpacer grip (requirement: run2/DESIGN_LOCK.md, LimitsSpec.hand_force_target), the bar's
//     full width. The hand model's own force cap (150 N, LimitsSpec.hand_force_limit_N) is another number: the virtual
//     hand can pull past the limit, and its note names the cap.
// From stowed to the catch the string is off the hooks: the gauge reads no load and says that no model of the hand
// load exists there. A quiet "virtual hand" marker explains, on click, that the lever follows the cursor through an
// assumed spring-damper.

import { provChip } from "../overlays.js";

export const HAND_LIMIT_N = 120;

const NOTE_HAND = (K, cap, lim) => `The lever is not glued to the cursor: a virtual hand pulls it towards the cursor with a
  spring of ${K.toFixed(0)} N/mm at the grip, critically damped, that can never pull or push harder than ${cap} N
  (the model's cap, not the ${lim} N design limit). So the lever lags the cursor when the bow pushes back, and stops
  short when the cap is reached. The spring and its damping are <b>assumed</b> (the hand is you, not the bow); the forces it meets are the
  sims'.`;
const NOTE_STOW = `From the stowed lever to the catch the string is off the hooks: the hand only moves the lever, the
  midarm and the carriage (their weight and slot friction are not in the sims). No model of the hand load exists
  there, so the gauge shows none.`;
// TOY-LATCH: after the hand-over the nut holds the string and the lever chain runs unloaded
export const NOTE_NUT = `The sear holds the nut and the nut holds the string: the carriage teeth have let go of it. The
  hand only moves the lever, the midarm and the carriage (their weight and slot friction are not in the sims). No
  model of the hand load exists for this unloaded lever, so the gauge shows none.`;

// TOY-POLISH: a gauge's top-left corner beside a point (px, relative to the host), kept inside the host: on the side
// where it fits (the phone's one-column view is 390 px wide), never over the point itself unless the host is smaller
export function besidePoint(el, host, xy, dx, dy) {
  const w = el.offsetWidth, h = el.offsetHeight;
  const W = host?.clientWidth || 0, H = host?.clientHeight || 0;
  let x = xy[0] + dx, y = xy[1] + dy;
  // Gabriel 12-20 (1920x1080): on the one-canvas page the stage runs under the side rails and the top bar; keep the
  // tooltip in the free middle so it never sits behind a panel
  let x0 = 0, x1 = W, y0 = 0;
  const hr = host?.getBoundingClientRect?.();
  const L = document.getElementById("va-left"), R = document.getElementById("va-right"), T = document.querySelector(".va-top");
  if (hr && L?.offsetWidth) x0 = Math.max(x0, L.getBoundingClientRect().right - hr.left + 6);
  if (hr && R?.offsetWidth) x1 = Math.min(x1, R.getBoundingClientRect().left - hr.left - 6);
  if (hr && T?.offsetHeight) y0 = Math.max(y0, T.getBoundingClientRect().bottom - hr.top + 4);
  if (x1 - x0 < w) { x0 = 0; x1 = W; }
  if (W && w) {
    if (x + w > x1) x = xy[0] - Math.abs(dx) - w; // the other side of the point
    x = Math.max(x0, Math.min(x1 - w, x));
  }
  if (H && h) y = Math.max(Math.min(y0, H - h), Math.min(H - h, y));
  return [Math.round(x), Math.round(y)];
}

export class Gauge {
  constructor(host, { limitN = HAND_LIMIT_N, capN, handK_N_per_mm, qsSrc }) {
    this.limitN = limitN;
    const el = document.createElement("div");
    el.id = "toy-gauge";
    el.className = "toy-gauge";
    el.innerHTML = `<div class="toy-g-bar" title="0 to ${limitN} N"><i class="toy-g-now"></i><i class="toy-g-qs"></i></div>
      <div class="toy-g-row" id="toy-g-now">hand now <b>–</b></div>
      <div class="toy-g-row" id="toy-g-qs">sims here <b>–</b></div>
      <div class="toy-g-row" id="toy-g-lim">limit <b>${limitN} N</b> <span class="muted">requirement (LimitsSpec.hand_force_target)</span></div>
      <button type="button" class="toy-mark" id="toy-g-hand" aria-expanded="false" title="how the lever follows the cursor">virtual hand ${provChip("assumed")}</button>
      <div class="toy-note toy-g-note" id="toy-g-note" hidden></div>`;
    host.append(el);
    this.el = el;
    this.host = host;
    this.qsSrc = qsSrc;
    this.$ = (id) => el.querySelector(`#${id}`);
    this.bar = el.querySelector(".toy-g-now");
    this.qsMark = el.querySelector(".toy-g-qs");
    const note = this.$("toy-g-note");
    this.$("toy-g-hand").addEventListener("click", (e) => {
      e.stopPropagation();
      const open = note.hidden || note.dataset.what !== "hand";
      note.innerHTML = NOTE_HAND(handK_N_per_mm, capN, limitN);
      note.dataset.what = "hand";
      note.hidden = !open;
      this.$("toy-g-hand").setAttribute("aria-expanded", String(open));
    });
    this.lastT = -Infinity;
    this.shown = null;
  }

  // x, y: the grip on screen (px, relative to the host); null hides the gauge
  place(xy) {
    if (!xy) {
      this.el.style.visibility = "hidden";
      return;
    }
    this.el.style.visibility = "";
    const [x, y] = besidePoint(this.el, this.host, xy, 18, -30);
    this.el.style.transform = `translate(${x}px, ${y}px)`;
  }

  // v: { F (N, + pulling), onHooks, qsPull, qsReturn }; now: ms (the numbers refresh at ~10 Hz unless force)
  update(v, now, force = false) {
    if (!force && now - this.lastT < 100) return false;
    this.lastT = now;
    const lim = this.limitN;
    if (!v.onHooks) {
      this.$("toy-g-now").innerHTML = `hand now <b>no load</b> <span class="muted">${v.why || "string off the hooks"}</span>`;
      this.$("toy-g-qs").innerHTML = `sims here <b>none</b> <button type="button" class="toy-mark" id="toy-g-stow" title="why no value">no model here</button>`;
      this.$("toy-g-stow").addEventListener("click", (e) => {
        e.stopPropagation();
        const note = this.$("toy-g-note");
        note.innerHTML = v.note || NOTE_STOW;
        note.dataset.what = "stow";
        note.hidden = false;
      });
      this.bar.style.width = "0%";
      this.qsMark.style.display = "none";
      this.shown = { F: null, qsPull: null, qsReturn: null, onHooks: false };
      return true;
    }
    this.$("toy-g-now").innerHTML = `hand now <b>${v.F.toFixed(1)} N</b> ${provChip("simulated")} <span class="muted">live lever model (reduced)</span>`;
    this.$("toy-g-qs").innerHTML = `sims here <b>${v.qsPull.toFixed(1)} N</b> pulling · <b>${v.qsReturn.toFixed(1)} N</b> letting back ${provChip("simulated")} <span class="muted" title="${this.qsSrc}">carriage_statics, quasi-static</span>`;
    this.bar.style.width = `${Math.max(0, Math.min(100, (100 * v.F) / lim))}%`;
    this.bar.classList.toggle("neg", v.F < 0);
    this.qsMark.style.display = "";
    this.qsMark.style.left = `${Math.max(0, Math.min(100, (100 * v.qsPull) / lim))}%`;
    this.shown = { F: v.F, qsPull: v.qsPull, qsReturn: v.qsReturn, onHooks: true };
    return true;
  }

  remove() {
    this.el.remove();
  }
}
