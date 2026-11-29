"""Frente 10: numeros do painel e do dossie que test_publicacao.py nao cobre, conferidos um a um contra dados/.
Cada linha: OK, DIVERGE (valor diferente de dados/) ou 04/11 (numero da listagem preliminar ainda em uso)."""
from __future__ import annotations
import csv, html, json, re
from pathlib import Path
RAIZ = Path(__file__).resolve().parents[2]; D = RAIZ / "dados"
j = lambda n: json.loads((D / n).read_text(encoding="utf-8"))
lo, cr, cmp_, iso, ise, mod = j("lista_oficial_2026.json"), j("cruzamentos.json"), j("comparacao_listas.json"), j("isentos_oficial.json"), j("isentos.json"), j("modelo.json")
P = (RAIZ / "painel" / "index.html").read_text(encoding="utf-8")
i, k = P.index("const AF="), P.index("const rd="); PS = P[:i] + P[k:]
T = html.unescape(re.sub(r"<[^>]+>", " ", PS)); T = re.sub(r"\s+", " ", T)
sl = lambda n: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", (RAIZ / "dossie" / "project" / "slides" / f"{n}.html").read_text(encoding="utf-8"))))
br = lambda n: f"{n:,}".replace(",", ".")
out = []
def tem(onde, txt, rot, estado="OK"):
    out.append((estado if txt in onde else "AUSENTE", rot, txt))
L = lo["lista_oficial"]; S = L["por_situacao_na_base"]; O = L["por_origem"]
par = lambda f: S[f]["inadimplente"] + S[f]["encerrado"]
pag = {k_: S["C"][k_] + S["P"][k_] for k_ in S["C"]}
# painel, aba Quadro
tem(PS, f"pag:{{t:{L['por_faixa']['C'] + L['por_faixa']['P']},v:[{pag['ativo']},{pag['inadimplente'] + pag['encerrado']},{pag['sem_contrato']}]}}", "painel G pagantes = dados")
for f, n in (("C", "con"), ("P", "pat"), ("I", "ise")):
    tem(PS, f"{n}:{{t:{L['por_faixa'][f]},v:[{S[f]['ativo']},{par(f)},{S[f]['sem_contrato']}]}}", f"painel G {n} = dados")
