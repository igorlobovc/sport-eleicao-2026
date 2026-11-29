"""Frente 10: identidades de soma sobre dados/ (nao precisa de fontes/). Imprime OK/FALHA por identidade.
'menos de 5' e tratado como intervalo [1, 4]."""
from __future__ import annotations
import csv, json, re
from pathlib import Path
RAIZ = Path(__file__).resolve().parents[2]; D = RAIZ / "dados"
j = lambda n: json.loads((D / n).read_text(encoding="utf-8"))
lo, cr, cmp_, fl, ise, iso, mod = j("lista_oficial_2026.json"), j("cruzamentos.json"), j("comparacao_listas.json"), j("fluxo_2025_2026.json"), j("isentos.json"), j("isentos_oficial.json"), j("modelo.json")
res = []
def iv(x): return (1, 4) if x == "menos de 5" else (x, x)
def soma(xs):
    a = [iv(x) for x in xs]; return (sum(p[0] for p in a), sum(p[1] for p in a))
def ident(nome, partes, total):
    lo_, hi = soma(partes); t = iv(total)
    ok = lo_ <= t[1] and hi >= t[0]
    res.append((ok, nome, f"{lo_}" if lo_ == hi else f"[{lo_}, {hi}]", total))
L = lo["lista_oficial"]; doc = lo["documento"]; mv = lo["de_0411_para_2711"]
ident("oficial: categorias = linhas", doc["por_categoria"].values(), doc["linhas"])
ident("oficial: faixas = total", L["por_faixa"].values(), L["total"])
ident("oficial: 4 categorias isentas = Isentos", [doc["por_categoria"][k] for k in ("BENEMÉRITO", "SUBSCRITOR", "REMIDO", "PROPRIETÁRIO")], L["por_faixa"]["I"])
for f in "CPI":
    ident(f"oficial {f}: origem = faixa", L["por_origem"][f].values(), L["por_faixa"][f])
    ident(f"oficial {f}: situacao = faixa", L["por_situacao_na_base"][f].values(), L["por_faixa"][f])
    ident(f"oficial {f}: novos por situacao = origem 'nenhum'", L["nem_2024_nem_2025_por_situacao_na_base"][f].values(), L["por_origem"][f]["nem_2024_nem_2025"])
    for k in ("linhas_a_menos", "sairam", "entraram"):
        ident(f"04/11->27/11 {k} {f}: origem = faixa", mv[k]["por_origem"][f].values(), mv[k]["por_faixa"][f])
        ident(f"04/11->27/11 {k} {f}: situacao = faixa", mv[k]["por_situacao_na_base"][f].values(), mv[k]["por_faixa"][f])
    ident(f"04/11->27/11 {f}: sairam + repetidas = linhas a menos", [mv["sairam"]["por_faixa"][f], mv["linhas_repetidas_retiradas"][f]], mv["linhas_a_menos"]["por_faixa"][f])
    f0411 = next(r["n"] for r in [dict(n=cr["listagem_2026"]["por_faixa"][f])])
    a, b = iv(mv["linhas_a_menos"]["por_faixa"][f]), iv(mv["entraram"]["por_faixa"][f])
    res.append((f0411 - a[1] + b[0] <= L["por_faixa"][f] <= f0411 - a[0] + b[1], f"04/11->27/11 {f}: 04/11 - a menos + a mais = oficial", f"[{f0411 - a[1] + b[0]}, {f0411 - a[0] + b[1]}]", L["por_faixa"][f]))
    ident(f"2025->oficial {f}: seguem + sairam = aptos 2025", lo["de_2025_para_oficial"][f].values(), cr["aptos_2025"]["por_faixa"][f])
    ident(f"sensibilidade {f}: exato - vizinho = piso", [lo["sensibilidade_nome"][f]["piso"], lo["sensibilidade_nome"][f]["com_vizinho_aproximado"]], lo["sensibilidade_nome"][f]["sem_contrato_exato"])
    ident(f"sensibilidade {f}: exato = situacao sem_contrato", [lo["sensibilidade_nome"][f]["sem_contrato_exato"]], L["por_situacao_na_base"][f]["sem_contrato"])
    ident(f"ativos nov/2025 {f}: nomes iguais nos dois JSON", [lo["ativos_nov2025"][f]["nomes"]], cr["ativos_nov2025"][f]["nomes"])
    ident(f"04/11 {f}: situacao = faixa", [r["n"] for r in cr["listagem_2026"]["faixa_situacao"] if r["faixa"] == f], cr["listagem_2026"]["por_faixa"][f])
    ident(f"04/11 {f}: historico x situacao = faixa", [r["n"] for r in cr["listagem_2026"]["faixa_historico_situacao"] if r["faixa"] == f], cr["listagem_2026"]["por_faixa"][f])
    ident(f"04/11 {f}: origem (fluxo.json) = faixa", fl["aptos_2026_por_origem"][f].values(), cr["listagem_2026"]["por_faixa"][f])
    ident(f"04/11 {f}: novos por situacao = origem 'nenhum'", fl["nem_2024_nem_2025_por_situacao_na_base"][f].values(), fl["aptos_2026_por_origem"][f]["nem_2024_nem_2025"])
    ident(f"2025->04/11 {f}: seguem + sairam = aptos 2025", fl["aptos_2025"][f].values(), cr["aptos_2025"]["por_faixa"][f])
    for a_ in ("2024", "2025", "2026"):
        pass
    ident(f"comparacao 2026 {f}: aptos = 04/11", [cmp_["2026"]["por_faixa"][f]["aptos"]], cr["listagem_2026"]["por_faixa"][f])
    ident(f"comparacao 2024 {f}: aptos = caderno", [cmp_["2024"]["por_faixa"][f]["aptos"]], cr["aptos_2024"]["por_faixa"][f])
    s0 = next(r["n"] for r in cr["listagem_2026"]["faixa_situacao"] if r["faixa"] == f and r["situacao"] == "sem_contrato")
    x, y = iv(mv["linhas_a_menos"]["por_situacao_na_base"][f]["sem_contrato"]), iv(mv["entraram"]["por_situacao_na_base"][f]["sem_contrato"])
    alvo = L["por_situacao_na_base"][f]["sem_contrato"]
    res.append((s0 - x[1] + y[0] <= alvo <= s0 - x[0] + y[1], f"04/11->27/11 {f}: sem_contrato 04/11 - sairam + entraram = sem_contrato oficial", f"[{s0 - x[1] + y[0]}, {s0 - x[0] + y[1]}]", alvo))
