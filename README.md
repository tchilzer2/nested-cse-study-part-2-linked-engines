# Nested CSE study, part 2: linked engines

*An investigation by Thomas Michael Chilzer Jr. (Chilzer Quantum Labs). Part 1 built engines made of engines as trees,
and proved that one engine over n parts always holds n − 1 write bits plus one free bit. Part 2 starts from the
author's next idea: link little engines that belong to **different** host engines, without merging the hosts. Does the
link produce an extra paired bit that no single engine can hold?*

**DOI** [10.5281/zenodo.25168078](https://doi.org/10.5281/zenodo.25168078) (all versions; v0.2.2: [10.5281/zenodo.25668618](https://doi.org/10.5281/zenodo.25668618); v0.2.1: [10.5281/zenodo.25169184](https://doi.org/10.5281/zenodo.25169184); v0.2.0: [10.5281/zenodo.25168526](https://doi.org/10.5281/zenodo.25168526); v0.1.0: [10.5281/zenodo.25168079](https://doi.org/10.5281/zenodo.25168079)) · **Cite** [CITATION.cff](CITATION.cff)

**Part 1** (Report 1, Step 2 proofs, Step 3 carry law and gate toybox): DOI
[10.5281/zenodo.25096176](https://doi.org/10.5281/zenodo.25096176) ·
[github.com/tchilzer2/nested-cse-study-engines-made-of-cse-bits](https://github.com/tchilzer2/nested-cse-study-engines-made-of-cse-bits)
· **Who did what** [CONTRIBUTIONS.md](CONTRIBUTIONS.md)

**v0.2.2 (2026-12-26):** the results of part 1's Step 2 are called by name, as in part 1 v0.3.1: the
Two-State Theorem, the Locality Theorem, the Bit Conservation Theorem and the Write Lemma, in the predictions and
the code comments.
Only names changed; the predictions exactly as first committed are at commits f2edbc8 (Stage 1) and 4686c7a
(Stage 2).

### Start here

| Stage | What it is | Predictions (written first) | Results | Status |
|---|---|---|---|---|
| Stage 1 | Link little engines from two different hosts: same base (control), different hosts sharing primes (a), different hosts with no prime in common (b). Is there an extra paired bit? | [PREDICTIONS_STAGE1.md](PREDICTIONS_STAGE1.md): the author's predictions first, then Claude's (pushed before any test) | [RESULTS_STAGE1.md](RESULTS_STAGE1.md) | done: **yes**, linked hosts give extra paired bits (88 of 300 networks sharing primes, 62 of 300 sharing none; same base: 0 of 300); Claude 6 of 6; Thomas T1 weak pass, strong fail; T2 pass |
| Stage 2 | Chains of linked hosts and the gates AND3, OR3 and more | [PREDICTIONS_STAGE2.md](PREDICTIONS_STAGE2.md) (pushed before any scored run) | [RESULTS_STAGE2.md](RESULTS_STAGE2.md), [toybox/TOYBOX.md](toybox/TOYBOX.md), [ERRATA.md](ERRATA.md) | done: **AND3, OR3, NAND3, NOR3, AND4, OR4** and more built and exact plane by plane, using a half-circle readout of the phase between unmerged hosts (the AND is in the readout; one link already gives AND3 and OR3; chains add gates with unequal inputs); no MUX; Claude 7 of 7 and Thomas T3, T4 as scored; corrected after an independent review (v0.2.1) |

**Corrections:** an independent fresh-context review of v0.2.0 found overclaims and two checks that were not run as
written; all are listed in [ERRATA.md](ERRATA.md) and fixed in v0.2.1. The scored results did not change.

Later stages follow the author's direction and are pre-registered the same way.

## Files

| Path | What |
|---|---|
| `ncse/` | the nested engine and the CSE toolkit, carried over unchanged from part 1 v0.3.0 |
| `data/` | the certified parts catalog and node certificates, from part 1 |
| `ncse/links.py`, `ncse/chains.py` | Stage 1 linked networks; Stage 2 chains of linked hosts (third-tier engines) and their phase readout |
| `toybox/` | Stage 2 gates: one data sheet per gate, index in TOYBOX.md |
| `experiments/`, `tests/`, `results/` | code, tests and results of each stage (added after its predictions) |

## License

Code: PolyForm Noncommercial 1.0.0 ([LICENSE.md](LICENSE.md)). Documents, results and data: CC BY-NC 4.0
([LICENSE-DOCS.md](LICENSE-DOCS.md)). Both with the Stewardship & Peace Clause ([STEWARDSHIP.md](STEWARDSHIP.md)).
Commercial use requires a written agreement with the author. Trademarks: [TRADEMARKS.md](TRADEMARKS.md).

Idea and direction: Thomas Michael Chilzer Jr. Code, tests and reports: Claude (Anthropic, Claude Opus 5.5), AI
contributor, directed and reviewed by the author.

Contact: [github.com/tchilzer2](https://github.com/tchilzer2) · tchilzer2@gmail.com · Discord: lightsoldier1779
