"""FE summary of Gabriel's 11:13 Tensioner (sync_fe L0-L2, plus the targeted L2p check) -> tens_fe_1113.json."""
import json, sys
from pathlib import Path
sys.path.insert(0, "docs/tens_root")
import sync_fe
FE = Path("scratch/cad_sync/fe")
recs = sync_fe.records(FE / "Tensioner_2026-12-12_1113.jsonl")
v = sync_fe.verdict(recs)
a3 = {(r["case"], r["part"]): r for r in json.load(open("docs/cad/CAD-SYNC/fe_summary.json"))["A3"]["rows"]}
out = dict(about="sim Tensioner on data/cad_exports/2026-12-12_CAD-SYNC2_raw/Tensioner_2026-12-12_1113.step "
           "(TENS-ROOT2 model via docs/tens_root/sync_fe.py, TET10 L0-L2), CAD-SYNC2 session 3",
           label="simulated (linear FE, TET10; E, nu, yields and loads assumed as TENS-ROOT2)",
           levels=[dict(level=x["job"]["level"], n_tet=x.get("n_tet"), balls=len(x["job"]["balls"])) for x in recs],
           rows=v["rows"], a3_margin={f"{k[0]}|{k[1]}": r["margin_7075"] for k, r in a3.items()})
p2 = FE / "Tensioner_2026-12-12_1113_L2p.jsonl"
if p2.exists():
    q = sync_fe.records(p2)[-1]; L2 = recs[-1]
    import report as R1
    LD = R1.loads(); chk = []
    for r in v["rows"]:
        st, kind = sync_fe.CASE_SETTING[r["case"]]
        a = L2["cases"][r["case"]]["regions"][r["part"]][0]; b = q["cases"][r["case"]]["regions"][r["part"]][0]
        mpa = b["vm"] * LD[st][kind] / 1000
        chk.append(dict(case=r["case"], part=r["part"], L2_per_kN=a["vm"], L2p_per_kN=b["vm"], at_L2p=b["at"],
                        change_pct=round(100 * (b["vm"] - a["vm"]) / a["vm"], 1), MPa=round(mpa, 0),
                        margin_7075=round(R1.SY["7075-T6"] / mpa, 2)))
    out["L2p_targeted_check"] = dict(about="L2 mesh plus h 0.15 balls (r 1.5) at the two L2 peaks that moved off the "
                                     "L1 balls: (-218.63, 10.54, 17.9) and (-214.52, 21.01, 17.95)", rows=chk)
Path("docs/cad/CAD-SYNC2/tens_fe_1113.json").write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")
print("| case | part | MPa (L2) | margin 7075 | last halving % | CAD-A3 margin | at (frame B) |")
print("|---|---|---|---|---|---|---|")
for r in v["rows"]:
    print(f"| {r['case']} | {r['part']} | {r['MPa']:.0f} | {r['margin_7075']} | {r['change_pct']} | "
          f"{a3[(r['case'], r['part'])]['margin_7075']} | {tuple(round(x, 2) for x in r['at'])} |")
if "L2p_targeted_check" in out:
    print("\nL2p:")
    for c in out["L2p_targeted_check"]["rows"]:
        print(c)
