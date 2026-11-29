"""Frente 2 (cobertura da base de 29/11/2025). Só contagens e taxas (1 a 4 vira '<5').
Usa src/carregar.py apenas para LER; as contas são refeitas aqui. Lê também o CSV bruto para ver o que a base tem de data.
Uso: python revisoes/scripts/f2_cobertura.py"""
import sys, collections, math, csv, re
from pathlib import Path
R = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R / "src"))
import carregar as c

def m(n): return "<5" if isinstance(n, int) and 0 < n < 5 else n
def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z*z/n; ce = (p + z*z/(2*n)) / d; h = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / d
    return (ce - h, ce + h)

B, K, L25, LO = c.base_contratos(), c.caderno_2024(), c.lista_2025(), c.lista_oficial_2026()
bn = collections.defaultdict(list)
for b in B: bn[b["nome"]].append(b)
kn = collections.defaultdict(list)
for k in K: kn[k["nome"]].append(k)
n25 = {x["nome"] for x in L25}; no = {x["nome"] for x in LO}

print("== 1. O que a base traz (campos e datas)")
csv.field_size_limit(10**9)
with open(R / "fontes" / "contratos_nov2025.csv", encoding="utf-8", errors="replace", newline="") as f:
    rd = csv.reader(f); h = next(rd); tot = nasc = 0; lens = collections.Counter()
    for x in rd:
        tot += 1; lens[len(x)] += 1
        if len(x) == 7 and re.match(r"\d{4}-\d\d-\d\d", x[6] or ""): nasc += 1
print("colunas:", h); print("linhas:", tot, "| por nº de campos:", dict(lens), "| com data de nascimento:", nasc)
print("-> não há data de início, de fim nem de admissão do contrato: a idade dos contratos não é verificável nesta base")
st = collections.Counter(b["status"] or "(vazio)" for b in B)
print("contratos por situação:", {k: m(v) for k, v in st.most_common()})
ATV = {"Ativo", "Ativo-não-renovado", "Permuta"}
so_enc = sum(1 for v in bn.values() if not ({b["status"] for b in v} & (ATV | {"Inativo-inadimplente"})))
print(f"nomes na base: {len(bn)}; só com contrato encerrado: {so_enc}; nomes da base fora do caderno 2024, da lista 2025 e da oficial: {sum(1 for n in bn if n not in kn and n not in n25 and n not in no)}")

print("== 2. Cobertura do caderno de 2024 por faixa (linhas) e por ano de admissão")
tx = {}
for f in "CPI":
    X = [k for k in K if k["faixa"] == f]; fora = sum(1 for k in X if k["nome"] not in bn)
    lo, hi = wilson(fora, len(X)); tx[f] = (fora / len(X), lo, hi)
    print(f"  {f}: fora da base {fora} de {len(X)} = {100*fora/len(X):.2f}% (IC95 {100*lo:.2f}-{100*hi:.2f})")
tf = sum(1 for k in K if k["nome"] not in bn); print(f"  total: {tf} de {len(K)} = {100*tf/len(K):.2f}%")
def per(a):
    y = a.year
    return "ate1999" if y < 2000 else "2000-09" if y < 2010 else "2010-19" if y < 2020 else str(y)
for f in "CPI":
    g = collections.Counter(); gf = collections.Counter()
    for k in K:
        if k["faixa"] != f or not k["adm"]: continue
        g[per(k["adm"])] += 1; gf[per(k["adm"])] += k["nome"] not in bn
    print(f"  {f} por admissão:", {p: f"{m(gf[p])}/{g[p]}" + (f" ({100*gf[p]/g[p]:.1f}%)" if g[p] >= 30 else "") for p in sorted(g)})

