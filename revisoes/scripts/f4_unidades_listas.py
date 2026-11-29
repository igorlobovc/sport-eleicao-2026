"""Frentes 4 e 10: unidade (linhas x nomes distintos) de cada lado das comparacoes entre listas,
Isentos por nome (A36, A38, A69) e as tres listas contra a base (A31). So contagens."""
from __future__ import annotations
import collections, math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import f4_comum as c
C = collections.Counter; m = c.m
L4, LO, L25, B, K = c.l0411(), c.oficial(), c.l2025(), c.base(), c.caderno()
bn = collections.defaultdict(list)
for b in B: bn[b["nome"]].append(b)
kn = collections.defaultdict(list)
for k in K: kn[k["nome"]].append(k)

def f25(n):  # regra declarada em docs/metodo.md: caderno de 2024 (menor urna); na falta, plano na base
    if n in kn: return min(kn[n], key=lambda k: k["urna"])["faixa"]
    v = [x for x in bn.get(n, []) if x["faixa"]]
    return (([x for x in v if x["ativo"]] or v)[0]["faixa"]) if v else "sem"
for x in L25: x["faixa"] = f25(x["nome"])

print("== 1. Linhas x nomes distintos, total e por faixa")
T = {}
for rot, L in (("2024", K), ("2025", L25), ("04/11", L4), ("27/11", LO)):
    tot = (len(L), len({x["nome"] for x in L})); T[rot] = {"T": tot}
    s = f"{rot}: linhas {tot[0]}, nomes {tot[1]}, excedente {m(tot[0]-tot[1])}"
    for f in "CPI":
        a = [x["nome"] for x in L if x["faixa"] == f]; T[rot][f] = (len(a), len(set(a)))
        s += f" | {f}: {len(a)} / {len(set(a))}"
    print("  ", s)
print("== 2. Participacao dos Isentos: por linha e por nome")
for rot in T:
    l, n = T[rot]["I"], T[rot]["T"]
    print(f"   {rot}: linhas {100*l[0]/n[0]:.2f}% ({l[0]}/{n[0]}) | nomes {100*l[1]/n[1]:.2f}% ({l[1]}/{n[1]})")
print("== 3. Crescimento 2025 -> 27/11: por linha e por nome")
for f in "TCPI":
    a, b = T["2025"][f], T["27/11"][f]
    print(f"   {f}: linhas {b[0]-a[0]:+d} | nomes {b[1]-a[1]:+d}")
print("   2025 -> 04/11 (A38):", {f: (T['04/11'][f][0]-T['2025'][f][0], T['04/11'][f][1]-T['2025'][f][1]) for f in "TCPI"})

print("== 4. Lista de 2025: os nomes repetidos sao a mesma pessoa?")
g = collections.defaultdict(list)
for x in L25: g[x["nome"]].append(x)
rep = {n: v for n, v in g.items() if len(v) > 1}
mesmo = sum(1 for v in rep.values() if len({(x["cpf"], x["nasc"]) for x in v}) == 1)
print("   nomes repetidos:", len(rep), "| linhas excedentes:", sum(len(v) - 1 for v in rep.values()), "| com mesmo CPF mascarado e nascimento em todas as linhas:", m(mesmo), "| com CPF ou nascimento diferente:", m(len(rep) - mesmo))
print("   por faixa atribuida:", {f: m(sum(1 for n in rep if f25(n) == f)) for f in "CPI"})
g4 = collections.defaultdict(list)
for k in K: g4[k["nome"]].append(k)
r4 = {n: v for n, v in g4.items() if len(v) > 1}
print("   caderno de 2024: nomes repetidos", len(r4), "| em faixas diferentes:", m(sum(1 for v in r4.values() if len({k['faixa'] for k in v}) > 1)), "| com dia/mes de nascimento igual em todas:", sum(1 for v in r4.values() if len({k['ddmm'] for k in v}) == 1), "| por faixa (menor urna):", {f: sum(1 for n in r4 if f25(n) == f) for f in "CPI"})

