"""Recalcula das fontes os números do registro de afirmações. Precisa de fontes/ preenchida (ver fontes/MANIFESTO.csv)."""
import json, sys
from pathlib import Path
import pytest
RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))
pytestmark = pytest.mark.skipif(not (RAIZ / "fontes" / "contratos_nov2025.csv").exists(), reason="fontes ausentes")


@pytest.fixture(scope="session")
def d():
    import construir
    return construir.main()


def seg(d, faixa, **f):
    return sum(r["n"] for r in d["listagem_2026"]["faixa_historico_situacao"] if r["faixa"] == faixa and all(r[k] == v for k, v in f.items()))


def test_listas(d):
    L = d["listas"]
    assert L["listagem_2026"]["linhas"] == 6778 and L["lista_2025"]["linhas"] == 6163 and L["caderno_2024"]["linhas"] == 13535
    assert d["listagem_2026"]["por_faixa"] == {"I": 3365, "P": 1233, "C": 2180}
    assert d["aptos_2024"]["por_faixa"] == {"I": 3305, "P": 2889, "C": 7341}
    assert d["aptos_2024"]["admissao_maxima"] == "2023-12-16" and d["aptos_2025"]["admissao_maxima"] == "2023-12-15"
    assert sum(d["aptos_2025"]["por_faixa"].values()) == 6163 and d["aptos_2025"]["por_faixa"]["C"] == 2084


def test_validacao_nome(d):
    v = d["validacao_nome"]
    assert v["lista2025_x_base"]["pares_comparaveis"] == v["lista2025_x_base"]["cpf_confere"] == 5844
    assert v["lista2025_x_caderno2024"]["pares_comparaveis"] == v["lista2025_x_caderno2024"]["dia_mes_nascimento_confere"] == 6120


def test_situacao_2026(d):
    assert seg(d, "C", situacao="ativo") == 940
    assert seg(d, "C", situacao="inadimplente") == 259 and seg(d, "C", situacao="encerrado") == 485 and seg(d, "C", situacao="sem_contrato") == 496
    assert 2180 - seg(d, "C", situacao="ativo") == 1240
    assert sum(seg(d, "C", historico="nenhuma_lista", situacao=s) for s in ("inadimplente", "encerrado", "sem_contrato")) == 857
    assert seg(d, "P", situacao="ativo") == 842 and seg(d, "P", situacao="sem_contrato") == 102


def test_sem_registro(d):
    s = d["sensibilidade_nome"]["C"]
    assert s["sem_contrato_exato"] == 496 and 25 <= s["grafia_diferente_estimada"] <= 35
    cob = d["validacao_nome"]["cobertura_da_base"]
    assert cob["caderno_2024"] / cob["de"] > .98


def test_sumiram(d):
    a = d["ativos_nov2025"]["C"]
    assert a["na_lista_2025"] - a["nas_duas"] == 928 and a["nomes"] == 2316


def test_registro_de_afirmacoes_bem_formado():
    import csv, pathlib
    linhas = list(csv.reader(open(pathlib.Path(__file__).parents[1] / "afirmacoes" / "afirmacoes.csv", encoding="utf-8")))
    validas = {"confirmada", "estimativa", "rebaixada", "retirada", "nao verificada"}
    assert all(len(l) == 8 for l in linhas if l)
    assert all(l[6] in validas for l in linhas[1:] if l)


def test_isentos():
    import isentos
    r = isentos.main()
    assert r["categorias_2024"] == {"Remido": 1654, "Benemérito": 162, "Proprietário": 215, "Subscritor": 1274}
    assert r["categorias_2026"] == {"Remido": 1701, "Benemérito": 165, "Proprietário": 223, "Subscritor": 1276}
    assert r["nomes_novos_2026"] == 191 and r["sem_titulo_isento_na_base"] == 150
    assert r["admissao_por_ano"]["2021"] == 153 and r["admissao_por_ano"]["2022"] == 59 and r["admissao_por_ano"]["2023"] == 85
    assert r["maiores_lotes_por_dia"][1] == {"dia": "2021-02-15", "n": 124}
    assert r["nomes_novos_por_classe"] == {"sem_contrato": 83, "so_contrato_pagante": 67, "titulo_isento_na_base": 41}
    fl = r["fluxo_2025_2026"]
    assert [fl["participacao"][a]["isentos"] for a in ("2024", "2025", "2026")] == [3305, 2996, 3365]
    assert (fl["entraram"], fl["sairam"], fl["isentos_2026_ja_isentos_em_2025"]) == (420, 53, 2945)
    assert fl["entraram_por_origem"]["isento_2024_fora_de_2025"] == 235 and fl["entraram_por_origem"]["fora_de_2024_e_2025"] == 161


