// TOY-POLISH (Play mode, finishing, Gabriel 12-14): keyboard, first-use hint, haptic tick, session save / replay, the
// Play link. Loaded only through toy/mode.js (Play is entered): nothing here runs on the default page.
//
// - keys: a capture-phase keydown on window while Play is on. Escape lets go of a held part (only then: otherwise the
//   page's own Escape runs as before), R resets to rest, and the timeline's keys (Space, the arrow keys: playback.js
//   bindKeys and the timeline slider) are stopped before they reach the timeline. Removed when Play is left, so they
//   work again.
// - hint: one line near the lever until the first grab, then never again in this browser (localStorage
//   "px2.toy.hintSeen", the ws_v/a pattern of va_look.js). Existing panel colours and font (toy.css .toy-hint).
// - haptic: off by default; ?haptic=1 (one visit, not stored) or the switch in Play's "?" note (stored as
//   "px2.toy.haptic"). On, and only where navigator.vibrate exists, the catch and the break each call it once (12 ms).
//   It changes no number and draws nothing.
// - session: the two cores' event lists (step-stamped), their step counts and their final states, as JSON in which the
//   numbers JSON cannot carry (-0, NaN, +-Infinity) are tagged, so a saved session reads back to the same bits.
//   Replay = ToyCore.replay of each list on fresh models (the same arithmetic in the same order).
// - link: the page, the build, ?play=1, the start point and Play's settings. Only the parameters named in LINK_KEYS
//   are ever written: no personal data, nothing from the session.

export const HINT_KEY = "px2.toy.hintSeen";
export const HAPTIC_KEY = "px2.toy.haptic";
export const HAPTIC_MS = 12;
export const STARTS = ["rest", "half_draw", "cocked", "ready"];
export const LINK_KEYS = ["build", "play", "toystart", "toytime", "ttime", "stime", "bolt", "ea", "haptic"];
export const SESSION_KIND = "px2-play-session";
export const SESSION_V = 1;

const store = {
  get(k) {
    try {
      return localStorage.getItem(k);
    } catch {
      return null;
    }
  },
  set(k, v) {
    try {
      localStorage.setItem(k, v);
    } catch { /* private mode: not remembered */ }
  },
};
export { store };

// ------------------------------------------------------------------------------------------------ keys
const TIMELINE_KEYS = new Set([" ", "Spacebar", "ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown"]);
// on: { held(): bool, escape(): void, reset(): void }
export function wireKeys(on) {
  function onKey(e) {
    const t = e.target;
    const tag = t?.tagName;
    const field = tag === "INPUT" || tag === "SELECT" || tag === "TEXTAREA";
    if (e.key === "Escape") {
      if (!on.held()) return; // nothing held: the page's own Escape (menus, drawers) as before
      e.stopPropagation();
      e.preventDefault();
      on.escape();
      return;
    }
    if ((e.key === "r" || e.key === "R") && !field && !e.ctrlKey && !e.metaKey && !e.altKey) {
      e.stopPropagation();
      e.preventDefault();
      on.reset();
      return;
    }
    if (TIMELINE_KEYS.has(e.key) || e.code === "Space") {
      // Play's own range input (the bolt weight) keeps its arrow keys; the timeline's slider and keys get nothing
      if (field && t.id !== "tl-slider") return;
      e.stopPropagation();
      if (tag !== "BUTTON") e.preventDefault(); // Space on a focused button still presses it
    }
  }
  window.addEventListener("keydown", onKey, true);
  return () => window.removeEventListener("keydown", onKey, true);
}

// ------------------------------------------------------------------------------------------------ hint
export class Hint {
  constructor(host, text = "Drag the lever, then let go") {
    this.el = null;
    if (store.get(HINT_KEY) === "1") return;
    const el = document.createElement("div");
    el.id = "toy-hint";
    el.className = "toy-hint";
    el.setAttribute("role", "note");
    el.textContent = text;
    el.style.visibility = "hidden";
    host.append(el);
    this.el = el;
  }

  get shown() {
    return !!this.el;
  }

