# Part 2, Stage 1 results: linked engines and the extra paired bit

**Study:** Nested CSE study, part 2: linked engines · **Run:** 2026-12-13 · **Predictions:**
[PREDICTIONS_STAGE1.md](PREDICTIONS_STAGE1.md), pushed to GitHub (commit f2edbc8) before any test · **Idea, direction
and predictions T1 to T4:** Thomas Michael Chilzer Jr. · **Definitions, predictions C1 to C6, code, runs and this
report:** Claude (Anthropic, Claude Opus 5.5), AI contributor, directed and reviewed by the author · **Version:** v0.1.0 · **DOI:**
[10.5281/zenodo.25168079](https://doi.org/10.5281/zenodo.25168079) (all versions: [10.5281/zenodo.25168078](https://doi.org/10.5281/zenodo.25168078))

> **Corrections after an independent review (v0.2.1):** see [ERRATA.md](ERRATA.md). Results unchanged; wording
> corrected on what the extra states are (E-S1-1), on checks that could not fail (E-S1-2, E-S1-3), and C3 was run plane
> by plane afterwards (E-S1-2).

## The answer

**Yes: linking little engines from two different hosts, without merging the hosts, produces extra paired bits that a
merged engine over the same parts does not have.** The network is looser than the merged engine: every merged state is
a network state, and the extra states come from dropping the requirement that all six parts share ticks. (With no link
at all, the two hosts would hold far more: 16 · G states, 193,536 in the worked example below.) They appeared in both readings of "different base structures": in 88
of 300 networks whose hosts share primes (arm a) and in 62 of 300 whose hosts share no prime at all (arm b). Linking
two little engines inside one host (arm i, same base) never adds anything: 300 of 300.

How many extra paired bits a network has is set by one number,
**F = gcd(L_A, L_B) / gcd(L_UA, L_UB)**
(L_A, L_B: the two hosts' periods; L_UA, L_UB: the two little engines' periods). The network holds 2^(n−1) · F states
instead of the merged engine's 2^(n−1), and **each factor 2 in F is one extra paired bit**: up to 6 in arm (a) and 4 in
arm (b). In plain words: the hosts must carry more factors of 2 in their periods than the link between their little
engines does; every extra factor of 2 on both sides is one more bit. The odd part of F gives extra timing positions
that are not bits.

## Scores

| ID | Prediction | Result |
|---|---|---|
| T1 (weak) | Thomas: different bases produce the extra paired bit (at least one network in arm a and in arm b) | **pass** (88 in a, 62 in b) |
| T1 (strong) | Thomas: every network with different bases produces it | **fail**: 29.33% of arm (a) and 20.67% of arm (b) |
| T2 | Thomas: two second-tier engines from the same base do not produce it | **pass** (300 of 300; proved in part 1) |
| T3, T4 | Thomas: a third nested engine from these; AND3 and OR3 | not tested in Stage 1 (later stages) |
| C1 | Same base adds nothing | **pass**: 300 of 300 hosts keep the link two-state in all 32 write patterns (600 plane-by-plane rechecks) |
| C2 | Count law by brute force, no CRT | **pass**: 12 of 12 small networks, each over all 286,654,464 offset vectors, joint ticks found by scanning the clock |
| C3 | Count law on sampled networks (G ≤ 20,000) | **pass as a consistency check**: 108 of 108 in arm (a), 203 of 203 in arm (b), every pair of write patterns. Not as pre-registered: the count used the CRT rule, not plane-by-plane joint ticks (ERRATA E-S1-2). Run afterwards plane by plane on 9,600 sampled shifts: 9,600 of 9,600 agree |
| C4 | Dial law: steps of g_link/2 keep the link two-state; the cycle is exactly 2F steps | **pass**: 300 of 300 in each arm. Plane by plane only for steps 0, 1 and 2 of one pattern pair; the cycle length is an arithmetic identity, not a finding (ERRATA E-S1-3) |
| C5 | Extra paired bits in both arms | **pass** |
| C6 | Shares within 15 points of each other | **pass**: 29.33% against 20.67% (8.66 points) |

**Claude: 6 of 6. Thomas: T1 passed in its weak form and failed in its strong form; T2 passed; T3 and T4 are for later
stages.**

## Details

**Brute force (C2).** The four smallest parts (periods 18, 96, 288 and 576) were split into two hosts of two, in all 12
ways. Every one of the 286,654,464 offset vectors was counted, with two-state found by scanning the clock for joint
ticks. The counts were 8, 24, 128 and 384 states, exactly 2^3 · F with F = 1, 3, 16 and 48. The network with F = 48
holds 4 extra paired bits and an odd factor 3.

**How the extra bits are spread.** Number of networks by extra paired bits (v2 of F):

| Extra paired bits | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| Arm (a), primes shared | 212 | 53 | 16 | 13 | 4 | 1 | 1 |
| Arm (b), no prime shared | 238 | 5 | 0 | 1 | 56 | 0 | 0 |

In arm (a), 101 networks have F = 1 (nothing extra) and 111 have an odd F above 1 (timing positions only). In arm (b)
the numbers are 164 and 74. Arm (b) is lopsided because its pool is narrow (only 396 qualifying host pairs exist): the
56 networks with 4 extra bits all contain the part 23extended as a host's third part, outside its little engine. Its
period has 6 factors of 2, so it lifts its host high in 2s while the little engines (such as 23core, with 2 factors of
2) keep the link low.

**Sharing primes is not what decides it.** Arms (a) and (b) differ by 8.66 points, and in all 600 networks the extra
bits are exactly the factors of 2 described above (an arithmetic identity once F is known, not a separate finding). Whether the hosts share a prime plane changes the periods, and
through them F, but nothing beyond that.

**Shape of the bits.** The relative dial between the hosts is one cycle of 2F positions (by arithmetic: a step of
g/2 on a circle of G has order 2F). So the extra bits behave like a counter: stepping one position along the dial can
change several bits at once, as adding 1 does. Only the half-way move returns to the start after two moves. They are
not independent switches.

**Example (arm a, one extra bit).** Host A = [[7core_7, inner6_17_19_97_109_193_433], inner6_19_29_109_113_337_433],
host B = [[pair_7_19, inner6_19_29_97_109_337_1297], inner5_17_29_97_193_337]: L_A = 12,096, L_B = 36,288,
L_UA = 12,096, L_UB = 18,144, so G = 12,096, g = 6,048 and F = 2. Merged, the six parts hold 32 states; linked, they hold
64.

## What this means

* Thomas's central prediction holds as scored. A single engine, however nested, is capped at n − 1 write bits plus one
  free bit (part 1). Two hosts linked through their little engines are not one engine, so that cap does not apply to
  them: they keep a relative dial the merged engine pins.
* What creates the bit is that **the hosts are not merged**, together with the factor-of-2 condition. Two different
  hosts are needed, but they do not need different primes.
* For building: to get k extra paired bits, pick two hosts whose periods both carry at least k more factors of 2 than
  the gcd of the two little engines' periods.
* Reading the extra bit needs both hosts' clocks: it is the phase of host B against host A, which the merged engine
  pins.

## Reproduce

`python experiments/s1_links.py` (about 11 minutes; prints every score), then `python experiments/verify_stage1.py`
(checks every number in this file against `results/S1_results.json` and `results/S1_networks.jsonl`). Tests:
`python -m pytest tests`. The unit tests in `tests/test_links.py` were written after the predictions were committed.
Plane-by-plane link check: `python experiments/s1_supplement.py` (about 6 minutes; `results/S1_supplement.json`).
