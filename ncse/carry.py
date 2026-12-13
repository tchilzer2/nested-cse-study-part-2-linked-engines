"""Step 3: where the nested engine's AND terms come from. The canonical engine and the wrap decomposition.

The nested engine (ncse/nested.py) makes two kinds of reference choice by "the smaller tick":

* the label of a little CSE: of its two ticks, the one in [0, L/2) counts as its state 0 (Part.ticks[0]);
* the reference tick of the partial construct when the coupling law places unit k: the smaller of the two joint ticks
  of units 0..k-1 (CSE.__init__, states[0]).

Which of the two ticks is smaller depends on where the tick sits in the circle of length L, so it switches when the
tick wraps past L/2: like a carry in addition. This module replaces both choices by an **anchor** choice that does
not depend on tick sizes: the tick at which the unit's anchor leaf (its first leaf whose period carries the top power
of 2) is in state 0.

* `canonical_build` is a second, independent engine that makes every choice by the anchor.
* `wraps` replays the real engine and records, at every coupling, whether each "smaller tick" choice disagreed with
  the anchor choice (beta for the unit's label, gamma for the partial construct's tick).
* `predicted_config` composes the configuration in pure GF(2) from the tree, the write bits and the wrap bits alone
  (no ticks, no CRT): with all wraps 0 it is the canonical map, which is affine (XOR-linear) by construction.

The Step 3 claim (PREDICTIONS_STEP3.md): the real engine's configuration equals predicted_config exactly, so every AND
term in the nested engine comes from a wrap bit.
"""
from __future__ import annotations

import math

from .lab.core import v2
from .lab.cse import CSE, _crt_two
from .lab.parts import Part
from .nested import Tree, flatten_cse


# --------------------------------------------------------------------------------------------------- helpers
def anchor(leaves: list[Part], idx: list[int], L: int) -> int:
    """First index in idx whose leaf period has the top power of 2 of L."""
    top = v2(L)
    return next(i for i in idx if v2(leaves[i].T) == top)


def leaf_state(leaf: Part, off: int, t: int) -> int:
    return leaf.ticks.index((t + off) % leaf.T)


def anchor_tick(ticks, L: int, leaves: list[Part], offs: list[int]) -> int:
    """Of a unit's two ticks, the one at which its anchor leaf is in state 0."""
    a = anchor(leaves, list(range(len(leaves))), L)
    hits = [t for t in ticks if leaf_state(leaves[a], offs[a], t) == 0]
    assert len(hits) == 1, (ticks, L)
    return hits[0]


def carriers(leaves: list[Part], L: int) -> list[int]:
    top = v2(L)
    return [i for i, p in enumerate(leaves) if v2(p.T) == top]


# --------------------------------------------------------------------------------------------- canonical engine
def canonical_build(tree: Tree, bits):
    """Like Tree.build, but every reference tick is the anchor tick. Returns (root roster as a Part, leaf offsets)."""
    it = iter(bits)
    part, lo, _ = _cbuild(tree, it)
    if list(it):
        raise ValueError("too many bits")
    return part, lo


def _cbuild(t: Tree, it):
    if t.leaf:
        return t.leaf, [0], [t.leaf]
    kids = [_cbuild(k, it) for k in t.kids]
    units = [k[0] for k in kids]
    own = tuple(next(it) for _ in range(len(units) - 1))
    # base offsets: unit k's anchor tick aligned with the partial construct's anchor tick (mod the gcd)
    offs = [0]
    st, per = list(units[0].ticks), units[0].T
    p_leaves, p_lo = list(kids[0][2]), list(kids[0][1])
    for (u, lo, lv) in kids[1:]:
        xp = anchor_tick(st, per, p_leaves, p_lo)
        ak = anchor_tick(u.ticks, u.T, lv, lo)
        g = math.gcd(u.T, per)
        o = (ak - xp) % g
        st, per = _crt_two(st, per, u, o)
        assert len(st) == 2
        offs.append(o)
        p_leaves += lv
        p_lo += [o + s for s in lo]
    # writes: the same written units and shifts as the CSE toolkit
    c = CSE(units)
    for i, w in zip(c.written, own):
        offs[i] += w * c.h[i]
    st, per = sorted((x - offs[0]) % units[0].T for x in units[0].ticks), units[0].T
    for u, o in zip(units[1:], offs[1:]):
        st, per = _crt_two(st, per, u, o)
    assert len(st) == 2 and per == c.L
    planes = [(pr, (d + o) % m) for u, o in zip(units, offs) for (pr, d), m in zip(u.planes, u.m)]
    f = Part(t.name, planes, "canonical", "nested", [u.name for u in units])
    f.__dict__["T"] = per
    f.__dict__["ticks"] = sorted(st)
    leaf_offs = [o + s for o, (_, lo, _) in zip(offs, kids) for s in lo]
    leaves = [p for (_, _, lv) in kids for p in lv]
    return f, leaf_offs, leaves


