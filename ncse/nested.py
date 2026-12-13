"""The nested Chilzer State Engine: little CSEs, each written with its own bits, used as the parts of a bigger CSE.

Definitions (used by every experiment in this repository):

* Level 0 is a certified catalog part (ncse.lab.parts.catalog): a roster of planes (p, dial) with exactly two
  admissible ticks a and a + T/2.
* A nesting tree has catalog parts at its leaves. Every internal node is a CSE over its children ("a little CSE";
  the root is "the big CSE").
* Building is bottom-up and depth-first. Each child is built first and flattened into one two-state roster. Then
  the node's own CSE is formed over those rosters (ncse.lab.cse.CSE: coupling-law base offsets computed from the
  children's ticks as they now stand), written in direct mode with the node's own bits (CSE.offsets), and flattened
  in turn.
* Bit order: a node owns (number of children - 1) bits, one per written child (CSE.written order). The flat bit
  vector of a tree lists, depth-first, every child's bits first and then the node's own bits.
* Flattening: the planes of every child, each dial raised by that child's offset; the period is the lcm L; the two
  ticks are the CSE prediction (X, X + L/2).
* Labelling rule (LABEL): which of a little CSE's two ticks counts as its state 0 when the node above couples it.
  "smaller" (default, the CSE toolkit's own convention): the smaller tick. "first-unit": the tick at which the
  little CSE's first child is in state 0. Only the AND (degree-2) terms depend on this choice (see the report).

The CSE toolkit in ncse/lab is vendored unchanged (apart from path roots) from CQBlocks v1.0.0
(DOI 10.5281/zenodo.24908937), which vendored it from Rotational Relationship Lab part 2 @ 1e1d011.
"""
from __future__ import annotations

from .lab.core import v2  # noqa: F401  (re-exported for the experiments)
from .lab.cse import CSE
from .lab.parts import Part, catalog

LABEL = "smaller"


def flatten_cse(name: str, units: list[Part], writes) -> Part:
    """The written CSE over `units` as one roster; ticks from the CSE prediction (X and X + L/2)."""
    c = CSE(units)
    offs = c.offsets(writes)
    planes = []
    for u, o in zip(units, offs):
        for (pr, d), m in zip(u.planes, u.m):
            planes.append((pr, (d + o) % m))
    pr = c.predict(writes, 0)
    f = Part(name, planes, "nested", "nested", [u.name for u in units])
    f.__dict__["T"] = c.L
    if LABEL == "smaller":
        f.__dict__["ticks"] = sorted(pr["ticks"])
    elif LABEL == "first-unit":
        X, Y = pr["ticks"]
        f.__dict__["ticks"] = [X, Y] if pr["states"][0] == 0 else [Y, X]
    else:
        raise ValueError(LABEL)
    return f


class Tree:
    """A nesting tree. A leaf is a catalog Part; a node is a list of subtrees."""

    def __init__(self, spec, name="root"):
        self.name = name
        if isinstance(spec, Part):
            self.leaf, self.kids = spec, []
        else:
            self.leaf = None
            self.kids = [Tree(s, f"{name}.{i}") for i, s in enumerate(spec)]

    def n_bits(self) -> int:
        """Write bits owned by this subtree: its own (children - 1) plus all descendants'."""
        if self.leaf:
            return 0
        return len(self.kids) - 1 + sum(k.n_bits() for k in self.kids)

    def leaves(self) -> list[Part]:
        return [self.leaf] if self.leaf else [p for k in self.kids for p in k.leaves()]

    def depth(self) -> int:
        return 0 if self.leaf else 1 + max(k.depth() for k in self.kids)

    def spec(self):
        """JSON-ready structure: leaf names in nested lists."""
        return self.leaf.name if self.leaf else [k.spec() for k in self.kids]

    def build(self, bits):
        """bits: flat tuple in tree bit order. Returns (root roster as a Part, offset of every leaf from the root)."""
        it = iter(bits)
        out = self._build(it)
        rest = list(it)
        if rest:
            raise ValueError("too many bits")
        return out

    def _build(self, it):
        if self.leaf:
            return self.leaf, [0]
        units, sub_offs = [], []
        for k in self.kids:
            u, so = k._build(it)
            units.append(u)
            sub_offs.append(so)
        own = tuple(next(it) for _ in range(len(units) - 1))
        c = CSE(units)
        offs = c.offsets(own)
        f = flatten_cse(self.name, units, own)
        leaf_offs = [o + s for o, so in zip(offs, sub_offs) for s in so]
        return f, leaf_offs


def tree_from_spec(spec, byname: dict) -> Tree:
    def conv(s):
        return byname[s] if isinstance(s, str) else [conv(x) for x in s]
    return Tree(conv(spec))


def leaf_view(leaves: list[Part], leaf_offs: list[int], X: int) -> list[int]:
    """State of every leaf at root tick X (0 at its tick a, 1 at a + T/2); raises if a leaf is not admissible."""
    return [p.ticks.index((X + o) % p.T) for p, o in zip(leaves, leaf_offs)]


_CAT = None


def parts() -> list[Part]:
    global _CAT
    if _CAT is None:
        _CAT = catalog()
    return _CAT
