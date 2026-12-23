// VIEW-BLACK (Gabriel 12-08): a quiet accuracy tag for a knowingly approximate FE field. A field whose manifest.d
// entry carries "accuracy": {"level", "note"} (DESIGN_LOCK: a field Gabriel let in despite a failed accuracy check)
// arrives with it in its /api/fe_fields summary (px2_twin/twin/fe_fields.py registry_accuracy). Where that field is
// the one shown, a small muted "≈" follows the part's name (parts tree, part panel) and the FE legend's title; the
// note is its title (hover) and, tapped, shows inline after it (CSS ::after, viewer.css .acc-mark). Nothing is drawn
// over the 3D view, no colour changes; a field without "accuracy" adds no element. fe_stress.js is not touched:
// its HTML is decorated after it is written.

// DMESH-LITE-PEAK: on the light (phone) level a display mesh has fewer points and can miss the peak. A field that does
// arrives with "light_accuracy" too (px2_twin/twin/fe_light.py: how low it reads, then the field's own note); the same
// mark shows it while that level is the one drawn. Full detail is unchanged.

// TWIN-HONEST: a field of a shot-loaded 7075 part arrives with "judged" (fe_fields.py judged_notes): its colours compare
// with yield, the part is judged on fatigue at the design loads, or its worst spot is left out (the cable knob's lip). The
// same mark says so where nothing else does.

// the mark of a painted entry: Play's live one, else the light level's while it is drawn, else the field's own
const entryAccuracy = (st) =>
  st.liveAccuracy || (st.detailLevel === "lite" && st.summary?.light_accuracy) || st.summary?.accuracy || st.summary?.judged || null;

// the accuracy of the FE field shown on a part (fe.state[node] painted from a field), or null
export function partAccuracy(fe, node) {
  const st = fe?.state?.[node];
  return st && st.kind === "fe" ? entryAccuracy(st) : null; // TOY-FE: Play's live marker
}

const tip = (acc) => `${acc.level}${acc.note ? `: ${acc.note}` : ""}`;

// put (or update, or remove) the mark as the last child of `host`. Idempotent; returns the mark or null.
export function syncMark(host, acc) {
  if (!host) return null;
  let m = host.querySelector(":scope > .acc-mark");
  if (!acc) {
    if (m) m.remove();
    return null;
  }
  if (!m) {
    m = document.createElement("span");
    m.className = "acc-mark";
    m.tabIndex = 0;
    m.setAttribute("role", "note");
    m.textContent = "≈";
    m.addEventListener("click", (e) => { e.stopPropagation(); m.classList.toggle("open"); }); // tap: the note inline
    host.append(m);
  }
  const t = tip(acc);
  if (m.title !== t) {
    m.title = t;
    m.dataset.note = t;
    m.dataset.level = acc.level;
    m.setAttribute("aria-label", `accuracy ${t}`);
  }
  return m;
}

// legend hosts: the FE legend title of the right drawer (.ef-cap) and of the workstation contour (.ct), plus each
// field row of the drawer's list (its part name)
export function decorateLegend(el, fe, entry) {
  if (!el) return;
  const acc = entry && (entry.kind === "fe" || entry.kind === "pending") ? entryAccuracy(entry) : null;
  const cap = el.querySelector(".fe-leg > .ef-cap") || el.querySelector(":scope > .ct");
  if (cap) syncMark(cap, acc);
  for (const li of el.querySelectorAll(".fe-leg .ef-list li[data-fe-id]")) {
    const f = fe?.byId?.[li.dataset.feId];
    const st = fe?.state?.[f?.part];
    const light = st?.kind === "fe" && st.id === f?.id && st.detailLevel === "lite" ? f.light_accuracy : null;
    syncMark(li.querySelector(":scope > b"), light || f?.accuracy || f?.judged || null);
  }
}

