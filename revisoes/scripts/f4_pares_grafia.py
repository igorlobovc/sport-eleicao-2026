"""Frente 4: os pares de grafia parecida entre quem saiu e quem entrou (04/11 -> 27/11).
O nome que entrou casa com a base? O piso de A62 (vizinho aproximado) ja desconta esses casos?
Usa aproximado.vizinho so como sonda (e a funcao auditada na frente 1). So contagens."""
import collections, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import f4_comum as c
from rapidfuzz import fuzz
import carregar, aproximado
m = c.m
L4, LO, B = c.l0411(), c.oficial(), c.base()
bn = collections.defaultdict(list)
for b in B: bn[b["nome"]].append(b)
c4, co = collections.Counter(x["nome"] for x in L4), collections.Counter(x["nome"] for x in LO)
saiu = [x for x in L4 if co[x["nome"]] == 0]; entrou = [x for x in LO if c4[x["nome"]] == 0]
usados, pares = set(), []
for s in saiu:
    cand = [(fuzz.ratio(s["nome"], e["nome"]), i) for i, e in enumerate(entrou) if i not in usados and e["faixa"] == s["faixa"] and fuzz.ratio(s["nome"], e["nome"]) >= 85]
    if cand: _, i = max(cand); usados.add(i); pares.append((s, entrou[i]))
print("pares a ratio >= 85, mesma faixa:", len(pares), "| Contribuintes:", sum(p[0]["faixa"] == "C" for p in pares))
pc = [p for p in pares if p[0]["faixa"] == "C"]
print("Contribuintes: nome que SAIU tinha contrato na base:", m(sum(p[0]["nome"] in bn for p in pc)), "| nome que ENTROU tem contrato na base:", m(sum(p[1]["nome"] in bn for p in pc)) or 0, "| entrou sem contrato:", sum(p[1]["nome"] not in bn for p in pc))
idx = aproximado.indice(B)
viz = sum(1 for _, e in pc if aproximado.vizinho(dict(nome=e["nome"], tok=carregar.tokens(e["bruto"])), idx))
print("desses nomes que entraram sem contrato, com vizinho aproximado na base (descontados no piso de A62):", m(viz) or 0, "de", len(pc))
ent_sc = [e for e in entrou if e["faixa"] == "C" and e["nome"] not in bn]
print("entradas de Contribuinte sem contrato na base:", len(ent_sc), "| das quais sao o lado novo de um par de grafia:", sum(1 for e in ent_sc if any(e is p[1] for p in pc)))
print("diferenca de comprimento do nome normalizado nos pares (entrou - saiu): mediana", sorted(len(e["nome"]) - len(s["nome"]) for s, e in pares)[len(pares) // 2], "| pares em que o nome ficou mais longo:", m(sum(len(e["nome"]) > len(s["nome"]) for s, e in pares)) or 0, "| mais curto:", m(sum(len(e["nome"]) < len(s["nome"]) for s, e in pares)) or 0)
