# TOY-4L-NAND4: NAND4 on a chain of 5 linked hosts

Part 2, Stage 2 (chain of linked hosts). Output = 1 when the chain's phase ρ is in the upper half of its circle (ρ ≥ G/2): the gate is made by this readout, not inside the engine (ERRATA E-S2-2). Controls a, b, c, d are the link steps of links 1 to 4. Built and checked plane by plane: exact.

| Host | Parts ([[p1, p2], p3]; little engine = p1, p2) | Pattern | Period L_H | Little engine period |
|---|---|---|---|---|
| H0 | inner5_17_19_97_109_1297, inner6_29_97_337_379_433_1297, 23shared_7 | 0 | 399,168 | 18,144 |
| H1 | inner5_17_19_61_97_181, inner6_17_19_61_109_181_433, 7extended | 0 | 37,255,680 | 4,320 |
| H2 | quad_17_19_97_193, pair_7_19, 23core | 0 | 16,251,840 | 576 |
| H3 | inner6_29_97_113_337_379_433, inner6_17_29_113_193_257_337, inner6_17_19_109_193_257_1297 | 0 | 145,152 | 48,384 |
| H4 | inner6_17_19_61_109_181_1297, inner_7_97_17, inner5_19_61_109_181_1621 | 0 | 12,960 | 12,960 |

| Link | g (gcd of little engines) | Step on the phase circle (g/2 mod G) | Dial setting k (program) |
|---|---|---|---|
| 1 (control a) | 864 | 432 | 0 |
| 2 (control b) | 288 | 144 | 1 |
| 3 (control c) | 576 | 288 | 0 |
| 4 (control d) | 864 | 432 | 0 |

G = 2,592; start phase ρ0 = 2,448; half circle at 1,296.

| a | b | c | d | ρ | output |
|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 2,448 | 1 |
| 0 | 0 | 0 | 1 | 2,016 | 1 |
| 0 | 0 | 1 | 0 | 2,160 | 1 |
| 0 | 0 | 1 | 1 | 1,728 | 1 |
| 0 | 1 | 0 | 0 | 2,304 | 1 |
| 0 | 1 | 0 | 1 | 1,872 | 1 |
| 0 | 1 | 1 | 0 | 2,016 | 1 |
| 0 | 1 | 1 | 1 | 1,584 | 1 |
| 1 | 0 | 0 | 0 | 2,016 | 1 |
| 1 | 0 | 0 | 1 | 1,584 | 1 |
| 1 | 0 | 1 | 0 | 1,728 | 1 |
| 1 | 0 | 1 | 1 | 1,296 | 1 |
| 1 | 1 | 0 | 0 | 1,872 | 1 |
| 1 | 1 | 0 | 1 | 1,440 | 1 |
| 1 | 1 | 1 | 0 | 1,584 | 1 |
| 1 | 1 | 1 | 1 | 1,152 | 0 |
