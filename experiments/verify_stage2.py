"""Checks every number in RESULTS_STAGE2.md against the result files."""
import json
import re
import sys
from fractions import Fraction as Fr
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
txt = re.sub(r"\s+", " ", (ROOT / "RESULTS_STAGE2.md").read_text(encoding="utf-8"))
S = json.loads((ROOT / "results" / "S2_results.json").read_text(encoding="utf-8"))
R = [json.loads(x) for x in open(ROOT / "results" / "S2_chains.jsonl", encoding="utf-8")]
R4 = [r for r in R if r["m"] == 4]
sc, n4, n5, gd = S["score"], S["named4"], S["named5"], S["gadgets"]
fails, total = [], 0


def has(phrase, cond=True):
    global total
    total += 1
    if not (cond and re.sub(r"\s+", " ", phrase) in txt):
        fails.append(phrase)


has(f"AND3 and OR3 could each be programmed on {n4['AND3']}", n4["AND3"] == n4["OR3"])
has(f"NAND3 and NOR3 on {n4['NAND3']}", n4["NAND3"] == n4["NOR3"])
has(f"AND4, OR4, NAND4 and NOR4 could each be programmed on {n5['AND4']}", len(set(n5.values())) == 1)
a = gd["AND3"]
rows = json.loads((ROOT / "toybox" / "TOYBOX.json").read_text(encoding="utf-8"))["gadgets"]["AND3"]["rows"]
rh = [r["rho"] for r in rows]
has(f"The phase circle has {a['G']:,} positions, so the half-way mark is {a['G'] // 2:,}")
has(f"back by {a['d'][0]:,}, {a['d'][1]:,} and {a['d'][2]:,} positions ({Fr(a['d'][0], a['G'])}, {Fr(a['d'][1], a['G'])} "
    f"and {Fr(a['d'][2], a['G'])} of the circle)")
has(f"sets the start at {a['rho0']:,}")
low = sorted(set(rh[:7]), reverse=True)
has("(" + ", ".join(f"{x:,}" for x in rh[:7]) + ")",
    all(r["out"] == 0 for r in rows[:7]))
has(f"round to {rh[7]:,}, in the upper half", rows[7]["out"] == 1 and a["exact"])
has(f"300 of 300 four-host and 300 of 300 five-host chains valid", S["valid4"] == S["valid5"] == 300 and sc["T3"])
has("both built and exact plane by plane", sc["T4"])
has("**pass**: 300 of 300 and 300 of 300 chains, and every toybox gadget", sc["E1"])
has("**pass**: all 600 chains", sc["E2"])
has(f"**pass**: {n4['AND3']} of 300 each ({round(100 * n4['AND3'] / 300, 2)}%)", sc["E3"])
has(f"**pass**: {S['mux']} of 300", sc["E4"] and S["mux"] == 0)
ng = sum(1 for v in gd.values() if v)
has(f"**pass**: {ng} of {ng} gates", sc["E5"] and all(v["exact"] for v in gd.values() if v))
has(f"**pass**: {n5['AND4']} of 300 each; both examples exact", sc["E6"])
has("**pass**: exact on all 16 patterns", sc["E7"] and len(json.loads((ROOT / "toybox" / "TOYBOX.json").read_text())["toffoli"]["rows"]) == 16)
has("Claude: 7 of 7", S["claude_passed"] == 7)
has(f"| AND3, OR3, NAND3, NOR3 | 4 | {gd['AND3']['G']:,} | {n4['AND3']} of 300 chains each |",
    gd["AND3"]["G"] == gd["OR3"]["G"] == gd["NAND3"]["G"] == gd["NOR3"]["G"])
has(f"| MAJ3, MINORITY3 | 4 | {gd['MAJ3']['G']:,} | {n4['MAJ3']} of 300 |", gd["MINORITY3"]["G"] == gd["MAJ3"]["G"] and n4["MINORITY3"] == n4["MAJ3"])
has(f"| PARITY3, XNOR3 | 4 | {gd['PARITY3']['G']:,} | {n4['PARITY3']} of 300 |", gd["XNOR3"]["G"] == gd["PARITY3"]["G"] and n4["XNOR3"] == n4["PARITY3"])
has(f"| AND4, OR4, NAND4, NOR4 | 5 | {gd['AND4']['G']:,} | {n5['AND4']} of 300 each |", len({gd[x]["G"] for x in ("AND4", "OR4", "NAND4", "NOR4")}) == 1)
t = S["toffoli"]
has(f"the AND3 chain with {t['target_k']} more steps on the last link", t["hosts"] == a["hosts"] and t["exact"])
has(f"{S['distinct_functions4']} of the 256 three-input functions and {S['distinct_functions5']:,} of the 65,536")
fine = [r for r in R4 if any(Fr(x, r["G"]).denominator % 2 == 0 and Fr(x, r["G"]).denominator > 2 for x in r["d"])]
odd_only = [r for r in R4 if all(Fr(x, r["G"]).denominator % 2 == 1 for x in r["d"])]
halves = [r for r in R4 if r not in fine and r not in odd_only]
has(f"AND3 appeared only in chains with a step finer than a half turn whose denominator has a factor of 2: {sum('AND3' in r['named'] for r in fine)} of {len(fine)} such chains",
    all("AND3" not in r["named"] for r in R4 if r not in fine) and not odd_only)
only_half = [r for r in halves if all(Fr(x, r["G"]) in (0, Fr(1, 2)) for x in r["d"])]
odd_fine = [r for r in halves if r not in only_half]
has(f"Of the other {len(halves)} chains, {len(only_half)} had only half turns or no move, and {len(odd_fine)} had finer steps with odd denominators only",
    all(Fr(1, 2) in [Fr(x, r["G"]) for x in r["d"]] and all(Fr(x, r["G"]).denominator % 2 == 1 or Fr(x, r["G"]) == Fr(1, 2) for x in r["d"]) for r in odd_fine))
has(f"None of the {len(halves)} gave AND3; {sum(bool(r['named']) for r in halves)} gave only PARITY3 and XNOR3",
    all(set(r["named"]) <= {"PARITY3", "XNOR3"} for r in halves))
has(f"but {len(odd_fine)} chains with odd fine steps are too few")
o, n = gd["OR3"], gd["AND3"]
has(f"AND3 at start phase {n['rho0']:,} and OR3 at start phase {o['rho0']:,}", o["hosts"] == n["hosts"] and o["pats"] == n["pats"])
has(f"(program k = {', '.join(map(str, n['k']))} against {', '.join(map(str, o['k']))})")
has(f"({n4['AND3']} and {n4['OR3']}; {n5['AND4']} and {n5['OR4']})")
print(f"{total - len(fails)} of {total} Stage 2 checks pass")
for f in fails:
    print("FAIL:", f[:120])
sys.exit(1 if fails else 0)
