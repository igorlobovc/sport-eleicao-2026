"""De 2025 para 2026: quem ficou, quem saiu e de onde vem cada apto da listagem de 2026.
Grava dados/fluxo_2025_2026.json. Não imprime nem grava dado pessoal."""
from __future__ import annotations
import collections, json
import carregar as c


def main() -> dict:
    cad, l25, l26, base = c.caderno_2024(), c.lista_2025(), c.listagem_2026(), c.base_contratos()
    por_nome = collections.defaultdict(list)
    for r in base: por_nome[r["nome"]].append(r)
    kn = collections.defaultdict(list)
    for r in cad: kn[r["nome"]].append(r)
    n24, n25, n26 = set(kn), {r["nome"] for r in l25}, {r["nome"] for r in l26}

    def faixa25(nome):  # mesma regra de construir.py
        if nome in kn: return min(kn[nome], key=lambda k: k["urna"])["faixa"]
        v = [x for x in por_nome.get(nome, []) if x["faixa"]]
        return (([x for x in v if x["ativo"]] or v)[0]["faixa"]) if v else "sem"

    def situacao(nome) -> str:
        b = por_nome.get(nome, [])
        return "sem_contrato" if not b else ("ativo" if any(x["ativo"] for x in b) else "parado")

    def origem(nome) -> str:
        return "lista_2025" if nome in n25 else ("so_caderno_2024" if nome in n24 else "nem_2024_nem_2025")
    sai = collections.Counter((faixa25(r["nome"]), r["nome"] in n26) for r in l25)
    org = collections.Counter((r["faixa"], origem(r["nome"])) for r in l26)
    nov = collections.Counter((r["faixa"], situacao(r["nome"])) for r in l26 if origem(r["nome"]) == "nem_2024_nem_2025")
    out = dict(
        aptos_2025={f: dict(seguem=sai[(f, True)], sairam=sai[(f, False)]) for f in "CPI"},
        aptos_2026_por_origem={f: {k: org[(f, k)] for k in ("lista_2025", "so_caderno_2024", "nem_2024_nem_2025")} for f in "CPI"},
        nem_2024_nem_2025_por_situacao_na_base={f: {k: nov[(f, k)] for k in ("ativo", "parado", "sem_contrato")} for f in "CPI"},
    )
    (c.RAIZ / "dados" / "fluxo_2025_2026.json").write_text(json.dumps(c.mascarar(out), ensure_ascii=False, indent=1), encoding="utf-8")
    return out


if __name__ == "__main__":
    for k, v in main().items(): print(k, v)