def test_dados_sem_contagem_abaixo_de_cinco():
    """AGENTS.md, regra 1: agregado de pessoas com menos de 5 não vai para dados/."""
    def pequenos(o):
        if isinstance(o, dict): return sum(pequenos(v) for v in o.values())
        if isinstance(o, list): return sum(pequenos(v) for v in o)
        return int(isinstance(o, int) and not isinstance(o, bool) and 0 < o < 5)
    for nome in ("cruzamentos.json", "isentos.json", "comparacao_listas.json"):
        assert pequenos(json.loads((RAIZ / "dados" / nome).read_text(encoding="utf-8"))) == 0, nome


def test_comparacao_das_tres_listas():
    import comparacao
    r = comparacao.main()
    sem = lambda ano, f: r[ano]["por_faixa"][f]["sem_contrato"]
    assert (sem("2024", "C"), sem("2024", "P"), sem("2024", "I")) == (162, 60, 29) and r["2024"]["por_faixa"]["C"]["aptos"] == 7341
    assert (sem("2025", "C"), sem("2025", "P"), sem("2025", "I")) == (0, 0, 0) and r["2025"]["sem_contrato"] == 1
    assert [r["2025"]["por_faixa"][f]["aptos"] for f in "CPI"] == [2084, 1082, 2996]
    assert (sem("2026", "C"), sem("2026", "P"), sem("2026", "I")) == (496, 102, 83) and r["2026"]["sem_contrato"] == 681


def test_fluxo_2025_2026():
    import fluxo
    r = fluxo.main()
    assert r["aptos_2025"] == {"C": {"seguem": 917, "sairam": 1167}, "P": {"seguem": 593, "sairam": 489}, "I": {"seguem": 2943, "sairam": 53}}
    o = r["aptos_2026_por_origem"]
    assert o["C"] == {"lista_2025": 896, "so_caderno_2024": 389, "nem_2024_nem_2025": 895}
    assert sum(sum(v.values()) for v in o.values()) == 6778
    assert r["nem_2024_nem_2025_por_situacao_na_base"]["C"] == {"ativo": 38, "parado": 368, "sem_contrato": 489}


def test_chapa20_2024():
    import pytest
    pytest.importorskip("rapidfuzz"); pytest.importorskip("docx")
    import carregar, chapa20_2024
    if not (carregar.FONTES / "chapa20_2024.xlsx").exists(): pytest.skip("fonte fora do repositório")
    r = chapa20_2024.main()
    assert r["lidos"] == 191 and r["localizados_no_caderno_2024"] == {"n": 160, "na_lista_2025": 88, "na_listagem_2026": 96}
    assert r["por_faixa_2024"]["C"] == {"n": 62, "na_lista_2025": 29, "na_listagem_2026": 23}
    assert r["por_faixa_2024"]["I"]["na_listagem_2026"] == 36


def test_lealdade_2022():
    import pytest
    pytest.importorskip("rapidfuzz")
    import carregar, lealdade_2022
    if not (carregar.FONTES / "lealdade_2022.csv").exists(): pytest.skip("fonte fora do repositório")
    r = lealdade_2022.main()
    assert r["integrantes"] == 154 and r["presentes"] == {"2024": 101, "2025": 70, "2026": 93, "base": 137}
    assert r["fora_de_2026"] == {"n": 61, "na_base": 46, "faixa_na_base": {"C": 32, "nao_localizado": 15, "P": 14}}
    assert r["por_faixa_2024"]["I"] == {"n": 30, "na_lista_2025": 26, "na_listagem_2026": 30}


