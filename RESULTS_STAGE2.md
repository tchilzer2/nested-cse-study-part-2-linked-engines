# Part 2, Stage 2 results: third-tier engines and the gates AND3, OR3 and more

**Study:** Nested CSE study, part 2: linked engines · **Run:** 2026-12-13 · **Predictions:**
[PREDICTIONS_STAGE2.md](PREDICTIONS_STAGE2.md), pushed to GitHub (commit 4686c7a) before any scored run · **Direction
and predictions T3, T4:** Thomas Michael Chilzer Jr. · **Definitions, predictions E1 to E7, code, runs, toybox and this
report:** Claude (Anthropic, Claude Opus 5.5), AI contributor, directed and reviewed by the author · **Version:** v0.2.0 · **DOI:**
[10.5281/zenodo.25168526](https://doi.org/10.5281/zenodo.25168526) (all versions: [10.5281/zenodo.25168078](https://doi.org/10.5281/zenodo.25168078))

## The answer

**Yes. Third-tier engines (chains of linked hosts) build AND3 and OR3, the gates part 1 could not build on a single
engine, and four-input gates too.** In 300 four-host chains, AND3 and OR3 could each be programmed on 131, and NAND3 and
NOR3 on 131. In 300 five-host chains, AND4, OR4, NAND4 and NOR4 could each be programmed on 109. MUX never appeared,
as predicted. Every gate added to the toybox was rebuilt from the prime planes and is exact on every input pattern,
and AND3 also works in reversible (Toffoli) form: target = w_t ⊕ AND3(a, b, c).

## How the gate works (plain words)

Four hosts are linked in a line: H0, H1, H2, H3. Each link is a Stage 1 network, with its relative dial. Each input
moves one link one step along its dial, and everything after that link moves with it. The output reads the **phase**
of the last host against the first: which half of its circle it sits in.

The dial positions, which are Stage 1's extra paired bits, and the hosts' own bits form the **program**: they set the
start phase, and so which gate the chain computes. One chain can be programmed as AND3, OR3, NAND3 or NOR3.

**The AND3 gadget** (toybox/TOY-3L-AND3.md). The phase circle has 4,320 positions, so the half-way mark is 2,160. The
three inputs move the phase back by 810, 162 and 144 positions (3/16, 3/80 and 1/30 of the circle). The program sets
the start at 972. Any one or two inputs keep the phase in the lower half (972, 828, 810, 666, 162, 18, 0). All three
together take it past zero, round to 4,176, in the upper half: output 1. **The AND is a borrow on the counter**, the
same kind of carry that produced every AND in part 1, now on a dial no single engine has.

## Scores

| ID | Prediction | Result |
|---|---|---|
| T3 | Thomas: a third nested engine can be built from combinations of linked networks | **pass**: 300 of 300 four-host and 300 of 300 five-host chains valid in every input pattern, and they compute AND3, OR3, AND4 and OR4 |
| T4 | Thomas: this solves AND3 and OR3 | **pass**: both built and exact plane by plane |
| E1 | Phase law ρ(w) = ρ(0) − Σ w_i g_i/2 (mod G) | **pass**: 300 of 300 and 300 of 300 chains, and every toybox gadget |
| E2 | Every host and link two-state in every input pattern | **pass**: all 600 chains, and every toybox gadget plane by plane |
| E3 | AND3 and OR3 each on at least 25% of chains | **pass**: 131 of 300 each (43.67%) |
| E4 | MUX never | **pass**: 0 of 300 |
| E5 | Every toybox gadget exact from the prime planes | **pass**: 12 of 12 gates |
| E6 | AND4 and OR4 on five-host chains | **pass**: 109 of 300 each; both examples exact |
| E7 | AND3 in Toffoli form | **pass**: exact on all 16 patterns |

**Claude: 7 of 7. Thomas: T3 and T4 passed.**

## The toybox, part 2

12 gates, one data sheet each (the scored chain with the smallest G that computes it), plus the Toffoli AND3. Index:
[toybox/TOYBOX.md](toybox/TOYBOX.md).

| Gate | Hosts | G | How often programmable |
|---|---|---|---|
| AND3, OR3, NAND3, NOR3 | 4 | 4,320 | 131 of 300 chains each |
| MAJ3, MINORITY3 | 4 | 4,320 | 50 of 300 |
| PARITY3, XNOR3 | 4 | 864 | 28 of 300 |
| AND4, OR4, NAND4, NOR4 | 5 | 2,592 | 109 of 300 each |
| AND3, Toffoli form | 4 | 4,320 | the AND3 chain with 15 more steps on the last link as the target bit |

Across all chains, 182 of the 256 three-input functions and 1,412 of the 65,536 four-input functions can be
programmed.

## What we learned

* **Linking gives the engine steps with a factor of 2.** A step is how far one input moves the phase, as a fraction of
  the circle. Single engines only have fractions with odd denominators (part 1's step lemma); every chain here has at
  least one with a factor of 2 in its denominator. AND3 appeared only in chains with a step finer than a half turn
  whose denominator has a factor of 2: 131 of 279 such chains. Of the other 21 chains, 15 had only half turns or no
  move, and 6 had finer steps with odd denominators only (thirds, fifths, sevenths, 1/15, 1/21, 13/15) beside a half
  turn. None of the 21 gave AND3; 6 gave only PARITY3 and XNOR3. This supports the counter explanation, but 6 chains
  with odd fine steps are too few to call it proved.
* **The program bits are real.** The same chain is AND3 at start phase 972 and OR3 at start phase 0, with only the
  link dials changed (program k = 14, 60, 10 against 8, 64, 16). Stage 1's extra paired bits are what choose the gate.
* **AND and OR came in equal numbers** in both samples (131 and 131; 109 and 109). OR3 is AND3 with every input and
  the output reversed; why the counts match exactly was not examined.
* **MUX stays out of reach** of a half-circle readout of a sum, here and in a grid check of every circle up to 60
  positions. A MUX would need a different kind of readout or a different combination.

## Limits, stated plainly

* **The readout is Claude's definition**: the half circle of the phase between the first and last host, using part 1's
  anchor rule. A readout that requires two parts to stay jointly two-state for every input can only give XOR
  functions (argued in PREDICTIONS_STAGE2.md, not tested). Every nonlinear gate in this study, part 1 included, comes
  from a half-circle (wrap) rule.
* **Inputs are counter steps.** An input moves its link one step along its dial and the rest of the chain follows; this
  is the link's own write applied as a step of the Stage 1 counter, not an XOR write.
* Hosts are random catalog parts; nobody hand-picked chains for small G. Bigger or more structured chains were not
  tried.

## Reproduce

`python experiments/s2_chains.py` (under a minute; writes the results and the toybox), then
`python experiments/verify_stage2.py` (checks every number in this file). Tests: `python -m pytest tests`. A second run
gave byte-identical results, chains and data sheets. The unit tests in `tests/test_chains.py` were written after the
predictions were committed; they use a chain from a development seed (3), not a scored seed.
