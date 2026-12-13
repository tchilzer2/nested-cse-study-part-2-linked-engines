"""Checks every number in RESULTS_STAGE2.md (and the Stage 2 numbers in ERRATA.md) against the result files."""
import json
import re
import sys
from fractions import Fraction as Fr
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
txt = re.sub(r"\s+", " ", (ROOT / "RESULTS_STAGE2.md").read_text(encoding="utf-8"))
err = re.sub(r"\s+", " ", (ROOT / "ERRATA.md").read_text(encoding="utf-8"))
S = json.loads((ROOT / "results" / "S2_results.json").read_text(encoding="utf-8"))
X = json.loads((ROOT / "results" / "S2_supplement.json").read_text(encoding="utf-8"))
TB = json.loads((ROOT / "toybox" / "TOYBOX.json").read_text(encoding="utf-8"))
sc, n4, n5, gd = S["score"], S["named4"], S["named5"], S["gadgets"]
one, ch, sp = X["one_link"], X["chains"], X["degenerate_split"]
fails, total = [], 0


def has(phrase, cond=True, where=None):
    global total
    total += 1
    if not (cond and re.sub(r"\s+", " ", phrase) in (where or txt)):
        fails.append(phrase)


# the answer
has(f"gives AND3 in {one['AND3']} of {one['networks']} networks and AND4 in {one['AND4']} of {one['networks']}")
has(f"inputs alike ({one['distinct_functions3']} distinct three-input gates)", one["all_symmetric"])
has(f"Chains reach {ch['distinct_functions3']}, of which {ch['nonsymmetric_functions']} treat their inputs differently",
    ch["distinct_functions3"] == S["distinct_functions4"])
has(f"{ch['chains_with_a_nonsymmetric_function']} of 300 chains reach at least one of those")
# AND3 gadget
a = gd["AND3"]
rows = TB["gadgets"]["AND3"]["rows"]
rh = [r["rho"] for r in rows]
has(f"The phase circle has {a['G']:,} positions, so the half-way mark is {a['G'] // 2:,}")
has(f"back by {a['d'][0]:,}, {a['d'][1]:,} and {a['d'][2]:,} positions ({Fr(a['d'][0], a['G'])}, {Fr(a['d'][1], a['G'])} "
    f"and {Fr(a['d'][2], a['G'])} of the circle)")
