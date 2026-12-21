// Play's first-contact freeze (Gabriel 12-21, "the very first time the carriage hits the string, the whole twin freezes
// for 10 sec"): the live peak of the moving plate fields (fe_live.js mvPeak) needs a candidate vertex set per moving
// record, about 5 s of work per record. mode.js asks this module worker for it while Play is up and the record is
// loaded, so the first contact finds it ready. The same code as the main thread's path (fe_live.js mvCandidateVerts,
// fe_moving_math.js mvLines / mvU) on copies of the same data: the same vertices. Nothing else runs here.
import { mvCandidateVerts } from "./fe_live.js";
import { mvLines, mvU } from "../fe_moving_math.js";

self.onmessage = (ev) => {
  const { id, src, flags, scaling } = ev.data;
  try {
    const { verts, probes } = mvCandidateVerts(src, flags, scaling, mvLines, mvU);
    self.postMessage({ id, verts, probes });
  } catch (err) {
    self.postMessage({ id, error: String(err?.message || err) });
  }
};
