"""Listas de sócios de 2018 contra a lista oficial de 27/11/2026: quem já era sócio, em que categoria,
a idade dos Isentos pelo nascimento de 2018 e a linha de votante que traz a marca de falecido no nome. Grava dados/listas_2018.json.
Cruzamento por nome exato, como nos outros scripts. Não imprime nem grava dado pessoal.
Uso: python3 src/listas_2018.py"""
from __future__ import annotations
import collections, json, random, sys
from datetime import date
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import carregar as c
from aproximado import indice, vizinho
from isentos import CATS, categoria


def marcado(x) -> bool:
    return any(t.startswith("FALECID") or t == "OBITO" for t in x["tok"])


def sem_marca(x) -> tuple:
    """O nome até a marca: 'FULANO DE TAL (FALECIDO)' vira ('FULANO', 'DE', 'TAL')."""
    out = []
    for t in x["tok"]:
        if t.startswith("FALECID") or t == "OBITO": break
        out.append(t)
    return tuple(out)


def main() -> dict:
    S18, B, K, L25, L26, LO = c.socios_2018(), c.base_contratos(), c.caderno_2024(), c.lista_2025(), c.listagem_2026(), c.lista_oficial_2026()
    bruto = c.socios_2018(repetidas=True)
    em18 = collections.defaultdict(list)
    for s in S18: em18[s["nome"]].append(s)
    kn = collections.defaultdict(list); bn = collections.defaultdict(list)
    for k in K: kn[k["nome"]].append(k)
    for b in B: bn[b["nome"]].append(b)
    n25 = {x["nome"] for x in L25}
    idx18 = indice(S18)
    CORTE = max(s["adm"] for s in S18 if s["adm"])   # última admissão que as listas de 2018 trazem

    out: dict = dict(listas_2018=dict(
        arquivos={a: dict(linhas=sum(1 for s in bruto if s["arquivo"] == a), nomes_distintos=len({s["nome"] for s in bruto if s["arquivo"] == a}),
                             ultima_admissao=str(max(s["adm"] for s in bruto if s["arquivo"] == a and s["adm"]))) for a in c.ARQUIVOS_2018},
        linhas_sem_repetir_titulo=len(S18), nomes_distintos=len(em18),
        por_faixa={f: sum(1 for s in S18 if s["faixa"] == f) for f in "CPI"},
        isentos_por_categoria=dict(collections.Counter(categoria(s["cat"]) for s in S18 if s["faixa"] == "I")),
        ultima_admissao=str(CORTE), sem_data_de_admissao=sum(1 for s in S18 if not s["adm"])))

    # ---- controle: quanto as listas de 2018 pegam de quem o caderno de 2024 diz que já era sócio
    def cobertura(f):
        r = [k for k in K if k["faixa"] == f and k["adm"] and k["adm"] <= CORTE]
        return dict(no_caderno_2024_admitidos_ate_o_corte=len(r), com_o_nome_em_2018=sum(1 for k in r if k["nome"] in em18))
    out["controle_pelo_caderno_2024"] = {f: cobertura(f) for f in "CPI"}

    # ---- a lista oficial nas listas de 2018
    of = dict(por_faixa={f: dict(linhas=sum(1 for x in LO if x["faixa"] == f), com_o_nome_em_2018=sum(1 for x in LO if x["faixa"] == f and x["nome"] in em18)) for f in "CPI"})
    iso = [x for x in LO if x["faixa"] == "I"]

    def em_2018_como(x) -> str:
        v = em18.get(x["nome"])
        if not v: return "fora_das_listas_de_2018"
        cs = [s for s in v if s["faixa"] == "I"]
        return "ja_isento_em_2018" if cs else "so_como_pagante"

    def adm_no_caderno(x) -> str:
        v = [k["adm"] for k in kn.get(x["nome"], []) if k["adm"]]
        if not v: return "fora_do_caderno_2024"
        return "caderno_diz_admissao_ate_o_corte" if min(v) <= CORTE else "caderno_diz_admissao_depois_do_corte"
    como = collections.Counter((categoria(x["cat"]), em_2018_como(x)) for x in iso)
    linhas = lambda k: sum(n for (a, _), n in como.items() if a == k)
    of["isentos_por_categoria"] = {k: dict(linhas=linhas(k), com_o_nome_em_2018=linhas(k) - como[(k, "fora_das_listas_de_2018")], fora_das_listas_de_2018=como[(k, "fora_das_listas_de_2018")]) for _, k in CATS}
    # quem em 2018 só aparece como pagante: só as categorias com 5 ou mais, e sem total, para a contagem pequena não sair por subtração
    of["isentos_em_2018_so_como_pagante"] = {k: como[(k, "so_como_pagante")] for _, k in CATS if como[(k, "so_como_pagante")] >= 5}
    fora = [x for x in iso if x["nome"] not in em18]; dentro = [x for x in iso if x["nome"] in em18]
    random.seed(1); ctrl = random.sample(dentro, 1200)
    viz = sum(1 for x in fora if vizinho(x, idx18))
    of["isentos_fora_das_listas_de_2018"] = dict(
        linhas=len(fora), por_admissao_no_caderno_2024=dict(collections.Counter(adm_no_caderno(x) for x in fora)),
        por_categoria_e_admissao={k: dict(collections.Counter(adm_no_caderno(x) for x in fora if categoria(x["cat"]) == k)) for k in ("Remido", "Subscritor")},
        com_nome_parecido_em_2018=viz, sem_nome_parecido_em_2018=len(fora) - viz,
        taxa_de_nome_parecido_no_controle=round(sum(1 for x in ctrl if vizinho(x, idx18)) / len(ctrl), 4))

    # ---- Remidos fora de 2018 com admissão no caderno posterior ao corte: categoria fechada a sócio novo (Estatuto, art. 10)
    rem = [x for x in fora if categoria(x["cat"]) == "Remido" and adm_no_caderno(x) == "caderno_diz_admissao_depois_do_corte"]
    adm = lambda x: min(k["adm"] for k in kn[x["nome"]] if k["adm"])
    ano = collections.Counter(adm(x).year for x in rem)
    dia_pico = collections.Counter(k["adm"] for k in K if k["faixa"] == "I" and k["adm"] and k["adm"].year == 2021).most_common(1)[0]
    of["remidos_fora_de_2018_com_admissao_posterior"] = dict(
        n=len(rem), por_ano_de_admissao_no_caderno={"2018_a_2020": sum(ano[a] for a in (2018, 2019, 2020)), "2021": ano[2021], "2022": ano[2022], "2023": ano[2023]},
        no_dia_de_pico_de_2021=dict(dia=str(dia_pico[0]), admissoes_de_isentos_no_dia=dia_pico[1], remidos_do_grupo=sum(1 for x in rem if adm(x) == dia_pico[0])),
        na_lista_de_2025=sum(1 for x in rem if x["nome"] in n25),
        com_titulo_isento_na_base=sum(1 for x in rem if any(b["faixa"] == "I" for b in bn.get(x["nome"], []))),
        so_com_contrato_pagante_na_base=sum(1 for x in rem if bn.get(x["nome"]) and not any(b["faixa"] == "I" for b in bn[x["nome"]])))

    # ---- os grupos que o registro já mede (A64, A69): onde estavam em 2018
    i24 = {k["nome"] for k in K if k["faixa"] == "I"}
    novos = [x for x in iso if x["nome"] not in i24]
    sem_titulo = [x for x in novos if not any(b["faixa"] == "I" for b in bn.get(x["nome"], []))]
    def faixa25(nome):
        if nome in kn: return min(kn[nome], key=lambda k: k["urna"])["faixa"]
        v = [b for b in bn.get(nome, []) if b["faixa"]]
        return (([b for b in v if b["ativo"]] or v)[0]["faixa"]) if v else "sem"
    i25 = {x["nome"] for x in L25 if faixa25(x["nome"]) == "I"}
    entraram = {x["nome"] for x in iso} - i25
    grupo = lambda rs: dict(n=len(rs), **dict(collections.Counter(em_2018_como(x) for x in rs)))
    of["isentos_fora_dos_isentos_do_caderno_2024"] = grupo(novos)
    of["isentos_sem_titulo_isento_na_base"] = grupo(sem_titulo)
    nomes_iso = {}
    for x in iso: nomes_iso.setdefault(x["nome"], x)
    of["nomes_isentos_que_entraram_desde_2025"] = grupo([nomes_iso[n] for n in entraram])
    for f in "CP":
        fx = [x for x in LO if x["faixa"] == f]
        nv = [x for x in fx if x["nome"] not in n25 and x["nome"] not in kn]
        sc = [x for x in fx if x["nome"] not in bn]
        of[{"C": "contribuintes", "P": "patrimoniais"}[f]] = dict(
            fora_de_2024_e_2025=dict(n=len(nv), com_o_nome_em_2018=sum(1 for x in nv if x["nome"] in em18)),
            sem_contrato_na_base=dict(n=len(sc), com_o_nome_em_2018=sum(1 for x in sc if x["nome"] in em18)))
    out["lista_oficial_nas_listas_de_2018"] = of

    # ---- idade dos Isentos da lista oficial no dia da eleição, pelo nascimento das linhas de Isentos de 2018
    DIA = date(2026, 12, 12)
    idade = lambda d: DIA.year - d.year - ((DIA.month, DIA.day) < (d.month, d.day))
    nasc = collections.defaultdict(set)
    for s in S18:
        if s["faixa"] == "I" and s["nasc"]: nasc[s["nome"]].add(s["nasc"])
    um = [(x, next(iter(nasc[x["nome"]]))) for x in iso if len(nasc.get(x["nome"], ())) == 1]
    cem = [(x, d) for x, d in um if idade(d) >= 100]
    todos = [idade(next(iter(v))) for v in nasc.values() if len(v) == 1]
    out["idade_dos_isentos_da_oficial"] = dict(
        dia=str(DIA), linhas_de_isentos=len(iso), com_nascimento_unico_em_2018=len(um),
        com_mais_de_uma_data_em_2018=sum(1 for x in iso if len(nasc.get(x["nome"], ())) > 1),
        por_idade={"ate_89": sum(1 for _, d in um if idade(d) <= 89), "de_90_a_99": sum(1 for _, d in um if 90 <= idade(d) <= 99),
                   "de_100_a_109": sum(1 for _, d in um if 100 <= idade(d) <= 109), "110_ou_mais": sum(1 for _, d in um if idade(d) >= 110)},
        menos_de_18=sum(1 for _, d in um if idade(d) < 18),
        com_100_ou_mais=dict(n=len(cem), no_caderno_2024=sum(1 for x, _ in cem if x["nome"] in kn),
                             com_data_em_01_01=sum(1 for _, d in cem if (d.day, d.month) == (1, 1)), com_ano_1900=sum(1 for _, d in cem if d.year == 1900)),
        isentos_das_listas_de_2018=dict(nomes_com_nascimento_unico=len(todos), com_100_ou_mais=sum(1 for i in todos if i >= 100)))

    # ---- a marca de falecido escrita no nome
    listas = (("caderno_2024", K), ("lista_2025", L25), ("listagem_0411", L26), ("lista_oficial", LO))
    marc = {k: [x for x in L if marcado(x)] for k, L in listas}
    chaves = set().union(*({sem_marca(x) for x in v} for v in marc.values()))
    limpo_of = [x for x in LO if tuple(x["tok"]) in chaves]
    bm = [b for b in B if marcado(b)]
    nomes04, nomes_of = {x["nome"] for x in L26}, {x["nome"] for x in LO}
    out["marca_de_falecido_no_nome"] = dict(
        linhas_com_a_marca={k: len(v) for k, v in marc.items()},
        mesmas_linhas_em_2024_2025_e_0411={sem_marca(x) for x in marc["caderno_2024"]} == {sem_marca(x) for x in marc["lista_2025"]} == {sem_marca(x) for x in marc["listagem_0411"]},
        faixa_na_listagem_0411=dict(collections.Counter(x["faixa"] for x in marc["listagem_0411"])),
        mesmo_nome_sem_a_marca={k: sum(1 for x in L if tuple(x["tok"]) in chaves) for k, L in listas},
        na_oficial_com_a_mesma_categoria_de_0411=all(x["cat"] in {y["cat"] for y in marc["listagem_0411"]} for x in limpo_of) and bool(limpo_of),
        conta_como_saida_e_entrada_de_0411_para_2711=all(x["nome"] not in nomes_of for x in marc["listagem_0411"]) and all(x["nome"] not in nomes04 for x in limpo_of),
        nas_listas_de_2018=dict(linhas_com_a_marca=sum(1 for s in S18 if marcado(s)), das_que_estao_nas_listas_de_votantes=sum(1 for s in S18 if marcado(s) and sem_marca(s) in chaves),
                                mesmo_nome_sem_a_marca=sum(1 for s in S18 if tuple(s["tok"]) in chaves)),
        na_base_de_29_11_2025=dict(linhas_com_a_marca=len(bm), nomes_com_a_marca=len({sem_marca(b) for b in bm}),
                                   das_que_estao_nas_listas_de_votantes=sum(1 for b in bm if sem_marca(b) in chaves),
                                   dessas_com_titulo_isento_ativo=sum(1 for b in bm if sem_marca(b) in chaves and b["faixa"] == "I" and b["ativo"]),
                                   mesmo_nome_sem_a_marca=sum(1 for b in B if tuple(b["tok"]) in chaves)))
    (c.RAIZ / "dados" / "listas_2018.json").write_text(json.dumps(c.mascarar(out), ensure_ascii=False, indent=1), encoding="utf-8")
    return out


if __name__ == "__main__":
    print(json.dumps(c.mascarar(main()), ensure_ascii=False, indent=1))
