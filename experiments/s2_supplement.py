"""Stage 2 supplement (after the review, not pre-registered).

1. One link is enough: on every Stage 1 network (arms a and b), let 3 (and 4) inputs each move the one link one step
   (equal steps) under the same phase readout, with every host pattern and dial setting. Which gates are reachable?
2. What the chain adds: functions that are not symmetric in their inputs need unequal steps.
3. The dividing line for AND3 / AND4: a step that is a whole turn or a half turn (0 or G/2) rules them out.
Writes results/S2_supplement.json.
"""
import itertools
import json
import math
import random
import time

from common import RESULTS, parts
from ncse import chains

t0 = time.time()
P = parts()
BY = {p.name: p for p in P}


def tt(n, f):
    return sum(int(bool(f(*[(i >> j) & 1 for j in range(n)]))) << i for i in range(2 ** n))


AND = {3: tt(3, lambda *x: all(x)), 4: tt(4, lambda *x: all(x))}
OR = {3: tt(3, lambda *x: any(x)), 4: tt(4, lambda *x: any(x))}
MAJ3 = tt(3, lambda *x: sum(x) >= 2)


def fn(G, ds, rho):
    n = len(ds)
    return sum((((rho - sum(w * d for w, d in zip(ws, ds))) % G) >= G // 2) << sum(b << i for i, b in enumerate(ws))
               for ws in itertools.product((0, 1), repeat=n))


def reach(G, ds, bases, delta):
    """Functions of the start phase over every reachable phase (bases + multiples of delta), by breakpoints."""
    pts = sorted({(sum(w * d for w, d in zip(ws, ds)) + h) % G for ws in itertools.product((0, 1), repeat=len(ds))
                  for h in (0, G // 2)})
    res = {b % delta for b in bases}
    out = set()
    for j, lo in enumerate(pts):
        hi = pts[j + 1] if j + 1 < len(pts) else pts[0] + G
        if any(lo + ((r - lo) % delta) < hi for r in res):
            out.add(fn(G, ds, lo))
    return out


def symmetric(f, n):
    return all(((f >> i) & 1) == ((f >> j) & 1) for i in range(2 ** n) for j in range(2 ** n)
               if bin(i).count("1") == bin(j).count("1"))


# ---- 1. one link
N = [json.loads(x) for x in open(RESULTS / "S1_networks.jsonl", encoding="utf-8")]
one = dict(networks=0, AND3=0, OR3=0, MAJ3=0, AND4=0, OR4=0, all_symmetric=True, F_even=dict(AND3=0, n=0),
           F_odd=dict(AND3=0, n=0))
union3 = set()
example = None
for x in N:
    if x["arm"] not in ("a", "b"):
        continue
    A, B = [BY[n] for n in x["A"]], [BY[n] for n in x["B"]]
    c = chains.Chain([A, B], (0, 0), (0,))
    bases = list(chains.bases(c).values())
    d, G = c.d[0], c.G
    delta = math.gcd(G, d)
    f3 = reach(G, [d] * 3, bases, delta)
    f4 = reach(G, [d] * 4, bases, delta)
    union3 |= f3
    one["networks"] += 1
    one["AND3"] += AND[3] in f3
    one["OR3"] += OR[3] in f3
    one["MAJ3"] += MAJ3 in f3
    one["AND4"] += AND[4] in f4
    one["OR4"] += OR[4] in f4
    one["all_symmetric"] &= all(symmetric(f, 3) for f in f3)
    key = "F_even" if x["F"] % 2 == 0 else "F_odd"
    one[key]["n"] += 1
    one[key]["AND3"] += AND[3] in f3
one["distinct_functions3"] = len(union3)

# ---- 2. chains: non-symmetric functions
rng = random.Random(67)
union_chain, nonsym_chains = set(), 0
for _ in range(300):
    s = rng.sample(P, 12)
    H = [s[3 * i:3 * i + 3] for i in range(4)]
    rf = chains.reachable_functions(chains.Chain(H, (0,) * 4, (0,) * 3))
    union_chain |= set(rf)
    nonsym_chains += any(not symmetric(f, 3) for f in rf)
two = dict(chains=300, distinct_functions3=len(union_chain),
           nonsymmetric_functions=sum(not symmetric(f, 3) for f in union_chain),
           chains_with_a_nonsymmetric_function=nonsym_chains,
           symmetric_functions_in_chains=sum(symmetric(f, 3) for f in union_chain))

# ---- 3. degenerate steps
R = [json.loads(x) for x in open(RESULTS / "S2_chains.jsonl", encoding="utf-8")]
split = {}
for m, nm in ((4, "AND3"), (5, "AND4")):
    rs = [r for r in R if r["m"] == m]
    deg = [r for r in rs if any(d % r["G"] in (0, r["G"] // 2) for d in r["d"])]
    nd = [r for r in rs if r not in deg]
    split[nm] = dict(nondegenerate=len(nd), nondegenerate_with=sum(nm in r["named"] for r in nd),
                     degenerate=len(deg), degenerate_with=sum(nm in r["named"] for r in deg))
res = dict(one_link=one, chains=two, degenerate_split=split, seconds=round(time.time() - t0))
(RESULTS / "S2_supplement.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
print(json.dumps(res, indent=1))
