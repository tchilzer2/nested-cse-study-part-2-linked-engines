"""Part 2, Stage 1: linked engines. Scores PREDICTIONS_STAGE1.md (C1 to C6, T1 and T2).

Writes results/S1_results.json and results/S1_networks.jsonl.
"""
from __future__ import annotations

import itertools
import json
import math
import random
import time

import numpy as np

from common import RESULTS, parts
from ncse import links
from ncse.lab.core import factorize, hit_indicator, v2
from ncse.nested import Tree

SEED = 61
N_ARM = 300
C3_MAX_G = 20000
SPOT = 200  # random dial shifts per network re-counted with the generalized CRT joint_ticks

t0 = time.time()
P = parts()
BY = {p.name: p for p in P}
PR = {p.name: frozenset(q for q, _ in p.planes) for p in P}


# ---------------------------------------------------------------- C2: brute force on the four smallest parts

def indicator(part):
    """1 at every tick in [0, T) where every plane of the part hits: found by scanning, no CRT."""
    t = np.arange(part.T)
    ok = np.ones(part.T, bool)
    for (p, d), m in zip(part.planes, part.m):
        ok &= hit_indicator(p, 10, 3, 1, d)[t % m].astype(bool)
    return ok


def pair_table(pi, pj):
    """table[oi, oj] = True when parts i, j at offsets oi, oj share exactly 2 joint ticks per lcm (by scanning)."""
    Ii, Ij = indicator(pi), indicator(pj)
    L = math.lcm(pi.T, pj.T)
    t = np.arange(L)
    Mi = Ii[(t[None, :] + np.arange(pi.T)[:, None]) % pi.T].astype(np.int32)
    Mj = Ij[(t[None, :] + np.arange(pj.T)[:, None]) % pj.T].astype(np.int32)
    return (Mi @ Mj.T) == 2


small = sorted([p for p in P if p.T <= 576], key=lambda p: p.T)
assert [p.T for p in small] == [18, 96, 288, 576]
for p in small:
    assert int(indicator(p).sum()) == 2