has(f"sets the start at {a['rho0']:,}", a["rho0"] == rh[0])
has("(" + ", ".join(f"{x:,}" for x in rh[:7]) + ")", all(r["out"] == 0 for r in rows[:7]))
has(f"round to {rh[7]:,}, in the upper half", rows[7]["out"] == 1 and a["exact"])
onb = sorted(k for k, g in TB["gadgets"].items() if g and any(r["rho"] in (0, g["G"] // 2) for r in g["rows"]))
has("so no row sits on the boundary. (For PARITY3, XNOR3 and the four-input gates",
    onb == sorted(["PARITY3", "XNOR3", "AND4", "OR4", "NAND4", "NOR4"])
    and all(r["rho"] not in (0, S["toffoli"]["G"] // 2) for r in TB["toffoli"]["rows"]))
# scores
has("300 of 300 four-host and 300 of 300 five-host chains valid", S["valid4"] == S["valid5"] == 300 and sc["T3"])
has("both built and exact plane by plane, with the gate in the readout", sc["T4"])
has("**pass**: 300 of 300 and 300 of 300 chains, and every toybox gadget", sc["E1"] and S["law4"] == S["law5"] == 300)
has("**pass**: all 600 chains (with the all-zero program)", sc["E2"])
has(f"**pass**: {n4['AND3']} of 300 each ({round(100 * n4['AND3'] / 300, 2)}%)", sc["E3"] and n4["AND3"] == n4["OR3"])
has(f"**pass**: {S['mux']} of 300", sc["E4"] and S["mux"] == 0)
ng = sum(1 for v in gd.values() if v)
has(f"**pass**: {ng} of {ng} gates", sc["E5"] and all(v["exact"] for v in gd.values() if v))
has(f"**pass**: {n5['AND4']} of 300 each; both examples exact", sc["E6"] and n5["AND4"] == n5["OR4"])
t = S["toffoli"]
has(f"on all 16 patterns, the target being {t['target_k']} more steps on the last link",
    sc["E7"] and len(TB["toffoli"]["rows"]) == 16 and t["exact"])
has("Claude: 7 of 7 as scored", S["claude_passed"] == 7)
# toybox table
has(f"| AND3, OR3, NAND3, NOR3 | 4 | {gd['AND3']['G']:,} | {n4['AND3']} of 300 chains each |",
    gd["AND3"]["G"] == gd["OR3"]["G"] == gd["NAND3"]["G"] == gd["NOR3"]["G"] and n4["NAND3"] == n4["NOR3"] == n4["AND3"])
has(f"| MAJ3, MINORITY3 | 4 | {gd['MAJ3']['G']:,} | {n4['MAJ3']} of 300 |",
    gd["MINORITY3"]["G"] == gd["MAJ3"]["G"] and n4["MINORITY3"] == n4["MAJ3"])
has(f"| PARITY3, XNOR3 | 4 | {gd['PARITY3']['G']:,} | {n4['PARITY3']} of 300 |",
    gd["XNOR3"]["G"] == gd["PARITY3"]["G"] and n4["XNOR3"] == n4["PARITY3"])
has(f"| AND4, OR4, NAND4, NOR4 | 5 | {gd['AND4']['G']:,} | {n5['AND4']} of 300 each |",
    len({gd[x]["G"] for x in ("AND4", "OR4", "NAND4", "NOR4")}) == 1 and len(set(n5.values())) == 1)
has(f"| AND3, target form | 4 | {t['G']:,} | the AND3 chain with {t['target_k']} more steps", t["hosts"] == a["hosts"])
has(f"{S['distinct_functions4']} of the 256 three-input functions and {S['distinct_functions5']:,} of the 65,536")
# what decides
s3, s4 = sp["AND3"], sp["AND4"]
has(f"gave AND3 in {s3['nondegenerate_with']} of {s3['nondegenerate']}; with one, {s3['degenerate_with']} of {s3['degenerate']}",
    s3["degenerate_with"] == 0)
has(f"AND4 in {s4['nondegenerate_with']} of {s4['nondegenerate']}, against {s4['degenerate_with']} of {s4['degenerate']}",
    s4["degenerate_with"] == 0)
G7 = 70
has("(three steps of 1/7 of the circle give AND3)",
    sum((((20 - 10 * sum(w)) % G7) >= G7 // 2) << i for i, w in
        enumerate([(i & 1, i >> 1 & 1, i >> 2 & 1) for i in range(8)])) == 128)
has(f"AND3 was reachable in {one['F_even']['AND3']} of {one['F_even']['n']} networks with even F and in "
    f"{one['F_odd']['AND3']} of {one['F_odd']['n']} with odd F")
has(f"({n4['AND3']} and {n4['OR3']}; {n5['AND4']} and {n5['OR4']})")
# errata numbers
has(f"Counted afterwards over all {one['networks']} Stage 1 networks (`experiments/s2_supplement.py`): AND3 in "
    f"{one['AND3']}, AND4 in {one['AND4']}", where=err)
has(f"(0 of {s3['degenerate']}) or AND4 (0 of {s4['degenerate']}); chains without one did ({s3['nondegenerate_with']} "
    f"of {s3['nondegenerate']}; {s4['nondegenerate_with']} of {s4['nondegenerate']})", where=err)
has(f"(AND3: start {a['rho0']:,} instead of 972)", where=err)

print(f"{total - len(fails)} of {total} Stage 2 checks pass")
for f in fails:
    print("FAIL:", f[:130])
sys.exit(1 if fails else 0)
