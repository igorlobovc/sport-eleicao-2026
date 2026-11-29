"""Frente 1, complemento: homônimos com chave comparável, repetidos de 2025 (A65) e chapas (A66).
Só contagens (1 a 4 vira '<5'). Usa src/carregar.py e src/chapas_2026.relacao_2026 apenas para LER.
Uso: python revisoes/scripts/f1b_identidade_extra.py"""
import sys, collections, csv, re
from pathlib import Path
R = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R / "src"))
import carregar as c
from rapidfuzz import fuzz, process
def m(n): return "<5" if isinstance(n, int) and 0 < n < 5 else n

B, K, L25, LO = c.base_contratos(), c.caderno_2024(), c.lista_2025(), c.lista_oficial_2026()
kn = collections.defaultdict(list)
for k in K: kn[k["nome"]].append(k)
no = collections.Counter(x["nome"] for x in LO)

print("== 1. Homônimos na base só com CPF de 6 dígitos (formato comparável)")
csv.field_size_limit(10**9); por = collections.defaultdict(set)
with open(R / "fontes" / "contratos_nov2025.csv", encoding="utf-8", errors="replace", newline="") as f:
    rd = csv.reader(f); next(rd)
    for x in rd:
        if len(x) == 7 and x[2] in c.STATUS and re.fullmatch(r"\*{3}\d{6}\*{3}", x[4] or ""): por[c.norm(x[3])].add(x[4])
h = sum(1 for v in por.values() if len(v) > 1); n = sum(len(v) for v in por.values())
print(f"  nomes com CPF de 6 dígitos: {len(por)}; com 2+ CPFs distintos: {h}; pessoas: {n}; prob. de coincidência de nome novo ~ {100*2*h/n:.2f}%")
print(f"  -> em 473 'sem contrato' observados, os verdadeiros seriam ~{473/(1-2*h/n):.0f}")

print("== 2. Nomes repetidos na lista de 2025: mesma pessoa ou homônimo? efeito em A65")
g = collections.defaultdict(list)
for x in L25: g[x["nome"]].append(x)
rep = {nm: v for nm, v in g.items() if len(v) > 1}
mesma = sum(1 for v in rep.values() if len({(x["cpf_meio"], x["nasc"]) for x in v}) == 1)
print(f"  nomes repetidos: {len(rep)}; mesma pessoa (CPF e nascimento iguais): {m(mesma)}; pessoas distintas: {m(len(rep) - mesma)}")
def f25(nm): return min(kn[nm], key=lambda k: k["urna"])["faixa"] if nm in kn else "?"
ef = collections.Counter()
for nm, v in rep.items():
    if 0 < no[nm] < len(v): ef[f25(nm)] += len(v) - no[nm]
print("  linhas de 2025 contadas como 'seguem' em A65 sem linha correspondente na oficial, por faixa:", {k: m(v) for k, v in ef.items()})

print("== 3. Lista 2025 fora do caderno por nome exato: há par no caderno pelo dia/mês de nascimento?")
kdd = collections.defaultdict(list)
for k in K:
    if k["ddmm"]: kdd[(int(k["ddmm"][0]), int(k["ddmm"][1]))].append(" ".join(k["tok"]))
fora = [x for x in L25 if x["nome"] not in kn]
d = collections.Counter()
for x in fora:
    best = max((fuzz.token_set_ratio(" ".join(x["tok"]), s) for s in kdd.get((x["nasc"].day, x["nasc"].month), [])), default=0) if x["nasc"] else 0
    d[">=90" if best >= 90 else "70-89" if best >= 70 else "50-69" if best >= 50 else "<50"] += 1
print(f"  {len(fora)} fora; melhor semelhança com alguém do caderno nascido no mesmo dia/mês:", {k: m(v) for k, v in sorted(d.items())})

print("== 4. A66: integrantes eletivos das chapas não localizados na oficial")
try:
    import chapas_2026 as ch
    nomes = list(no); toks = {}
    for x in LO: toks.setdefault(x["nome"], " ".join(x["tok"]))
    strs = [toks[nm] for nm in nomes]
    casa = ch.Casador(LO)
    for k in ("10", "20"):
        pes = {}
        for r in ch.relacao_2026(R / "fontes" / f"chapa{k}_2026.pdf"):
            if r["tipo"] != "nato": pes.setdefault(r["nome"], r)
        modo = collections.Counter(); dist = collections.Counter(); exato = 0
        for nm, r in pes.items():
            a, md = casa.acha(nm, r["tok"]); modo[md or "nao"] += 1
            if nm in no: exato += 1
            if not a:
                s = " ".join(r["tok"])
                b1 = process.extractOne(s, strs, scorer=fuzz.token_set_ratio); b2 = process.extractOne(s, strs, scorer=fuzz.ratio)
                sc = max(b1[1] if b1 else 0, b2[1] if b2 else 0)
                dist[">=90 (provável grafia)" if sc >= 90 else "80-89 (duvidoso)" if sc >= 80 else "<80 (sem par)"] += 1
        print(f"  chapa {k}: eletivos {len(pes)}; nome exato {exato}; modos do casador do repo {dict((a, m(b)) for a, b in modo.items())}")
        print(f"     não localizados, melhor semelhança independente (rapidfuzz) na oficial: { {a: m(b) for a, b in dist.items()} }")
except Exception as e:
    print("  não rodou:", type(e).__name__)
