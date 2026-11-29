"""Frente 1 (identidade). Conferência independente; só imprime contagens e taxas (1 a 4 vira '<5').
Usa src/carregar.py apenas para LER os arquivos; situação, cruzamentos e casamento aproximado são refeitos aqui.
Uso: python revisoes/scripts/f1_identidade.py"""
import sys, collections, random, math, re
from pathlib import Path
R = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R / "src"))
import carregar as c
from rapidfuzz import fuzz, process

def m(n): return "<5" if isinstance(n, int) and 0 < n < 5 else n
def wilson(k, n, z=1.96):
    if n == 0: return (0, 0)
    p = k / n; d = 1 + z*z/n; ce = (p + z*z/(2*n)) / d; h = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / d
    return (ce - h, ce + h)

B, K, L25, L26, LO = c.base_contratos(), c.caderno_2024(), c.lista_2025(), c.listagem_2026(), c.lista_oficial_2026()
bn = collections.defaultdict(list)
for b in B: bn[b["nome"]].append(b)
kn = collections.defaultdict(list)
for k in K: kn[k["nome"]].append(k)
n25 = {x["nome"] for x in L25}
ATV = {"Ativo", "Ativo-não-renovado", "Permuta"}
def sit(nome):
    v = bn.get(nome)
    if not v: return "sem"
    st = {b["status"] for b in v}
    if st & ATV: return "ativo"
    if "Inativo-inadimplente" in st: return "inad"
    return "enc"

print("== 1. Reprodução independente (A62, A63, A64)")
C = [x for x in LO if x["faixa"] == "C"]
print("C na oficial:", len(C), dict(collections.Counter(sit(x["nome"]) for x in C)))
def org(n): return "l25" if n in n25 else ("k24" if n in kn else "nem")
print("origem C:", dict(collections.Counter(org(x["nome"]) for x in C)))
print("nem/nem C por situação:", dict(collections.Counter(sit(x["nome"]) for x in C if org(x["nome"]) == "nem")))
for f in "CPI":
    X = [x for x in LO if x["faixa"] == f]
    a = sum(1 for x in X if org(x["nome"]) != "nem"); sa = sum(1 for x in X if org(x["nome"]) != "nem" and sit(x["nome"]) == "sem")
    b_ = len(X) - a; sb = sum(1 for x in X if org(x["nome"]) == "nem" and sit(x["nome"]) == "sem")
    print(f"  faixa {f}: em 2024/2025: {m(sa)} sem contrato de {a}; nem/nem: {sb} de {b_}")

print("== 2. '0 -> 473': a lista de 2025 contra a base")
f25 = lambda n: (min(kn[n], key=lambda k: k["urna"])["faixa"] if n in kn else None)
print("lista 2025: nomes na base:", sum(1 for x in L25 if x["nome"] in bn), "de", len(L25))
print("lista 2025 no caderno por nome exato:", sum(1 for x in L25 if x["nome"] in kn), "de", len(L25))

print("== 3. A05 refeito: precisão e o que ela não mede")
z = lambda s: s.lstrip("0")
comp = ok = 0
for x in L25:
    cs = {z(b["cpf_meio"]) for b in bn.get(x["nome"], []) if len(b["cpf_meio"]) >= 4}
    if len(x["cpf_meio"]) < 6 or not cs: continue
    comp += 1; ok += z(x["cpf_meio"]) in cs
print("pares comparáveis:", comp, "CPF confere:", ok)
# revocação por segunda chave: CPF (6 dígitos do meio) SEM passar pelo nome
bcpf = collections.defaultdict(set)
for b in B:
    if len(b["cpf_meio"]) >= 5: bcpf[z(b["cpf_meio"])].add(b["nome"])
tem = igual = dif = 0
for x in L25:
    if len(x["cpf_meio"]) < 6: continue
    v = bcpf.get(z(x["cpf_meio"]))
    if not v: continue
    tem += 1
    if x["nome"] in v: igual += 1
    else: dif += 1
print(f"lista 2025 com CPF(6) presente na base: {tem}; mesmo nome normalizado: {igual}; nome diferente: {m(dif)} (inclui colisão de 6 dígitos entre pessoas distintas)")
print("  -> revocação lista 2025 x base por nome = %.4f; mas as duas saem do MESMO sistema (Imply)" % (igual / tem))