sem_ativo = sum(L["por_faixa"][f] - S[f]["ativo"] for f in "CP"); tot_pag = L["por_faixa"]["C"] + L["por_faixa"]["P"]
tem(T, f"{br(sem_ativo)} pagantes sem plano ativo um ano atrás ({round(100 * sem_ativo / tot_pag)}%)", "painel Quadro: pagantes sem plano ativo")
tem(T, f"{pag['sem_contrato']} pagantes sem nenhum contrato", "painel Quadro: pagantes sem contrato")
d25 = lo["de_2025_para_oficial"]
tem(PS, "[" + ",".join(f"['{f}',{d25[f]['seguem']},{d25[f]['sairam']}]" for f in "CPI") + "]", "painel Quadro: 2025 -> oficial")
n = L["nem_2024_nem_2025_por_situacao_na_base"]["C"]
tem(T, f"{O['C']['nem_2024_nem_2025']} Contribuintes de agora não estão no caderno de 2024 nem na lista de 2025. Na base de 29/11/2025, {n['sem_contrato']} deles não têm contrato, {n['inadimplente'] + n['encerrado']} só têm plano parado e {n['ativo']} têm plano ativo", "painel Quadro: origem dos Contribuintes")
tem(T, "Dois conselhos: quem segue apto na listagem de 04/11", "painel Quadro: conselhos rotulados como 04/11")
tem(PS, f"['Nov/2026',{tot_pag},{L['por_faixa']['I']}]", "painel Quadro: composicao 2026")
# painel, aba Tese
tem(PS, f"[[162,7341],[0,2084],[{S['C']['sem_contrato']},{L['por_faixa']['C']}]]", "painel Tese CM Contribuintes")
tem(PS, f"[[60,2889],[0,1082],[{S['P']['sem_contrato']},{L['por_faixa']['P']}]]", "painel Tese CM Patrimoniais")
tem(PS, f"[[29,3305],[0,2996],[{S['I']['sem_contrato']},{L['por_faixa']['I']}]]", "painel Tese CM Isentos")
c = iso["nomes_novos_por_classe"]
tem(PS, f"IN=[{c['titulo_isento_na_base']},{c['so_contrato_pagante']},{c['sem_contrato']}]", "painel Tese: 193 por classe")
tem(T, f"{iso['sem_titulo_isento_na_base']} não tinham título isento na base de 29/11/2025. Piso de {iso['sem_titulo_isento_na_base'] - iso['sem_titulo_com_vizinho_aproximado']}", "painel Tese: 153 e piso")
p = iso["fluxo_2025_2026"]
tem(T, f"Dos {br(p['participacao']['2026']['isentos'])} Isentos de agora, {br(p['isentos_2026_ja_isentos_em_2025'])} já eram Isentos na lista de 2025. Entraram {p['entraram']} e saíram {p['sairam']}", "painel Tese: fluxo de Isentos")
tem(T, f"A lista cresceu {lo['documento']['linhas'] - 6163} nomes", "painel Tese: crescimento em 'nomes' (e diferenca de LINHAS)")
tem(T, f"{lo['ativos_nov2025']['C']['na_2025_e_fora_da_oficial']} Contribuintes que pagavam em nov/2025", "painel Tese: 959 com o verbo 'pagavam'")
tem(T, "Em 2025, 556 dos 1.685 votos foram em separado", "painel Tese: 556 de 1.685 (A10 diz 1683)")
tem(sl("canal"), "556 de 1.683", "dossie canal: 556 de 1.683 (painel diz 1.685)")
# desatualizados
tem(PS, "['12/12/2026',6778,null,'Listagem preliminar de 04/11','']", "painel Retrospecto: 2026 = 6.778", "04/11")
tem(T, "895 Contribuintes da listagem não estão no caderno de 2024 nem na lista de 2025; 489 deles não têm contrato", "painel Pedidos, grupo A: 895 e 489", "04/11")
tem(T, "150 titulares de 2026 não tinham título isento na base", "painel Pedidos, grupo B: 150", "04/11")
tem(T, "É o que confere os 895 Contribuintes", "painel Pedidos, pedido 1: 895", "04/11")
tem(T, "2026 | Isento | 3.365" if False else "3.365", "painel: 3.365 em algum lugar", "04/11")
tem(T, "em 14/11 a Comissão ainda analisava os dois registros", "painel Dados: 'o deferimento das chapas' ainda em aberto (A51: deferidas em 25/11)", "VENCIDO")
ped = (RAIZ / "docs" / "pedidos.md").read_text(encoding="utf-8")
tem(ped, "895 Contribuintes da listagem", "docs/pedidos.md: 895", "04/11"); tem(ped, "150 titulares de 2026", "docs/pedidos.md: 150", "04/11"); tem(ped, "Versão de 16/11/2026", "docs/pedidos.md: versao de 16/11", "04/11")
for arq in ("isentos.html", "projecao.html", "listagem.html"):
    t = (RAIZ / "dossie" / "slides" / arq).read_text(encoding="utf-8")
    out.append(("04/11" if ("3.365" in t or "49,6%" in t) else "OK", f"dossie/slides/{arq} (pasta antiga, fora do teste)", "3.365 ou 49,6%"))
# tabelas da aba Dados
for nome in ("aptos_por_lista_e_faixa", "isentos_participacao", "isentos_categorias", "isentos_titular_novo", "origem_aptos_2026", "novos_2026_situacao_na_base", "fluxo_2025_2026"):
    out.append(("04/11", f"dados/csv/{nome}.csv e aba Dados: '2026' e a listagem de 04/11, sem rotulo", "gerado de comparacao_listas.json, fluxo_2025_2026.json ou isentos.json"))
