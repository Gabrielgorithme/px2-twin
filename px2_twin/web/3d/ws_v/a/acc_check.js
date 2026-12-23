// VIEW-BLACK: the quiet accuracy tag in numbers (no picture). Read by test_va_black.py (?acccheck=1).
// The FE colours on, both drawers open, the active FE field's part selected. Then:
//   baseline  the real catalog: only real marks (fields tagged in manifest.d on main, e.g. FE-TRIG's
//             TriggerReleaseBlock), each on a part whose catalog field carries "accuracy", with that field's note;
//             element count N0
//   tagged    the same catalog with "accuracy" on every field of that part (fe.setCatalog: the path a real
//             /api/fe_fields answer takes): one mark after the part's name in the tree and the part panel, one after
//             the FE legend's title (drawer and contour), one per listed field of that part; the note in title and,
//             tapped, inline (::after); every mark static, inside an existing panel (nothing new over the canvas)
//   light     DMESH-LITE-PEAK: the tree marks of the parts with "light_accuracy", light level drawn, and the rule in full detail
//   restored  the real catalog again: the real marks only, element count back to N0 (a field without it adds no
//             element)
import { partAccuracy } from "../../fe_accuracy.js";

const wait = (ms) => new Promise((r) => setTimeout(r, ms));
const NOTE = "test: moving-load field, approximate (acc_check.js)";
const HOSTS = "#tree, #part-info, #effort-legend, #ws-contour";