print("== 5. Isentos 2025 -> lista oficial: fluxo por nome e identidade")
i25n = {x["nome"] for x in L25 if x["faixa"] == "I"}; ion = {x["nome"] for x in LO if x["faixa"] == "I"}
iol = [x for x in LO if x["faixa"] == "I"]
ent_l = sum(1 for x in iol if x["nome"] not in i25n); sai = len(i25n - ion); fic = len(i25n & ion)
print(f"   2025: {T['2025']['I'][0]} linhas, {len(i25n)} nomes | oficial: {len(iol)} linhas, {len(ion)} nomes")
print(f"   entraram (linhas da oficial fora dos nomes Isentos de 2025): {ent_l} | entraram (nomes): {len(ion - i25n)} | sairam (nomes): {sai} | ficam (nomes): {fic}")
print(f"   identidade por nome: {len(i25n)} + {len(ion - i25n)} - {sai} = {len(i25n) + len(ion - i25n) - sai} (oficial em nomes: {len(ion)})")
print(f"   conta que o leitor faz com os numeros publicados: 2996 + {ent_l} - {sai} = {2996 + ent_l - sai} contra {len(iol)} publicados: diferenca {2996 + ent_l - sai - len(iol)}")
i4n = {x["nome"] for x in L4 if x["faixa"] == "I"}
print(f"   04/11: entraram (nomes) {len(i4n - i25n)}, sairam {len(i25n - i4n)}; 2996 + 420 - 53 = {2996+420-53} contra 3365 linhas")

print("== 6. A69 refeito: Isentos da oficial que nao eram Isentos no caderno de 2024")
i24n = {k["nome"] for k in K if k["faixa"] == "I"}
def classe(n):
    b = bn.get(n, [])
    return "titulo_isento" if any(x["faixa"] == "I" for x in b) else ("so_pagante" if b else "sem_contrato")
novos = [x for x in iol if x["nome"] not in i24n]; antigos = [x for x in iol if x["nome"] in i24n]
cn = C(classe(x["nome"]) for x in novos); ca = C(classe(x["nome"]) for x in antigos)
print("   novos:", len(novos), dict(cn), "| sem titulo isento:", cn["so_pagante"] + cn["sem_contrato"], "| por categoria:", {k: v for k, v in C(x['cat'] for x in novos if classe(x['nome']) != 'titulo_isento').items()})
print("   controle (ja eram Isentos em 2024):", len(antigos), {k: m(v) for k, v in ca.items()}, f"| sem titulo isento na base: {ca['so_pagante']+ca['sem_contrato']} = {100*(ca['so_pagante']+ca['sem_contrato'])/len(antigos):.2f}%")
tx = (ca["so_pagante"] + ca["sem_contrato"]) / len(antigos)
print(f"   se os {len(novos)} novos fossem titulares antigos com a mesma taxa do controle, esperados sem titulo: {tx*len(novos):.1f}; observados {cn['so_pagante']+cn['sem_contrato']}")
print("   novos que estao no caderno de 2024 como pagantes:", sum(1 for x in novos if x["nome"] in kn), "| na lista de 2025:", sum(1 for x in novos if x["nome"] in g), "| em nenhuma das duas:", sum(1 for x in novos if x["nome"] not in kn and x["nome"] not in g))
sp = [x for x in novos if classe(x["nome"]) == "so_pagante"]
print("   'so contrato pagante' (", len(sp), "): faixa do contrato na base", {k: m(v) for k, v in C(("P" if any(b['faixa']=='P' for b in bn[x['nome']]) else "C" if any(b['faixa']=='C' for b in bn[x['nome']]) else "outro") for x in sp).items()}, "| com plano ativo em 29/11/2025:", sum(1 for x in sp if any(b["ativo"] for b in bn[x["nome"]])), "| categoria na oficial:", {k: m(v) for k, v in C(x['cat'] for x in sp).items()})
import datetime
d = datetime.date(2021, 2, 15)
print("   admitidos em 15/02/2021 no caderno (Isentos):", sum(1 for k in K if k["faixa"] == "I" and k["adm"] == d), "| Proprietarios nesse dia:", sum(1 for k in K if k["faixa"] == "I" and k["adm"] == d and c.norm(k["cat"]).startswith("PROPRIETARI")))

