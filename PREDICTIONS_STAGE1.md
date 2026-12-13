# Part 2, Stage 1: predictions (written before any Stage 1 test)

**Study:** Nested CSE study, part 2: linked engines · **Stage 1:** does linking little engines from different hosts
produce an extra paired bit? · **Written:** 2026-12-13, committed and pushed to GitHub before any test of this stage ·
**Idea, direction and predictions T1 to T4:** Thomas Michael Chilzer Jr. · **Definitions, predictions C1 to C6 and
tests:** Claude (Anthropic, Claude Opus 5.5), AI contributor, directed by the author

Part 1 of this study (DOI [10.5281/zenodo.25096176](https://doi.org/10.5281/zenodo.25096176), v0.3.0:
[10.5281/zenodo.25167019](https://doi.org/10.5281/zenodo.25167019)) built engines made of engines as **trees**: every
little CSE has one parent, and the whole tree is one engine whose parts all share one pair of ticks. It proved that such
an engine over n parts holds exactly n − 1 write bits and one free bit, however it is nested (Step 2, Theorem 3). Part 2
starts from Thomas's proposal: link little engines that belong to **different** host engines, without merging the
hosts.

## Thomas's proposal and predictions (his words, recorded first)

> We have learned that building 2 engines generates a spare paired bit. We learned that engines made of these multi
> engine structures do not produce a spare paired bit. I predict that if we build a multi engine sturcture whose free
> bits create a logical 2 state result, then build another engine like it with different function, provided both
> engines made of engines have a logical 2 state interconnect(as other engine builds), Combining these two different
> kinds of 'sub engine' builds Will produce that extra paired bit. Then a 3rd nested engine may be built from
> combinations of these. I also predict that IF this works, it may solve for AND3 and OR3. But first we have to test and
> see if building 1 engine big enough to produce a second engine from the produced bits, then another that connects to
> it (not at base but at the little engine level) will produce that bit.

> The extra bit that is produced by combining the first two base engines. The bit that cannot be produced by combining
> 2 bits as engines within its own structure of available bits depending on the size of the base host engine. We build
> a second host whos engine parts are enough to generate as many free bits to create a second little engine that can
> directly connect to the first engine. Then that bit that couldnt be generated(written or whatever) now can. I propose
> that because the second tier engines composing bits are from the same structure at base, That is the reason 2 second
> tier engines do not produce the next free bit by combining them. But if those second tier structures combine from
> different base structures altogether, I predict they will. That in turn creates yet another level of construction
> but, we wont go there for quite some time. we need to get this part down and examine everything

He chose to test both readings of "different base structures": (a) hosts built from different parts that may share
prime planes, and (b) hosts with no prime plane in common.

| ID | Thomas's prediction | Scored in Stage 1 as |
|---|---|---|
| T1 | Linking little engines whose hosts are different base structures produces the extra paired bit | **weak:** at least one network with the extra bit in arm (a) and in arm (b); **strong:** every network in arms (a) and (b) has it. Both are reported |
| T2 | Two second-tier engines built from the same base structure do not produce it | arm (i): no network has an extra bit |
| T3 | A third nested engine may then be built from combinations of these | recorded; not tested in Stage 1 |
| T4 | If this works, it may solve AND3 and OR3 | recorded; tested in a later stage |

## Definitions (Claude's, agreed with the author in conversation)

* **Part, engine.** As in part 1: a part is a certified roster of prime planes with exactly two admissible ticks, a and
  a + T/2. An engine (a CSE, flat or nested) is a set of parts placed at offsets so that all of them share exactly two
  joint ticks. All parts run on one global clock.
* **Host and little engine.** A host is an engine built as a nesting tree; here a host is `[[p1, p2], p3]`, and its
  little engine is the inner node `[p1, p2]`. Its write bits are all set; every write pattern is counted.
* **Network.** Two hosts A and B on disjoint parts, each two-state, plus a **link**: the parts of A's little engine U_A
  and of B's little engine U_B, taken together, are also two-state (they share two joint ticks). The hosts are **not**
  merged: a part of A and a part of B outside the link need not share ticks.
* **States** are offset vectors of all parts, counted up to one global time shift (every offset moved by the same t).
  A merged engine over the same n parts has exactly 2^(n−1) states (part 1, Theorem 1).
* **Relative dial.** Keep A's and B's own configurations and move every part of B by s ticks. A and B stay two-state
  for every s, and s only matters mod G = gcd(L_A, L_B). The values of s mod G that keep the link two-state are the
  network's **relative dial**. In the merged engine the dial has exactly 2 positions (they are the write bit between
  the two hosts).
* **Extra paired bit.** The dial has twice as many positions as in the merged engine, or more: the network then holds
  a choice the merged engine cannot hold. Each doubling of the dial is one extra paired bit; an odd factor is extra
  timing states that are not bits. Moving B one position along the dial writes it.
* **Arms** (6 parts in every network, so no bit can come from extra parts):
  * **(i) same base:** one host over 6 parts, `[[p1, p2], [p3, p4], [p5, p6]]`, with the two little engines
    `[p1, p2]` and `[p3, p4]` linked (they already share ticks inside the host);
  * **(a) different hosts, shared planes allowed:** A and B on disjoint parts, with at least one prime plane in both;
  * **(b) different hosts, no shared planes:** A and B with no prime plane in common.

## Claude's predictions

From the generalized Chinese remainder theorem (part 1, Lemmas 0 and 1): fix A's and B's own configurations and move all
of B by s ticks. A and B stay two-state for every s. The link is two-state exactly when s falls in 2 of the
g_link = gcd(L_UA, L_UB) residues, and only s mod G = gcd(L_A, L_B) changes the state. So:

**Count law.** The dial has 2F positions and the network has 2^(n−1) · F states, with
**F = gcd(L_A, L_B) / gcd(L_UA, L_UB)**. Stepping host B by g_link/2 ticks moves one position along the dial.
**Bit law.** The network has v2(F) extra paired bits (powers of 2 in F) and an odd factor of extra timing states. So the
extra paired bit appears exactly when F is even, that is when v2(gcd(L_A, L_B)) > v2(gcd(L_UA, L_UB)).
**Shape of the bits.** The dial is one cycle of 2F positions, so its bits act like a counter: one step can change
several of them at once, as adding 1 does, and only the half-way move (G/2) returns to the start after two moves.
They are not independent switches.

| ID | Prediction | Pass if |
|---|---|---|
| C1 | Arm (i): the link adds nothing: every configuration of the host already keeps the link two-state, so the states stay 2^(n−1) (proved in part 1) | every network of arm (i) |
| C2 | Count law, by an independent brute-force count on small networks (every offset vector of every part, joint ticks found by scanning the clock, no CRT) | exact on every small network |
| C3 | Count law on every sampled network, by a direct count of the shifts s in [0, G) that keep the link two-state (joint ticks of the link roster recomputed plane by plane), equal to 2G/g_link | exact on every network with G ≤ 20,000 |
| C4 | Dial law: in every network, stepping host B by g_link/2 keeps A, B and the link two-state (plane-by-plane recheck of the link roster), and it takes exactly 2F steps, no fewer, to come back to the starting state | every network |
| C5 | Extra paired bits exist in both arm (a) and arm (b) | at least one network in each |
| C6 | The share of networks with an extra paired bit is about the same in (a) and (b), because it depends on powers of 2, not on shared primes | the two shares differ by less than 15 percentage points |

## Tests

* **Small networks (C2).** The four parts with period at most 576 (periods 18, 96, 288 and 576), split into two hosts
  of 2 parts, with one part of each host as its little engine (the smallest possible case): every split and choice,
  12 networks. For each pair of parts that must be two-state, a table over both offsets is built by scanning the clock
  for joint ticks; every one of the 286,654,464 offset vectors is then counted from the tables, and states = vectors /
  L_net. These parts share primes; this test checks the count law only.
* **Sampled networks (C1, C3 to C6).** Seed 61, from the 51 catalog parts: 300 networks in arm (i) (6 distinct parts,
  random order), 300 in arm (a) (two random disjoint part triples sharing at least one prime; random nesting) and 300
  in arm (b). Arm (b) is narrow: the catalog has only 396 pairs of disjoint part triples with no prime in common
  (counted before any test), and each uses at least one of the four parts that carry neither prime 17 nor prime 19
  (23core, 23extended, inner6_29_97_113_337_379_433, inner6_29_97_337_379_433_1297). Arm (b) takes 300 of those 396
  pairs at random, with random nesting.
* Every number in the results will be checked against the result files by a verifier script, as in part 1. A
  prediction that fails is reported as failed. This file is not edited after it is committed; corrections go in
  ERRATA.md.