# dossie
U = {}
for r in csv.DictReader(open(D / "apuracao_urnas.csv", encoding="utf-8")):
    if r["votos"] != "": U.setdefault(r["eleicao"], {}).setdefault(int(r["urna"]), {})[r["candidato"]] = int(r["votos"])
tot = lambda a, us: sum(sum(U[a][u].values()) for u in us)
s = sl("separado")
tem(s, f"{tot('2024', [9])} de {br(tot('2024', range(9, 19)))}", "dossie separado: 2024 urna 9 sobre Contribuintes"); tem(s, f"{tot('2025', [9])} de {tot('2025', range(9, 19))}", "dossie separado: 2025")
mx = max(tot("2025", [u]) for u in range(10, 19)); tem(s, f"recebeu {mx}; as nove, {round(tot('2025', range(10, 19)) / 9)} em média", "dossie separado: maior urna e media")
ch = lambda u, k_: sum(v for c_, v in U["2025"][u].items() if c_.startswith(k_))
for k_, rot in (("Chapa 20", "Chapa 20"), ("Chapa 30", "Chapa 30"), ("Chapa 10", "Chapa 10")):
    a = sum(ch(u, k_) for u in range(10, 19)); b = ch(9, k_)
    tem(s, f"{a} · {100 * a / 515:.1f}".replace(".", ",") + f"% {b} · " + f"{100 * b / 251:.1f}".replace(".", ",") + "%", f"dossie separado: {rot} na lista e na urna 9")
tem(s, f"a Chapa 30 fez {ch(3, 'Chapa 30')} e a Chapa 20, {ch(3, 'Chapa 20')}", "dossie separado: urna 3")
ls = sl("listagem")
for f, rot in (("C", "Contribuintes"), ("P", "Patrimoniais"), ("I", "Isentos")):
    tem(ls, f"{100 * S[f]['sem_contrato'] / L['por_faixa'][f]:.1f}".replace(".", ",") + f"% · {S[f]['sem_contrato']} de {br(L['por_faixa'][f])}", f"dossie listagem: {rot} 2026")
ss = sl("isentos")
tem(ss, f"{iso['sem_titulo_isento_na_base']} títulos isentos com titular novo desde 29/11/2025", "dossie isentos: titulo afirma 'titular novo desde 29/11/2025'")
tem(ss, f"{c['titulo_isento_na_base']} já tinham título isento · {c['so_contrato_pagante']} só contrato pagante · {c['sem_contrato']} sem nenhum contrato", "dossie isentos: classes")
tem(ss, "Isentos são 50,4% da lista. Eram 48,6% em 2025 e 24,4% em 2024", "dossie isentos: participacao (2024 e 2025 em linhas, 2026 em pessoas)")
tem(sl("numeros"), f"0 → {S['C']['sem_contrato']}", "dossie numeros: 0 -> 473")
tem(sl("fornecedores"), f"{br(d25['C']['sairam'])} dos 2.084 Contribuintes aptos em 2025 fora da lista oficial, e {O['C']['nem_2024_nem_2025']} Contribuintes de agora fora do caderno de 2024 e da lista de 2025", "dossie fornecedores: 1.212 e 848")
tem(sl("testes"), f"{S['C']['sem_contrato']} Contribuintes, {S['P']['sem_contrato']} Patrimoniais e {S['I']['sem_contrato']} Isentos sem registro", "dossie testes: sem registro por faixa")
el = len({(r["eleicao"], r["data"]) for r in csv.DictReader(open(D / "apuracao_urnas.csv", encoding="utf-8"))})
tem(sl("metodo"), f"{el} eleições, de 2021 a 2025", "dossie metodo: numero de eleicoes na apuracao")
tem(sl("virada"), "250 votos de Contribuinte baixam a folga para", "dossie virada: 250 votos em separado (2025 teve 251)")
for e, rot, txt in out: print(f"{e:8} | {rot} | {txt[:150]}")
print("resumo:", {k_: sum(1 for e, *_ in out if e == k_) for k_ in sorted({e for e, *_ in out})})