print("== 3. Esperado de 'sem contrato' entre os 2.074 Contribuintes só por falha de cobertura+grafia")
nC = sum(1 for x in LO if x["faixa"] == "C"); semC = sum(1 for x in LO if x["faixa"] == "C" and x["nome"] not in bn)
p, lo, hi = tx["C"]
print(f"  taxa do caderno (faixa C) x {nC}: {p*nC:.0f} (IC95 da taxa: {lo*nC:.0f} a {hi*nC:.0f}); observado {semC}; excesso {semC - p*nC:.0f} (de {semC - hi*nC:.0f} a {semC - lo*nC:.0f})")
pt = tf / len(K); print(f"  taxa geral x {nC}: {pt*nC:.0f}")
# a mesma conta, mas a taxa só vale para quem estava no cadastro em 2024: separar
C = [x for x in LO if x["faixa"] == "C"]
ant = [x for x in C if x["nome"] in kn or x["nome"] in n25]; nov = [x for x in C if not (x["nome"] in kn or x["nome"] in n25)]
print(f"  C da oficial que estão no caderno/lista 2025: {len(ant)}; sem contrato: {m(sum(1 for x in ant if x['nome'] not in bn))}")
print(f"  C da oficial fora das duas: {len(nov)}; sem contrato: {sum(1 for x in nov if x['nome'] not in bn)} ({100*sum(1 for x in nov if x['nome'] not in bn)/len(nov):.1f}%)")
print("  -> para a cobertura explicar os sem contrato do segundo grupo, a base teria de falhar em mais da metade dele; no caderno ela falha em ~2%")
# quem do caderno está fora da base: está na oficial?
fk = {k["nome"] for k in K if k["nome"] not in bn}
print(f"  nomes do caderno fora da base: {len(fk)}; desses, na lista oficial: {m(len(fk & no))}; na lista 2025: {m(len(fk & n25))}")

print("== 4. A base guarda quem saiu antes de 2024? (indícios indiretos)")
# conselho de 2022 (lista com nomes) e chapas de 2024: gente que era sócia antes; quantos estão na base e quantos fora do caderno
try:
    le = []
    with open(R / "fontes" / "lealdade_2022.csv", encoding="utf-8") as f:
        for r in csv.reader(f):
            if r and len(c.tokens(r[0])) >= 2: le.append(c.norm(r[0]))
    le = set(le)
    print(f"  Lealdade 2022: {len(le)} nomes; na base por nome exato: {len(le & set(bn))}; fora do caderno 2024 por nome exato: {len(le - set(kn))}; desses na base: {len((le - set(kn)) & set(bn))}  (lista digitada: nome exato subestima)")
except FileNotFoundError: print("  sem lealdade_2022.csv")
# admissões antigas do caderno: a base cobre igual sócios de qualquer época (acima); mas o caderno só tem quem estava apto em 2024
print("  nomes só-encerrados na base que não estão em nenhuma lista de aptos (2024, 2025, 2026):", sum(1 for n, v in bn.items() if n not in kn and n not in n25 and n not in no and not ({b['status'] for b in v} & (ATV | {'Inativo-inadimplente'}))))

print("== 5. Faixa do contrato na base x faixa na lista oficial (quem tem contrato)")
t = collections.Counter()
for x in LO:
    v = bn.get(x["nome"])
    if not v: continue
    fs = {b["faixa"] for b in v if b["faixa"]}
    t[(x["faixa"], "mesma" if x["faixa"] in fs else "outra")] += 1
print("  ", {f"{a}/{b}": m(n) for (a, b), n in sorted(t.items())})
print("  -> Contribuinte da oficial cujo único contrato na base é de OUTRA faixa conta como 'com contrato' na A62")
ca = collections.Counter()
for x in C:
    v = bn.get(x["nome"])
    if not v: ca["sem"] += 1; continue
    vc = [b for b in v if b["faixa"] == "C"]
    if not vc: ca["so_outra_faixa"] += 1; continue
    s = {b["status"] for b in vc}
    ca["ativo" if s & ATV else "inad" if "Inativo-inadimplente" in s else "enc"] += 1
print("  A62 restrita a contratos de Contribuinte:", {k: m(v) for k, v in ca.items()})
