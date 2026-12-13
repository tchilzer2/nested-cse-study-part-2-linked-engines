"""Stage 1 supplement (after the review, not pre-registered): the link's two-state test recomputed plane by plane.

PREDICTIONS_STAGE1.md asked C3 to recompute the link's joint ticks plane by plane; the scored run counted dial positions
with the CRT compatibility rule instead. Here, for every arm (a) and (b) network, 16 shifts of host B are drawn
(seed 61): 8 on the predicted dial (random step k) and 8 off it, each with a random pair of host write patterns, and
the link roster's joint ticks are recomputed from the prime planes. Prediction: two-state exactly on the dial.
Writes results/S1_supplement.json.
"""
import json
import random
import time

from common import RESULTS, parts
from ncse import links

t0 = time.time()
BY = {p.name: p for p in parts()}
N = [json.loads(x) for x in open(RESULTS / "S1_networks.jsonl", encoding="utf-8")]
rng = random.Random(61)
checked = agree = on_dial = off_dial = 0
bad = []
for x in N:
    if x["arm"] not in ("a", "b"):
        continue
    A, B = [BY[n] for n in x["A"]], [BY[n] for n in x["B"]]
    oA, oB = links.host_offsets(A), links.host_offsets(B)
    g, G = x["g"], x["G"]
    for j in range(16):
        pa, pb = rng.randrange(4), rng.randrange(4)
        ta = links.part_ticks(A[:2], oA[pa][:2])[0]
        tb = links.part_ticks(B[:2], oB[pb][:2])[0]
        s0 = (tb[0] - ta[0]) % g
        if j < 8:
            s = (s0 + rng.randrange(2 * x["F"]) * (g // 2)) % G
        else:
            s = rng.randrange(G)
        predicted = (s - s0) % (g // 2) == 0
        tk, L = links.plane_ticks(A[:2] + B[:2], oA[pa][:2] + [o + s for o in oB[pb][:2]])
        two = len(tk) == 2 and (tk[1] - tk[0]) % L == L // 2
        checked += 1
        on_dial += predicted
        off_dial += not predicted
        if two == predicted:
            agree += 1
        else:
            bad.append(dict(A=x["A"], B=x["B"], s=s, predicted=predicted, ticks=len(tk)))
res = dict(networks=600, shifts_checked=checked, on_dial=on_dial, off_dial=off_dial, agree=agree,
           disagreements=bad[:10], seconds=round(time.time() - t0))
(RESULTS / "S1_supplement.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
print(res)
