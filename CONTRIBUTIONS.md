# Contributions and credit

Everyone who helps this work is credited by name. This file is where that credit lives.

## Stage 1: linked engines and the extra paired bit

| Who | What |
|---|---|
| **Thomas Michael Chilzer Jr.** (author) | The idea of part 2: link little engines that grow from different host engines, not merged, and look for the extra paired bit; predictions T1 to T4 (his words, recorded first); the choice to test both readings of "different base structures"; the Chilzer State Engine, its parts, Theorem 2 and all of part 1's direction (earlier work) |
| **Claude** (Anthropic, Claude Opus 5.5), AI contributor | The network definition, the relative dial and the definition of the extra paired bit; the count law and bit law (predictions C1 to C6); the test design, `ncse/links.py`, the tests, the run, the checker and RESULTS_STAGE1.md, directed and reviewed by the author |

## Stage 2: third-tier engines and the gates AND3, OR3 and more

| Who | What |
|---|---|
| **Thomas Michael Chilzer Jr.** (author) | The direction: build third-tier engines from combinations of linked networks and try for AND3, OR3 and gates like them; add them to the toy box; predictions T3 and T4 |
| **Claude** (Anthropic, Claude Opus 5.5), AI contributor | The chain construction, the phase readout and the program idea; predictions E1 to E7; `ncse/chains.py`, the tests, the runs, the toybox data sheets, the checker and RESULTS_STAGE2.md, directed and reviewed by the author |

## Review and corrections (v0.2.1)

| Who | What |
|---|---|
| **Thomas Michael Chilzer Jr.** (author) | Asked for an independent fresh review before moving on |
| **Claude** (Anthropic), fresh-context reviewer | Reviewed v0.2.0 cold: found that one link already gives AND3 (the chain is not what makes it), that the AND is in the readout, the wrong even-fraction explanation, C3 not run as written, checks that could not fail, and boundary-sitting gadgets; recomputed the AND3 gadget independently |
| **Claude** (Anthropic, Claude Opus 5.5), AI contributor | ERRATA.md, the supplements (`s1_supplement.py`, `s2_supplement.py`), the mid-interval witness, the corrected reports and checkers |