# ------------------------------------------------------------------------------------- wraps of the real engine
def wraps(tree: Tree, bits) -> list[dict]:
    """Replay the real engine; for every node and unit k >= 1 record the wrap bits and what they flip.

    beta: unit k's label (its smaller tick) is not its anchor tick. gamma: the partial construct's smaller joint tick
    is not its anchor tick. flip/leaves: the GF(2) effect on the configuration (see predicted_config).
    """
    out: list[dict] = []
    it = iter(bits)
    _wbuild(tree, it, out, 0)
    if list(it):
        raise ValueError("too many bits")
    return out


def _wbuild(t: Tree, it, out, leaf0):
    """Real engine build (same steps as Tree._build) with the wrap bits recorded. Returns (part, leaf offs, leaves)."""
    if t.leaf:
        return t.leaf, [0], [t.leaf]
    kids, start = [], leaf0
    for k in t.kids:
        r = _wbuild(k, it, out, start)
        kids.append((r, start))
        start += len(r[2])
    units = [r[0] for r, _ in kids]
    own = tuple(next(it) for _ in range(len(units) - 1))
    # replay of CSE.__init__'s base loop (smaller-tick references)
    st, per = list(units[0].ticks), units[0].T
    p_leaves, p_lo = list(kids[0][0][2]), list(kids[0][0][1])
    p_glob = list(range(kids[0][1], kids[0][1] + len(p_leaves)))
    for k in range(1, len(units)):
        (u, lo, lv), s0 = kids[k]
        g = math.gcd(u.T, per)
        o = (u.ticks[0] - st[0]) % g
        beta = int(u.ticks[0] != anchor_tick(u.ticks, u.T, lv, lo))
        gamma = int(st[0] != anchor_tick(st, per, p_leaves, p_lo))
        vk, vp = v2(u.T), v2(per)
        if vk <= vp:
            flip = beta ^ (gamma if vk == vp else 0)
            fl = [s0 + i for i in carriers(lv, u.T)]
        else:
            flip = gamma
            fl = [p_glob[i] for i in carriers(p_leaves, per)]
        out.append(dict(node=t.name, k=k, beta=beta, gamma=gamma, flip=flip, leaves=fl if flip else []))
        st, per = _crt_two(st, per, u, o)
        p_leaves += lv
        p_lo += [o + x for x in lo]
        p_glob += list(range(s0, s0 + len(lv)))
    c = CSE(units)
    offs = c.offsets(own)
    f = flatten_cse(t.name, units, own)
    leaf_offs = [o + x for o, ((_, lo, _), _) in zip(offs, kids) for x in lo]
    leaves = [p for ((_, _, lv), _) in kids for p in lv]
    return f, leaf_offs, leaves


# --------------------------------------------------------------------------------- the GF(2) composition law
def predicted_config(tree: Tree, bits, wrap_list: list[dict] | None = None) -> tuple[int, ...]:
    """Leaf states (up to the root free bit) from the tree shape, the write bits and the wrap bits only.

    Inside every little CSE: start with each child's own vector (normalised so its anchor leaf reads 0); a written
    child k with bit 1 has its carrier leaves flipped (Lemma 2); every wrap flip flips its recorded leaves; finally the
    node's vector is normalised so the node's anchor leaf reads 0. No ticks or CRT are used here; the wrap bits come
    from `wraps` (or are all 0 for the canonical map).
    """
    W = wraps(tree, bits) if wrap_list is None else wrap_list
    by = {(w["node"], w["k"]): w for w in W}
    index_tree(tree)
    it = iter(bits)
    vec, _ = _compose(tree, it, by)
    return tuple(vec)


