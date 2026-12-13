# TOY-3L-PARITY3: PARITY3 on a chain of 4 linked hosts

Part 2, Stage 2 (chain of linked hosts). Output = 1 when the chain's phase ρ is in the upper half of its circle (ρ ≥ G/2): the gate is made by this readout, not inside the engine (ERRATA E-S2-2). Controls a, b, c are the link steps of links 1 to 3. Built and checked plane by plane: exact.

| Host | Parts ([[p1, p2], p3]; little engine = p1, p2) | Pattern | Period L_H | Little engine period |
|---|---|---|---|---|
| H0 | inner6_19_29_109_113_379_433, inner6_19_29_97_113_379_433, inner6_17_19_29_113_379_433 | 0 | 6,048 | 6,048 |
| H1 | inner6_19_29_97_109_113_1297, inner6_19_29_113_379_433_1297, inner6_17_19_61_97_1297_1621 | 0 | 90,720 | 18,144 |
| H2 | inner6_17_109_181_541_1297_1621, quad_17_19_97_193, inner6_29_97_337_379_433_1297 | 0 | 181,440 | 25,920 |
| H3 | inner6_17_19_97_181_433_541, inner5_17_19_109_433_1297, inner6_17_61_97_109_181_1621 | 0 | 12,960 | 12,960 |

| Link | g (gcd of little engines) | Step on the phase circle (g/2 mod G) | Dial setting k (program) |
|---|---|---|---|
| 1 (control a) | 6,048 | 432 | 0 |
| 2 (control b) | 2,592 | 432 | 0 |
| 3 (control c) | 12,960 | 432 | 1 |

G = 864; start phase ρ0 = 0; half circle at 432.

| a | b | c | ρ | output |
|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 |
| 0 | 0 | 1 | 432 | 1 |
| 0 | 1 | 0 | 432 | 1 |
| 0 | 1 | 1 | 0 | 0 |
| 1 | 0 | 0 | 432 | 1 |
| 1 | 0 | 1 | 0 | 0 |
| 1 | 1 | 0 | 0 | 0 |
| 1 | 1 | 1 | 432 | 1 |
