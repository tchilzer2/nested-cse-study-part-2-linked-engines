"""Tests for ncse/chains.py: chains of linked hosts (third-tier engines) and their phase readout."""
import itertools
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ncse.nested import parts  # noqa: E402
from ncse import chains, links  # noqa: E402

BY = {p.name: p for p in parts()}
# a dev chain (seed 3, not a scored seed) with 16 reachable functions and G / delta = 140
NAMES = ["inner6_19_29_109_181_379_541", "inner6_19_29_97_109_113_433", "inner5_17_29_97_193_337",
         "inner6_17_109_181_433_541_1621", "inner5_17_19_97_109_1297", "triple_17_19_97",
         "inner6_19_29_113_379_433_1297", "inner6_19_29_97_113_379_433", "inner6_17_19_61_97_1297_1621",
         "inner6_17_19_97_109_193_433", "inner6_19_29_61_109_379_1621", "inner6_17_109_181_541_1297_1621"]
SMALL = [BY[n] for n in NAMES]
HOSTS = [SMALL[0:3], SMALL[3:6], SMALL[6:9], SMALL[9:12]]


def test_dev_chain_is_rich():
    c = chains.Chain(HOSTS, (0, 0, 0, 0), (0, 0, 0))
    assert (c.G, c.d, c.delta) == (60480, [2160, 1296, 9072], 432)
    assert len(chains.reachable_functions(c)) == 16


def test_anchor_tick_is_a_host_tick_with_top_part_in_state_0():
    for pat, offs in enumerate(links.host_offsets(HOSTS[1])):
        x = chains.anchor_tick(HOSTS[1], offs, 0)
        tk, L = links.part_ticks(HOSTS[1], offs)
        assert x in tk
        i = chains.top_leaf(HOSTS[1])
        p = HOSTS[1][i]
        assert (x + offs[i]) % p.T == p.ticks[0]
        assert chains.anchor_tick(HOSTS[1], offs, 5) == (x - 5) % L


def test_every_link_two_state_for_every_control_pattern():
    c = chains.Chain(HOSTS, (1, 2, 0, 3), (0, 1, 2))
    for w in itertools.product((0, 1), repeat=3):
        pl = c.place(w)
        for i in range(3):
            ps = HOSTS[i][:2] + HOSTS[i + 1][:2]
            offs = [o + pl.shift[i] for o in pl.offs[i][:2]] + [o + pl.shift[i + 1] for o in pl.offs[i + 1][:2]]
            assert len(links.part_ticks(ps, offs)[0]) == 2


def test_phase_law():
    c = chains.Chain(HOSTS, (0, 1, 3, 2), (1, 0, 1))
    r0 = c.phase((0, 0, 0))
    for w in itertools.product((0, 1), repeat=3):
        assert c.phase(w) == (r0 - sum(wi * d for wi, d in zip(w, c.d))) % c.G


def test_reachable_functions_match_brute_force():
    c = chains.Chain(HOSTS, (0, 0, 0, 0), (0, 0, 0))
    fast = set(chains.reachable_functions(c))
    brute = set()
    for pats in itertools.product(range(4), repeat=4):
        b = chains.Chain(HOSTS, pats, (0, 0, 0)).phase((0, 0, 0))
        for m in range(c.G // c.delta):
            brute.add(chains.function_at(c, (b + m * c.delta) % c.G))
    assert fast == brute


def test_program_for_reaches_requested_phase():
    c = chains.Chain(HOSTS, (0, 0, 0, 0), (0, 0, 0))
    for f, (pats, rho) in list(chains.reachable_functions(c).items())[:16]:
        prog = chains.program_for(c, pats, rho)
        assert chains.Chain(HOSTS, pats, prog).phase((0, 0, 0)) == rho
        assert chains.Chain(HOSTS, pats, prog).table() == f
