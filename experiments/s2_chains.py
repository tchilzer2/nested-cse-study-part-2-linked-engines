"""Part 2, Stage 2: third-tier engines (chains of linked hosts) and their gates. Scores PREDICTIONS_STAGE2.md.

Writes results/S2_results.json, results/S2_chains.jsonl, toybox/TOY-3L-*.md, toybox/TOY-4L-*.md, toybox/TOYBOX.md
and toybox/TOYBOX.json.
"""
from __future__ import annotations

import itertools
import json
import math
import random
import time

from common import RESULTS, ROOT, parts
from ncse import chains
from ncse.links import plane_ticks, part_ticks

t0 = time.time()
P = parts()
TOY = ROOT / "toybox"
TOY.mkdir(exist_ok=True)


def tt(n, f):
    return sum(int(bool(f(*[(i >> j) & 1 for j in range(n)]))) << i for i in range(2 ** n))


N3 = {"AND3": tt(3, lambda a, b, c: a & b & c), "OR3": tt(3, lambda a, b, c: a | b | c),
      "MAJ3": tt(3, lambda a, b, c: a + b + c >= 2), "PARITY3": tt(3, lambda a, b, c: a ^ b ^ c)}
N3.update({"NAND3": 255 ^ N3["AND3"], "NOR3": 255 ^ N3["OR3"], "MINORITY3": 255 ^ N3["MAJ3"],
           "XNOR3": 255 ^ N3["PARITY3"]})
MUX = set()
for pr in itertools.permutations(range(3)):
    f = tt(3, lambda *x: x[pr[1]] if x[pr[2]] else x[pr[0]])
    MUX |= {f, 255 ^ f}
N4 = {"AND4": tt(4, lambda a, b, c, d: a & b & c & d), "OR4": tt(4, lambda a, b, c, d: a | b | c | d)}
N4.update({"NAND4": 65535 ^ N4["AND4"], "NOR4": 65535 ^ N4["OR4"]})


