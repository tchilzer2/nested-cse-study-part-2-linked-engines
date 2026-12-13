# TOY-3L-AND3-TOFFOLI: target form, output = w_t XOR AND3(a, b, c), on a chain of 4 linked hosts

The target bit w_t moves the last link 15 more steps along its dial, which moves the phase by G/2 and flips the half circle (a target form in the style of a Toffoli gate; full reversibility is not shown). Checked plane by plane on all 16 patterns: exact.

Hosts: H0 = [[7core, inner6_19_29_109_113_433_1297], 7core_7] (pattern 0); H1 = [[inner5_19_109_181_541_1621, pair_7_19], 23core] (pattern 0); H2 = [[inner5_17_19_97_109_1297, inner6_29_97_337_379_433_1297], inner6_17_19_29_113_379_433] (pattern 0); H3 = [[triple_17_19_97, inner_7_97_17], inner6_17_19_97_181_433_541] (pattern 0).
Program k = [2, 36, 14]; G = 4,320.

| w_t | a | b | c | ρ | output |
|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 1,044 | 0 |
| 0 | 0 | 0 | 1 | 900 | 0 |
| 0 | 0 | 1 | 0 | 882 | 0 |
| 0 | 0 | 1 | 1 | 738 | 0 |
| 0 | 1 | 0 | 0 | 234 | 0 |
| 0 | 1 | 0 | 1 | 90 | 0 |
| 0 | 1 | 1 | 0 | 72 | 0 |
| 0 | 1 | 1 | 1 | 4,248 | 1 |
| 1 | 0 | 0 | 0 | 3,204 | 1 |
| 1 | 0 | 0 | 1 | 3,060 | 1 |
| 1 | 0 | 1 | 0 | 3,042 | 1 |
| 1 | 0 | 1 | 1 | 2,898 | 1 |
| 1 | 1 | 0 | 0 | 2,394 | 1 |
| 1 | 1 | 0 | 1 | 2,250 | 1 |
| 1 | 1 | 1 | 0 | 2,232 | 1 |
| 1 | 1 | 1 | 1 | 2,088 | 0 |
