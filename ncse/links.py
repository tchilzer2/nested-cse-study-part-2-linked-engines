"""Linked engines (part 2, Stage 1).

A host is a nesting tree [[p1, p2], p3] over three catalog parts; its little engine is [p1, p2]. A network is two hosts
A and B on disjoint parts, each two-state, plus a link: the parts of A's and B's little engines, together, are also
two-state. The hosts are not merged. Moving every part of B by s ticks (s = the relative dial) keeps A and B two-state;
this module finds which s keep the link two-state too.

Offset convention (as in part 1): a part at offset o has its joint ticks at t with (t + o) mod T in part.ticks; as a
plane roster, offset o adds o to every plane's dial.
"""
from __future__ import annotations

import itertools
import math

from .lab.core import Plane, joint, joint_ticks
from .nested import Tree


def host_tree(triple) -> Tree:
    return Tree([[triple[0], triple[1]], triple[2]])


def host_offsets(triple) -> list[list[int]]:
    """Leaf offsets of the host for each of its 4 write patterns (bits in tree order)."""
    t = host_tree(triple)
    return [t.build(bits)[1] for bits in itertools.product((0, 1), repeat=t.n_bits())]


def numbers(A, B) -> dict:
    L_A, L_B = math.lcm(*[p.T for p in A]), math.lcm(*[p.T for p in B])
    L_UA, L_UB = math.lcm(*[p.T for p in A[:2]]), math.lcm(*[p.T for p in B[:2]])
    G, g = math.gcd(L_A, L_B), math.gcd(L_UA, L_UB)
    return dict(L_A=L_A, L_B=L_B, L_UA=L_UA, L_UB=L_UB, G=G, g=g, F=G // g)


def part_ticks(ps, offs, shift: int = 0):
    """Joint ticks of parts at offsets (+ shift), from each part's two ticks (generalized CRT)."""
    return joint_ticks([[(x - o - shift) % p.T for x in p.ticks] for p, o in zip(ps, offs)], [p.T for p in ps])


def roster(ps, offs, shift: int = 0) -> list[Plane]:
    return [Plane(pr, 10, 1, (d + o + shift) % m) for p, o in zip(ps, offs) for (pr, d), m in zip(p.planes, p.m)]


def plane_ticks(ps, offs, shift: int = 0):
    """Joint ticks recomputed from the prime planes themselves (hit sets of every plane)."""
    tk, L = joint(roster(ps, offs, shift))
    return sorted(int(t) for t in tk), L


def link_joint(ta, La, tb, Lb, s: int) -> int:
    """Number of joint ticks of the link when B's little engine (ticks tb mod Lb) is moved by s."""
    return len(joint_ticks([list(ta), [(b - s) % Lb for b in tb]], [La, Lb])[0])


def same_state(A, B, shift: int) -> bool:
    """Is moving all of B by `shift` the same network state (equal up to one global time shift)?"""
    ps = list(A) + list(B)
    res = [[0]] * len(A) + [[shift % p.T] for p in B]
    return bool(joint_ticks(res, [p.T for p in ps])[0])