print("== 4. Revocação entre SISTEMAS diferentes: lista 2025 (Imply) x caderno 2024")
fora = [x for x in L25 if x["nome"] not in kn]
print("lista 2025 fora do caderno por nome exato:", len(fora), "de", len(L25), "= %.2f%%" % (100 * len(fora) / len(L25)))
# a lista de 2025 é, por construção, subconjunto do caderno: quem não casa por nome é a mesma pessoa com outra grafia (ou erro da interseção)
kdd = collections.defaultdict(list)
for k in K:
    if k["ddmm"]: kdd[(int(k["ddmm"][0]), int(k["ddmm"][1]))].append(k)
sys.path.insert(0, str(R / "src"))
from aproximado import indice, vizinho
idxK = indice(K)
par = det = 0
for x in fora:
    if not x["nasc"]: continue
    cand = kdd.get((x["nasc"].day, x["nasc"].month), [])
    best = max((fuzz.token_sort_ratio(" ".join(x["tok"]), " ".join(k["tok"])) for k in cand), default=0)
    if best >= 70:
        par += 1; det += 1 if vizinho(x, idxK) else 0
print(f"  desses, com par no caderno pelo dia/mês de nascimento + nome parecido (>=70): {par}; o detector 'vizinho' do repositório acha: {m(det)}")
taxa_var = par / len(L25)
print("  taxa de grafia divergente entre sistemas (piso): %.2f%% IC95 %s" % (100 * taxa_var, tuple(round(100*v, 2) for v in wilson(par, len(L25)))))

print("== 5. Teto de falha (grafia + cobertura) no sistema de 2026: Remidos da lista oficial")
for cat in ("REMIDO", "BENEMERITO", "SUBSCRITOR", "PROPRIETARIO"):
    X = [x for x in LO if c.norm(x["cat"]).startswith(cat[:7])]
    s = sum(1 for x in X if x["nome"] not in bn); nn = sum(1 for x in X if org(x["nome"]) == "nem")
    lo, hi = wilson(s, len(X))
    print(f"  {cat}: {len(X)} na oficial; sem contrato na base: {m(s)} ({100*s/len(X):.2f}%, IC95 {100*lo:.2f}-{100*hi:.2f}); nem/nem: {m(nn)}")
    if cat == "REMIDO": tr = (s / len(X), lo, hi)
print("  aplicado aos 2.074 Contribuintes: esperado %.0f (IC %.0f a %.0f) 'sem contrato' só por grafia+cobertura, se a taxa dos Remidos valer" % (2074*tr[0], 2074*tr[1], 2074*tr[2]))

print("== 6. Teste com grupo de controle refeito com outro detector (rapidfuzz), Contribuintes")
nomes_b = list(bn); tokb = {n: " ".join(bn[n][0]["tok"]) for n in nomes_b}; strs = [tokb[n] for n in nomes_b]
def viz2(x):
    s = " ".join(x["tok"])
    r = process.extract(s, strs, scorer=fuzz.token_sort_ratio, limit=3, score_cutoff=88)
    for _, sc, i in r:
        if nomes_b[i] != x["nome"]: return True
    r = process.extract(s, strs, scorer=fuzz.token_set_ratio, limit=3, score_cutoff=100)   # um nome contido no outro
    for _, sc, i in r:
        if nomes_b[i] != x["nome"] and min(len(x["tok"]), len(bn[nomes_b[i]][0]["tok"])) >= 3: return True
    return False
random.seed(7)
idxB = indice(B)
for f in "CPI":
    alvo = [x for x in LO if x["faixa"] == f and x["nome"] not in bn]
    ctrl = [x for x in LO if x["faixa"] == f and x["nome"] in bn]; ctrl = random.sample(ctrl, min(600, len(ctrl)))
    for nome_det, det_ in (("vizinho(repo)", lambda x: bool(vizinho(x, idxB))), ("rapidfuzz(meu)", viz2)):
        ka = sum(1 for x in alvo if det_(x)); kc = sum(1 for x in ctrl if det_(x))
        ra, rf = ka / len(alvo), kc / len(ctrl)
        t = max(0, (ra - rf) / (1 - rf))
        print(f"  {f} {nome_det}: alvo {ka}/{len(alvo)} ({100*ra:.1f}%), controle {kc}/{len(ctrl)} ({100*rf:.1f}%); excesso corrigido (ra-rf)/(1-rf) = {t*len(alvo):.0f}; 'piso' do repo = {len(alvo)-ka}")

