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
    # auditoria de 28/11/2026, achado 20: situação contra oposição somada e placar sem as urnas de voto em separado
    D = m.decomposicao_2025()
    assert D["situacao_menos_oposicao_somada"] == {"lista": -79, "separado": -1}
    pl = lambda k: (D["placar"][k]["chapa20"], D["placar"][k]["chapa30"])
    assert (pl("sem_urna_9"), pl("sem_urna_3"), pl("sem_urnas_3_e_9")) == ((647, 659), (669, 597), (521, 519))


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


def test_sensibilidade():
    """A73 (auditoria de 28/11/2026): do que dependem o saldo de +93 e os 76% da lista oficial."""
    import json, math
    cz = json.loads((RAIZ / "dados" / "cruzamentos.json").read_text(encoding="utf-8"))["ativos_nov2025"]
    assert m.ATIVOS_FORA_LISTA_2025 == {f: cz[f]["nomes"] - cz[f]["na_lista_2025"] for f in "PC"}       # 758 e 670 saem de dados/
    z = m.zero; kw = m.OFICIAL; opp = m.projetar(.5, **kw)["oposicao"]
    t = z(lambda t: m.projetar(.5, transferencia=t, **kw)["saldo"], 0, 1)
    assert round(100 * (1 - t), 1) == 13.8 and math.ceil(opp * (1 - t)) == 93
    t = z(lambda t: m.projetar(.5, transferencia=t, perdido_migra=True, **kw)["saldo"], 0, 1)
    assert round(100 * (1 - t), 1) == 6.9 and math.ceil(opp * (1 - t)) == 47
    s0 = m.projetar(.5, **kw)["saldo"]                                    # auditoria do Codex de 29/11/2026: cada voto que muda de lado tira 2 do saldo
    assert s0 - 2 * 46 > 0 > s0 - 2 * 47 and s0 - 92 > 0 >= s0 - 93       # com 46 a oposição ainda está à frente; com 47, não. Abstenção: 93
    y0 = z(lambda y: m.projetar(.5, None, y, **kw)["saldo"], 0, 1); vc = m.voto()["C"]
    assert math.ceil(m.projetar(.5, **kw)["grupo"] * vc["validos"] * (y0 - vc["sit"])) == 47                      # o mesmo limiar pelo voto do grupo
    assert round(100 * z(lambda d: m.projetar(.5, desloc=d, **kw)["saldo"], 0, .5), 1) == 3.7
    assert round(m.projetar(.5, **kw)["grupo"]) == 245 and round(100 * z(lambda y: m.projetar(.5, None, y, **kw)["saldo"], 0, 1)) == 79
    assert len({round(m.projetar(.5, **{**kw, "grupo": n})["saldo"], 6) for n in (0, 473, 932, 2074)}) == 1      # o tamanho do grupo não entra
    assert round(m.projetar(.5, separado_c=251, **kw)["saldo"]) == 46 and round(m.projetar(.5, separado_c=251, separado_p=305, **kw)["saldo"]) == 94
    p = [m.simular(n=4000, desvio=d, **kw)["prob_oposicao_frente"] for d in (.02, .05, .08, .12)]
    assert p[0] > .9 and .72 < p[1] < .80 and p[3] < .66 and p == sorted(p, reverse=True)
    s = json.loads((RAIZ / "dados" / "modelo.json").read_text(encoding="utf-8"))["lista_oficial"]["sensibilidade"]
    assert s["transferencia_que_zera_o_saldo"]["votos"] == 93 and s["grupo_no_ponto_central"]["votos_que_mudam_de_lado"] == 47 and s["transferencia_que_zera_o_saldo"]["votos_que_mudam_de_lado"] == 47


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
    # auditoria do Codex de 29/11/2026: o voto em separado cresceu mais na urna 3 (Patrimonial) que na urna 9, e p alto não prova composição igual
    urna = collections.Counter()
    for r in csv.DictReader(open(arq, encoding="utf-8")):
        if r["eleicao"] in ("2024", "2025") and r["urna"] in ("3", "9"): urna[(r["eleicao"], r["urna"])] += int(r["votos"])
    assert (urna[("2024", "3")], urna[("2025", "3")], urna[("2024", "9")], urna[("2025", "9")]) == (12, 305, 14, 251)
    assert (305 - 12, 251 - 14, 556 - 26) == (293, 237, 530)
    p1, p2 = sep["20"] / 251, lista["20"] / 515; ep = (p1 * (1 - p1) / 251 + p2 * (1 - p2) / 515) ** .5
    assert (round(100 * (p1 - p2), 1), round(100 * (p1 - p2 - 1.96 * ep), 1), round(100 * (p1 - p2 + 1.96 * ep), 1)) == (-0.3, -7.7, 7.2)