def verify_planes(c: chains.Chain, target_k=None) -> dict:
    """Everything recomputed from the prime planes, for every control pattern (and target bit)."""
    n = c.m - 1
    rows, ok = [], True
    wts = (0, 1) if target_k is not None else (0,)
    for wt in wts:
        for w in itertools.product((0, 1), repeat=n):
            k = list(c.k)
            if wt:
                k[-1] += target_k
            cc = chains.Chain(c.hosts, c.pats, k)
            pl = cc.place(w)
            X = []
            for h, offs, sh in zip(cc.hosts, cc.offs, pl.shift):
                tk, L = plane_ticks(h, offs, sh)
                good = len(tk) == 2 and (tk[1] - tk[0]) % L == L // 2
                i = chains.top_leaf(h)
                hit = [x for x in tk if (x + offs[i] + sh) % h[i].T == h[i].ticks[0]]
                good &= len(hit) == 1
                ok &= good
                X.append(hit[0] if hit else None)
            for i in range(n):
                ps = cc.hosts[i][:2] + cc.hosts[i + 1][:2]
                offs = [o + pl.shift[i] for o in cc.offs[i][:2]] + [o + pl.shift[i + 1] for o in cc.offs[i + 1][:2]]
                tk, L = plane_ticks(ps, offs)
                ok &= len(tk) == 2 and (tk[1] - tk[0]) % L == L // 2
            rho = (X[-1] - X[0]) % c.G
            rows.append(dict(w=list(w), wt=wt, rho=rho, out=int(rho >= c.G // 2)))
    return dict(ok=ok, rows=rows)


def law_ok(c: chains.Chain) -> bool:
    r0 = c.phase((0,) * (c.m - 1))
    return all(c.phase(w) == (r0 - sum(a * d for a, d in zip(w, c.d))) % c.G
               for w in itertools.product((0, 1), repeat=c.m - 1))


def links_ok(c: chains.Chain) -> bool:
    for w in itertools.product((0, 1), repeat=c.m - 1):
        pl = c.place(w)
        for i in range(c.m - 1):
            ps = c.hosts[i][:2] + c.hosts[i + 1][:2]
            offs = [o + pl.shift[i] for o in c.offs[i][:2]] + [o + pl.shift[i + 1] for o in c.offs[i + 1][:2]]
            if len(part_ticks(ps, offs)[0]) != 2:
                return False
    for h, offs in zip(c.hosts, c.offs):
        if len(part_ticks(h, offs)[0]) != 2:
            return False
    return True


def run(m, seed, names):
    rng = random.Random(seed)
    recs, witnesses, all_f = [], {}, set()
    for _ in range(300):
        s = rng.sample(P, 3 * m)
        H = [s[3 * i:3 * i + 3] for i in range(m)]
        c = chains.Chain(H, (0,) * m, (0,) * (m - 1))
        rf = chains.reachable_functions(c)
        all_f |= set(rf)
        named = sorted(nm for nm, f in names.items() if f in rf)
        rec = dict(m=m, hosts=[[p.name for p in h] for h in H], G=c.G, d=c.d, g=c.g, delta=c.delta,
                   n_functions=len(rf), named=named, mux=bool(MUX & set(rf)) if m == 4 else None,
                   law_ok=law_ok(c), valid=links_ok(c))
        recs.append(rec)
        for nm in named:
            witnesses.setdefault(nm, []).append((c.G, max(c.LH), H, rf[names[nm]]))
    return recs, witnesses, all_f


out = open(RESULTS / "S2_chains.jsonl", "w", encoding="utf-8")
R4, W4, F4 = run(4, 67, N3)
print("4-host done", round(time.time() - t0), "s")
R5, W5, F5 = run(5, 71, N4)
print("5-host done", round(time.time() - t0), "s")
for r in R4 + R5:
    out.write(json.dumps(r) + "\n")
out.close()


def build_gadget(name, wit, target=False):
    """The witness chain with the smallest G whose program passes the plane check (and has a target move if asked)."""
    for G, _, H, (pats, rho) in sorted(wit, key=lambda x: (x[0], x[1])):
        c0 = chains.Chain(H, pats, (0,) * (len(H) - 1))
        k = chains.program_for(c0, pats, rho)
        c = chains.Chain(H, pats, k)
        tk = None
        if target:
            dl = c.d[-1]
            gg = math.gcd(dl, c.G)
            if dl == 0 or (c.G // 2) % gg:
                continue
            tk = ((c.G // 2) // gg * pow(dl // gg, -1, c.G // gg)) % (c.G // gg)
        v = verify_planes(c, tk)
        f = (N3 | N4)[name]
        n = c.m - 1
        want = [((f >> sum(b << i for i, b in enumerate(r["w"]))) & 1) ^ r["wt"] for r in v["rows"]]
        exact = v["ok"] and [r["out"] for r in v["rows"]] == want
        return dict(name=name, hosts=[[p.name for p in h] for h in H], pats=list(pats), k=list(k), G=c.G, g=c.g,
                    d=c.d, LH=c.LH, LU=c.LU, rho0=rho, table=f, target_k=tk, law_ok=law_ok(c),
                    plane_ok=v["ok"], exact=exact, rows=v["rows"], n_controls=n)
    return None


gadgets = {}
for nm in list(N3) + list(N4):
    wit = (W4 if nm in N3 else W5).get(nm)
    if wit:
        gadgets[nm] = build_gadget(nm, wit)
        print(nm, gadgets[nm]["exact"] if gadgets[nm] else None, round(time.time() - t0), "s")
toff = build_gadget("AND3", W4.get("AND3", []), target=True) if W4.get("AND3") else None
print("AND3 target", toff and toff["exact"])


def sheet(gd, tag):
    n = gd["n_controls"]
    letters = "abcd"[:n]
    L = [f"# TOY-{tag}-{gd['name']}: {gd['name']} on a chain of {n + 1} linked hosts", "",
         f"Part 2, Stage 2 (chain of linked hosts). Output = 1 when the chain's phase ρ is in the upper half of its "
         f"circle (ρ ≥ G/2): the gate is made by this readout, not inside the engine (ERRATA E-S2-2). Controls {', '.join(letters)} are the link steps of links 1 to {n}. Built and checked plane by "
         f"plane: {'exact' if gd['exact'] else 'NOT exact'}.", "",
         "| Host | Parts ([[p1, p2], p3]; little engine = p1, p2) | Pattern | Period L_H | Little engine period |",
         "|---|---|---|---|---|"]
    for i, h in enumerate(gd["hosts"]):
        L.append(f"| H{i} | {', '.join(h)} | {gd['pats'][i]} | {gd['LH'][i]:,} | {gd['LU'][i]:,} |")
    L += ["", "| Link | g (gcd of little engines) | Step on the phase circle (g/2 mod G) | Dial setting k (program) |",
          "|---|---|---|---|"]
    for i in range(n):
        L.append(f"| {i + 1} (control {letters[i]}) | {gd['g'][i]:,} | {gd['d'][i]:,} | {gd['k'][i]} |")
    L += ["", f"G = {gd['G']:,}; start phase ρ0 = {gd['rho0']:,}; half circle at {gd['G'] // 2:,}.", "",
          "| " + " | ".join(letters) + " | ρ | output |", "|" + "---|" * (n + 2)]
    for r in gd["rows"]:
        L.append("| " + " | ".join(str(x) for x in r["w"]) + f" | {r['rho']:,} | {r['out']} |")
    (TOY / f"TOY-{tag}-{gd['name']}.md").write_text("\n".join(L) + "\n", encoding="utf-8")


for nm, gd in gadgets.items():
    if gd:
        sheet(gd, "3L" if nm in N3 else "4L")
if toff:
    t = dict(toff)
    t["name"] = "AND3"
    L = [f"# TOY-3L-AND3-TOFFOLI: target form, output = w_t XOR AND3(a, b, c), on a chain of 4 linked hosts", "",
         f"The target bit w_t moves the last link {toff['target_k']} more steps along its dial, which moves the phase "
         f"by G/2 and flips the half circle (a target form in the style of a Toffoli gate; full reversibility is not "
         f"shown). Checked plane by plane on all 16 patterns: "
         f"{'exact' if toff['exact'] else 'NOT exact'}.", "",
         "Hosts: " + "; ".join(f"H{i} = [[{h[0]}, {h[1]}], {h[2]}] (pattern {toff['pats'][i]})"
                              for i, h in enumerate(toff["hosts"])) + ".",
         f"Program k = {toff['k']}; G = {toff['G']:,}.", "", "| w_t | a | b | c | ρ | output |", "|---|---|---|---|---|---|"]
    for r in toff["rows"]:
        L.append(f"| {r['wt']} | " + " | ".join(str(x) for x in r["w"]) + f" | {r['rho']:,} | {r['out']} |")
    (TOY / "TOY-3L-AND3-TOFFOLI.md").write_text("\n".join(L) + "\n", encoding="utf-8")


def share(R, nm):
    return sum(nm in r["named"] for r in R)


S = dict(
    chains4=len(R4), chains5=len(R5),
    valid4=sum(r["valid"] for r in R4), valid5=sum(r["valid"] for r in R5),
    law4=sum(r["law_ok"] for r in R4), law5=sum(r["law_ok"] for r in R5),
    named4={nm: share(R4, nm) for nm in N3}, named5={nm: share(R5, nm) for nm in N4},
    mux=sum(bool(r["mux"]) for r in R4),
    distinct_functions4=len(F4), distinct_functions5=len(F5),
    gadgets={nm: (dict((k, v) for k, v in gd.items() if k != "rows") if gd else None) for nm, gd in gadgets.items()},
    toffoli=dict((k, v) for k, v in toff.items() if k != "rows") if toff else None,
)
gd_ok = [gd for gd in gadgets.values() if gd]
score = dict(
    E1=S["law4"] == 300 and S["law5"] == 300 and all(gd["law_ok"] for gd in gd_ok),
    E2=S["valid4"] == 300 and S["valid5"] == 300 and all(gd["plane_ok"] for gd in gd_ok),
    E3=S["named4"]["AND3"] >= 75 and S["named4"]["OR3"] >= 75,
    E4=S["mux"] == 0,
    E5=bool(gd_ok) and all(gd["exact"] for gd in gd_ok),
    E6=bool(gadgets.get("AND4")) and bool(gadgets.get("OR4")) and gadgets["AND4"]["exact"] and gadgets["OR4"]["exact"],
    E7=bool(toff) and toff["exact"],
)
score["T3"] = S["valid4"] == 300 and S["valid5"] == 300 and any(
    gadgets.get(x) and gadgets[x]["exact"] for x in ("AND3", "OR3", "AND4", "OR4"))
score["T4"] = all(gadgets.get(x) and gadgets[x]["exact"] for x in ("AND3", "OR3"))
S["score"] = score
S["claude_passed"] = sum(score[f"E{i}"] for i in range(1, 8))
S["seconds"] = round(time.time() - t0)
(RESULTS / "S2_results.json").write_text(json.dumps(S, indent=1), encoding="utf-8")
idx = ["# Toybox, part 2: gates on third-tier engines (chains of linked hosts)", "",
       "One data sheet per gate: the scored chain with the smallest G that computes it, built and checked plane by "
       "plane. The gate is made by the half-circle readout of the phase; one link already gives AND3 and OR3, and the chain "
       "adds gates with unequal inputs. See RESULTS_STAGE2.md and ERRATA.md.", "", "| Gate | Sheet | Hosts | G | Exact |", "|---|---|---|---|---|"]
for nm, gd in gadgets.items():
    if gd:
        tag = "3L" if nm in N3 else "4L"
        idx.append(f"| {nm} | [TOY-{tag}-{nm}.md](TOY-{tag}-{nm}.md) | {gd['n_controls'] + 1} | {gd['G']:,} | "
                   f"{'yes' if gd['exact'] else 'NO'} |")
if toff:
    idx.append(f"| AND3, target form | [TOY-3L-AND3-TOFFOLI.md](TOY-3L-AND3-TOFFOLI.md) | 4 | {toff['G']:,} | "
               f"{'yes' if toff['exact'] else 'NO'} |")
(TOY / "TOYBOX.md").write_text("\n".join(idx) + "\n", encoding="utf-8")
(TOY / "TOYBOX.json").write_text(json.dumps(dict(gadgets=gadgets, toffoli=toff), indent=1), encoding="utf-8")
print(json.dumps(dict(score=score, named4=S["named4"], named5=S["named5"], mux=S["mux"],
                      distinct=(S["distinct_functions4"], S["distinct_functions5"]), seconds=S["seconds"]), indent=1))
