# TOY-3L-MINORITY3: MINORITY3 on a chain of 4 linked hosts

Part 2, Stage 2 (chain of linked hosts). Output = 1 when the chain's phase ρ is in the upper half of its circle (ρ ≥ G/2): the gate is made by this readout, not inside the engine (ERRATA E-S2-2). Controls a, b, c are the link steps of links 1 to 3. Built and checked plane by plane: exact.

| Host | Parts ([[p1, p2], p3]; little engine = p1, p2) | Pattern | Period L_H | Little engine period |
|---|---|---|---|---|
| H0 | inner6_17_19_61_97_1297_1621, inner6_17_19_61_109_181_433, inner6_17_109_181_433_541_1621 | 0 | 12,960 | 12,960 |
| H1 | inner6_19_29_61_109_181_379, inner6_19_29_109_337_433_1297, inner6_17_61_97_109_181_1621 | 0 | 90,720 | 45,360 |
| H2 | inner6_17_61_97_181_433_541, inner6_29_97_113_337_379_433, triple_17_19_97 | 0 | 30,240 | 30,240 |
| H3 | inner6_17_19_97_109_193_433, inner6_19_29_97_113_379_433, inner6_19_29_109_181_379_541 | 0 | 60,480 | 12,096 |

| Link | g (gcd of little engines) | Step on the phase circle (g/2 mod G) | Dial setting k (program) |
|---|---|---|---|
| 1 (control a) | 6,480 | 3,240 | 2 |
| 2 (control b) | 15,120 | 3,240 | 0 |
| 3 (control c) | 6,048 | 3,024 | 6 |

G = 4,320; start phase ρ0 = 2,592; half circle at 2,160.

| a | b | c | ρ | output |
|---|---|---|---|---|
| 0 | 0 | 0 | 2,592 | 1 |
| 0 | 0 | 1 | 3,888 | 1 |
| 0 | 1 | 0 | 3,672 | 1 |
| 0 | 1 | 1 | 648 | 0 |
| 1 | 0 | 0 | 3,672 | 1 |
| 1 | 0 | 1 | 648 | 0 |
| 1 | 1 | 0 | 432 | 0 |
| 1 | 1 | 1 | 1,728 | 0 |
