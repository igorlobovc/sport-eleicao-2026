"""Isentos (Remido, Subscritor, Proprietário, Benemérito): admissões por ano no caderno de 2024
e nomes novos na listagem de 2026, classificados pela base de contratos de 29/11/2025.
Grava dados/isentos.json. Não imprime nem grava dado pessoal."""
from __future__ import annotations
import collections, json
import aproximado, carregar as c

CATS = (("REMID", "Remido"), ("SUBSCRITOR", "Subscritor"), ("PROPRIETARI", "Proprietário"), ("BENEMERIT", "Benemérito"))


def categoria(s: str) -> str | None:
    n = c.norm(s)
    return next((v for k, v in CATS if n.startswith(k)), None)


def main(oficial: bool = False) -> dict:
    """oficial=False: listagem de 04/11/2026 (dados/isentos.json). oficial=True: lista oficial de 27/11 (dados/isentos_oficial.json)."""
    cad, l25, base = c.caderno_2024(), c.lista_2025(), c.base_contratos()
    l26 = c.lista_oficial_2026() if oficial else c.listagem_2026()
    i24 = [r for r in cad if r["faixa"] == "I"]
    i26 = [r for r in l26 if r["faixa"] == "I"]
    n_i24 = {r["nome"] for r in i24}
    por_nome = collections.defaultdict(list)
    for r in base: por_nome[r["nome"]].append(r)
    idx = (aproximado.indice(base), aproximado.indice(cad))
    viz = lambda r: bool(aproximado.vizinho(r, idx[0]) or aproximado.vizinho(r, idx[1]))

    def classe(r) -> str:
        b = por_nome.get(r["nome"], [])
        if any(x["faixa"] == "I" for x in b): return "titulo_isento_na_base"
        return "so_contrato_pagante" if b else "sem_contrato"

    adm = collections.Counter((r["adm"].year, categoria(r["cat"])) for r in i24 if r["adm"])
    dia = collections.Counter(r["adm"] for r in i24 if r["adm"])
    novos = [r for r in i26 if r["nome"] not in n_i24]
    antigos = [r for r in i26 if r["nome"] in n_i24]
    cls = collections.Counter((classe(r), categoria(r["cat"])) for r in novos)
    s26_ = {r["nome"] for r in i26}
    sem_titulo = [r for r in novos if classe(r) != "titulo_isento_na_base"]
    s26 = {r["nome"] for r in i26}
    # fluxo 2025 -> 2026: a lista de 2025 não traz categoria; a faixa vem do caderno de 2024 e, na falta, da base
    kn = collections.defaultdict(list)
    for r in cad: kn[r["nome"]].append(r)

    def faixa25(nome):
        if nome in kn: return min(kn[nome], key=lambda k: k["urna"])["faixa"]
        v = [x for x in por_nome.get(nome, []) if x["faixa"]]
        return (([x for x in v if x["ativo"]] or v)[0]["faixa"]) if v else "sem"
    f25 = {r["nome"]: faixa25(r["nome"]) for r in l25}
    i25 = {n for n, f in f25.items() if f == "I"}

    def origem(r) -> str:
        n = r["nome"]
        if n in f25: return "lista_2025_como_pagante"
        if n in n_i24: return "isento_2024_fora_de_2025"
        if n in kn: return "pagante_2024_fora_de_2025"
        return "fora_de_2024_e_2025"
    entraram = [r for r in i26 if r["nome"] not in i25]
    part = lambda rs, ano: dict(aptos=len(rs), isentos=sum(1 for f in rs if f == "I"))
    fluxo = dict(
        participacao={"2024": part([r["faixa"] for r in cad], 2024), "2025": part([faixa25(r["nome"]) for r in l25], 2025), "2026": part([r["faixa"] for r in l26], 2026)},
        # unidade no nome de cada chave (auditoria do Codex de 29/11/2026): estoque em linhas, linhas com nome ausente em 2025 e saídas em nomes.
        # A ausência de nome não conta a multiplicidade: na preliminar são 420, mas entram 424 linhas no multiconjunto. O fluxo completo está em fluxo_na_mesma_unidade.
        linhas_2026_com_nome_isento_em_2025=len(i26) - len(entraram),
        linhas_com_nome_ausente_em_2025=len(entraram), linhas_com_nome_ausente_em_2025_por_origem=dict(collections.Counter(origem(r) for r in entraram)),
        nomes_que_sairam=len(i25 - s26_),
    )
    out = dict(
        fluxo_2025_2026=fluxo,
        categorias_2024=dict(collections.Counter(categoria(r["cat"]) for r in i24)),
        categorias_2026=dict(collections.Counter(categoria(r["cat"]) for r in i26)),
        admissao_por_ano={str(a): sum(adm[(a, k)] for _, k in CATS) for a in sorted({a for a, _ in adm}) if a >= 2009},
        admissao_por_ano_lotes={f"{a}|{k}": n for (a, k), n in sorted(adm.items()) if a >= 2009 and n >= 25 and k in ("Proprietário", "Benemérito")},
        maiores_lotes_por_dia=[dict(dia=str(d), n=n) for d, n in dia.most_common(3)],
        nomes_novos_2026=len(novos),
        nomes_novos_por_classe=dict(collections.Counter(classe(r) for r in novos)),
        sem_titulo_por_categoria=dict(collections.Counter(categoria(r["cat"]) for r in sem_titulo)),
        sem_titulo_isento_na_base=len(sem_titulo),
        sem_titulo_com_vizinho_aproximado=sum(viz(r) for r in sem_titulo),
        controle_vizinho=dict(n=len(antigos), com_vizinho=sum(viz(r) for r in antigos)),
        isentos_2024_fora_de_2026=sum(1 for n in n_i24 if n not in s26),
        cobertura_base=dict(isentos_2024=len(n_i24), com_titulo_isento_na_base=len(n_i24 & {r["nome"] for r in base if r["faixa"] == "I"})),
    )
    out["linhas_e_nomes_2026"] = dict(linhas=len(i26), nomes_distintos=len(s26))
    # auditoria de 28/11/2026, achado 4: o fluxo acima é por nome e o estoque é em linhas (2.996 + 422 - 54 não dá 3.324).
    # Aqui, as duas contas na mesma unidade. Em linhas, por multiconjunto de nomes; em nomes, por conjunto.
    c25 = collections.Counter(r["nome"] for r in l25 if f25[r["nome"]] == "I"); c26 = collections.Counter(r["nome"] for r in i26)
    seguem = sum(min(v, c26[n]) for n, v in c25.items())
    out["fluxo_na_mesma_unidade"] = dict(
        em_linhas=dict(isentos_2025=sum(c25.values()), seguem=seguem, entraram=len(i26) - seguem, sairam=sum(c25.values()) - seguem, isentos_2026=len(i26)),
        em_nomes=dict(isentos_2025=len(c25), seguem=len(set(c25) & set(c26)), entraram=len(set(c26) - set(c25)), sairam=len(set(c25) - set(c26)), isentos_2026=len(c26)))
    nomes = lambda L, fx: (len({r["nome"] for r in L}), len({r["nome"] for r in L if fx(r) == "I"}))
    out["participacao_em_nomes"] = {a: dict(aptos=t, isentos=i) for a, (t, i) in (("2024", nomes(cad, lambda r: r["faixa"])), ("2025", nomes(l25, lambda r: f25[r["nome"]])), ("2026", nomes(l26, lambda r: r["faixa"])))}
    c.gravar(("isentos_oficial.json" if oficial else "isentos.json"), out)
    return out


if __name__ == "__main__":
    import sys
    r = main(oficial="--oficial" in sys.argv)
    print(r["fluxo_2025_2026"]); print({k: r[k] for k in ("nomes_novos_2026", "sem_titulo_isento_na_base", "sem_titulo_com_vizinho_aproximado", "controle_vizinho", "isentos_2024_fora_de_2026", "cobertura_base")})