print("== 7. Homônimos")
for nome_l, L in (("oficial", LO), ("listagem 04/11", L26), ("lista 2025", L25), ("caderno 2024", K)):
    cnt = collections.Counter(x["nome"] for x in L); rep = [n for n, v in cnt.items() if v > 1]
    print(f"  {nome_l}: nomes repetidos {m(len(rep))}; linhas nesses nomes {m(sum(cnt[n] for n in rep))}")
# homônimo verdadeiro no caderno: mesmo nome, dia/mês de nascimento diferente
hv = sum(1 for n, v in kn.items() if len({k["ddmm"] for k in v if k["ddmm"]}) > 1)
print("  caderno: nomes repetidos com nascimentos diferentes (pessoas distintas):", m(hv), "| com o mesmo nascimento (mesma pessoa em duas linhas):", m(sum(1 for n, v in kn.items() if len(v) > 1) - hv))
hb = sum(1 for n, v in bn.items() if len({z(b["cpf_meio"]) for b in v if len(b["cpf_meio"]) >= 5}) > 1)
pes = sum(max(1, len({z(b["cpf_meio"]) for b in v if len(b["cpf_meio"]) >= 5})) for v in bn.values())
print(f"  base: nomes com 2+ CPFs(6) distintos: {hb} de {len(bn)} nomes; pessoas estimadas {pes}")
q = 2 * hb / pes
print("  prob. de um nome NOVO coincidir com alguém da base (2H/n): %.2f%% -> dos 'sem contrato' verdadeiros, ~%.1f%% aparecem como 'com contrato'" % (100*q, 100*q))
amb = [x for x in C if len({z(b["cpf_meio"]) for b in bn.get(x["nome"], []) if len(b["cpf_meio"]) >= 5}) > 1]
mud = 0
for x in amb:
    por = collections.defaultdict(set)
    for b in bn[x["nome"]]: por[z(b["cpf_meio"])].add(b["status"])
    ss = set()
    for st in por.values(): ss.add("ativo" if st & ATV else "inad" if "Inativo-inadimplente" in st else "enc")
    mud += len(ss) > 1
print(f"  Contribuintes da oficial cujo nome tem 2+ CPFs na base: {m(len(amb))}; em que a situação depende de qual pessoa é: {m(mud)}")
repo = {n for n, v in collections.Counter(x["nome"] for x in LO).items() if v > 1}
print("  nomes repetidos na oficial por faixa:", {f: m(sum(1 for x in LO if x["nome"] in repo and x["faixa"] == f)) for f in "CPI"})
# efeito em 'saíram de 2025' (A65): contagem por linha de 2025 x por nome
c25 = collections.Counter(x["nome"] for x in L25); co = collections.Counter(x["nome"] for x in LO)
print("  lista 2025: linhas em nomes repetidos cujo nome está na oficial com MENOS linhas:", m(sum(max(0, c25[n] - co[n]) for n in c25 if c25[n] > 1 and co[n] > 0)))

print("== 8. A65 exposto à revocação: 'saíram' de 2025 com par de grafia na oficial")
no = set(co); sai = [x for x in L25 if x["nome"] not in no]
idxO = indice(LO)
kv = sum(1 for x in sai if vizinho(x, idxO)); fic = random.sample([x for x in L25 if x["nome"] in no], 1000); kc = sum(1 for x in fic if vizinho(x, idxO))
print(f"  saíram {len(sai)}; com vizinho na oficial {kv} ({100*kv/len(sai):.1f}%); controle {kc}/1000 ({kc/10:.1f}%); excesso = {max(0,(kv/len(sai)-kc/1000)/(1-kc/1000))*len(sai):.0f}")
