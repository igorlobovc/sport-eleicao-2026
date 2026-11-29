"""Frente 4 (A61, A69, A70): de 04/11 a 27/11, refeito sem usar src/lista_oficial.py.
Saida: so contagens e taxas. Contagem de 1 a 4 sai como 'menos de 5'."""
from __future__ import annotations
import collections, math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import f4_comum as c
from rapidfuzz import fuzz

C = collections.Counter
L4, LO, L25, B, K = c.l0411(), c.oficial(), c.l2025(), c.base(), c.caderno()
m = c.m

def sit(nome, bn):
    r = bn.get(nome)
    if not r: return "sem_contrato"
    if any(x["ativo"] for x in r): return "ativo"
    if any(x["status"] == "Inativo-inadimplente" for x in r): return "inadimplente"
    return "encerrado"

bn = collections.defaultdict(list)
for b in B: bn[b["nome"]].append(b)

print("== 1. Linhas, nomes distintos e nomes repetidos por faixa")
for rot, L in (("04/11", L4), ("27/11", LO)):
    cnt = C(x["nome"] for x in L)
    print(rot, "linhas", len(L), "distintos", len(cnt), "repetidos", m(sum(v > 1 for v in cnt.values())), "linhas excedentes", m(len(L) - len(cnt)))
    for f in "CPI":
        cf = C(x["nome"] for x in L if x["faixa"] == f)
        print("  ", f, "linhas", sum(cf.values()), "distintos", len(cf), "excedentes", m(sum(cf.values()) - len(cf)))
    print("   faixa nao reconhecida:", sum(x["faixa"] == "?" for x in L), "| nome em mais de uma faixa:", m(sum(1 for n in cnt if len({x["faixa"] for x in L if x["nome"] == n}) > 1) if rot == "27/11" else sum(1 for n, v in cnt.items() if v > 1 and len({x["faixa"] for x in L if x["nome"] == n}) > 1)))
print("   por categoria 04/11:", dict(C(x["cat"] for x in L4)))
print("   por categoria 27/11:", dict(C(x["cat"] for x in LO)))

print("== 2. Nomes repetidos de 04/11: mesma categoria ou duas categorias?")
c4 = C(x["nome"] for x in L4)
rep = [n for n, v in c4.items() if v > 1]
cats = {n: sorted(x["cat"] for x in L4 if x["nome"] == n) for n in rep}
print("   repetidos:", len(rep), "| em duas categorias diferentes:", m(sum(len(set(v)) > 1 for v in cats.values())), "| na mesma categoria:", m(sum(len(set(v)) == 1 for v in cats.values())))
print("   pares de categoria:", {k: m(v) for k, v in C("+".join(v) for v in cats.values()).items()})
co = C(x["nome"] for x in LO)
print("   desses nomes, seguem na lista oficial:", sum(1 for n in rep if co[n] > 0), "| com 1 linha:", sum(1 for n in rep if co[n] == 1))
cat_o = {x["nome"]: x["cat"] for x in LO}
print("   categoria que ficou na oficial:", {k: m(v) for k, v in C(cat_o[n] for n in rep if co[n] == 1 and len(set(cats[n])) > 1).items()})

print("== 3. Identidades de fluxo (multiconjunto de nomes)")
def resto(L, outro):
    visto, r = C(), []
    for x in L:
        visto[x["nome"]] += 1
        if visto[x["nome"]] > outro[x["nome"]]: r.append(x)
    return r
menos, mais = resto(L4, co), resto(LO, c4)
saiu = [x for x in menos if co[x["nome"]] == 0]; rept = [x for x in menos if co[x["nome"]] > 0]
print("   linhas a menos", len(menos), "| a mais", len(mais), "| 6778 - menos + mais =", len(L4) - len(menos) + len(mais))
print("   nomes que sairam", len(saiu), "| linhas repetidas retiradas", len(rept), "por faixa", {f: m(sum(x['faixa'] == f for x in rept)) for f in "CPI"})
print("   distintos: ", len(c4), "-", len({x['nome'] for x in saiu}), "+", len({x['nome'] for x in mais}), "=", len(c4) - len({x['nome'] for x in saiu}) + len({x['nome'] for x in mais}), "(oficial:", len(co), ")")
for f in "CPI":
    a, s, e, r, o = sum(x["faixa"] == f for x in L4), sum(x["faixa"] == f for x in saiu), sum(x["faixa"] == f for x in mais), sum(x["faixa"] == f for x in rept), sum(x["faixa"] == f for x in LO)
    print("  ", f, a, "-", m(s), "-", m(r), "+", m(e), "=", a - s - r + e, "| oficial", o, "| fecha:", a - s - r + e == o)
