# TOY-3L-AND3-TOFFOLI: target = w_t XOR AND3(a, b, c) on a chain of 4 linked hosts

The target bit w_t moves the last link 15 more steps along its dial, which moves the phase by G/2 and flips the half circle. Checked plane by plane on all 16 patterns: exact.

Hosts: H0 = [[7core, inner6_19_29_109_113_433_1297], 7core_7] (pattern 0); H1 = [[inner5_19_109_181_541_1621, pair_7_19], 23core] (pattern 0); H2 = [[inner5_17_19_97_109_1297, inner6_29_97_337_379_433_1297], inner6_17_19_29_113_379_433] (pattern 0); H3 = [[triple_17_19_97, inner_7_97_17], inner6_17_19_97_181_433_541] (pattern 0).
Program k = [14, 60, 10]; G = 4,320.

| w_t | a | b | c | ρ | output |
|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 972 | 0 |
| 0 | 0 | 0 | 1 | 828 | 0 |
| 0 | 0 | 1 | 0 | 810 | 0 |
| 0 | 0 | 1 | 1 | 666 | 0 |
| 0 | 1 | 0 | 0 | 162 | 0 |
| 0 | 1 | 0 | 1 | 18 | 0 |
| 0 | 1 | 1 | 0 | 0 | 0 |
| 0 | 1 | 1 | 1 | 4,176 | 1 |
| 1 | 0 | 0 | 0 | 3,132 | 1 |
| 1 | 0 | 0 | 1 | 2,988 | 1 |
| 1 | 0 | 1 | 0 | 2,970 | 1 |
| 1 | 0 | 1 | 1 | 2,826 | 1 |
| 1 | 1 | 0 | 0 | 2,322 | 1 |
| 1 | 1 | 0 | 1 | 2,178 | 1 |
| 1 | 1 | 1 | 0 | 2,160 | 1 |
| 1 | 1 | 1 | 1 | 2,016 | 0 |
