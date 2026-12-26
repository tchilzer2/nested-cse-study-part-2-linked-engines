"""Step 3, Stage 2: gate gadgets for the nested engine (the toybox).

A **gadget** is a little CSE U (the gate core) coupled under a host part in a CSE V = [U, host]:

* U's own write bits are the controls (a, b, ...);
* V's own write bit w writes the relation between U and the host: the target;
* U's label wrap (ncse.carry: the half-circle law, f = wrap_fn(tick_law(U))) flips that same relation whenever the
  host's period carries at least U's power of 2 (host_ok). So the target becomes w XOR f(controls): the reversible
  (Toffoli) form of the gate f.

Coordinates are the Write Lemma's relative states, which the free bit cannot change:
  inside U   r_i = s_i XOR s_anchor * [unit i is top in U]   for each written unit i of U (one per control)
  in V       r_t = s_k XOR s_c0 * [k is top in V]            k = the written unit of V, c0 = V's first carrier
where s_x is the state of unit x's anchor leaf in the root configuration.
"""
from __future__ import annotations

import math

from .carry import anchor, tick_law, wrap_fn
from .lab.core import v2
from .lab.cse import CSE
from .nested import Tree, leaf_view

GATES2 = {
    "ZERO": (0, 0, 0, 0), "ONE": (1, 1, 1, 1),
    "AND": (0, 0, 0, 1), "NAND": (1, 1, 1, 0), "OR": (0, 1, 1, 1), "NOR": (1, 0, 0, 0),
    "XOR": (0, 1, 1, 0), "XNOR": (1, 0, 0, 1),
    "A": (0, 1, 0, 1), "NOT_A": (1, 0, 1, 0), "B": (0, 0, 1, 1), "NOT_B": (1, 1, 0, 0),
    "A_AND_NOT_B": (0, 1, 0, 0), "NOT_A_AND_B": (0, 0, 1, 0),
    "A_OR_NOT_B": (1, 1, 0, 1), "NOT_A_OR_B": (1, 0, 1, 1),
}
"""Two-input truth tables, index k = a + 2b (a = first control, b = second)."""

GATES3 = {
    "AND3": tuple(int(k == 7) for k in range(8)),
    "OR3": tuple(int(k != 0) for k in range(8)),
    "NAND3": tuple(int(k != 7) for k in range(8)),
    "NOR3": tuple(int(k == 0) for k in range(8)),
    "MAJ3": tuple(int(bin(k).count("1") >= 2) for k in range(8)),
    "MINORITY3": tuple(int(bin(k).count("1") <= 1) for k in range(8)),
    "PARITY3": tuple(bin(k).count("1") % 2 for k in range(8)),
    "MUX": tuple((k >> 2 & 1) if k & 1 else (k >> 1 & 1) for k in range(8)),  # a ? c : b
}
"""Three-input truth tables, index k = a + 2b + 4c."""


def gate_name(table) -> str:
    t = tuple(table)
    for d in (GATES2, GATES3):
        for name, tt in d.items():
            if tt == t:
                return name
    return "f" + "".join(map(str, t))


def host_ok(L_core: int, host) -> bool:
    """The core's label wrap reaches the U-host relation exactly when v2(host period) >= v2(L_core)."""
    return v2(host.T) >= v2(L_core)


def gadget_tree(core_parts, host) -> Tree:
    """V = [U, host] with U = the little CSE over core_parts. Bit order: U's own bits (controls), then w (target)."""
    return Tree([list(core_parts), host])


def _states(tree: Tree, bits):
    leaves = tree.leaves()
    root, lo = tree.build(bits)
    return leaf_view(leaves, lo, root.ticks[0]), root


