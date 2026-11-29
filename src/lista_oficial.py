"""Lista oficial de sócios aptos de 27/11/2026: o que mudou desde a listagem de 04/11, de onde vem cada apto
e como cada faixa aparece na base de contratos de 29/11/2025. Grava dados/lista_oficial_2026.json.
Mesmas regras de construir.py e fluxo.py. Não imprime nem grava dado pessoal.
Uso: python3 src/extrair_lista_oficial.py && python3 src/lista_oficial.py"""
from __future__ import annotations
import collections, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import carregar as c
from aproximado import indice, vizinho
from construir import situacao

ORIGENS = ("lista_2025", "so_caderno_2024", "nem_2024_nem_2025")
SITUACOES = ("ativo", "inadimplente", "encerrado", "sem_contrato")


def main() -> dict:
    B, K, L25, L26, LO = c.base_contratos(), c.caderno_2024(), c.lista_2025(), c.listagem_2026(), c.lista_oficial_2026()
    bn = collections.defaultdict(list); kn = collections.defaultdict(list)
    for b in B: bn[b["nome"]].append(b)
    for k in K: kn[k["nome"]].append(k)
    n25 = {x["nome"] for x in L25}

    def origem(nome): return "lista_2025" if nome in n25 else ("so_caderno_2024" if nome in kn else "nem_2024_nem_2025")
    def faixa25(nome):  # mesma regra de construir.py
        if nome in kn: return min(kn[nome], key=lambda k: k["urna"])["faixa"]
        v = [x for x in bn.get(nome, []) if x["faixa"]]
        return (([x for x in v if x["ativo"]] or v)[0]["faixa"]) if v else "sem"
    def quadro(regs):  # faixa x origem e faixa x situação na base
        o = collections.Counter((r["faixa"], origem(r["nome"])) for r in regs)
        s = collections.Counter((r["faixa"], situacao(bn.get(r["nome"], []))) for r in regs)
        return dict(total=len(regs), por_faixa={f: sum(1 for r in regs if r["faixa"] == f) for f in "CPI"},
                    por_origem={f: {k: o[(f, k)] for k in ORIGENS} for f in "CPI"},
                    por_situacao_na_base={f: {k: s[(f, k)] for k in SITUACOES} for f in "CPI"})

    cnt = collections.Counter(x["nome"] for x in LO)
    out: dict = dict(documento=dict(codigo="LAV-F1444BED5E", emissao="27/11/2026 19h23", base="pagamentos registrados até 25/11/2026",
                                    linhas=len(LO), nomes_distintos=len(cnt), nomes_repetidos=sum(1 for v in cnt.values() if v > 1),
                                    por_categoria=dict(collections.Counter(x["cat"] for x in LO))))
    out["lista_oficial"] = quadro(LO)
    novos = [r for r in LO if origem(r["nome"]) == "nem_2024_nem_2025"]
    out["lista_oficial"]["nem_2024_nem_2025_por_situacao_na_base"] = {f: {k: sum(1 for r in novos if r["faixa"] == f and situacao(bn.get(r["nome"], [])) == k) for k in SITUACOES} for f in "CPI"}

    # ---- 04/11 -> 27/11, por multiconjunto de nomes (homônimos contam uma vez cada)
    c26, co = collections.Counter(x["nome"] for x in L26), collections.Counter(x["nome"] for x in LO)
    def resto(L, outro):
        visto, r = collections.Counter(), []
        for x in L:
            visto[x["nome"]] += 1
            if visto[x["nome"]] > outro[x["nome"]]: r.append(x)
        return r
    saiu, entrou = resto(L26, co), resto(LO, c26)
    some = [x for x in saiu if co[x["nome"]] == 0]            # o nome não está mais na lista
    repet = [x for x in saiu if co[x["nome"]] > 0]            # o nome segue; caiu a linha repetida
    f26 = {}; fo = {}
    for x in L26: f26.setdefault(x["nome"], x["faixa"])
    for x in LO: fo.setdefault(x["nome"], x["faixa"])
    troca = collections.Counter((f26[n], fo[n]) for n in f26 if n in fo and f26[n] != fo[n])
    cat26 = {}; cato = {}
    for x in L26: cat26.setdefault(x["nome"], c.norm(x["cat"]))
    for x in LO: cato.setdefault(x["nome"], c.norm(x["cat"]))
    idx_e, idx_s = indice(entrou), indice(some)
    out["de_0411_para_2711"] = dict(
        listagem_0411=len(L26), lista_oficial=len(LO), permanecem=len(L26) - len(saiu),
        linhas_a_menos=quadro(saiu), sairam=quadro(some), entraram=quadro(entrou),
        linhas_repetidas_retiradas={f: sum(1 for x in repet if x["faixa"] == f) for f in "CPI"},
        nomes_distintos=dict(listagem_0411=len(c26), lista_oficial=len(co), repetidos_0411=sum(1 for v in c26.values() if v > 1), repetidos_oficial=sum(1 for v in co.values() if v > 1)),
        trocaram_de_faixa={f"{a}>{b}": n for (a, b), n in sorted(troca.items())},
        trocaram_de_categoria=sum(1 for n in cat26 if n in cato and cat26[n][:8] != cato[n][:8]),
        grafia=dict(sairam_com_par_parecido_entre_os_que_entraram=sum(1 for x in some if vizinho(x, idx_e)),
                    entraram_com_par_parecido_entre_os_que_sairam=sum(1 for x in entrou if vizinho(x, idx_s))))

    # ---- 2025 -> lista oficial
    no = set(co)
    sai25 = collections.Counter((faixa25(x["nome"]), x["nome"] in no) for x in L25)
    out["de_2025_para_oficial"] = {f: dict(seguem=sai25[(f, True)], sairam=sai25[(f, False)]) for f in "CPI"}
    atv = collections.defaultdict(set)
    for b in B:
        if b["ativo"] and b["faixa"]: atv[b["faixa"]].add(b["nome"])
    out["ativos_nov2025"] = {f: dict(nomes=len(atv[f]), na_lista_2025=len(atv[f] & n25), na_lista_oficial=len(atv[f] & no),
                                     na_2025_e_fora_da_oficial=len((atv[f] & n25) - no)) for f in "CPI"}

    # ---- sem contrato: quanto pode ser grafia (mesmo teste de construir.py, com grupo de controle)
    import random
    idx = indice(B); random.seed(1); sens = {}
    for f in "CPI":
        alvo = [x for x in LO if x["faixa"] == f and x["nome"] not in bn]
        ctrl = [x for x in LO if x["faixa"] == f and x["nome"] in bn]
        ctrl = random.sample(ctrl, min(1200, len(ctrl)))
        ra = sum(1 for x in alvo if vizinho(x, idx)) / len(alvo); rf = sum(1 for x in ctrl if vizinho(x, idx)) / len(ctrl)
        sens[f] = dict(sem_contrato_exato=len(alvo), com_vizinho_aproximado=round(ra * len(alvo)), taxa_no_controle=round(rf, 4),
                       piso=len(alvo) - round(ra * len(alvo)))
    out["sensibilidade_nome"] = sens

    # ---- auditoria de 28/11/2026 (revisoes/2026-11-28_claude-code_auditoria-matematica.md)
    # achados 8 e 9: a base só foi conferida contra admitidos até 16/12/2023; o que ela guarda de quem entrou depois?
    from datetime import date
    def fora_da_base(a, b):
        r = [k for k in K if k["faixa"] == "C" and k["adm"] and a <= k["adm"] <= b]
        return dict(admitidos=len(r), fora_da_base=sum(1 for k in r if k["nome"] not in bn))
    loC = [x for x in LO if x["faixa"] == "C"]
    dentro = [x for x in loC if origem(x["nome"]) != "nem_2024_nem_2025"]
    out["cobertura_pos_caderno"] = dict(
        ultima_admissao_no_caderno=str(max(k["adm"] for k in K if k["adm"])),
        contribuintes_do_caderno_admitidos_jan_a_nov_2023=fora_da_base(date(2023, 1, 1), date(2023, 11, 30)),
        contribuintes_do_caderno_admitidos_1_a_16_dez_2023=fora_da_base(date(2023, 12, 1), date(2023, 12, 16)),
        contribuintes_ativos_na_base=dict(nomes=len(atv["C"]), no_caderno_2024=len(atv["C"] & set(kn)), fora_do_caderno_2024=len(atv["C"] - set(kn))),
        sem_contrato_entre_contribuintes_da_oficial=dict(
            fora_de_2024_e_2025=dict(n=len(novos_c := [x for x in loC if origem(x["nome"]) == "nem_2024_nem_2025"]), sem_contrato=sum(1 for x in novos_c if x["nome"] not in bn)),
            no_caderno_ou_na_lista_2025=dict(n=len(dentro), sem_contrato=sum(1 for x in dentro if x["nome"] not in bn))))
    # achados 11 e 30: sem contrato por categoria; o Remido (categoria fechada a sócio novo) dá um teto para grafia + cobertura
    cats = collections.Counter(x["cat"] for x in LO); sem = collections.Counter(x["cat"] for x in LO if x["nome"] not in bn)
    out["sem_contrato_por_categoria"] = {k: dict(n=cats[k], sem_contrato=sem[k]) for k in cats}
    # achado 12: as linhas de nome repetido retiradas entre 04/11 e 27/11 eram a mesma pessoa?
    nomes_rep = sorted({x["nome"] for x in repet})
    cpf_isento = collections.defaultdict(set); cpf25 = collections.defaultdict(set); lin25 = collections.Counter(x["nome"] for x in L25)
    for b in B:
        if b["ativo"] and b["faixa"] == "I" and b["cpf_meio"]: cpf_isento[b["nome"]].add(b["cpf_meio"])
    for x in L25: cpf25[x["nome"]].add(x["cpf_meio"])
    out["nomes_repetidos_retirados"] = dict(
        nomes=len(nomes_rep),
        com_dois_ou_mais_cpfs_em_titulo_isento_ativo_na_base=sum(1 for n in nomes_rep if len(cpf_isento[n]) >= 2),
        em_duas_linhas_na_lista_2025=sum(1 for n in nomes_rep if lin25[n] >= 2),
        em_duas_linhas_na_lista_2025_com_cpfs_diferentes=sum(1 for n in nomes_rep if lin25[n] >= 2 and len(cpf25[n]) >= 2))
    # achados 2 e 4: 2025 -> oficial por linha (multiconjunto): quando só um de dois homônimos segue, o outro conta como saída
    c25f = collections.Counter((faixa25(x["nome"]), x["nome"]) for x in L25)
    out["de_2025_para_oficial_por_linha"] = {f: dict(linhas_2025=sum(v for (g, _), v in c25f.items() if g == f),
                                                    sairam=sum(max(0, v - co[n]) for (g, n), v in c25f.items() if g == f)) for f in "CPI"}
    out["linhas_e_nomes"] = {a: dict(linhas=len(L), nomes_distintos=len({x["nome"] for x in L})) for a, L in (("caderno_2024", K), ("lista_2025", L25), ("listagem_0411", L26), ("lista_oficial", LO))}

    # ---- chapas de 2026: integrantes eletivos localizados na lista oficial
    try:
        import chapas_2026 as ch
        F = c.FONTES; casa = ch.Casador(LO); chap = {}
        for k in ("10", "20"):
            pes = {}
            for r in ch.relacao_2026(F / f"chapa{k}_2026.pdf"):
                if r["tipo"] != "nato": pes.setdefault(r["nome"], r)
            ach = [casa.acha(n, r["tok"])[0] for n, r in pes.items()]
            fx = collections.Counter(fo[a] for a in ach if a)
            chap[f"chapa{k}"] = dict(eletivos=len(pes), na_lista_oficial=sum(1 for a in ach if a), fora_da_lista_oficial=sum(1 for a in ach if not a),
                                     faixa_na_lista_oficial={f: fx[f] for f in "CPI"})
        out["chapas_2026"] = chap
    except (ImportError, FileNotFoundError):
        out["chapas_2026"] = "sem as relações das chapas ou sem rapidfuzz"

    (c.RAIZ / "dados" / "lista_oficial_2026.json").write_text(json.dumps(c.mascarar(out), ensure_ascii=False, indent=1), encoding="utf-8")
    return out


if __name__ == "__main__":
    print(json.dumps(main(), ensure_ascii=False, indent=1))
