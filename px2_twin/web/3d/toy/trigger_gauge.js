// TOY-TRIG (Play mode): the finger-force gauge at the trigger. DOM only (no three.js), the lever gauge's panel style
// (toy.css .toy-gauge). Numbers are written at the page's 10 Hz read-out tick.
//
// It shows, each with its provenance:
//   - the finger now: the live trigger model's finger torque / finger radius (simulated, reduced model);
//   - the sim's value at this angle: the finger force that holds the trigger there, pulling and letting back
//     (simulated, latch_contact's pull statics through the toy pack part=trigger at the build's latched force); with
//     nothing latched, the trigger spring alone (the sim's constant torque), and the gauge says so;
//   - the 10 N minimum and 45 N cap of the trigger pull as marks on the bar, and the 15 N target in words (requirement,
//     run2/lock/0_rules_and_sources.md rows 1 and 2: minimum and target Gabriel 12-21, cap a guideline of 12-03; the
//     45 N cap is also the finger model's limit);
//   - an angle bar with the friction-held band (where a released trigger stays): a quiet marker explains it on click
//     (friction assumed).

import { provChip } from "../overlays.js";
import { besidePoint } from "./gauge.js";

export const MIN_N = 10;
export const TARGET_N = 15;
export const CAP_N = 45;
const BAR_N = 50; // the force bar spans 0..50 N so that the cap mark sits inside it

const NOTE_FINGER = (K, r, cap) => `The trigger is not glued to the cursor: a virtual finger pushes it towards the cursor
  through a stiff spring (${K} N m/rad at the pivot, critically damped) at ${r} mm from the pivot, and it can only push,
  never pull, and never harder than ${cap} N. The cursor gives a precision drag: rest to the break is about 150 px on
  screen whatever the zoom. The finger and its spring are <b>assumed</b>; the forces it meets are the latch sim's.`;
const NOTE_SPRING = `Nothing is latched: the nut does not hold the string, so the sear does not press on the trigger. The
  trigger moves against its own spring alone (the latch sim's constant spring torque, 150 N mm), and the gauge's sim
  value is that spring.`;
export const NOTE_BAND = (b) => `Let go of the trigger between ${b.lo.toFixed(2)}° and ${b.hi.toFixed(2)}° and it stays
  where you left it: there the string's push through the nut and the sear, plus the trigger spring, is smaller than the
  friction at the two contacts, so nothing moves it back. Below ${b.lo.toFixed(2)}° it comes back to rest by itself; at
  ${b.hi.toFixed(2)}° the sear lets the nut go (the break). The band comes from the latch sim's statics at the build's
  latched force; the friction in it is <b>assumed</b> (nut-sear mu ${b.mu_ns}, sear-trigger mu ${b.mu_st}, the build's
  design values). With more friction the band widens (TOY-TRIG-REF's sweep: 2.89-3.82° at mu 0.30).`;