f4 = {}; fo = {}
for x in L4: f4.setdefault(x["nome"], set()).add(x["faixa"])
for x in LO: fo.setdefault(x["nome"], set()).add(x["faixa"])
print("   nomes nas duas listas com faixa diferente:", m(sum(1 for n in f4 if n in fo and f4[n] != fo[n])))

print("== 4. A70: taxa de saida dos Contribuintes de 04/11 por situacao na base")
c4C = [x for x in L4 if x["faixa"] == "C"]
den = C(sit(x["nome"], bn) for x in c4C); num = C(sit(x["nome"], bn) for x in saiu if x["faixa"] == "C")
S = ("ativo", "inadimplente", "encerrado", "sem_contrato")
for s in S: print(f"   {s}: {num[s]} de {den[s]} = {100 * num[s] / den[s]:.1f}%")
def z2(a, n1, b, n2):
    p = (a + b) / (n1 + n2); se = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2)); z = (a / n1 - b / n2) / se
    return z, math.erfc(abs(z) / math.sqrt(2))
def chi2(obs):  # tabela 2 x k: [(saiu, ficou)]
    tot_s = sum(a for a, _ in obs); tot = sum(a + b for a, b in obs); x = 0
    for a, b in obs:
        n = a + b
        for o, e in ((a, n * tot_s / tot), (b, n * (tot - tot_s) / tot)): x += (o - e) ** 2 / e
    return x
pchi = c.chi2_sf
g1 = (num["encerrado"] + num["sem_contrato"], den["encerrado"] + den["sem_contrato"]); g0 = (num["ativo"] + num["inadimplente"], den["ativo"] + den["inadimplente"])
z, p = z2(*g1, *g0); print(f"   grupo sem contrato vigente {g1[0]}/{g1[1]} = {100*g1[0]/g1[1]:.2f}% x demais {g0[0]}/{g0[1]} = {100*g0[0]/g0[1]:.2f}% | z = {z:.2f}, p bilateral = {p:.4f}")
x = chi2([(num[s], den[s] - num[s]) for s in S]); print(f"   quatro grupos: qui2 = {x:.2f}, gl 3, p = {pchi(x, 3):.4f}")
a = (num["ativo"], den["ativo"]); na = (sum(num[s] for s in S[1:]), sum(den[s] for s in S[1:]))
z, p = z2(*na, *a); print(f"   corte alternativo, sem plano ativo {na[0]}/{na[1]} = {100*na[0]/na[1]:.2f}% x ativo {a[0]}/{a[1]} = {100*a[0]/a[1]:.2f}% | z = {z:.2f}, p = {p:.4f}")
sc = (num["sem_contrato"], den["sem_contrato"]); resto_ = (sum(num[s] for s in S[:3]), sum(den[s] for s in S[:3]))
z, p = z2(*sc, *resto_); print(f"   corte alternativo, sem contrato {sc[0]}/{sc[1]} = {100*sc[0]/sc[1]:.2f}% x com contrato {resto_[0]}/{resto_[1]} = {100*resto_[0]/resto_[1]:.2f}% | z = {z:.2f}, p = {p:.4f}")
rr = (g1[0] / g1[1]) / (g0[0] / g0[1]); se = math.sqrt(1 / g1[0] - 1 / g1[1] + 1 / g0[0] - 1 / g0[1])
print(f"   razao de taxas grupo/demais = {rr:.2f} (IC95% {rr*math.exp(-1.96*se):.2f} a {rr*math.exp(1.96*se):.2f})")
ent = C(sit(x["nome"], bn) for x in mais if x["faixa"] == "C"); nent = sum(ent.values())
eg = ent["encerrado"] + ent["sem_contrato"]
print(f"   entradas de Contribuinte: {nent}; no grupo sem contrato vigente: {eg} ({100*eg/nent:.0f}%); binomial contra a fracao de 04/11 ({g1[1]}/{len(c4C)} = {g1[1]/len(c4C):.3f}): p = {c.binom_p(eg, nent, g1[1]/len(c4C)):.2g}")
oC = [x for x in LO if x["faixa"] == "C"]; so = C(sit(x["nome"], bn) for x in oC)
print("   oficial C por situacao:", dict(so), "| grupo:", so["encerrado"] + so["sem_contrato"], f"= {100*(so['encerrado']+so['sem_contrato'])/len(oC):.1f}% de {len(oC)}; em 04/11 {100*g1[1]/len(c4C):.1f}% de {len(c4C)}")
print(f"   variacao liquida: grupo {g1[1]} -> {so['encerrado']+so['sem_contrato']} ({100*((so['encerrado']+so['sem_contrato'])/g1[1]-1):+.1f}%); demais {g0[1]} -> {so['ativo']+so['inadimplente']} ({100*((so['ativo']+so['inadimplente'])/g0[1]-1):+.1f}%)")