ident("04/11->27/11: listagem - a menos + a mais = oficial", [mv["lista_oficial"], mv["linhas_a_menos"]["total"]], mv["listagem_0411"] + mv["entraram"]["total"])
ident("04/11->27/11: permanecem + a menos = listagem", [mv["permanecem"], mv["linhas_a_menos"]["total"]], mv["listagem_0411"])
ident("04/11->27/11: permanecem + entraram = oficial", [mv["permanecem"], mv["entraram"]["total"]], mv["lista_oficial"])
ident("04/11->27/11: sairam + repetidas = linhas a menos (total)", [mv["sairam"]["total"], sum(mv["linhas_repetidas_retiradas"].values())], mv["linhas_a_menos"]["total"])
ident("nomes distintos: 04/11 - sairam + entraram = oficial", [mv["nomes_distintos"]["lista_oficial"], mv["sairam"]["total"]], mv["nomes_distintos"]["listagem_0411"] + mv["entraram"]["total"])
ident("linhas - nomes repetidos = nomes distintos (04/11; so vale se cada repetido tem 2 linhas)", [mv["nomes_distintos"]["listagem_0411"], mv["nomes_distintos"]["repetidos_0411"]], mv["listagem_0411"])
ident("aptos 2025: faixas = 6163", cr["aptos_2025"]["por_faixa"].values(), cr["listas"]["lista_2025"]["linhas"])
ident("aptos 2024: urnas = 13535", cr["aptos_2024"]["por_urna"].values(), cr["listas"]["caderno_2024"]["linhas"])
ident("aptos 2024: faixas = 13535", cr["aptos_2024"]["por_faixa"].values(), cr["listas"]["caderno_2024"]["linhas"])
ident("base: status = linhas", cr["listas"]["base_contratos"]["por_status"].values(), cr["listas"]["base_contratos"]["linhas"])
for a_ in ("2024", "2025", "2026"):
    ident(f"comparacao {a_}: faixas = total", [v["aptos"] for v in cmp_[a_]["por_faixa"].values()], cmp_[a_]["total"])
    ident(f"comparacao {a_}: sem contrato por faixa = total", [v["sem_contrato"] for v in cmp_[a_]["por_faixa"].values()], cmp_[a_]["sem_contrato"])
