"""Mapa dos ativos da base de 29/11/2025 nas listas (2025, 04/11/2026, 27/11/2026). Só contagens; 1 a 4 vira 'menos de 5'.
Usa src/carregar.py apenas para ler os arquivos; as contagens são refeitas aqui."""
import sys, collections, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
import carregar as c
m = lambda n: "menos de 5" if 0 < n < 5 else n
B, L25, L26, LO = c.base_contratos(), c.lista_2025(), c.listagem_2026(), c.lista_oficial_2026()
n25 = {x["nome"] for x in L25}; n26 = {x["nome"] for x in L26}; no = {x["nome"] for x in LO}
fo = {}
for x in LO: fo.setdefault(x["nome"], x["faixa"])
fx_ativo = collections.defaultdict(set)   # nome -> faixas com contrato ativo
status = collections.Counter()
for b in B:
    status[(b["faixa"] or "sem faixa", b["status"] or "(situação vazia)")] += 1
    if b["ativo"]: fx_ativo[b["nome"]].add(b["faixa"] or "sem faixa")
out = {}
out["base_linhas"] = len(B); out["base_nomes"] = len({b["nome"] for b in B})
out["linhas_por_faixa_e_status"] = {f"{f}|{s}": m(n) for (f, s), n in sorted(status.items())}
out["nomes_com_contrato_ativo"] = len(fx_ativo)
out["ativos_em_mais_de_uma_faixa"] = m(sum(1 for v in fx_ativo.values() if len(v) > 1))
out["ativos_sem_faixa_reconhecida"] = m(sum(1 for v in fx_ativo.values() if v == {"sem faixa"}))
pres = collections.Counter()
for n, fs in fx_ativo.items():
    for f in fs:
        pres[(f, n in n25, n in n26, n in no)] += 1
out["ativo_por_faixa_da_base x (lista_2025, listagem_0411, oficial_2711)"] = {f"{f}|{'S' if a else 'N'}{'S' if b else 'N'}{'S' if d else 'N'}": m(n) for (f, a, b, d), n in sorted(pres.items())}
cruz = collections.Counter()
for n, fs in fx_ativo.items():
    if n in no:
        for f in fs: cruz[(f, fo[n])] += 1
out["ativo: faixa na base x faixa na lista oficial"] = {f"{a}>{b}": m(n) for (a, b), n in sorted(cruz.items())}
# lado da lista: linhas da oficial cujo nome tem contrato ativo, por faixa da lista
out["linhas_da_oficial_com_nome_ativo_por_faixa_da_lista"] = dict(collections.Counter(x["faixa"] for x in LO if x["nome"] in fx_ativo))
out["nomes_da_oficial_com_contrato_ativo"] = len(no & set(fx_ativo))
print(json.dumps(out, ensure_ascii=False, indent=1))
