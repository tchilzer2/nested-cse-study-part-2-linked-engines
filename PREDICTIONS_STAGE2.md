# Part 2, Stage 2: predictions (written before any scored test)

**Study:** Nested CSE study, part 2: linked engines · **Stage 2:** third-tier engines built from linked networks, and
the gates AND3 and OR3 · **Written:** 2026-12-13, committed and pushed to GitHub before any scored run ·
**Direction and predictions T3, T4:** Thomas Michael Chilzer Jr. · **Definitions, predictions E1 to E7 and tests:**
Claude (Anthropic, Claude Opus 5.5), AI contributor, directed by the author

Stage 1 ([RESULTS_STAGE1.md](RESULTS_STAGE1.md), DOI [10.5281/zenodo.25168079](https://doi.org/10.5281/zenodo.25168079))
found that two linked hosts hold a relative dial of 2F positions, a counter that no single engine can hold. Part 1
(v0.3.0) built gates on single engines and found every two-input gate but no AND3, OR3 or MUX.

## Thomas's direction and predictions (his words, recorded first)

From Stage 1 (PREDICTIONS_STAGE1.md, T3 and T4):

> Then a 3rd nested engine may be built from combinations of these. I also predict that IF this works, it may solve for
> AND3 and OR3.

For this stage:

> The next steps are to try for those extra gates through third tier engines as we just described in the previous
> steps. If the previous steps solves the problem and you find that those gates (AND3 and OR3 and any others like
> them) can be built, build some and add them to the toy box. Then report all findings and results.

| ID | Thomas's prediction | Scored as |
|---|---|---|
| T3 | A third nested engine can be built from combinations of linked networks | **pass** if every scored chain (below) is a valid structure in every control pattern (E2) and at least one computes a gate that part 1 could not build on a single engine (AND3, OR3 or a four-input gate) |
| T4 | This solves AND3 and OR3 | **pass** if AND3 and OR3 are both built and verified plane by plane (E5) |

## Definitions (Claude's)

* **Host:** a nesting tree `[[p1, p2], p3]` over three catalog parts; its **little engine** is `[p1, p2]`. A host is
  built with its own 2 write bits (its **pattern**).
* **Chain (the third-tier engine):** hosts H0, H1, ..., H(m−1) on distinct parts. Link i joins the little engines of
  H(i) and H(i+1) and must be two-state. H0 sits at its built offsets. H(i+1) and everything after it are moved
  together by `s_i + (k_i + w_i) · g_i / 2`, where g_i is the gcd of the two little engines' periods and s_i is the
  smallest shift that makes link i two-state. Any multiple of g_i / 2 keeps link i two-state (Stage 1), so every
  setting below is valid by construction (checked anyway, E2).
* **Controls** w_i (one per link): writing w_i = 1 moves the link one step along its dial: the link's own write
  (the Write Lemma's shift g_i / 2), applied as one step of the Stage 1 counter.
* **Program:** the four hosts' patterns and the dial settings k_i. These are the extra paired bits from Stage 1 and the
  hosts' own bits: they choose which gate the chain computes.
* **Readout (phase):** X(H) is a host's anchor tick: its joint tick at which its first part with the most factors of 2
  in its period is in state 0 (the anchor rule of part 1 Step 3). The chain's phase is
  **ρ = (X(H_last) − X(H0)) mod G**, with G = gcd(L_first, L_last). ρ does not change under a global time shift, so it is
  a property of the structure. The output is **f = 1 when ρ is in the upper half of its circle (ρ ≥ G/2)**, the same
  half-circle rule that produced every AND in part 1.
* **Why a phase readout.** If the output were instead the relative state of two parts that must stay jointly two-state
  in every control pattern, each control would have to move them by a whole number of their own steps, and the output
  would be an XOR (linear) function of the controls. Every AND in the CSE comes from a half-circle (wrap) rule
  (part 1, Step 3); this stage uses the same rule on the chain's phase.
* **Gate:** a chain and a program such that f(w) equals a named function on all control patterns. Truth tables are
  indexed a + 2b + 4c (+ 8d), as in part 1. Named gates: AND3, OR3, NAND3, NOR3, MAJ3, MINORITY3, PARITY3, XNOR3, MUX
  (any of its input orders, and its complement), and for four controls AND4, OR4, NAND4, NOR4.
* **Target form:** if the last link has a step count k with k · g_last / 2 ≡ G/2 (mod G), moving it by that is a target
  bit w_t that flips the half-circle, so the output is w_t ⊕ f(controls) (the reversible, Toffoli form of part 1).

## Exploration done before this file (declared)

Numbers only, with no builds: 3,000 four-host chains (seed 5) and 500 five-host chains (seed 5), with the start phase
treated as free. In that setting, AND3 and OR3 were each possible in 1,469 of 3,000, MAJ3 in 464, PARITY3 in 228, MUX
in 0; AND4 and OR4 in 188 of 500. A grid check of every half-circle-of-a-sum function, with every circle of up to 60
positions, reached 208 of the 256 three-input functions and never MUX. None of the scored chains below were used.

## Claude's predictions

**Phase law.** ρ(w) = ρ(0) − Σ_i w_i · (g_i / 2) mod G. The step sizes (g_i/2)/G can have even denominators (halves,
quarters, eighths), which no single engine has (part 1: odd denominators only). That is why AND3 and OR3 become
possible.

| ID | Prediction | Pass if |
|---|---|---|
| E1 | Phase law, measured from builds | 0 mismatches over every scored chain, every control pattern, with the all-zero program and with each toybox program |
| E2 | Every host and every link is two-state in every control pattern | all scored chains (part by part); every toybox gadget plane by plane |
| E3 | AND3 and OR3 can each be programmed on many chains | each in at least 25% of the 300 four-host chains |
| E4 | MUX is never computed | 0 of 300 chains, for any reachable program |
| E5 | Every toybox gadget is exact when everything is recomputed from the prime planes (hosts, links, anchor ticks, ρ) | all gadgets, all control patterns |
| E6 | AND4 and OR4 on five-host chains | each programmable on at least one of 300 chains, and one example of each passes E5 |
| E7 | Target form for AND3 | at least one AND3 gadget has a target move, and w_t ⊕ AND3 holds plane by plane on all 16 patterns |

## Tests

* **Scored chains.** Seed 67: 300 four-host chains (12 distinct catalog parts each, random order, so random nesting).
  Seed 71: 300 five-host chains (15 distinct parts). For each chain: build every host pattern (part-level CRT), find
  every reachable start phase ρ0 (host patterns and dial settings), and list which named functions some program
  computes.
* **Toybox.** For each named gate that occurs, the realizing chain with the smallest G is built in full and checked
  plane by plane (E5), with a data sheet in `toybox/`.
* Every number in the results will be checked against the result files by a verifier script. A prediction that fails
  is reported as failed. This file is not edited after it is committed; corrections go in ERRATA.md.