print("== 5. Pares de grafia parecida entre quem saiu e quem entrou (criterio proprio)")
def par(a, b):
    return fuzz.ratio(a["nome"], b["nome"]) >= 88 or (fuzz.token_set_ratio(a["bruto"].upper(), b["bruto"].upper()) >= 95 and abs(len(a["nome"]) - len(b["nome"])) <= 12)
usados = set(); pares = []
for s_ in saiu:
    cand = [(fuzz.ratio(s_["nome"], e["nome"]), i) for i, e in enumerate(mais) if i not in usados and e["faixa"] == s_["faixa"] and par(s_, e)]
    if cand:
        _, i = max(cand); usados.add(i); pares.append((s_, mais[i]))
print("   pares (mesma faixa):", len(pares), "por faixa", {f: m(sum(p[0]['faixa'] == f for p in pares)) for f in "CPI"})
for lim in (92, 85, 80):
    n = sum(1 for s_ in saiu if any(e["faixa"] == s_["faixa"] and fuzz.ratio(s_["nome"], e["nome"]) >= lim for e in mais))
    print(f"   saidas com alguma entrada da mesma faixa a ratio >= {lim}: {m(n)}")
pc = [p for p in pares if p[0]["faixa"] == "C"]
ts = C((sit(a["nome"], bn), sit(b["nome"], bn)) for a, b in pc)
print("   pares de Contribuinte, situacao (saida -> entrada):", {f"{a}->{b}": m(v) for (a, b), v in ts.items()})
np_ = len(pares)
print(f"   sem os pares: sairam {len(saiu)-np_} e entraram {len(mais)-np_}; identidade de nomes: {len(c4)} - {len(saiu)-np_} + {len(mais)-np_} = {len(c4)-len(saiu)+len(mais)}")
npc = C(sit(a["nome"], bn) for a, _ in pc)
num2 = {s: num[s] - npc[s] for s in S}
g1b = (num2["encerrado"] + num2["sem_contrato"], g1[1]); g0b = (num2["ativo"] + num2["inadimplente"], g0[1])
z, p = z2(*g1b, *g0b); print(f"   A70 sem os pares: grupo {g1b[0]}/{g1b[1]} = {100*g1b[0]/g1b[1]:.2f}% x demais {g0b[0]}/{g0b[1]} = {100*g0b[0]/g0b[1]:.2f}% | z = {z:.2f}, p = {p:.4f}")
x = chi2([(num2[s], den[s] - num2[s]) for s in S]); print(f"   quatro grupos sem os pares: qui2 = {x:.2f}, p = {pchi(x, 3):.4f}")
entp = C(sit(b["nome"], bn) for _, b in pc); eg2 = eg - entp["encerrado"] - entp["sem_contrato"]; n2 = nent - len(pc)
print(f"   entradas de C sem os pares: {n2}; no grupo: {eg2} ({100*eg2/max(n2,1):.0f}%); binomial p = {c.binom_p(eg2, n2, g1[1]/len(c4C)):.2g}")

print("== 6. Origem (lista de 2025 / so caderno / nenhum) de quem saiu, Contribuintes: taxa de saida")
n25 = {x["nome"] for x in L25}; kn = {k["nome"] for k in K}
org = lambda n: "lista_2025" if n in n25 else ("so_caderno_2024" if n in kn else "nenhum")
do = C(org(x["nome"]) for x in c4C); no = C(org(x["nome"]) for x in saiu if x["faixa"] == "C")
for k in ("lista_2025", "so_caderno_2024", "nenhum"): print(f"   {k}: {no[k]} de {do[k]} = {100*no[k]/do[k]:.1f}%")
x = chi2([(no[k], do[k] - no[k]) for k in do]); print(f"   qui2 = {x:.2f}, gl 2, p = {pchi(x, 2):.4f}")
print("== 7. Patrimoniais: taxa de saida por situacao")
c4P = [x for x in L4 if x["faixa"] == "P"]
dp = C(sit(x["nome"], bn) for x in c4P); npp = C(sit(x["nome"], bn) for x in saiu if x["faixa"] == "P")
for s in S: print(f"   {s}: {m(npp[s])} de {dp[s]}" + (f" = {100*npp[s]/dp[s]:.1f}%" if npp[s] >= 5 else ""))