def test_chapas_2026():
    """A51 a A55: relações finais de 2026 contra o Conselho eleito em 2024, a Chapa 10 de 2024 e a Lealdade de 2022."""
    import shutil
    pytest.importorskip("rapidfuzz")
    import carregar, chapas_2026
    if not (carregar.FONTES / "chapa10_2026.pdf").exists() or not shutil.which("pdftotext"): pytest.skip("fonte fora do repositório")
    r = chapas_2026.main()
    c10, c20 = r["chapas"]["10"], r["chapas"]["20"]
    assert c10["por_cargo"] == {"ca": 5, "nato": 17, "mesa": 4, "titular": 133, "suplente": 50} and c10["registros"] == 209
    assert c20["por_cargo"] == {"ca": 5, "nato": 17, "mesa": 4, "titular": 130, "suplente": 50} and c20["registros"] == 206
    assert (c10["eletivos"], c10["no_conselho_atual"]["total"], c10["na_chapa10_2024"]["total"], c10["na_lealdade_2022"]["total"], c10["em_alguma_chapa_anterior"], c10["em_nenhuma"]) == (190, 23, 55, 50, 93, 97)
    assert (c20["eletivos"], c20["no_conselho_atual"]["total"], c20["na_chapa10_2024"]["total"], c20["na_lealdade_2022"]["total"], c20["em_alguma_chapa_anterior"], c20["em_nenhuma"]) == (189, 23, 19, 15, 50, 139)
    assert r["tamanho_das_referencias"] == {"cd_atual": 183, "chapa10_2024": 183, "lealdade_2022": 154}
    assert r["destino_das_chapas_anteriores"]["cd_atual"] == {"membros": 183, "na_chapa10_2026": 23, "na_chapa20_2026": 23, "nas_duas": 0, "em_nenhuma": 137}
    assert r["destino_das_chapas_anteriores"]["chapa10_2024"] == {"membros": 183, "na_chapa10_2026": 55, "na_chapa20_2026": 19, "nas_duas": 0, "em_nenhuma": 109}
    assert r["mesmo_nome_nas_duas_chapas_de_2026"] == 0
    assert c10["categoria_declarada"] == {"sem_categoria": 9, "I": 70, "C": 48, "P": 63} and c20["categoria_declarada"] == {"P": 62, "I": 42, "sem_categoria": 3, "C": 82}
    assert r["natos"] == {"em_2026": 17, "iguais_nas_duas_relacoes": 17, "em_2024": 17, "de_2026_que_ja_eram_em_2024": 14, "categoria_declarada_diferente_entre_as_relacoes": 7}


def test_candidatos_2025():
    """A57: onde estão, nas relações de 2026, os seis candidatos de 15/12/2025."""
    import shutil
    pytest.importorskip("rapidfuzz")
    import carregar, chapas_2026
    if not (carregar.FONTES / "candidatos_2025.csv").exists() or not shutil.which("pdftotext"): pytest.skip("fonte fora do repositório")
    r = chapas_2026.main()["candidatos_2025"]
    assert r["presidente_chapa10_2025"] == {"chapa10_2026": [], "chapa20_2026": ["ca"]}
    assert r["presidente_chapa30_2025"] == {"chapa10_2026": ["nato"], "chapa20_2026": ["mesa", "nato"]}
    assert r["vice_chapa30_2025"] == {"chapa10_2026": [], "chapa20_2026": ["titular"]}
    assert r["presidente_chapa20_2025"] == {"chapa10_2026": ["nato"], "chapa20_2026": ["nato"]}
    assert r["vice_chapa20_2025"] == {"chapa10_2026": ["titular"], "chapa20_2026": []}
    assert r["vice_chapa10_2025"] == {"chapa10_2026": [], "chapa20_2026": []}


def test_csv_em_dia():
    """dados/csv/ tem de ser exatamente o que src/exportar_csv.py gera a partir dos JSON."""
    import carregar, exportar_csv
    for nome, linhas in exportar_csv.tabelas().items():
        assert (carregar.RAIZ / "dados" / "csv" / f"{nome}.csv").read_text(encoding="utf-8") == exportar_csv.texto(linhas), nome