tables = {}
c2 = []
total_vectors = math.prod(p.T for p in small)
for split in [((0, 1), (2, 3)), ((0, 2), (1, 3)), ((0, 3), (1, 2))]:
    for ua in split[0]:
        for ub in split[1]:
            a1, a2 = ua, [x for x in split[0] if x != ua][0]
            b1, b2 = ub, [x for x in split[1] if x != ub][0]
            def tab(i, j):
                if (i, j) not in tables:
                    tables[(i, j)] = pair_table(small[i], small[j])
                return tables[(i, j)]
            TA, TB, TL = tab(a1, a2), tab(b1, b2), tab(a1, b1)
            rA, rB = TA.sum(1).astype(np.int64), TB.sum(1).astype(np.int64)
            vectors = int((TL.astype(np.int64) * rA[:, None] * rB[None, :]).sum())
            L_net = math.lcm(*[p.T for p in small])
            L_A, L_B = math.lcm(small[a1].T, small[a2].T), math.lcm(small[b1].T, small[b2].T)
            F = math.gcd(L_A, L_B) // math.gcd(small[a1].T, small[b1].T)
            c2.append(dict(A=[small[a1].name, small[a2].name], B=[small[b1].name, small[b2].name],
                           vectors=vectors, states=vectors / L_net, predicted=2 ** 3 * F, F=F,
                           ok=vectors % L_net == 0 and vectors // L_net == 2 ** 3 * F))
print("C2", sum(r["ok"] for r in c2), "of", len(c2), "; vectors per network", total_vectors)


# ---------------------------------------------------------------- arms

rng = random.Random(SEED)


def shares_prime(a, b):
    return bool(frozenset().union(*(PR[p.name] for p in a)) & frozenset().union(*(PR[p.name] for p in b)))


arm_i = [rng.sample(P, 6) for _ in range(N_ARM)]
arm_a = []
while len(arm_a) < N_ARM:
    s = rng.sample(P, 6)
    if shares_prime(s[:3], s[3:]):
        arm_a.append((s[:3], s[3:]))
names = [p.name for p in P]
tri = list(itertools.combinations(names, 3))
qual = [(a, b) for a, b in itertools.combinations(tri, 2)
        if not set(a) & set(b) and not shares_prime([BY[x] for x in a], [BY[x] for x in b])]
assert len(qual) == 396
rng.shuffle(qual)
arm_b = []
for a, b in qual[:N_ARM]:
    a, b = [BY[x] for x in a], [BY[x] for x in b]
    rng.shuffle(a)
    rng.shuffle(b)
    arm_b.append((a, b) if rng.random() < 0.5 else (b, a))

out = open(RESULTS / "S1_networks.jsonl", "w", encoding="utf-8")

# ---- arm (i): one host over 6 parts, little engines [p1, p2] and [p3, p4]
c1_ok = 0
c1_plane_checked = 0
for six in arm_i:
    t = Tree([[six[0], six[1]], [six[2], six[3]], [six[4], six[5]]])
    good = True
    configs = list(itertools.product((0, 1), repeat=t.n_bits()))
    for k, bits in enumerate(configs):
        offs = t.build(bits)[1]
        if len(links.part_ticks(six[:4], offs[:4])[0]) != 2:
            good = False
        if k in (0, len(configs) - 1):
            tk, L = links.plane_ticks(six[:4], offs[:4])
            c1_plane_checked += 1
            if len(tk) != 2 or (tk[1] - tk[0]) % L != L // 2:
                good = False
    c1_ok += good
    out.write(json.dumps(dict(arm="i", parts=[p.name for p in six], configs=len(configs), link_always_two_state=good,
                              states=len(configs) if good else None)) + "\n")
print("C1", c1_ok, "of", len(arm_i))


# ---- arms (a) and (b)
def primes_of(n):
    return sorted(factorize(n))


def run_network(arm, A, B):
    n = links.numbers(A, B)
    G, g, F = n["G"], n["g"], n["F"]
    oA, oB = links.host_offsets(A), links.host_offsets(B)
    rec = dict(arm=arm, A=[p.name for p in A], B=[p.name for p in B], **n, v2_F=v2(F), F_even=F % 2 == 0,
               v2_G=v2(G), v2_g=v2(g), checks={})
    ck = rec["checks"]
    # hosts two-state, little engines two-state (plane by plane), every write pattern
    ta_all, tb_all = [], []
    ok_hosts = True
    for ps, offs_list, store, Lu in ((A, oA, ta_all, n["L_UA"]), (B, oB, tb_all, n["L_UB"])):
        for offs in offs_list:
            if len(links.part_ticks(ps, offs)[0]) != 2:
                ok_hosts = False
            tk, L = links.plane_ticks(ps[:2], offs[:2])
            if L != Lu or len(tk) != 2 or tk != links.part_ticks(ps[:2], offs[:2])[0]:
                ok_hosts = False
            store.append(tk)
    ck["hosts_and_little_engines_two_state"] = ok_hosts
    # C3: dial positions for every pair of write patterns
    if G <= C3_MAX_G:
        s = np.arange(G)
        counts = []
        spot_ok = True
        for ta in ta_all:
            for tb in tb_all:
                c = np.zeros(G, np.int64)
                for a in ta:
                    for b in tb:
                        c += ((b - s - a) % g == 0)
                counts.append(int((c == 2).sum()))
                for x in rng.sample(range(G), min(SPOT // 16 + 1, G)):
                    if links.link_joint(ta, n["L_UA"], tb, n["L_UB"], x) != int(c[x]):
                        spot_ok = False
        rec["dial_positions"] = sorted(set(counts))
        # states: each network state is one (pattern A, pattern B, dial position mod G) up to the global shift
        rec["states"] = sum(counts)
        ck["C3_dial_2F"] = all(c == 2 * F for c in counts)
        ck["C3_states_2^(n-1)F"] = sum(counts) == 2 ** 5 * F
        ck["C3_spot_joint_ticks_agree"] = spot_ok
    # C4: step along the dial, plane by plane, for pattern pair (0, 0)
    ta, tb = ta_all[0], tb_all[0]
    s0 = (tb[0] - ta[0]) % g
    step = g // 2
    c4 = True
    for k in (0, 1, 2):
        sh = s0 + k * step
        tk, L = links.plane_ticks(A[:2] + B[:2], oA[0][:2] + [o + sh for o in oB[0][:2]])
        if len(tk) != 2 or (tk[1] - tk[0]) % L != L // 2:
            c4 = False
    if step > 1 and links.link_joint(ta, n["L_UA"], tb, n["L_UB"], s0 + 1) == 2:
        c4 = False
    order_ok = links.same_state(A, B, 2 * F * step)
    for r in primes_of(2 * F):
        if links.same_state(A, B, (2 * F // r) * step):
            order_ok = False
    ck["C4_steps_two_state_plane_by_plane"] = c4
    ck["C4_cycle_length_exactly_2F"] = order_ok
    return rec


nets = []
for arm, pool in (("a", arm_a), ("b", arm_b)):
    for A, B in pool:
        rec = run_network(arm, A, B)
        nets.append(rec)
        out.write(json.dumps(rec) + "\n")
    print(arm, "done", round(time.time() - t0), "s")
out.close()


def summary(arm):
    rs = [r for r in nets if r["arm"] == arm]
    c3 = [r for r in rs if "C3_dial_2F" in r["checks"]]
    return dict(networks=len(rs),
                hosts_ok=sum(r["checks"]["hosts_and_little_engines_two_state"] for r in rs),
                F_even=sum(r["F_even"] for r in rs), F_odd_above_1=sum(r["F"] % 2 == 1 and r["F"] > 1 for r in rs),
                F_1=sum(r["F"] == 1 for r in rs), max_v2_F=max(r["v2_F"] for r in rs),
                v2_F_counts={str(k): sum(r["v2_F"] == k for r in rs) for k in sorted({r["v2_F"] for r in rs})},
                share_F_even=round(100 * sum(r["F_even"] for r in rs) / len(rs), 2),
                c3_networks=len(c3), c3_dial_ok=sum(r["checks"]["C3_dial_2F"] for r in c3),
                c3_states_ok=sum(r["checks"]["C3_states_2^(n-1)F"] for r in c3),
                c3_spot_ok=sum(r["checks"]["C3_spot_joint_ticks_agree"] for r in c3),
                c4_steps_ok=sum(r["checks"]["C4_steps_two_state_plane_by_plane"] for r in rs),
                c4_cycle_ok=sum(r["checks"]["C4_cycle_length_exactly_2F"] for r in rs))


Sa, Sb = summary("a"), summary("b")
score = dict(
    C1=c1_ok == len(arm_i),
    C2=all(r["ok"] for r in c2),
    C3=all(S["c3_dial_ok"] == S["c3_states_ok"] == S["c3_spot_ok"] == S["c3_networks"] for S in (Sa, Sb)),
    C4=all(S["c4_steps_ok"] == S["c4_cycle_ok"] == S["networks"] == S["hosts_ok"] for S in (Sa, Sb)),
    C5=Sa["F_even"] > 0 and Sb["F_even"] > 0,
    C6=abs(Sa["share_F_even"] - Sb["share_F_even"]) < 15,
    T1_weak=Sa["F_even"] > 0 and Sb["F_even"] > 0,
    T1_strong=Sa["F_even"] == Sa["networks"] and Sb["F_even"] == Sb["networks"],
    T2=c1_ok == len(arm_i),
)
res = dict(seed=SEED, c2=dict(networks=c2, vectors_per_network=total_vectors),
           arm_i=dict(networks=len(arm_i), link_always_two_state=c1_ok, plane_checks=c1_plane_checked,
                      states_each=2 ** 5),
           arm_a=Sa, arm_b=Sb, arm_b_pool=len(qual), score=score,
           claude_passed=sum(score[k] for k in ("C1", "C2", "C3", "C4", "C5", "C6")),
           seconds=round(time.time() - t0))
(RESULTS / "S1_results.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
print(json.dumps(dict(score=score, a=Sa, b=Sb), indent=1))
