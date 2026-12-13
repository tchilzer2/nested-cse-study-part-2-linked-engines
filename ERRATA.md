# Errata

Corrections to part 2, found by an independent fresh-context review (Claude, Anthropic, on 2026-12-13, at the author's
request) of v0.2.0. The pre-registration files (PREDICTIONS_STAGE1.md, PREDICTIONS_STAGE2.md) are never edited;
corrections live here. The scored results did not change. What changed is what they are said to show, three checks
that were added, and where the toybox gadgets sit. Fixed in v0.2.1.

## Stage 2

**E-S2-1 (critical): the third tier is not what makes AND3 and OR3.** v0.2.0 said third-tier engines (chains of linked
hosts) build AND3 and OR3, and that Stage 1's extra paired bits choose the gate. In fact a single Stage 1 network (two
hosts, one link), with three inputs that each move the one link one step, gives AND3 under the same readout. The
reviewer's example: an arm (b) network with G = 108, step 6 and F = 9, so no extra paired bit, has phases 12, 6, 0
and 102 for 0, 1, 2 and 3 inputs (half-way mark 54): AND3. Counted afterwards over all 600 Stage 1 networks
(`experiments/s2_supplement.py`): AND3 in 309, AND4 in 269. What the chain adds is unequal inputs: single links only
give gates that treat inputs alike (12 distinct), and chains give 182, of which 166 do not. T3 still passes as its
written criterion says, but that criterion did not isolate the third tier.

**E-S2-2 (important): the AND is in the readout, not in the engine.** v0.2.0 called the AND "a borrow on the counter,
the same kind of carry that produced every AND in part 1". The inputs are fixed shifts applied from outside, so the
phase is a plain sum and the engine stays linear. The gate is the half-circle comparator applied when reading. Nothing
in the structure responds to the crossing, whereas in part 1 the half-circle rule shaped the build. Wording corrected;
making the AND internal is listed as open.

**E-S2-3 (important): "even denominators are why AND3 becomes possible" was wrong.** Three steps of 1/7 of the circle
give AND3, and part 1 had already noted that odd fractions do not rule it out. The six "odd fine step" chains offered as
support all contained a half-turn input, which on its own rules AND3 out. The real dividing line in the data: chains
with a step of 0 or exactly half the circle never gave AND3 (0 of 105) or AND4 (0 of 119); chains without one did (131
of 195; 109 of 181). The claim in PREDICTIONS_STAGE2.md ("That is why AND3 and OR3 become possible") is withdrawn.

**E-S2-4: toybox gadgets sat on the readout boundary.** The witness start phase was the first reachable phase of each
interval, so some rows landed exactly on 0 or on the half-way mark (AND3 row (1, 1, 0): ρ = 0; target-form row: ρ =
G/2). The witness is now the reachable phase nearest the middle of the interval (AND3: start 1,044 instead of 972).
Where a chain's reachable phases come in coarse steps (PARITY3, XNOR3 and the four-input gates), some rows still sit
exactly on 0 or on the half-way mark, read with the rule ρ ≥ G/2. Function counts and scores are unchanged.

**E-S2-5: "Toffoli form" overstated.** The target bit is 15 more steps on the last link, not one step, and full
reversibility (recovering the controls) was not shown. Now called the target form.

**E-S2-6: E2 and T3 validity were checked with the all-zero program only**, not every program. Every program is valid
by construction (any multiple of g/2 keeps a link two-state), and every toybox program was checked plane by plane, but
the wording said more than was checked.

**E-S2-7: the XOR-only remark needs its condition.** "A readout that requires two parts to stay jointly two-state can
only give XOR" holds when every input moves parts by a fixed amount, as in these chains. Part 1's single engines are
jointly two-state and still have AND terms, through their labelling rule.

## Stage 1

**E-S1-1 (important): "bits no single engine can hold" / "break that cap".** The network is not an engine: it is the
merged engine with the requirement that all six parts share ticks dropped, so every merged state is a network state.
Linking removes states compared with two unlinked hosts (16 · G states; 193,536 in the worked example against 64 when
linked). Part 1's cap is about engines and does not apply to networks. Wording corrected.

**E-S1-2 (important): C3 was not run as pre-registered.** PREDICTIONS_STAGE1.md asked for the link's joint ticks to be
recomputed plane by plane. The scored run counted dial positions with the CRT compatibility rule the count law is
derived from, and its spot check also used the CRT. C3 is rescored as a consistency check. Run afterwards
(`experiments/s1_supplement.py`): on 9,600 sampled shifts (16 per network, half on the predicted dial and half random,
random write patterns), the link roster's joint ticks recomputed from the prime planes agree with the dial in 9,600 of
9,600.

**E-S1-3: checks that could not fail.** C4's cycle-length check is an arithmetic identity (a step of g/2 on a circle of
G always has order 2F). C4's plane-by-plane stepping covered steps 0, 1 and 2 for one pattern pair only. The statement
that the extra bits are exactly the factors of 2 in all 600 networks is also an identity once F is known. C1 and T2 pass
by construction (part of a two-state engine is two-state). All are now labelled as such.

**E-S1-4: odd F.** An odd F above 1 adds positions (F = 3 multiplies the states by 3) but counts as no extra paired bit
by definition. Those positions do program gates (E-S2-1).

## Process

**E-P2-1: undeclared development use.** The unit tests for Stage 2 use a chain found by searching with a development
seed (3) using full builds. That search ran after the Stage 2 predictions were committed and before the scored run, and
the predictions file does not mention it. The code for each stage was written after its predictions were committed; no
scored seed (61, 67, 71) was run before its predictions were pushed. Git cannot show this; it is stated here.

**E-P2-2: two tests are weaker than they look.** `test_reachable_functions_match_brute_force` uses the same lattice of
reachable phases as the code, and `test_same_state_only_after_full_cycle` tests an identity. Independent checks: the
reviewer recomputed the AND3 gadget with clock scanning and no CRT (exact), and a full-program brute force over 12
scored chains matched `reachable_functions` with 0 mismatches.
