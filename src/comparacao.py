"""A mesma medida nas três listas: quantos aptos de 2024, 2025 e 2026 não têm nenhum contrato
na base de 29/11/2025, por faixa. Grava dados/comparacao_listas.json. Sem dado pessoal."""
from __future__ import annotations
import collections, json
import carregar as c


def main() -> dict:
    cad, l25, l26, base = c.caderno_2024(), c.lista_2025(), c.listagem_2026(), c.base_contratos()
    na_base = {r["nome"] for r in base}
    por_nome = collections.defaultdict(list)
    for r in base: por_nome[r["nome"]].append(r)
    kn = collections.defaultdict(list)
    for r in cad: kn[r["nome"]].append(r)

    def faixa25(nome):  # mesma regra de construir.py: caderno de 2024 (menor urna); na falta, plano na base
        if nome in kn: return min(kn[nome], key=lambda k: k["urna"])["faixa"]
        v = [x for x in por_nome.get(nome, []) if x["faixa"]]
        return (([x for x in v if x["ativo"]] or v)[0]["faixa"]) if v else "sem"
    listas = {
        "2024": [(r["faixa"], r["nome"]) for r in cad],
        "2025": [(faixa25(r["nome"]), r["nome"]) for r in l25],
        "2026": [(r["faixa"], r["nome"]) for r in l26],
    }
    out = {}
    for ano, itens in listas.items():
        tot = collections.Counter(f for f, _ in itens)
        sem = collections.Counter(f for f, n in itens if n not in na_base)
        out[ano] = dict(total=len(itens), sem_contrato=sum(sem.values()),
                        por_faixa={f: dict(aptos=tot[f], sem_contrato=sem[f]) for f in "CPI"})
    (c.RAIZ / "dados" / "comparacao_listas.json").write_text(json.dumps(c.mascarar(out), ensure_ascii=False, indent=1), encoding="utf-8")
    return out


if __name__ == "__main__":
    for ano, d in main().items(): print(ano, d)