def coords(core, host, s) -> tuple[tuple[int, ...], int]:
    """The gadget's own coordinates from the states s of its leaves (core parts, then host), in any configuration
    that contains it: the controls' relative states inside U and the target relation in V. Flipping the gadget's
    carrier leaves (its free bit, or any outer bit, by the Locality Theorem) leaves them unchanged."""
    Lc = math.lcm(*[p.T for p in core])
    topU = [int(v2(p.T) == v2(Lc)) for p in core]
    aU = anchor(core, list(range(len(core))), Lc)
    sU, sH = s[aU], s[len(core)]
    r_ctrl = tuple(s[i] ^ (sU & topU[i]) for i in CSE(core).written)
    Ts = [Lc, host.T]
    LV = math.lcm(*Ts)
    topV = [int(v2(T) == v2(LV)) for T in Ts]
    c0V = topV.index(1)
    kV = 1 - c0V
    unit = [sU, sH]
    return r_ctrl, unit[kV] ^ (unit[c0V] & topV[kV])


def verify_gadget(tree: Tree) -> dict:
    """Exhaustive check of a gadget tree [U, host]: controls are identity, target = w XOR f(controls) up to a constant,
    with f = the half-circle prediction from U's data sheets. Also rechecks the full configuration is one to one."""
    U, H = tree.kids
    core = [k.leaf for k in U.kids]
    nb_c = len(core) - 1
    law = tick_law(core)
    f_pred = wrap_fn(law, list(range(nb_c)))
    Lc = math.lcm(*[p.T for p in core])
    rows, configs, leaf_rows = {}, set(), {}
    for k in range(2 ** (nb_c + 1)):
        bits = tuple(k >> i & 1 for i in range(nb_c + 1))
        s, root = _states(tree, bits)
        assert len(root.ticks) == 2
        rows[bits] = coords(core, H.leaf, s)
        cvec = tuple(int(v2(p.T) == v2(root.T)) for p in tree.leaves())
        configs.add(min(tuple(s), tuple(x ^ c for x, c in zip(s, cvec))))
        c0 = cvec.index(1)
        leaf_rows[k] = [x ^ (s[c0] & c) for x, c in zip(s, cvec)]
    ctrl_off = rows[(0,) * (nb_c + 1)][0]
    controls_identity = all(tuple(r ^ o for r, o in zip(v[0], ctrl_off)) == b[:nb_c] for b, v in rows.items())
    e = [rows[tuple(k >> i & 1 for i in range(nb_c)) + (0,)][1] for k in range(2 ** nb_c)]
    target_ok = all(v[1] == b[-1] ^ e[sum(x << i for i, x in enumerate(b[:nb_c]))] for b, v in rows.items())
    matches_pred = e == f_pred or e == [1 - x for x in f_pred]
    reversible = len({(v[0], v[1]) for v in rows.values()}) == len(rows)
    one_to_one = len(configs) == len(rows)
    # every leaf row (relative to the root's first carrier) has no nonlinear part, or exactly f's nonlinear part
    nl_f = _nonlinear(anf(f_pred), nb_c)
    other_rows_affine = all(_nonlinear(anf([leaf_rows[k][j] for k in range(len(rows))]), nb_c + 1) in (set(), nl_f)
                            for j in range(len(tree.leaves())))
    ok = controls_identity and target_ok and matches_pred and reversible and one_to_one and other_rows_affine
    return dict(ok=ok, gate=gate_name(e), measured=e, predicted=f_pred, complement=e != f_pred, ctrl_offset=list(ctrl_off),
                controls_identity=controls_identity, target_ok=target_ok, matches_prediction=matches_pred,
                reversible=reversible, configs_one_to_one=one_to_one, other_rows_affine=other_rows_affine,
                L=root.T, L_core=Lc, tau0=law["tau0"], D=law["D"], host=H.leaf.name, core=[p.name for p in core])


def anf(values) -> list[int]:
    """Moebius transform over GF(2): truth table (index bit i = input i) -> ANF coefficients."""
    a = list(values)
    n = len(a).bit_length() - 1
    for i in range(n):
        for k in range(len(a)):
            if k >> i & 1:
                a[k] ^= a[k ^ (1 << i)]
    return a


def _nonlinear(coefs, nvars) -> set[int]:
    """Monomials (as bit masks) of degree >= 2 with coefficient 1."""
    return {k for k, c in enumerate(coefs) if c and bin(k).count("1") >= 2}
