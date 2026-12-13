"""Tests for ncse/links.py: linked engines (two hosts, one link between their little engines)."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ncse.nested import parts  # noqa: E402
from ncse import links  # noqa: E402

BY = {p.name: p for p in parts()}
A = [BY["pair_7_19"], BY["inner_7_97_17"], BY["quad_17_19_97_193"]]
B = [BY["triple_17_19_97"], BY["inner5_17_19_61_97_181"], BY["inner5_17_19_109_433_1297"]]


def test_numbers_by_hand():
    n = links.numbers(A, B)
    assert n["L_UA"] == math.lcm(18, 96) == 288
    assert n["L_A"] == math.lcm(18, 96, 576) == 576
    assert n["L_UB"] == math.lcm(288, 1440)
    assert n["G"] == math.gcd(n["L_A"], n["L_B"])
    assert n["g"] == math.gcd(n["L_UA"], n["L_UB"])
    assert n["F"] == n["G"] // n["g"]


def test_little_engine_ticks_plane_by_plane_are_two_state():
    for offs in links.host_offsets(A):
        tk, L = links.plane_ticks(A[:2], offs[:2])
        assert L == 288 and len(tk) == 2 and (tk[1] - tk[0]) % L == L // 2
        assert tk == links.part_ticks(A[:2], offs[:2])[0]


def test_dial_positions_count_two_G_over_g():
    n = links.numbers(A, B)
    oa, ob = links.host_offsets(A)[0], links.host_offsets(B)[3]
    ta, _ = links.part_ticks(A[:2], oa[:2])
    tb, _ = links.part_ticks(B[:2], ob[:2])
    pos = [s for s in range(n["G"]) if links.link_joint(ta, n["L_UA"], tb, n["L_UB"], s) == 2]
    assert len(pos) == 2 * n["G"] // n["g"]


def test_same_state_only_after_full_cycle():
    n = links.numbers(A, B)
    step = n["g"] // 2
    assert links.same_state(A, B, 2 * n["F"] * step)
    assert not links.same_state(A, B, step)
    assert links.same_state(A, B, 0)