for rot, I in (("isentos 04/11", ise), ("isentos oficial", iso)):
    p = I["fluxo_2025_2026"]; n26 = p["participacao"]["2026"]["isentos"]
    ident(f"{rot}: categorias 2026 = Isentos", I["categorias_2026"].values(), n26)
    ident(f"{rot}: categorias 2024 = Isentos 2024", I["categorias_2024"].values(), p["participacao"]["2024"]["isentos"])
    ident(f"{rot}: classes = nomes novos", I["nomes_novos_por_classe"].values(), I["nomes_novos_2026"])
    ident(f"{rot}: sem titulo por categoria = sem titulo", I["sem_titulo_por_categoria"].values(), I["sem_titulo_isento_na_base"])
    ident(f"{rot}: ja isentos + entraram = Isentos 2026", [p["isentos_2026_ja_isentos_em_2025"], p["entraram"]], n26)
    ident(f"{rot}: origem dos que entraram = entraram", p["entraram_por_origem"].values(), p["entraram"])
    ident(f"{rot}: Isentos 2025 + entraram - sairam = Isentos 2026  <- estoque em linhas, fluxo em nomes", [p["participacao"]["2025"]["isentos"], p["entraram"]], n26 + p["sairam"])
    ident(f"{rot}: ja isentos + sairam = Isentos 2025  <- idem", [p["isentos_2026_ja_isentos_em_2025"], p["sairam"]], p["participacao"]["2025"]["isentos"])
ident("chapa10: na lista + fora = eletivos", [lo["chapas_2026"]["chapa10"]["na_lista_oficial"], lo["chapas_2026"]["chapa10"]["fora_da_lista_oficial"]], lo["chapas_2026"]["chapa10"]["eletivos"])
ident("chapa20: na lista + fora = eletivos", [lo["chapas_2026"]["chapa20"]["na_lista_oficial"], lo["chapas_2026"]["chapa20"]["fora_da_lista_oficial"]], lo["chapas_2026"]["chapa20"]["eletivos"])
for k in ("chapa10", "chapa20"): ident(f"{k}: faixas = na lista", lo["chapas_2026"][k]["faixa_na_lista_oficial"].values(), lo["chapas_2026"][k]["na_lista_oficial"])
# apuracao
V = {}
for r in csv.DictReader(open(D / "apuracao_urnas.csv", encoding="utf-8")):
    if r["votos"] != "": V.setdefault(r["eleicao"], {}).setdefault(int(r["urna"]), {})[r["candidato"]] = int(r["votos"])
t25 = sum(sum(u.values()) for u in V["2025"].values()); s25 = sum(sum(V["2025"][u].values()) for u in (3, 9))
ident("2025: soma das urnas = 1683 (Ata, A10 e A35)", [t25], 1683)
ident("2025: lista + separado = 1685", [t25 - s25, s25], 1685)
ident("2024: soma das urnas = 2168", [sum(sum(u.values()) for u in V["2024"].values())], 2168)
c = mod["lista_oficial"]["projecao"]["central"]
res.append((abs(c["oposicao"] - c["situacao"] - c["saldo"]) < .11, "modelo oficial: oposicao - situacao = saldo", round(c["oposicao"] - c["situacao"], 1), c["saldo"]))
# mascaras que a subtracao desfaz
des = []
for f in "CPI":
    for k in ("sairam", "entraram"):
        if mv[k]["por_faixa"][f] == "menos de 5": des.append(f"{k}.por_faixa.{f} = total - outras faixas")
if mv["nomes_distintos"]["repetidos_oficial"] == "menos de 5": des.append("nomes_distintos.repetidos_oficial = linhas - nomes distintos")
if cmp_["2025"]["sem_contrato"] == "menos de 5": des.append("comparacao 2025 sem_contrato = 6163 - 6162 (validacao_do_metodo.csv)")
ruins = [r for r in res if not r[0]]
print(f"identidades testadas: {len(res)} | fecham: {len(res) - len(ruins)} | nao fecham: {len(ruins)}")
for ok, nome, a, b in ruins: print("  FALHA:", nome, "| partes:", a, "| total:", b)
print("celulas 'menos de 5' que se recuperam por subtracao de numeros publicados no mesmo arquivo:", len(des))
for d_ in des: print("  ", d_)
def pequenos(o):
    if isinstance(o, dict): return sum(pequenos(v) for v in o.values())
    if isinstance(o, list): return sum(pequenos(v) for v in o)
    return int(isinstance(o, int) and not isinstance(o, bool) and 0 < o < 5)
print("JSON de dados/ fora do teste test_dados_sem_contagem_abaixo_de_cinco (so cobre 3) e inteiros de 1 a 4 em cada um (podem nao ser pessoas):",
      {p.name: pequenos(json.loads(p.read_text(encoding='utf-8'))) for p in sorted(D.glob('*.json')) if p.name not in ('cruzamentos.json', 'isentos.json', 'comparacao_listas.json')})