export class TriggerGauge {
  constructor(host, { K, rMm, breakDeg, band, src }) {
    const el = document.createElement("div");
    el.id = "toy-tgauge";
    el.className = "toy-gauge toy-tgauge";
    const pct = (v) => `${(100 * v) / BAR_N}%`;
    const span = Math.max(breakDeg * 1.15, 4);
    this.span = span;
    const apct = (d) => `${Math.max(0, Math.min(100, (100 * d) / span))}%`;
    el.innerHTML = `<div class="toy-g-bar" title="finger force, 0 to ${BAR_N} N"><i class="toy-g-now"></i><i class="toy-g-qs"></i>
        <i class="toy-g-lim" style="left:${pct(MIN_N)}" title="${MIN_N} N minimum, ${TARGET_N} N target"></i><i class="toy-g-lim" style="left:${pct(CAP_N)}" title="${CAP_N} N cap"></i></div>
      <div class="toy-g-row" id="toy-t-now">finger now <b>–</b></div>
      <div class="toy-g-row" id="toy-t-qs">sim here <b>–</b></div>
      <div class="toy-g-row" id="toy-t-lim">min <b>${MIN_N} N</b>, target <b>${TARGET_N} N</b>, cap <b>${CAP_N} N</b> <span class="muted" title="run2/lock/0_rules_and_sources.md rows 1 and 2: minimum and target Gabriel 12-21, cap 12-03">requirement (trigger pull)</span></div>
      <div class="toy-g-bar toy-t-ang" title="trigger angle, 0 to ${span.toFixed(1)}°"><i class="toy-g-band" style="left:${apct(band.lo)};width:calc(${apct(band.hi)} - ${apct(band.lo)})"></i><i class="toy-g-qs toy-t-x"></i><i class="toy-g-lim" style="left:${apct(breakDeg)}" title="break ${breakDeg.toFixed(3)}°"></i></div>
      <div class="toy-g-row" id="toy-t-ang">angle <b>–</b></div>
      <button type="button" class="toy-mark" id="toy-t-band" aria-expanded="false" title="the band where a released trigger stays">stays ${band.lo.toFixed(2)}–${band.hi.toFixed(2)}° ${provChip("assumed")}</button>
      <button type="button" class="toy-mark" id="toy-t-finger" aria-expanded="false" title="how the trigger follows the cursor">virtual finger ${provChip("assumed")}</button>
      <div class="toy-note toy-g-note" id="toy-t-note" hidden></div>`;
    host.append(el);
    this.host = host;
    this.el = el;
    this.src = src;
    this.$ = (id) => el.querySelector(`#${id}`);
    this.bar = el.querySelector(".toy-g-now");
    this.qsMark = el.querySelector(".toy-g-qs");
    this.xMark = el.querySelector(".toy-t-x");
    this.apct = apct;
    const note = this.$("toy-t-note");
    const toggle = (what, html, btn) => (e) => {
      e.stopPropagation();
      const open = note.hidden || note.dataset.what !== what;
      note.innerHTML = html;
      note.dataset.what = what;
      note.hidden = !open;
      btn.setAttribute("aria-expanded", String(open));
    };
    this.$("toy-t-band").addEventListener("click", toggle("band", NOTE_BAND(band), this.$("toy-t-band")));
    this.$("toy-t-finger").addEventListener("click", toggle("finger", NOTE_FINGER(K, rMm, CAP_N), this.$("toy-t-finger")));
    this.springNote = () => {
      note.innerHTML = NOTE_SPRING;
      note.dataset.what = "spring";
      note.hidden = false;
    };
    this.shown = null;
    el.style.visibility = "hidden";
  }

  place(xy) {
    if (!xy) {
      this.el.style.visibility = "hidden";
      return;
    }
    this.el.style.visibility = "";
    const [x, y] = besidePoint(this.el, this.host, xy, 24, 10); // TOY-POLISH: kept inside the view (phone)
    this.el.style.transform = `translate(${x}px, ${y}px)`;
  }

  // v: { F (N now), latched, qsPull, qsReturn (N, the sim's at this angle), springN, x (deg), broken }
  update(v) {
    const now = this.$("toy-t-now"), qs = this.$("toy-t-qs");
    now.innerHTML = `finger now <b>${v.F.toFixed(1)} N</b> ${provChip("simulated")} <span class="muted">live trigger model (reduced)</span>`;
    if (v.latched && !v.broken) {
      qs.innerHTML = `sim here <b>${v.qsPull.toFixed(1)} N</b> pulling · <b>${v.qsReturn.toFixed(1)} N</b> letting back ${provChip("simulated")} <span class="muted" title="${this.src}">latch_contact statics</span>`;
      this.qsMark.style.display = "";
      this.qsMark.style.left = `${Math.max(0, Math.min(100, (100 * v.qsPull) / BAR_N))}%`;
    } else {
      qs.innerHTML = `sim here <b>${v.springN.toFixed(1)} N</b> ${provChip("simulated")} <span class="muted">${v.broken ? "after the break: " : "nothing latched: "}spring alone</span> <button type="button" class="toy-mark" id="toy-t-spring" title="why">why</button>`;
      this.$("toy-t-spring").addEventListener("click", (e) => {
        e.stopPropagation();
        this.springNote();
      });
      this.qsMark.style.display = "";
      this.qsMark.style.left = `${Math.max(0, Math.min(100, (100 * v.springN) / BAR_N))}%`;
    }
    this.bar.style.width = `${Math.max(0, Math.min(100, (100 * v.F) / BAR_N))}%`;
    this.$("toy-t-ang").innerHTML = `angle <b>${v.x.toFixed(2)}°</b> <span class="muted">${v.state}</span>`;
    this.xMark.style.left = this.apct(v.x);
    this.shown = { F: v.F, latched: v.latched, broken: v.broken, qsPull: v.latched && !v.broken ? v.qsPull : null, qsReturn: v.latched && !v.broken ? v.qsReturn : null,
      spring: !(v.latched && !v.broken), springN: v.springN, x: v.x, state: v.state };
    return true;
  }

  remove() {
    this.el.remove();
  }
}
