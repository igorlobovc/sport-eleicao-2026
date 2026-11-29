"""Frente 2/3, complemento: a base cobre admissões posteriores a 2023? Só contagens (1 a 4 vira '<5').
Usa src/carregar.py apenas para LER; lê o plano direto do CSV bruto. Uso: python revisoes/scripts/f2b_cobertura_recente.py"""
import sys, collections, math, csv, random
from pathlib import Path
R = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R / "src"))
import carregar as c
from rapidfuzz import fuzz, process
def m(n): return "<5" if isinstance(n, int) and 0 < n < 5 else n
def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z*z/n; ce = (p + z*z/(2*n)) / d; h = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / d
    return (ce - h, ce + h)
B, K, L25, LO = c.base_contratos(), c.caderno_2024(), c.lista_2025(), c.lista_oficial_2026()
bn = collections.defaultdict(list)
for b in B: bn[b["nome"]].append(b)
kn = collections.defaultdict(list)
for k in K: kn[k["nome"]].append(k)
no = {x["nome"] for x in LO}
ATV = {"Ativo", "Ativo-não-renovado", "Permuta"}

print("== 1. Contribuintes do caderno fora da base, por mês de admissão (2023)")
for mm in range(1, 13):
    X = [k for k in K if k["faixa"] == "C" and k["adm"] and k["adm"].year == 2023 and k["adm"].month == mm]
    f = sum(1 for k in X if k["nome"] not in bn); lo, hi = wilson(f, len(X))
    print(f"  2023-{mm:02d}: {len(X)} admitidos; fora da base {m(f)} ({100*f/len(X):.1f}%; IC95 {100*lo:.1f}-{100*hi:.1f})")
a = [k for k in K if k["faixa"] == "C" and k["adm"] and k["adm"].year == 2023]
r1 = [k for k in a if k["adm"].month >= 10]; r0 = [k for k in a if k["adm"].month < 10]
f1 = sum(1 for k in r1 if k["nome"] not in bn); f0 = sum(1 for k in r0 if k["nome"] not in bn)
p = (f1 + f0) / (len(r1) + len(r0)); zz = (f1/len(r1) - f0/len(r0)) / math.sqrt(p*(1-p)*(1/len(r1) + 1/len(r0)))
print(f"  out-dez: {f1}/{len(r1)} = {100*f1/len(r1):.1f}%  contra jan-set: {f0}/{len(r0)} = {100*f0/len(r0):.1f}%;  z = {zz:.1f}")
# os fora da base de out-dez têm vizinho de grafia na base? (se não, é ausência, não grafia)
nomes_b = list(bn); strs = [" ".join(bn[n][0]["tok"]) for n in nomes_b]
def viz(x): return bool(process.extractOne(" ".join(x["tok"]), strs, scorer=fuzz.token_sort_ratio, score_cutoff=88))
fr = [k for k in r1 if k["nome"] not in bn]; fa = [k for k in r0 if k["nome"] not in bn]
print(f"  com vizinho de grafia na base (token_sort>=88): out-dez {m(sum(viz(k) for k in fr))}/{len(fr)}; jan-set {sum(viz(k) for k in fa)}/{len(fa)}")
print("  categorias do caderno (faixa C), cobertos x fora:", dict(collections.Counter((k["cat"], k["nome"] in bn) for k in K if k["faixa"] == "C").most_common(8)))

print("== 2. Nomes com plano de Contribuinte ATIVO em 29/11/2025: quantos entraram depois do caderno?")
atvC = {b["nome"] for b in B if b["faixa"] == "C" and b["status"] in ATV}
print(f"  nomes ativos C: {len(atvC)}; no caderno 2024: {len(atvC & set(kn))}; fora do caderno: {len(atvC - set(kn))}")
ad = collections.Counter()
for n in atvC & set(kn):
    y = min(k["adm"] for k in kn[n] if k["adm"]).year if any(k["adm"] for k in kn[n]) else 0
    ad["<=2021" if y <= 2021 else str(y)] += 1
