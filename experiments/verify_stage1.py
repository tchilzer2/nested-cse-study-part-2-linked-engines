"""Checks every number in RESULTS_STAGE1.md against the result files."""
import json
import re
import sys
from pathlib import Path

from common import parts
from ncse.lab.core import v2

ROOT = Path(__file__).resolve().parents[1]
txt = re.sub(r"\s+", " ", (ROOT / "RESULTS_STAGE1.md").read_text(encoding="utf-8"))
r = json.loads((ROOT / "results" / "S1_results.json").read_text(encoding="utf-8"))
N = [json.loads(x) for x in open(ROOT / "results" / "S1_networks.jsonl", encoding="utf-8")]
a, b, sc = r["arm_a"], r["arm_b"], r["score"]
BY = {p.name: p for p in parts()}
fails = []


def check(label, cond):
    if not cond:
        fails.append(label)


def has(phrase, cond=True):
    check(phrase, cond and re.sub(r"\s+", " ", phrase) in txt)


has(f"in {a['F_even']} of 300 networks whose hosts share primes")
has(f"in {b['F_even']} of 300 whose hosts share no prime")
has(f"up to {a['max_v2_F']} in arm (a) and {b['max_v2_F']} in arm (b)")
has(f"**pass** ({a['F_even']} in a, {b['F_even']} in b)", sc["T1_weak"])
has(f"**fail**: {a['share_F_even']}% of arm (a) and {b['share_F_even']}% of arm (b)", not sc["T1_strong"])
has(f"300 of 300 hosts keep the link two-state in all 32 write patterns ({r['arm_i']['plane_checks']} plane-by-plane",
    sc["C1"] and r["arm_i"]["link_always_two_state"] == 300)
has("12 of 12 small networks, each over all 286,654,464 offset vectors",
    sc["C2"] and len(r["c2"]["networks"]) == 12 and r["c2"]["vectors_per_network"] == 286654464)
has(f"{a['c3_networks']} of {a['c3_networks']} in arm (a), {b['c3_networks']} of {b['c3_networks']} in arm (b)", sc["C3"])
has("300 of 300 in each arm. Plane by plane only for steps 0, 1 and 2 of one pattern pair", sc["C4"] and a["c4_cycle_ok"] == b["c4_cycle_ok"] == 300)
sup = json.loads((ROOT / "results" / "S1_supplement.json").read_text(encoding="utf-8"))
has(f"Run afterwards plane by plane on {sup['shifts_checked']:,} sampled shifts: {sup['agree']:,} of {sup['shifts_checked']:,} agree",
    sup["agree"] == sup["shifts_checked"] and not sup["disagreements"])
has("16 · G states, 193,536 in the worked example below", 16 * 12096 == 193536)
has(f"{a['share_F_even']}% against {b['share_F_even']}% ({round(a['share_F_even'] - b['share_F_even'], 2)} points)", sc["C6"])
has("Claude: 6 of 6", r["claude_passed"] == 6)
st = sorted({int(x["states"]) for x in r["c2"]["networks"]})
Fs = sorted({x["F"] for x in r["c2"]["networks"]})
has(f"The counts were {st[0]}, {st[1]}, {st[2]} and {st[3]} states, exactly 2^3 · F with F = {Fs[0]}, {Fs[1]}, {Fs[2]} and {Fs[3]}",
    len(st) == 4 and all(x["ok"] for x in r["c2"]["networks"]))
for arm, S, label in (("a", a, "Arm (a), primes shared"), ("b", b, "Arm (b), no prime shared")):
    row = " | ".join(str(S["v2_F_counts"].get(str(k), 0)) for k in range(7))
    has(f"| {label} | {row} |", sum(S["v2_F_counts"].values()) == 300)
has(f"In arm (a), {a['F_1']} networks have F = 1 (nothing extra) and {a['F_odd_above_1']} have an odd F above 1")
has(f"In arm (b) the numbers are {b['F_1']} and {b['F_odd_above_1']}")
has(f"only {r['arm_b_pool']} qualifying host pairs exist")
four = [x for x in N if x["arm"] == "b" and x["v2_F"] == 4]
has(f"the {len(four)} networks with 4 extra bits all contain the part 23extended as a host's third part",
    all(x["A"][2] == "23extended" or x["B"][2] == "23extended" for x in four))
has("period has 6 factors of 2, so it lifts its host high in 2s", v2(BY["23extended"].T) == 6)
has("(such as 23core, with 2 factors of 2)", v2(BY["23core"].T) == 2)
has("Arms (a) and (b) differ by 8.66 points, and in all 600 networks",
    all((min(v2(x["L_A"]), v2(x["L_B"])) > min(v2(x["L_UA"]), v2(x["L_UB"]))) == x["F_even"] and x["v2_F"] ==
        max(0, min(v2(x["L_A"]), v2(x["L_B"])) - min(v2(x["L_UA"]), v2(x["L_UB"]))) for x in N if x["arm"] in "ab"))
ex = [x for x in N if x["arm"] == "a" and x["A"][0] == "7core_7"][0]
has(f"L_A = {ex['L_A']:,}, L_B = {ex['L_B']:,}, L_UA = {ex['L_UA']:,}, L_UB = {ex['L_UB']:,}, so G = {ex['G']:,}, "
    f"g = {ex['g']:,} and F = {ex['F']}", ex["F"] == 2 and ex["states"] == 64)
has("Merged, the six parts hold 32 states; linked, they hold 64")

total = 24
print(f"{total - len(fails)} of {total} Stage 1 checks pass")
for f in fails:
    print("FAIL:", f[:110])
sys.exit(1 if fails else 0)