print("== 7. A31: sem contrato na base nas tres listas, por linha e por nome, e o que o 0 de 2025 mede")
for rot, L in (("2024", K), ("2025", L25), ("04/11", L4), ("27/11", LO)):
    for f in "CPI":
        a = [x["nome"] for x in L if x["faixa"] == f]; s = [n for n in a if n not in bn]
        print(f"   {rot} {f}: linhas {m(len(s))} de {len(a)} ({100*len(s)/len(a):.2f}%) | nomes {m(len(set(s)))} de {len(set(a))}")
fora_cad = [x for x in L25 if x["nome"] not in kn]
print("   lista de 2025: linhas com nome fora do caderno de 2024:", len(fora_cad), "| dessas, faixa veio da base:", sum(x["faixa"] != "sem" for x in fora_cad), "| sem faixa (nao estao na base):", m(sum(x["faixa"] == "sem" for x in fora_cad)))
print("   -> um nome de 2025 fora do caderno e fora da base nunca recebe faixa: nao pode aparecer como 'Contribuinte sem contrato'.")
print("   lista de 2025 inteira: linhas com nome fora da base:", m(sum(1 for x in L25 if x["nome"] not in bn)), "de", len(L25))
print("== 8. Base: nomes com caractere de substituicao (leitura com errors='replace') e linhas descartadas")
import csv
csv.field_size_limit(10**9); tot = sete = fffd = 0
with open(c.F / "contratos_nov2025.csv", encoding="utf-8", errors="replace", newline="") as f:
    rd = csv.reader(f); next(rd)
    for x in rd:
        tot += 1; sete += len(x) == 7
        if len(x) == 7 and "�" in (x[3] if len(x) > 3 else ""): fffd += 1
print("   linhas no CSV:", tot, "| com 7 campos:", sete, "| lidas por carregar:", len(B), "| descartadas:", tot - len(B), "| nome com U+FFFD:", m(fffd))
print("== 9. Caracteres fora de A-Z e espaco nos nomes (depois de tirar acento), por lista")
import re, unicodedata
def estranhos(L, k="bruto"):
    n = 0
    for x in L:
        s = "".join(ch for ch in unicodedata.normalize("NFD", x[k]) if unicodedata.category(ch) != "Mn").upper()
        n += bool(re.search(r"[^A-Z ]", s))
    return n
print("   04/11:", m(estranhos(L4)), "| 27/11:", m(estranhos(LO)))
print("== 10. Patrimoniais 04/11 -> 27/11: saida por situacao (teste)")
co = C(x["nome"] for x in LO)
def sit(n):
    r = bn.get(n)
    if not r: return "sem_contrato"
    if any(x["ativo"] for x in r): return "ativo"
    return "inadimplente" if any(x["status"] == "Inativo-inadimplente" for x in r) else "encerrado"
P4 = [x for x in L4 if x["faixa"] == "P"]
a = [x for x in P4 if sit(x["nome"]) == "sem_contrato"]; b_ = [x for x in P4 if sit(x["nome"]) != "sem_contrato"]
sa, sb = sum(co[x["nome"]] == 0 for x in a), sum(co[x["nome"]] == 0 for x in b_)
p = (sa + sb) / len(P4); z = (sa / len(a) - sb / len(b_)) / math.sqrt(p * (1 - p) * (1 / len(a) + 1 / len(b_)))
print(f"   sem contrato {sa}/{len(a)} = {100*sa/len(a):.1f}% x com contrato {sb}/{len(b_)} = {100*sb/len(b_):.1f}% | z = {z:.2f}, p = {math.erfc(abs(z)/math.sqrt(2)):.2g}")