def _compose(t: Tree, it, by):
    if t.leaf:
        return [0], [t.leaf]
    parts_ = [_compose(k, it, by) for k in t.kids]
    units_T = [math.lcm(*[p.T for p in lv]) for _, lv in parts_]
    own = tuple(next(it) for _ in range(len(parts_) - 1))
    L = math.lcm(*units_T)
    top = v2(L)
    c0 = next(i for i, T in enumerate(units_T) if v2(T) == top)
    written = [i for i in range(len(parts_)) if i != c0]
    vec, leaves, starts = [], [], []
    for v, lv in parts_:
        starts.append(len(vec))
        vec += v
        leaves += lv
    for i, w in zip(written, own):
        if w:
            lv = parts_[i][1]
            for j in carriers(lv, units_T[i]):
                vec[starts[i] + j] ^= 1
    # wrap flips: recorded with global leaf indices; convert to this node's local indices
    base = _first_leaf_index(t)
    for k in range(1, len(parts_)):
        w = by.get((t.name, k))
        if w and w["flip"]:
            for g in w["leaves"]:
                vec[g - base] ^= 1
    a = anchor(leaves, list(range(len(leaves))), L)
    if vec[a]:
        for j in carriers(leaves, L):
            vec[j] ^= 1
    return vec, leaves


def _first_leaf_index(t: Tree) -> int:
    """Global index of the first leaf of subtree t (leaf order of the whole tree). Set by index_tree."""
    return getattr(t, "_leaf0")


def index_tree(tree: Tree) -> Tree:
    """Record on every subtree the global index of its first leaf (needed by predicted_config)."""
    def walk(t, i):
        t._leaf0 = i
        if t.leaf:
            return i + 1
        for k in t.kids:
            i = walk(k, i)
        return i
    walk(tree, 0)
    return tree


# ------------------------------------------------------------------------------ the half-circle law (D-law)
def tick_law(units: list[Part], unit_leaves=None, unit_leaf_offs=None) -> dict:
    """The anchor tick of the real little CSE over fixed units, as a function of its own write bits w:

        tau(w) = tau0 + sum_i w_i D_i  (mod L),  D_i = CRT(T_i/2 - h_i mod T_i ; 0 mod T_j, j != i),

    one D per written unit, in CSE.written order; tau0 from the all-zero write. Writing unit i moves it by h_i and
    flips its state (Lemma 2) while the anchor unit (the first carrier) and every other unit keep theirs: the tick
    that does this is t + D_i. unit_leaves / unit_leaf_offs: leaves of each unit and their offsets inside it
    (default: every unit is a catalog part, its own single leaf).
    """
    from .lab.core import merge
    c = CSE(units)
    Ts = [u.T for u in units]
    D = []
    for i in c.written:
        a, mod = 0, 1
        for j, T in enumerate(Ts):
            r = (T // 2 - c.h[i]) % T if j == i else 0
            a = merge(a, mod, r, T)
            assert a is not None
            mod = math.lcm(mod, T)
        D.append(a % c.L)
    lv = unit_leaves or [[u] for u in units]
    lo = unit_leaf_offs or [[0] for _ in units]
    offs = c.offsets((0,) * len(c.written))
    leaves = [p for x in lv for p in x]
    loffs = [o + s for o, x in zip(offs, lo) for s in x]
    tau0 = anchor_tick(c.predict((0,) * len(c.written))["ticks"], c.L, leaves, loffs)
    return dict(L=c.L, tau0=tau0, D=D, written=list(c.written))


def wrap_fn(law: dict, which: list[int]) -> list[int]:
    """Truth table over the bits in `which` (index k: bit j of k drives which[j]; other bits 0) of the wrap bit
    [tau(w) >= L/2]: the half-circle test."""
    L, out = law["L"], []
    for k in range(2 ** len(which)):
        t = law["tau0"] + sum(law["D"][i] for j, i in enumerate(which) if k >> j & 1)
        out.append(int(t % L >= L // 2))
    return out