export async function runAccCheck() {
  for (let k = 0; k < 3600 && !(window.PX2V?.ready && document.body.dataset.wsReady === "1") && !window.PX2V?.error; k++) await wait(50);
  const V = window.PX2V;
  if (!V?.ready) return { pass: false, error: V?.error || "viewer not ready" };
  const S = V.S;
  const fe = S.feStress;
  const res = {};
  for (let k = 0; k < 200 && !fe?.hasFields(); k++) await wait(50);
  res.n_fields = fe?.catalog?.fields?.length || 0;
  if (!res.n_fields) return { pass: false, error: "no FE fields in the catalog", ...res };
  document.querySelector('#va-colour [data-colour="fe"]')?.click();
  V.setSample(100);
  // the catalog is read once at boot (viewer.js loadCatalog), before the FE colours are shown: after a swap, show the
  // FE colours afresh (effort, then FE) and move the sample, as a fresh visit would draw them
  const settle = async () => {
    document.querySelector('#va-colour [data-colour="effort"]')?.click();
    await wait(200);
    document.querySelector('#va-colour [data-colour="fe"]')?.click();
    for (let k = 0; k < 200; k++) {
      await wait(50);
      if (Object.values(fe.state).some((x) => x.kind === "fe")) break;
    }
    // ACC-TAG-BASE: fields land one after the other (slices.js): the counts below are taken once all shown ones have
    for (let k = 0; k < 400 && fe.priorityLoading.size; k++) await wait(50);
    V.setSample(101); await wait(150); V.setSample(100);
    V.refreshEffort?.();
    await wait(400);
  };
  await settle();
  const entry = fe.activeEntry(100, S.payload);
  res.part = entry?.summary?.part || null;
  res.entry_kind = entry?.kind || null;
  if (!res.part) return { pass: false, error: "no active FE entry", ...res };
  for (const side of ["left", "right"]) if (!document.body.classList.contains(`open-${side}`)) document.querySelector(`[data-drawer="${side}"]`)?.click();
  V.flushDrawers?.();
  V.select(res.part);
  await wait(500);
  const count = () => document.body.querySelectorAll("*").length;
  const allMarks = () => [...document.querySelectorAll(".acc-mark")];
  const isTest = (m) => (m.dataset.note || "").includes(NOTE);
  const marks = () => allMarks().filter(isTest); // the marks this check adds
  // TWIN-HONEST: the active part (a cam) now carries a real mark of its own, "judged" (fe_fields.py judged_notes). It is
  // checked first, on the served catalog; then it is left off this part, so that the check below still counts what one
  // "accuracy" tag adds to a part with no mark, and what is left when it goes.
  const served = fe.catalog;
  const own = (served.fields || []).find((f) => f.part === res.part && f.judged)?.judged;
  if (own) {
    const title = `${own.level}: ${own.note}`;
    const there = (q) => document.querySelector(q)?.title === title;
    res.judged = { note: title, tree: there(`#tree li[data-node="${CSS.escape(res.part)}"] .pname > .acc-mark`), panel: there("#part-info .pi-name > .acc-mark"),
      legend: there("#effort-legend .ef-cap > .acc-mark") || there("#ws-contour > .ct > .acc-mark") };
    const plain = JSON.parse(JSON.stringify(served));
    for (const list of [plain.fields, ...Object.values(plain.parts || {})]) for (const f of list) if (f.part === res.part) delete f.judged;
    fe.setCatalog(plain);
    await settle();
    V.select(null); await wait(100); V.select(res.part);
    await wait(500);
  }
  const original = fe.catalog;
  // the real tags on main: every real mark must carry the note of a field that has "accuracy" in the real catalog
  // DMESH-LITE-PEAK: or the light level's own tag ("light_accuracy"), drawn here because the test browser has no GPU
  const realTips = new Set((original.fields || []).flatMap((f) => [f.accuracy, f.light_accuracy, f.judged]).filter(Boolean).map((a) => `${a.level}${a.note ? `: ${a.note}` : ""}`));
  // TWIN-REVIEW-FIX: the shot model's "upper estimate" marks (bolt speed, bolt energy; ws/panels.js shotEstimateNote)
  // are real marks too, outside the FE hosts; every other real mark must carry a real field's note
  const shotMark = (m) => m.dataset.level === "upper estimate" && !m.closest(HOSTS) && m.title.startsWith("upper estimate: the shot model");
  const badReal = () => allMarks().filter((m) => !isTest(m) && !shotMark(m) && !realTips.has(m.title));
  const realOk = () => badReal().length === 0;
  res.real_tagged_fields = (original.fields || []).filter((f) => f.accuracy).map((f) => f.id);
  if ((original.fields || []).some((f) => f.part === res.part && f.accuracy)) return { pass: false, error: "the active part is already tagged on main", ...res };
  res.base = { marks: marks().length, real_marks: allMarks().length, real_ok: realOk(), elements: count() };
  res.base.shot_marks = allMarks().filter(shotMark).length;
  res.base.bad_real = badReal().slice(0, 5).map((m) => m.title.slice(0, 80));

  // DMESH-LITE-PEAK: a part whose light level reads its peak low is marked in the tree on the light level; the same
  // rule on the same entry in full detail gives the part's own tag only (none for NutV2). No full mesh is loaded.
  const say = (a) => (a ? `${a.level}${a.note ? `: ${a.note}` : ""}` : null);
  res.light = Object.fromEntries((original.fields || []).filter((f) => f.light_accuracy && fe.state[f.part]?.id === f.id).map((f) => [f.part, {
    level: fe.state[f.part].detailLevel, light: say(f.light_accuracy), own: say(f.accuracy),
    mark: document.querySelector(`#tree li[data-node="${CSS.escape(f.part)}"] .pname > .acc-mark`)?.title ?? null,
    full: say(partAccuracy({ state: { [f.part]: { ...fe.state[f.part], detailLevel: "full" } } }, f.part)),
  }]));

  // tagged
  const tagged = JSON.parse(JSON.stringify(original));
  let nTagged = 0;
  for (const f of tagged.fields) if (f.part === res.part) { f.accuracy = { level: "approximate", note: NOTE }; nTagged++; }
  for (const list of Object.values(tagged.parts || {})) for (const f of list) if (f.part === res.part) f.accuracy = { level: "approximate", note: NOTE };
  res.n_tagged_fields = nTagged;
  fe.setCatalog(tagged);
  await settle();
  V.select(null); await wait(100); V.select(res.part); // the panel re-renders as on a click
  await wait(500);
  const ms = marks();
  const where = (m) => (m.closest("#tree") ? "tree" : m.closest("#part-info") ? "panel" : m.closest("#effort-legend") ? (m.parentElement.matches(".ef-cap") ? "legend_title" : "legend_list") : m.closest("#ws-contour") ? "contour_title" : "elsewhere");
  res.tagged = {
    marks: ms.length,
    elements: count(),
    where: ms.map(where),
    hosts: ms.map((m) => `${m.parentElement.tagName.toLowerCase()}.${String(m.parentElement.className).split(" ")[0]} "${m.parentElement.textContent.replace("≈", "").trim().slice(0, 40)}"`),
    titles_ok: ms.every((m) => m.title === `approximate: ${NOTE}`),
    text: [...new Set(ms.map((m) => m.textContent))],
    static: ms.every((m) => getComputedStyle(m).position === "static"),
    inside_panels: ms.every((m) => !!m.closest(HOSTS)),
    muted_colour: [...new Set(ms.map((m) => getComputedStyle(m).color))],
    real_marks: allMarks().length - ms.length,
    real_ok: realOk(),
  };
  const pname = document.querySelector(`#tree li[data-node="${CSS.escape(res.part)}"] .pname`);
  res.tagged.tree_name_mark = !!pname?.querySelector(":scope > .acc-mark");
  res.tagged.panel_name_mark = !!document.querySelector("#part-info .pi-name > .acc-mark");
  res.tagged.legend_title_mark = !!document.querySelector("#effort-legend .ef-cap > .acc-mark") || !!document.querySelector("#ws-contour > .ct > .acc-mark");
  // the note is hidden until hovered (title) or tapped (::after)
  const m0 = pname?.querySelector(".acc-mark") || ms[0];
  const after = (m) => getComputedStyle(m, "::after").content;
  res.tagged.after_before_tap = m0 ? after(m0) : null;
  m0?.click();
  await wait(50);
  res.tagged.after_on_tap = m0 ? after(m0) : null;
  m0?.click();
  res.tagged.note_hidden_until_tap = !!m0 && (res.tagged.after_before_tap === "none" || res.tagged.after_before_tap === "normal") && res.tagged.after_on_tap.includes(NOTE);

  // restored
  fe.setCatalog(original);
  await settle();
  V.select(null); await wait(100); V.select(res.part);
  await wait(500);
  res.restored = { marks: marks().length, real_marks: allMarks().length, real_ok: realOk(), elements: count() };

  const w = res.tagged.where;
  res.pass = res.base.marks === 0 && res.restored.marks === 0 && res.restored.elements === res.base.elements &&
    res.base.real_ok && res.restored.real_ok && res.tagged.real_ok && res.restored.real_marks === res.base.real_marks &&
    res.tagged.real_marks === res.base.real_marks &&
    res.tagged.tree_name_mark && res.tagged.panel_name_mark && res.tagged.legend_title_mark && !w.includes("elsewhere") &&
    res.tagged.elements - res.base.elements === res.tagged.marks && res.tagged.titles_ok && res.tagged.static &&
    res.tagged.inside_panels && res.tagged.note_hidden_until_tap && res.tagged.text.join() === "≈";
  return res;
}
