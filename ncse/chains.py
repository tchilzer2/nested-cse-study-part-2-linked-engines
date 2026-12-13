"""Chains of linked hosts: the third-tier engine of part 2, Stage 2.

Hosts H0..H(m-1) ([[p1, p2], p3] each, distinct parts). Link i joins the little engines of H(i) and H(i+1). H0 sits
at its built offsets; H(i+1) and everything after it are moved together by r_i + (k_i + w_i) * g_i/2, where r_i is the
smallest relative shift that makes link i two-state, g_i = gcd of the two little engines' periods, k_i the program
(dial setting) and w_i the control. Readout: phase rho = (X(H_last) - X(H0)) mod G, G = gcd(L_first, L_last), with X a
host's anchor tick; output 1 when rho >= G/2.
"""
from __future__ import annotations

import itertools
import math

from .lab.core import v2
from .links import host_offsets, part_ticks


_OFFS: dict = {}
_UT: dict = {}


def offsets(host) -> list[list[int]]:
    key = tuple(p.name for p in host)
    if key not in _OFFS:
        _OFFS[key] = host_offsets(list(host))
    return _OFFS[key]


def little_ticks(host, pat) -> list[int]:
    key = (tuple(p.name for p in host), pat)
    if key not in _UT:
        _UT[key] = part_ticks(host[:2], offsets(host)[pat][:2])[0]
    return _UT[key]


def top_leaf(host) -> int:
    L = math.lcm(*[p.T for p in host])
    return next(i for i, p in enumerate(host) if v2(p.T) == v2(L))


def anchor_tick(host, offs, shift: int = 0) -> int:
    """The host's joint tick at which its first top-v2 part is in state 0 (part-level CRT)."""
    tk, L = part_ticks(host, offs, shift)
    if len(tk) != 2:
        raise ValueError("host not two-state")
    i = top_leaf(host)
    p = host[i]
    hit = [x for x in tk if (x + offs[i] + shift) % p.T == p.ticks[0]]
    assert len(hit) == 1
    return hit[0]


def egcd(a, b):
    if b == 0:
        return a, 1, 0
    g, x, y = egcd(b, a % b)
    return g, y, x - (a // b) * y


class Placement:
    def __init__(self, offs, shift):
        self.offs, self.shift = offs, shift


class Chain:
    def __init__(self, hosts, pats, k):
        self.hosts = [list(h) for h in hosts]
        self.m = len(hosts)
        self.pats, self.k = tuple(pats), tuple(k)
        self.LH = [math.lcm(*[p.T for p in h]) for h in self.hosts]
        self.LU = [math.lcm(*[p.T for p in h[:2]]) for h in self.hosts]
        self.g = [math.gcd(self.LU[i], self.LU[i + 1]) for i in range(self.m - 1)]
        self.G = math.gcd(self.LH[0], self.LH[-1])
        self.d = [(gi // 2) % self.G for gi in self.g]
        self.delta = math.gcd(self.G, *self.d)
        self.offs = [offsets(h)[p] for h, p in zip(self.hosts, self.pats)]
        self.r = [rel_shift(self.hosts[i], self.pats[i], self.hosts[i + 1], self.pats[i + 1], self.g[i])
                  for i in range(self.m - 1)]

    def place(self, w) -> Placement:
        sh = [0]
        for i in range(self.m - 1):
            sh.append(sh[-1] + self.r[i] + (self.k[i] + w[i]) * (self.g[i] // 2))
        return Placement(self.offs, sh)

    def phase(self, w) -> int:
        pl = self.place(w)
        x0 = anchor_tick(self.hosts[0], self.offs[0], pl.shift[0])
        xl = anchor_tick(self.hosts[-1], self.offs[-1], pl.shift[-1])
        return (xl - x0) % self.G

    def table(self) -> int:
        n = self.m - 1
        return sum((self.phase(w) >= self.G // 2) << sum(b << i for i, b in enumerate(w))
                   for w in itertools.product((0, 1), repeat=n))


def rel_shift(hA, pA, hB, pB, g) -> int:
    ta, tb = little_ticks(hA, pA), little_ticks(hB, pB)
    return min((b - a) % g for a in ta for b in tb)


def function_at(c: Chain, rho: int) -> int:
    n = c.m - 1
    out = 0
    for w in itertools.product((0, 1), repeat=n):
        D = sum(wi * d for wi, d in zip(w, c.d))
        out |= (((rho - D) % c.G) >= c.G // 2) << sum(b << i for i, b in enumerate(w))
    return out


def bases(c: Chain) -> dict:
    """Start phase (all-zero program) for every combination of host patterns: {pats: rho}."""
    out = {}
    for pats in itertools.product(range(4), repeat=c.m):
        out[pats] = Chain(c.hosts, pats, (0,) * (c.m - 1)).phase((0,) * (c.m - 1))
    return out


def reachable_functions(c: Chain) -> dict:
    """Every function some program computes: {table: (pats, rho)}. The witness start phase is the reachable phase
    nearest the middle of its interval, so gadgets do not sit on the half-circle boundary."""
    B = bases(c)
    res = {}
    for pats, b in B.items():
        res.setdefault(b % c.delta, (pats, b))
    n = c.m - 1
    pts = set()
    for w in itertools.product((0, 1), repeat=n):
        D = sum(wi * d for wi, d in zip(w, c.d)) % c.G
        pts.add(D)
        pts.add((D + c.G // 2) % c.G)
    pts = sorted(pts)
    out = {}
    for j, lo in enumerate(pts):
        hi = pts[j + 1] if j + 1 < len(pts) else pts[0] + c.G
        f = function_at(c, lo)
        if f in out:
            continue
        best = None
        mid = (lo + hi) / 2
        for r, (pats, b) in res.items():
            first = lo + ((r - lo) % c.delta)
            if first >= hi:
                continue
            last = first + ((hi - 1 - first) // c.delta) * c.delta
            x = min(last, max(first, first + round((mid - first) / c.delta) * c.delta))
            if best is None or abs(x - mid) < abs(best[1] - mid):
                best = (pats, x)
        if best:
            out[f] = (best[0], best[1] % c.G)
    return out


def program_for(c: Chain, pats, rho) -> tuple:
    """Dial settings k with Chain(hosts, pats, k).phase(0) == rho."""
    b = Chain(c.hosts, pats, (0,) * (c.m - 1)).phase((0,) * (c.m - 1))
    val, coef = c.G, [0] * len(c.d)
    for i, di in enumerate(c.d):
        if di == 0:
            continue
        g, x, y = egcd(val, di)
        coef = [x * cf for cf in coef]
        coef[i] += y
        val = g
    assert val == c.delta and (b - rho) % c.delta == 0
    mlt = (b - rho) // c.delta
    K = [c.G // math.gcd(di, c.G) if di else 1 for di in c.d]
    return tuple((mlt * cf) % Ki for cf, Ki in zip(coef, K))
