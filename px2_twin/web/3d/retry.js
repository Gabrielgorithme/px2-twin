// PLAY-EDGES (12-22): a request the page needs once and asked only once left its feature off until a reload when the server
// was busy or restarting. Asked again as fe_stress.js asks its field files (6 more times, 1.5 s longer each time: about
// half a minute), then said on the page in plain words. Nothing is shown while everything loads.

export const RETRIES = 6;
export const RETRY_STEP_MS = 1500;
const nap = (ms) => new Promise((r) => setTimeout(r, ms));

// The JSON of one answer; an error that asking again cannot change (the server refuses the request: 4xx) is `final`.
export async function answerJSON(r, url) {
  if (!r.ok) throw Object.assign(new Error(`${url}: HTTP ${r.status}`), { final: r.status >= 400 && r.status < 500 && r.status !== 408 && r.status !== 429 });
  return r.json(); // a body cut short throws here and is asked again too
}

// ask() until it answers, up to RETRIES more times; throws the last error. done: calls already made that failed.
export async function withRetry(ask, done = 0) {
  for (let k = done; ; k++) {
    if (k > 0) await nap(RETRY_STEP_MS * k);
    try {
      return await ask();
    } catch (e) {
      if (e?.final || k >= RETRIES) throw e;
    }
  }
}

// One line at the top of the 3D view per thing that did not load (click: close it). text null: it came after all.
export function pageNotice(key, text) {
  const host = document.getElementById("view")?.parentElement || document.body;
  let box = document.getElementById("page-notices");
  const old = box?.querySelector(`[data-key="${key}"]`);
  if (!text) {
    old?.remove();
    return;
  }
  if (!box) {
    box = document.createElement("div");
    box.id = "page-notices";
    box.style.cssText = "position:absolute;left:50%;top:80px;transform:translateX(-50%);z-index:6;display:flex;flex-direction:column;gap:4px;align-items:center;max-width:90%";
    host.append(box);
  }
  const m = old || document.createElement("div");
  m.className = "page-notice badge warn";
  m.dataset.key = key;
  m.setAttribute("role", "status");
  m.title = "click to close";
  m.style.cssText = "cursor:pointer;white-space:normal;color:#fff";
  m.textContent = text;
  if (!old) {
    m.addEventListener("click", () => m.remove());
    box.append(m);
  }
}
