"""TRIG-12 rework 2 (audit TRIG-12.2 F2): mutation check of the TRIG-12 tests.

Each mutation puts one feed of what a run reports back on the legacy evaluator, in a git archive of HEAD extracted
under <workdir>, and runs the TRIG-12 tests there (test_true_run_*, the governing and envelope tests). Every mutation
must make them fail. About 1.5 min per mutation on Winder, one pytest at a time.

    python docs/trigger_v3/pull_model_mutations.py . <workdir outside the repository> [mutation names]

M4p: latched forces, pull samples and scan-lattice peak all legacy (audit TRIG-12.2 M4'); M5: latched forces only
(audit M5); M6: frames of the latch taking the load on the legacy evaluator; M7: the last held frame before the break
on the legacy evaluator; M8: _settling_forces on the flat arm only; M9: pull samples' pull legacy, forces envelope.
"""
import io, shutil, subprocess, sys, tarfile
from pathlib import Path
clone, work = Path(sys.argv[1]), Path(sys.argv[2])
PY = sys.executable
M = {
 "M4p_all_feeds_legacy": [
   ('"F_trig": g["F"],\n                              "N_ns": env["N_ns"], "N_st": env["N_st"], "model": gk',
    '"F_trig": latched_fi["F_trig"],\n                              "N_ns": latched_fi["N_ns"], "N_st": latched_fi["N_st"], "model": gk'),
   ('fi = {**fi, "F_trig_legacy": fi["F_trig"], "F_trig": g["F"], "N_ns": env["N_ns"], "N_st": env["N_st"]}',
    'fi = {**fi, "F_trig_legacy": fi["F_trig"]}'),
   ('            peak = max(peak, float(g["F"]))\n', '            peak = max(peak, float(fi["F_trig"]))\n'),
   ('peak = max(peak, float(self.governing(_m, _info.get("string"))[1]["F"]))', 'peak = max(peak, float(_fi["F_trig"]))')],
 "M5_latched_forces_legacy": [
   ('"N_ns": env["N_ns"], "N_st": env["N_st"], "model": gk', '"N_ns": latched_fi["N_ns"], "N_st": latched_fi["N_st"], "model": gk')],
 "M6_creep_frames_legacy": [
   ('fi = self._settling_forces(f_string, float(c.get("mu", 0.15)), lt_spec) if',
    'fi = _eval_trigger_forces(self, f_string, float(c.get("mu", 0.15)), lt_spec) if')],
 "M7_prebreak_frame_legacy": [
   ('held_forces()[0] if self._static_hold(last_ok, f_string, mu, lt) or "lin" in self._last_hold[1]',
    '_eval_trigger_forces(self, f_string, mu, lt) if True')],
 "M8_settling_flat_arm_only": [
   ('keys = ("contact", "cad_seat") if self.seat_is_cad(s) else ("flat", "contact", "cad_seat")', 'keys = ("flat",)')],
 "M9_samples_pull_legacy_only": [
   ('fi = {**fi, "F_trig_legacy": fi["F_trig"], "F_trig": g["F"], "N_ns": env["N_ns"], "N_st": env["N_st"]}',
    'fi = {**fi, "F_trig_legacy": fi["F_trig"], "N_ns": env["N_ns"], "N_st": env["N_st"]}')],
}
data = subprocess.run(["git", "-C", str(clone), "archive", "HEAD"], capture_output=True, check=True).stdout
only = sys.argv[3:]                 # optional: names of the mutations to run
for name, reps in M.items():
    if only and name not in only:
        continue
    d = work / name
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    tarfile.open(fileobj=io.BytesIO(data)).extractall(d, filter="data")
    p = d / "px2_twin/sims/latch_contact/sim.py"
    t = p.read_text(encoding="utf-8")
    for a, b in reps:
        assert t.count(a) == 1, (name, a[:50])
        t = t.replace(a, b)
    p.write_text(t, encoding="utf-8", newline="\n")
    r = subprocess.run([PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", "px2_twin/sims/latch_contact/test_trig12.py",
                        "-k", "true_run or reported or governing or envelope or last_held"], cwd=d, capture_output=True, text=True)
    lines = [l for l in r.stdout.splitlines() if l.startswith(("FAILED", "E   ")) or "passed" in l or "failed" in l]
    print(name, "exit", r.returncode, "CAUGHT" if r.returncode else "NOT CAUGHT", flush=True)
    for l in lines[:6]:
        print("   ", l[:200], flush=True)
