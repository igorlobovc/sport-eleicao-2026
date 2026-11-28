"""Testa a apuração por seção e o modelo. Só usa dados/apuracao_urnas.csv, que é público."""
import sys
from pathlib import Path
RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))
import modelo as m


def total(ano):
    U = m.apuracao(ano); t = {}
    for u in U.values():
        for k, v in u.items(): t[k] = t.get(k, 0) + v
    return t


def test_totais_oficiais():
    assert total("2025") == {"Chapa 10 Paulo Bivar": 138, "Chapa 20 Matheus Souto Maior": 795, "Chapa 30 Severino Otávio": 737, "Nulos": 13, "Brancos": 2}
    t = total("2024"); assert (t["Yuri Romão"], t["Rafael Arruda"], t["Nulos"], t["Brancos"]) == (1770, 371, 26, 1)
    t = total("2022"); assert (t["Luciano Bivar"], t["Yuri Romão"]) == (53, 1463)
    t = total("2021"); assert t["Milton Bivar"] == 1023 and t["Nelo Campos"] == 985 and t["Leonardo Lopes"] == 1083


def test_separado():
    d = m.decomposicao_2025()["votantes"]
    assert d == {"lista": 1129, "separado": 556}
    U = m.apuracao("2024"); assert sum(U[3].values()) + sum(U[9].values()) == 26


def test_decomposicao():
    d = m.decomposicao_2025()["chapa20_menos_chapa30"]
    assert d["total"] == 58 and d["patrimonial_separado"] + d["contribuinte_separado"] == 56
    assert d["isentos"] + d["patrimonial_lista"] + d["contribuinte_lista"] == 2


def test_taxas():
    T = m.taxas()
    assert round(100 * T["I"][0], 1) == 11.8 and round(100 * T["P"][0], 1) == 24.1 and round(100 * T["C"][0], 1) == 24.7


def test_projecao():
    p = m.projetar(.5)
    assert 1290 < p["votantes"] < 1320 and 85 < p["saldo"] < 97
    assert m.projetar(.5, .5, .85)["saldo"] < 0            # grupo mobilizado vira
    assert abs(m.projetar(0)["saldo"] - m.projetar(1)["saldo"]) < 5   # saldo pouco sensível à taxa


def test_projecao_lista_oficial():
    """A67: a mesma projeção com os aptos da lista oficial de 27/11/2026."""
    p = m.projetar(.5, **m.OFICIAL)
    assert round(p["votantes"]) == 1263 and round(p["saldo"]) == 93
    assert m.projetar(.5, .5, .85, **m.OFICIAL)["saldo"] < 0
    assert sum(m.OFICIAL_2026.values()) == 6590


def test_simulacao():
    s = m.simular(n=4000)
    assert .70 < s["prob_oposicao_frente"] < .80 and s["saldo_p10"] < 0 < s["saldo_p90"]


def test_separado_por_chapa():
    """A48: votos de 2025 na lista (16 urnas) e em separado (urnas 3 e 9), por chapa."""
    import csv, collections, pathlib
    arq = pathlib.Path(__file__).resolve().parents[1] / "dados" / "apuracao_urnas.csv"
    v = collections.defaultdict(collections.Counter)
    for r in csv.DictReader(open(arq, encoding="utf-8")):
        if r["eleicao"] == "2025": v["sep" if r["urna"] in ("3", "9") else "lista"][r["candidato"].split()[1] if r["candidato"].startswith("Chapa") else r["candidato"]] += int(r["votos"])
    assert (v["lista"]["20"], v["lista"]["30"], v["lista"]["10"], sum(v["lista"].values())) == (521, 519, 81, 1129)
    assert (v["sep"]["20"], v["sep"]["30"], v["sep"]["10"], sum(v["sep"].values())) == (274, 218, 57, 556)


def test_separado_contribuinte():
    """A50: voto de Contribuinte na lista (urnas 10 a 18) e em separado (urna 9), 2024 e 2025."""
    import csv, collections, pathlib
    arq = pathlib.Path(__file__).resolve().parents[1] / "dados" / "apuracao_urnas.csv"
    v = collections.defaultdict(collections.Counter)
    tot = collections.Counter()
    for r in csv.DictReader(open(arq, encoding="utf-8")):
        if r["eleicao"] not in ("2024", "2025"):
            continue
        nome = r["candidato"].split()[1] if r["candidato"].startswith("Chapa") else r["candidato"]
        if r["eleicao"] == "2025":
            tot[nome] += int(r["votos"])
        if "Contribuinte" in r["secao"]:
            v[(r["eleicao"], "sep" if r["urna"] == "9" else "lista")][nome] += int(r["votos"])
    assert (sum(v[("2024", "lista")].values()), sum(v[("2024", "sep")].values())) == (1159, 14)
    lista, sep = v[("2025", "lista")], v[("2025", "sep")]
    assert (lista["20"], lista["30"], lista["10"], sum(lista.values())) == (305, 178, 26, 515)
    assert (sep["20"], sep["30"], sep["10"], sum(sep.values())) == (148, 78, 23, 251)
    assert (round(100 * lista["20"] / 515, 1), round(100 * sep["20"] / 251, 1)) == (59.2, 59.0)
    assert (tot["30"] - sep["30"], tot["20"] - sep["20"]) == (659, 647)
