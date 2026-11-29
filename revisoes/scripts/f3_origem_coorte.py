"""Frente 3 (origem dos aptos e coorte legítima). Só contagens e taxas (1 a 4 vira '<5').
Usa src/carregar.py apenas para LER. Uso: python revisoes/scripts/f3_origem_coorte.py"""
import sys, collections, math
from datetime import date
from pathlib import Path
R = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R / "src"))
import carregar as c
def m(n): return "<5" if isinstance(n, int) and 0 < n < 5 else n

B, K, L25, L26, LO = c.base_contratos(), c.caderno_2024(), c.lista_2025(), c.listagem_2026(), c.lista_oficial_2026()
bn = collections.defaultdict(list)
for b in B: bn[b["nome"]].append(b)
kn = collections.defaultdict(list)
for k in K: kn[k["nome"]].append(k)
n25 = {x["nome"] for x in L25}; no = {x["nome"] for x in LO}; fo = {}
for x in LO: fo.setdefault(x["nome"], x["faixa"])
ATV = {"Ativo", "Ativo-não-renovado", "Permuta"}

print("== 1. Caderno 2024, Contribuintes: admissão por ano e quantos seguem na lista oficial (por nome)")
ano = collections.Counter(); seg = collections.Counter(); segC = collections.Counter()
for k in K:
    if k["faixa"] != "C" or not k["adm"]: continue
    y = k["adm"].year if k["adm"].year >= 2019 else 2018
    ano[y] += 1; seg[y] += k["nome"] in no; segC[y] += fo.get(k["nome"]) == "C"
for y in sorted(ano): print(f"  {'<=2018' if y == 2018 else y}: {ano[y]} no caderno; na oficial {m(seg[y])} ({100*seg[y]/ano[y]:.1f}%); como Contribuinte {m(segC[y])}")
print("  2023 por mês (caderno C):", {mm: n for mm, n in sorted(collections.Counter(k['adm'].month for k in K if k['faixa'] == 'C' and k['adm'] and k['adm'].year == 2023).items())})
print("  2022 por mês (caderno C):", {mm: n for mm, n in sorted(collections.Counter(k['adm'].month for k in K if k['faixa'] == 'C' and k['adm'] and k['adm'].year == 2022).items())})
print("  admissão máxima:", max(k["adm"] for k in K if k["adm"]))

print("== 2. Tamanho esperado da coorte legítima (admitidos de 17/12/2023 a 12/12/2024) entre os Contribuintes da oficial")
r23 = segC[2023] / ano[2023]; r22 = segC[2022] / ano[2022]
print(f"  retenção até a oficial: coorte 2023 = {100*r23:.1f}% ({segC[2023]} de {ano[2023]}); coorte 2022 = {100*r22:.1f}% ({segC[2022]} de {ano[2022]})")
print("  o caderno só lista quem estava apto em 2024: a coorte 2023 ali (um ano de casa) é o análogo da coorte 2024 em nov/2025, não em 2026")
for nome_c, adm24 in (("admissões de 2024 = metade de 2023", ano[2023] / 2), ("= 2023", ano[2023]), ("= 1,5 x 2023", 1.5 * ano[2023])):
    print(f"  cenário {nome_c}: {adm24:.0f} sobreviventes de um ano x retenção {100*r23:.1f}% = {adm24*r23:.0f} na oficial")
print("  observado fora de 2024 e 2025 (Contribuintes):", sum(1 for x in LO if x["faixa"] == "C" and x["nome"] not in kn and x["nome"] not in n25))

print("== 3. A coorte legítima, por definição, tinha contrato antes de 29/11/2025: o que a base mostra")
def sit(n):
    v = bn.get(n)
    if not v: return "sem"
    s = {b["status"] for b in v}
    return "ativo" if s & ATV else "inad" if "Inativo-inadimplente" in s else "enc"
nov = [x for x in LO if x["faixa"] == "C" and x["nome"] not in kn and x["nome"] not in n25]
print("  848 por situação:", dict(collections.Counter(sit(x["nome"]) for x in nov)))
# estoque de Contribuintes na base que não estão no caderno (entraram depois de 16/12/2023 OU não estavam aptos em 2024)
bC = collections.defaultdict(set)
for b in B:
    if b["faixa"] == "C": bC[b["nome"]].add(b["status"])
fora_k = {n: s for n, s in bC.items() if n not in kn}
est = collections.Counter(("ativo" if s & ATV else "inad" if "Inativo-inadimplente" in s else "enc") for s in fora_k.values())
na_of = collections.Counter(("ativo" if s & ATV else "inad" if "Inativo-inadimplente" in s else "enc") for n, s in fora_k.items() if n in no)
print("  nomes com contrato de Contribuinte na base e fora do caderno:", len(fora_k), dict(est))
print("  desses, na lista oficial (qualquer faixa):", {k: m(v) for k, v in na_of.items()}, "| taxa entre os ativos: %.1f%%" % (100 * na_of["ativo"] / est["ativo"]))
dentro = {n: s for n, s in bC.items() if n in kn}
e2 = collections.Counter(("ativo" if s & ATV else "inad" if "Inativo-inadimplente" in s else "enc") for s in dentro.values())
o2 = collections.Counter(("ativo" if s & ATV else "inad" if "Inativo-inadimplente" in s else "enc") for n, s in dentro.items() if n in no)
print("  comparação: com contrato C na base e NO caderno:", len(dentro), dict(e2), "| na oficial:", {k: m(v) for k, v in o2.items()}, "| taxa entre os ativos: %.1f%%" % (100 * o2["ativo"] / e2["ativo"]))
print("  -> teto da coorte legítima com vínculo contínuo (ativo em 29/11/2025, fora do caderno, na oficial):", na_of["ativo"])

print("== 4. A base cobre as admissões mais recentes do caderno? (se cobre até dez/2023, deve cobrir 2024)")
for ini, fim, rot in ((date(2023, 1, 1), date(2023, 6, 30), "jan-jun/2023"), (date(2023, 7, 1), date(2023, 9, 30), "jul-set/2023"), (date(2023, 10, 1), date(2023, 12, 31), "out-dez/2023")):
    X = [k for k in K if k["faixa"] == "C" and k["adm"] and ini <= k["adm"] <= fim]
    f = sum(1 for k in X if k["nome"] not in bn)
    print(f"  admitidos {rot}: {len(X)}; fora da base {m(f)} ({100*f/len(X):.1f}%)")

print("== 5. Patrimoniais e Isentos fora de 2024 e 2025 (mesma leitura)")
for f in "PI":
    X = [x for x in LO if x["faixa"] == f and x["nome"] not in kn and x["nome"] not in n25]
    print(f"  {f}: {len(X)}", {k: m(v) for k, v in collections.Counter(sit(x['nome']) for x in X).items()})

print("== 6. Sensibilidade da origem a homônimo: nome novo que coincide com nome do caderno")
hk = sum(1 for n, v in kn.items() if len({k["ddmm"] for k in v if k["ddmm"]}) > 1)
print(f"  caderno: {hk} nomes com 2+ nascimentos distintos em {len(kn)} nomes -> prob. de coincidência de um nome novo ~ {100*2*hk/len(K):.2f}%; em 848, ~{848*2*hk/len(K):.0f} classificados a menos")
