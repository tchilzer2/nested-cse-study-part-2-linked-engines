"""Shared helpers for the experiments: tree sampling, per-write tables, the flat comparison, GF(2) algebra, shapers."""
from __future__ import annotations

import itertools
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
RESULTS = ROOT / "results"
RESULTS.mkdir(exist_ok=True)

from ncse import nested  # noqa: E402
from ncse.nested import CSE, Tree, leaf_view, parts, tree_from_spec, v2  # noqa: E402,F401
from ncse.lab.core import hit_indicator, joint_ticks  # noqa: E402

SEEDS = (7, 11, 13)
PER_SEED = 100
SMALL_T = 20000  # parts with T <= this form the "small pool"; depth-2 trees from it are CRT-checked


def all_bits(n):
    """Every bit vector of length n; index k has bit i = (k >> i) & 1."""
    for k in range(2 ** n):
        yield tuple((k >> i) & 1 for i in range(n))


def random_tree(pool, rng, depth, max_leaves):
    """A random nesting tree of exactly this depth, 2 or 3 children per node, distinct parts, <= max_leaves leaves."""
    pool = list(pool)
    rng.shuffle(pool)

    def make(d, it):
        if d == 0:
            return next(it)
        k = rng.randint(2, 3)
        return [make(d - 1 if rng.random() < 0.8 or d == 1 else 0, it) for _ in range(k)]

    while True:
        it = iter(rng.sample(pool, len(pool)))
        try:
            spec = make(depth, it)
        except StopIteration:
            continue
        t = Tree(spec)
        if len(t.leaves()) <= max_leaves and t.depth() == depth:
            return t


def sample_trees():
    """The study's 300 trees: 100 per seed; depth (2, 2, 3, 4)[k % 4]; small pool when k % 5 == 0."""
    import random
    P = parts()
    small = [p for p in P if p.T <= SMALL_T]
    out = []
    for seed in SEEDS:
        rng = random.Random(seed)
        for k in range(PER_SEED):
            depth = (2, 2, 3, 4)[k % 4]
            use_small = k % 5 == 0
            tree = random_tree(small if use_small else P, rng, depth, 11 if depth < 4 else 12)
            out.append(dict(seed=seed, k=k, tree=tree, small_pool=use_small, crt_check=use_small and depth == 2))
    return out


def exact_ticks(planes):
    """Independent check: joint ticks of a roster by the generalized CRT, plane by plane (smallest period first)."""
    ms, ph = [], []
    for p, d in planes:
        h = hit_indicator(p, 10, 3, 1, d)
        ms.append(len(h))
        ph.append(np.nonzero(h)[0])
    order = sorted(range(len(ms)), key=lambda i: ms[i])
    tk, T = joint_ticks([ph[i] for i in order], [ms[i] for i in order])
    return sorted(int(t) for t in tk), T


def canon(vec, mask):
    """A configuration up to the free bit: the smaller of vec and vec XOR mask."""
    t = tuple(a ^ m for a, m in zip(vec, mask))
    return min(tuple(vec), t)


def nested_rows(tree):
    """One row per write pattern: bits, root tick X (mod L/2), period, leaf states at X, flip vector."""
    leaves = tree.leaves()
    rows = []
    for b in all_bits(tree.n_bits()):
        root, lo = tree.build(b)
        X = root.ticks[0]
        s0 = leaf_view(leaves, lo, X)
        s1 = leaf_view(leaves, lo, X + root.T // 2)
        rows.append(dict(b=b, X=min(root.ticks) % (root.T // 2), L=root.T, s=tuple(s0),
                         c=tuple(a ^ c for a, c in zip(s0, s1)), root=root))
    return rows


def flat_rows(leaves):
    """The flat CSE over the same parts in the same order, every write pattern."""
    f = CSE(leaves)
    out = []
    for w in all_bits(len(f.written)):
        pr = f.predict(w, 0)
        offs = f.offsets(w)
        s0 = leaf_view(leaves, offs, pr["ticks"][0])
        s1 = leaf_view(leaves, offs, pr["ticks"][0] + f.L2)
        out.append(dict(b=w, X=pr["ticks"][0] % f.L2, L=f.L, s=tuple(s0), c=tuple(a ^ c for a, c in zip(s0, s1))))
    return out, f


def anf(values, nb):
    """Moebius transform: truth table (index = bits as an integer, bit i = input i) -> ANF coefficients over GF(2)."""
    a = list(values)
    for i in range(nb):
        for k in range(2 ** nb):
            if k >> i & 1:
                a[k] ^= a[k ^ (1 << i)]
    return a


def degree(coefs):
    return max((bin(k).count("1") for k, c in enumerate(coefs) if c), default=0)


def relative(row, cvec):
    """Leaf states with the carriers flipped so that the first carrier reads 0 (removes the free bit)."""
    c0 = cvec.index(1)
    return tuple(a ^ (row["s"][c0] & ci) for a, ci in zip(row["s"], cvec))


def node_info(tree):
    """Every internal node: name, leaf indices, own bit indices, subtree bit indices (tree bit order)."""
    info, leaf_i, bit_i = [], [0], [0]

    def walk(t):
        if t.leaf:
            leaf_i[0] += 1
            return
        l0, b0 = leaf_i[0], bit_i[0]
        for k in t.kids:
            walk(k)
        own = list(range(bit_i[0], bit_i[0] + len(t.kids) - 1))
        bit_i[0] += len(t.kids) - 1
        info.append(dict(name=t.name, node=t, leaves=list(range(l0, leaf_i[0])), own=own, sub=list(range(b0, bit_i[0]))))
    walk(tree)
    return info


def relation(a: str, b: str) -> str:
    """Where two nodes sit relative to each other in the tree (names like root.0.1)."""
    if a == b:
        return "same little CSE"
    if a.startswith(b + ".") or b.startswith(a + "."):
        return "ancestor and descendant"
    if a.rsplit(".", 1)[0] == b.rsplit(".", 1)[0]:
        return "siblings"
    return "other"


def shapers(X: dict, nb: int, max_combos: int = 400):
    """(3 bits, order) choices giving 8 strictly increasing ticks, other bits 0. X: bits tuple -> tick mod L/2."""
    found = []
    for c in list(itertools.combinations(range(nb), 3))[:max_combos]:
        for perm in itertools.permutations(c):
            ticks = []
            for lev in range(8):
                b = [0] * nb
                for k, i in enumerate(perm):
                    b[i] = lev >> k & 1
                ticks.append(X[tuple(b)])
            if all(y > x for x, y in zip(ticks, ticks[1:])):
                found.append((list(perm), ticks))
    return found


def lcm_all(ts):
    out = 1
    for t in ts:
        out = out * t // math.gcd(out, t)
    return out
