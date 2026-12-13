# Part 2, Stage 2 results: chains of linked hosts and the gates AND3, OR3 and more

**Study:** Nested CSE study, part 2: linked engines · **Run:** 2026-12-13 · **Predictions:**
[PREDICTIONS_STAGE2.md](PREDICTIONS_STAGE2.md), pushed to GitHub (commit 4686c7a) before any scored run · **Direction
and predictions T3, T4:** Thomas Michael Chilzer Jr. · **Definitions, predictions E1 to E7, code, runs, toybox and this
report:** Claude (Anthropic, Claude Opus 5.5), AI contributor, directed and reviewed by the author · **Version:**
v0.2.1 (corrected after an independent review; see [ERRATA.md](ERRATA.md), DOI [10.5281/zenodo.25169184](https://doi.org/10.5281/zenodo.25169184)) · **DOI** of v0.2.0:
[10.5281/zenodo.25168526](https://doi.org/10.5281/zenodo.25168526) (all versions:
[10.5281/zenodo.25168078](https://doi.org/10.5281/zenodo.25168078))

## The answer

**AND3, OR3, NAND3, NOR3 and the four-input AND4, OR4, NAND4, NOR4 can all be built from linked hosts, using a
half-circle readout of the phase between two hosts that are not merged.** Every gate in the toybox was rebuilt from the
prime planes and is exact on every input pattern.

Two things matter for how this is read. The first version of this report got both of them wrong; an independent
review caught them (ERRATA E-S2-1, E-S2-2):

* **One link is already enough for AND3 and OR3.** The third tier, the chain, is not what makes them. A single Stage 1
  network (two hosts, one link), with three inputs that each move the link one step, gives AND3 in 309 of 600 networks
  and AND4 in 269 of 600. What the chain adds is **unequal inputs**: a single link can only make gates that treat their
  inputs alike (12 distinct three-input gates). Chains reach 182, of which 166 treat their inputs differently, such as
  "a AND (b OR c)". 290 of 300 chains reach at least one of those.
* **The engine stays linear; the AND is in the readout.** The inputs move hosts by fixed amounts, so the phase is a
  plain sum. The gate comes from reading which half of the circle that sum lands in. Nothing in the structure responds
  when the phase crosses the half-way mark. In part 1, by contrast, the half-circle rule fed back into how the engine
  was built. Here it is a comparator applied when reading.

## How the gate works (plain words)

Hosts are linked in a line: H0, H1, H2, H3. Each link is a Stage 1 network, with its relative dial. Each input moves
one link one step along its dial, and everything after that link moves with it. The output reads the **phase** of the
last host against the first: which half of its circle it sits in. The dial settings and the hosts' own bits form the
**program**: they set the start phase, and so which gate the chain computes. One chain can be AND3, OR3, NAND3 or NOR3.

**The AND3 gadget** (toybox/TOY-3L-AND3.md). The phase circle has 4,320 positions, so the half-way mark is 2,160. The
three inputs move the phase back by 810, 162 and 144 positions (3/16, 3/80 and 1/30 of the circle). The program sets
the start at 1,044. Any one or two inputs keep the phase in the lower half (1,044, 900, 882, 738, 234, 90, 72). All
three together take it past zero, round to 4,248, in the upper half: output 1. The start phase is the reachable phase
nearest the middle of the AND3 window, so no row sits on the boundary. (For PARITY3, XNOR3 and the four-input gates
the reachable phases come in coarse steps, and some rows sit exactly on 0 or on the half-way mark; they are read with
the rule ρ ≥ G/2.)

## Scores (as pre-registered)

| ID | Prediction | Result |
|---|---|---|
| T3 | Thomas: a third nested engine can be built from combinations of linked networks | **pass as written**: 300 of 300 four-host and 300 of 300 five-host chains valid, and they compute AND3, OR3, AND4 and OR4. But the criterion did not isolate the third tier: one link already gives AND3 and OR3. The chain is what gives gates with unequal inputs |
| T4 | Thomas: this solves AND3 and OR3 | **pass**: both built and exact plane by plane, with the gate in the readout (above) |
| E1 | Phase law ρ(w) = ρ(0) − Σ w_i g_i/2 (mod G) | **pass**: 300 of 300 and 300 of 300 chains, and every toybox gadget. Inputs are fixed shifts, so this could only fail through a bug |
| E2 | Every host and link two-state in every input pattern | **pass**: all 600 chains (with the all-zero program), and every toybox gadget plane by plane |
| E3 | AND3 and OR3 each on at least 25% of chains | **pass**: 131 of 300 each (43.67%) |
| E4 | MUX never | **pass**: 0 of 300 |
| E5 | Every toybox gadget exact from the prime planes | **pass**: 12 of 12 gates |
| E6 | AND4 and OR4 on five-host chains | **pass**: 109 of 300 each; both examples exact |
| E7 | AND3 in Toffoli form | **pass as a target form**: target = w_t ⊕ AND3 on all 16 patterns, the target being 15 more steps on the last link. Full reversibility was not demonstrated |

**Claude: 7 of 7 as scored. Thomas: T3 and T4 passed as scored.** E3, E4 and E6 carried little risk: the declared
exploration had already shown similar shares.

## The toybox, part 2

12 gates, one data sheet each (the scored chain with the smallest G that computes it), plus the AND3 target form.
Index: [toybox/TOYBOX.md](toybox/TOYBOX.md).

| Gate | Hosts | G | How often programmable |
|---|---|---|---|
| AND3, OR3, NAND3, NOR3 | 4 | 4,320 | 131 of 300 chains each |
| MAJ3, MINORITY3 | 4 | 4,320 | 50 of 300 |
| PARITY3, XNOR3 | 4 | 864 | 28 of 300 |
| AND4, OR4, NAND4, NOR4 | 5 | 2,592 | 109 of 300 each |
| AND3, target form | 4 | 4,320 | the AND3 chain with 15 more steps on the last link as the target bit |

Across all chains, 182 of the 256 three-input functions and 1,412 of the 65,536 four-input functions can be
programmed.

## What decides whether AND3 is possible

* **A whole-turn or half-turn step rules it out.** If any input moves the phase by 0 or by exactly half the circle,
  that input either does nothing or simply flips the output, and AND3 is impossible. Four-host chains without such a
  step gave AND3 in 131 of 195; with one, 0 of 105. Five-host chains: AND4 in 109 of 181, against 0 of 119.
* **Otherwise it is geometry on the circle**: some start phase must keep every sum of one or two steps on one side of
  the half-way mark, while the sum of all three crosses it. Odd fractions can do this too (three steps of 1/7 of the
  circle give AND3), so the first version's claim that even fractions were the reason was wrong (ERRATA E-S2-3).
* **Stage 1's extra paired bits help but are not required.** On single links, AND3 was reachable in 124 of 150
  networks with even F and in 185 of 450 with odd F. What the gate needs is a fine dial; the extra bits make it finer.
* **AND and OR came in equal numbers** in both samples (131 and 131; 109 and 109). OR3 is AND3 with every input and
  the output reversed; why the counts match exactly was not examined.
* **MUX stays out of reach** of a half-circle readout of a sum, here and in a grid check of every circle up to 60
  positions. A MUX would need a different kind of readout or a different combination.

## Limits, stated plainly

* **The readout is Claude's definition**: the half circle of the phase between the first and last host, using part 1's
  anchor rule. With inputs that move parts by fixed amounts, a readout that requires two parts to stay jointly
  two-state for every input can only give XOR functions; the nonlinear part has to come from a half-circle rule. (In
  part 1, single engines have AND terms inside the engine because the half-circle rule shapes the build there.)
* **Inputs are counter steps** applied from outside: an input moves its link one step along its dial and the rest of
  the chain follows.
* **Making the AND internal is open.** Feeding the half-circle result back into a coupling, as part 1's builds do,
  would make the gate part of the structure rather than of the readout. That has not been tried.
* Hosts are random catalog parts; chains were not hand-picked.

## Reproduce

`python experiments/s2_chains.py` (under a minute; writes the results and the toybox), then
`python experiments/verify_stage2.py` (checks every number in this file). The single-link and step-split numbers:
`python experiments/s2_supplement.py` (`results/S2_supplement.json`, written after the review, not pre-registered).
Tests: `python -m pytest tests`. A second run gave byte-identical results. The unit tests in `tests/test_chains.py` were
written after the predictions were committed; they use a chain found with a development seed (3) after that commit,
which the predictions file does not mention (ERRATA E-P2-1).
