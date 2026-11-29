"""Complemento: quebra de cobertura em dez/2023 e homônimos de 2025. Só contagens (1 a 4 vira '<5'). Lê com src/carregar.py."""
import sys, collections
from datetime import date
from pathlib import Path
R = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R / "src"))
import carregar as c
def m(n): return "<5" if isinstance(n, int) and 0 < n < 5 else n
B, K, L25, LO = c.base_contratos(), c.caderno_2024(), c.lista_2025(), c.lista_oficial_2026()
bn = {b["nome"] for b in B}; no = collections.Counter(x["nome"] for x in LO); n25 = {x["nome"] for x in L25}
kn = collections.defaultdict(list)
for k in K: kn[k["nome"]].append(k)
print("== cobertura da base por janela de admissão (todas as faixas do caderno)")
for a, b_, r in ((date(2023,9,1), date(2023,9,30), "set/2023"), (date(2023,10,1), date(2023,10,31), "out/2023"), (date(2023,11,1), date(2023,11,15), "1-15/nov"), (date(2023,11,16), date(2023,11,30), "16-30/nov"), (date(2023,12,1), date(2023,12,16), "1-16/dez")):
    for fx in ("C", "PI"):
        X = [k for k in K if k["adm"] and a <= k["adm"] <= b_ and k["faixa"] in fx]
        if X: print(f"  {r} [{fx}]: {m(len(X))} admitidos; fora da base {m(sum(1 for k in X if k['nome'] not in bn))}")
D = [k for k in K if k["adm"] and k["adm"] >= date(2023,12,1) and k["faixa"] == "C"]
print(f"  C admitidos em dez/2023: {len(D)}; na lista 2025: {m(sum(1 for k in D if k['nome'] in n25))}; na oficial: {m(sum(1 for k in D if k['nome'] in no))}; dias distintos de admissão: {len({k['adm'] for k in D})}")
print("== homônimos verdadeiros na lista de 2025 (nascimentos diferentes) e a contagem de saídas")
g = collections.defaultdict(list)
for x in L25: g[x["nome"]].append(x)
def f25(nm): return min(kn[nm], key=lambda k: k["urna"])["faixa"] if nm in kn else "?"
ex = collections.Counter()
for nm, v in g.items():
    if len(v) > 1 and len({x["nasc"] for x in v}) > 1 and 0 < no[nm] < len(v): ex[f25(nm)] += len(v) - no[nm]
print("  pessoas distintas de 2025 contadas como 'seguem' porque o homônimo está na oficial, por faixa:", {k: m(v) for k, v in ex.items()}, "total", sum(ex.values()))
