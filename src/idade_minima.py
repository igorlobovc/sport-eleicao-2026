"""Regra dos 18 anos no dia da eleição (nota do clube de 12/10/2026): o que a base de contratos permite medir.
A resposta é: nada. O campo de nascimento vem preenchido em poucos contratos, todos com data de 2000 em diante,
e para quase todos os Isentos em que ele aparece a data é posterior à admissão do próprio sócio.
Grava dados/idade_minima.json. Não imprime nem grava dado pessoal.
Uso: python3 src/idade_minima.py"""
from __future__ import annotations
import collections, json, sys
from datetime import date
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import carregar as c

DIA = date(2026, 12, 12)


def idade(d: date) -> int:
    return DIA.year - d.year - ((DIA.month, DIA.day) < (d.month, d.day))


def main() -> dict:
    B, K, LO = c.base_contratos(), c.caderno_2024(), c.lista_oficial_2026()
    nasc = collections.defaultdict(set); adm = collections.defaultdict(list)
    for b in B:
        if b["nasc"]: nasc[b["nome"]].add(b["nasc"])
    for k in K:
        if k["adm"]: adm[k["nome"]].append(k["adm"])
    com = [b["nasc"] for b in B if b["nasc"]]
    iso = [x for x in LO if x["faixa"] == "I"]
    com_data = [x for x in iso if nasc.get(x["nome"])]
    menor = [x for x in com_data if max(idade(d) for d in nasc[x["nome"]]) < 18]
    out = dict(
        dia=str(DIA),
        base=dict(contratos=len(B), com_nascimento=len(com), todos_nascidos_de_2000_em_diante=all(d.year >= 2000 for d in com)),
        isentos_da_lista_oficial=dict(linhas=len(iso), nome_com_nascimento_na_base=len(com_data), que_daria_menos_de_18=len(menor),
                                      desses_com_admissao_no_caderno_2024_anterior_ao_nascimento=sum(1 for x in menor if any(a < min(nasc[x["nome"]]) for a in adm.get(x["nome"], [])))))
    (c.RAIZ / "dados" / "idade_minima.json").write_text(json.dumps(c.mascarar(out), ensure_ascii=False, indent=1), encoding="utf-8")
    return out


if __name__ == "__main__":
    print(json.dumps(c.mascarar(main()), ensure_ascii=False, indent=1))