  // xy: the lever's grip on screen (px, relative to the host), or null; the line sits under the grip, kept in the host
  place(xy, host) {
    if (!this.el) return;
    if (!xy) {
      this.el.style.visibility = "hidden";
      return;
    }
    const w = this.el.offsetWidth, hh = this.el.offsetHeight;
    const W = host ? host.clientWidth : Infinity, H = host ? host.clientHeight : Infinity;
    const x = Math.max(4, Math.min(W - w - 4, xy[0] - w / 2));
    const y = Math.max(4, Math.min(H - hh - 4, xy[1] + 22));
    this.el.style.transform = `translate(${Math.round(x)}px, ${Math.round(y)}px)`;
    this.el.style.visibility = "";
    // Gabriel 12-20 showcase: the line sits over the model; it fades out on its own 10 s after it first shows (not
    // stored as seen: the next visit shows it again until the first grab)
    this._fadeT ||= setTimeout(() => this.remove(), 10000);
  }

  // the first grab: gone, and never shown again in this browser
  seen() {
    store.set(HINT_KEY, "1");
    this.remove();
  }

  remove() {
    if (this.el) this.el.remove();
    this.el = null;
  }
}

// ------------------------------------------------------------------------------------------------ haptic
// nav: the navigator (a stub in the tests). on: the option. Calls nav.vibrate(HAPTIC_MS) once per tick, only when on
// and nav.vibrate is a function; returns whether it did.
export class Haptic {
  constructor(nav, on) {
    this.nav = nav;
    this.on = !!on;
    this.calls = []; // [kind, step] per tick that vibrated (tests)
  }

  get available() {
    return !!this.nav && typeof this.nav.vibrate === "function";
  }

  tick(kind, step = null) {
    if (!this.on || !this.available) return false;
    try {
      this.nav.vibrate(HAPTIC_MS);
    } catch {
      return false;
    }
    this.calls.push([kind, step]);
    return true;
  }
}
export function hapticWanted(params) {
  const q = params.get("haptic");
  if (q === "1") return true;
  if (q === "0") return false;
  return store.get(HAPTIC_KEY) === "1";
}

// ------------------------------------------------------------------------------------------------ session
// values JSON cannot carry (-0, NaN, +-Infinity, an undefined field), tagged both ways: a saved session reads back to
// the same keys and the same bits
const TAG = "$num";
const SPECIAL = (v) => v === undefined || (typeof v === "number" && (!Number.isFinite(v) || Object.is(v, -0)));
function toJsonSafe(v) {
  if (SPECIAL(v)) return { [TAG]: v === undefined ? "undefined" : Object.is(v, -0) ? "-0" : String(v) };
  if (Array.isArray(v)) return v.map(toJsonSafe);
  if (v && typeof v === "object") {
    const r = {};
    for (const k of Object.keys(v)) r[k] = toJsonSafe(v[k]);
    return r;
  }
  return v;
}
function fromJsonSafe(v) {
  if (Array.isArray(v)) return v.map(fromJsonSafe);
  if (v && typeof v === "object") {
    const ks = Object.keys(v);
    if (ks.length === 1 && ks[0] === TAG && typeof v[TAG] === "string") {
      const t = v[TAG];
      return t === "undefined" ? undefined : t === "-0" ? -0 : Number(t);
    }
    const r = {};
    for (const k of ks) r[k] = fromJsonSafe(v[k]);
    return r;
  }
  return v;
}
export const encodeSession = (s) => JSON.stringify(toJsonSafe(s));
export function decodeSession(text) {
  const s = fromJsonSafe(typeof text === "string" ? JSON.parse(text) : text);
  if (!s || s.kind !== SESSION_KIND) throw new Error("not a Play session file");
  if (s.v !== SESSION_V) throw new Error(`Play session version ${s.v}, this page reads ${SESSION_V}`);
  return s;
}

// ------------------------------------------------------------------------------------------------ link
// settings: { toystart, toytime, ttime, stime, bolt, ea, haptic }; only LINK_KEYS are written
export function playLink(loc, build, settings) {
  const p = new URLSearchParams();
  p.set("build", build);
  p.set("play", "1");
  for (const [k, v] of Object.entries(settings)) {
    if (!LINK_KEYS.includes(k) || v === null || v === undefined || v === false) continue;
    p.set(k, String(v === true ? 1 : v));
  }
  return `${loc.origin}${loc.pathname}?${p}`;
}
// 1/x as its denominator ("20" for 1/20), the form the link carries
export const denom = (f) => String(Math.round(1 / f));
// a factor from a link: the list's entry whose denominator is `s` (or the one tagged "auto"), else null
export function factorFrom(s, list, autoValue = null) {
  if (s === null || s === undefined) return null;
  if (s === "auto") return autoValue;
  return list.find((f) => denom(f) === s) ?? null;
}
