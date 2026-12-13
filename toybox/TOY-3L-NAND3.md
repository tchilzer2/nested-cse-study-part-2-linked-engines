# TOY-3L-NAND3: NAND3 on a chain of 4 linked hosts

Part 2, Stage 2 (chain of linked hosts). Output = 1 when the chain's phase ρ is in the upper half of its circle (ρ ≥ G/2): the gate is made by this readout, not inside the engine (ERRATA E-S2-2). Controls a, b, c are the link steps of links 1 to 3. Built and checked plane by plane: exact.

| Host | Parts ([[p1, p2], p3]; little engine = p1, p2) | Pattern | Period L_H | Little engine period |
|---|---|---|---|---|
| H0 | 7core, inner6_19_29_109_113_433_1297, 7core_7 | 0 | 2,540,160 | 2,540,160 |
| H1 | inner5_19_109_181_541_1621, pair_7_19, 23core | 0 | 1,015,740 | 1,620 |
| H2 | inner5_17_19_97_109_1297, inner6_29_97_337_379_433_1297, inner6_17_19_29_113_379_433 | 0 | 18,144 | 18,144 |
| H3 | triple_17_19_97, inner_7_97_17, inner6_17_19_97_181_433_541 | 0 | 4,320 | 288 |

| Link | g (gcd of little engines) | Step on the phase circle (g/2 mod G) | Dial setting k (program) |
|---|---|---|---|
| 1 (control a) | 1,620 | 810 | 10 |
| 2 (control b) | 324 | 162 | 36 |
| 3 (control c) | 288 | 144 | 14 |

G = 4,320; start phase ρ0 = 3,204; half circle at 2,160.

| a | b | c | ρ | output |
|---|---|---|---|---|
| 0 | 0 | 0 | 3,204 | 1 |
| 0 | 0 | 1 | 3,060 | 1 |
| 0 | 1 | 0 | 3,042 | 1 |
| 0 | 1 | 1 | 2,898 | 1 |
| 1 | 0 | 0 | 2,394 | 1 |
| 1 | 0 | 1 | 2,250 | 1 |
| 1 | 1 | 0 | 2,232 | 1 |
| 1 | 1 | 1 | 2,088 | 0 |