print("  ativos C que estão no caderno, por ano de admissão:", dict(sorted(ad.items())))
for f in "PI":
    s = {b["nome"] for b in B if b["faixa"] == f and b["status"] in ATV}
    print(f"  ativos {f}: {len(s)}; fora do caderno: {len(s - set(kn))}")
print("  -> se a base tivesse as admissões de 17/12/2023 a 29/11/2025, os ativos fora do caderno seriam da ordem das admissões de dois anos; em 2022 e 2023 o caderno registra 1.206 e 4.294")

print("== 3. Planos de Contribuinte na base: há plano 'novo' (quase só fora do caderno)?")
csv.field_size_limit(10**9); pl = collections.defaultdict(lambda: collections.Counter())
with open(R / "fontes" / "contratos_nov2025.csv", encoding="utf-8", errors="replace", newline="") as f:
    rd = csv.reader(f); next(rd)
    for x in rd:
        if len(x) != 7 or x[2] not in c.STATUS or c.faixa(x[0]) != "C": continue
        n = c.norm(x[3]); t = pl[x[0]]
        t["contratos"] += 1; t["ativos"] += x[2] in ATV; t["no_caderno"] += n in kn; t["ativos_fora_caderno"] += (x[2] in ATV and n not in kn)
        if n in kn:
            ys = [k["adm"].year for k in kn[n] if k["adm"]]
            if ys: t["adm2023"] += min(ys) == 2023; t["adm2022"] += min(ys) == 2022
for p, t in sorted(pl.items(), key=lambda kv: -kv[1]["contratos"]):
    print(f"  {p}: contratos {t['contratos']}; ativos {m(t['ativos'])}; nome no caderno {m(t['no_caderno'])} (adm 2022: {m(t['adm2022'])}, 2023: {m(t['adm2023'])}); ativos fora do caderno {m(t['ativos_fora_caderno'])}")

print("== 4. Repetidos na lista de 2025 pelo nascimento (mesma pessoa em duas linhas?)")
g = collections.defaultdict(list)
for x in L25: g[x["nome"]].append(x)
rep = [v for v in g.values() if len(v) > 1]
print(f"  nomes repetidos {len(rep)}; com o mesmo nascimento completo: {m(sum(1 for v in rep if len({x['nasc'] for x in v}) == 1))}; nascimentos diferentes: {m(sum(1 for v in rep if len({x['nasc'] for x in v}) > 1))}")
def f25(nm): return min(kn[nm], key=lambda k: k["urna"])["faixa"] if nm in kn else "?"
print("  por faixa (mesmo nascimento):", {k: m(v) for k, v in collections.Counter(f25(v[0]['nome']) for v in rep if len({x['nasc'] for x in v}) == 1).items()})
I25 = [x for x in L25 if f25(x["nome"]) == "I"]
print(f"  Isentos de 2025: {len(I25)} linhas, {len({x['nome'] for x in I25})} nomes; fora da oficial por linha: {sum(1 for x in I25 if x['nome'] not in no)}")

print("== 5. A66: taxa de falso positivo do meu critério (>=90) em nomes que sabidamente não estão na oficial")
nomes_o = list(no); tk = {}
for x in LO: tk.setdefault(x["nome"], " ".join(x["tok"]))
so = [tk[n] for n in nomes_o]
random.seed(3); ctrl = random.sample([k for k in K if k["nome"] not in no and len(k["tok"]) >= 3], 400)
def sc(s): return max(process.extractOne(s, so, scorer=fuzz.token_set_ratio)[1], process.extractOne(s, so, scorer=fuzz.ratio)[1])
fp = sum(1 for k in ctrl if sc(" ".join(k["tok"])) >= 90)
print(f"  controle (caderno 2024, fora da oficial por nome exato): {fp}/400 = {100*fp/400:.1f}% atingem >=90 por acaso")
