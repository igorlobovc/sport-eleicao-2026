"""Recalcula das fontes os números do registro de afirmações. Precisa de fontes/ preenchida (ver fontes/MANIFESTO.csv)."""
import json, re, sys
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
    assert s["sem_nome_parecido"] == 435        # A07: a mesma conta de A62 (exato menos todos os que têm nome parecido na base)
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
    assert (fl["linhas_com_nome_ausente_em_2025"], fl["nomes_que_sairam"], fl["linhas_2026_com_nome_isento_em_2025"]) == (420, 53, 2945)
    assert fl["linhas_com_nome_ausente_em_2025_por_origem"]["isento_2024_fora_de_2025"] == 235 and fl["linhas_com_nome_ausente_em_2025_por_origem"]["fora_de_2024_e_2025"] == 161
    assert r["participacao_em_nomes"]["2026"] == {"aptos": 6732, "isentos": 3322}        # A69: nomes distintos na listagem de 04/11


def test_dados_sem_contagem_abaixo_de_cinco():
    """AGENTS.md, regra 1: agregado de pessoas com menos de 5 não vai para dados/."""
    def pequenos(o):
        if isinstance(o, dict): return sum(pequenos(v) for v in o.values())
        if isinstance(o, list): return sum(pequenos(v) for v in o)
        return int(isinstance(o, int) and not isinstance(o, bool) and 0 < o < 5)
    for nome in ("cruzamentos.json", "isentos.json", "comparacao_listas.json", "isentos_oficial.json", "lista_oficial_2026.json", "fluxo_2025_2026.json",
                 "chapa20_2024.json", "lealdade_2022.json", "listas_2018.json", "idade_minima.json", "chapa20_2022.json"):
        assert pequenos(json.loads((RAIZ / "dados" / nome).read_text(encoding="utf-8"))) == 0, nome


def test_comparacao_das_tres_listas():
    import comparacao
    r = comparacao.main()
    sem = lambda ano, f: r[ano]["por_faixa"][f]["sem_contrato"]
    assert (sem("2024", "C"), sem("2024", "P"), sem("2024", "I")) == (162, 60, 29) and r["2024"]["por_faixa"]["C"]["aptos"] == 7341
    assert (sem("2025", "C"), sem("2025", "P"), sem("2025", "I")) == (0, 0, 0) and 0 < r["2025"]["sem_contrato"] < 5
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


def test_extracao_lista_oficial():
    """A60: o texto remontado da lista oficial fecha com o SHA-256 que o clube imprime em cada página e com a raiz."""
    pytest.importorskip("pymupdf")
    import extrair_lista_oficial as e
    if not e.PDF.exists(): pytest.skip("fonte fora do repositório")
    P, ident = e.extrair(com_identidade=True)
    assert ident == dict(doc=e.DOC, inicial=e.INICIAL, raiz=e.RAIZ)        # lidos da capa e do termo, iguais aos registrados
    assert e.confere(P, ident) == [] and len(P) == 100 and sum(len(p["registros"]) for p in P) == 6590
    # auditoria de 28/11/2026, achado 25: o encadeamento inicial sai dos dados da capa (não há chave), e o CSV que as análises leem é a extração
    import csv, hashlib
    assert hashlib.sha256(f"{e.DOC}|base 25/11/2026|emissão 27/11/2026 19h23|6590 sócios|102 páginas".encode()).hexdigest() == e.INICIAL
    if e.CSV.exists():
        no_csv = [(r["nome"], r["categoria"]) for r in csv.DictReader(open(e.CSV, encoding="utf-8", newline=""), delimiter=";")]
        assert no_csv == [(r["nome"], r["cat"]) for p in P for r in p["registros"]]
    P[40]["registros"][0]["nome"] += "X"                      # uma letra a mais em um nome tem de quebrar a conferência
    assert e.confere(P)[0] == 42


def test_lista_oficial():
    """A58, A59, A61 a A66: lista oficial de 27/11/2026 contra a listagem de 04/11, as listas anteriores e a base."""
    import carregar, lista_oficial
    if not (carregar.FONTES / "lista_oficial_2026.csv").exists(): pytest.skip("fonte fora do repositório")
    o = lista_oficial.main(); doc, lo, mv = o["documento"], o["lista_oficial"], o["de_0411_para_2711"]
    assert doc["linhas"] == 6590 and doc["nomes_distintos"] == 6586
    assert doc["por_categoria"] == {"BENEMÉRITO": 164, "SUBSCRITOR": 1238, "REMIDO": 1699, "PROPRIETÁRIO": 223, "PATRIMONIAIS": 1192, "CONTRIBUINTES": 2074}
    assert lo["por_faixa"] == {"C": 2074, "P": 1192, "I": 3324}
    assert lo["por_situacao_na_base"]["C"] == {"ativo": 898, "inadimplente": 244, "encerrado": 459, "sem_contrato": 473}
    assert lo["por_origem"] == {"C": {"lista_2025": 855, "so_caderno_2024": 371, "nem_2024_nem_2025": 848},
                                "P": {"lista_2025": 583, "so_caderno_2024": 283, "nem_2024_nem_2025": 326},
                                "I": {"lista_2025": 2918, "so_caderno_2024": 243, "nem_2024_nem_2025": 163}}
    assert lo["nem_2024_nem_2025_por_situacao_na_base"]["C"] == {"ativo": 34, "inadimplente": 90, "encerrado": 260, "sem_contrato": 464}
    assert o["sensibilidade_nome"]["C"]["sem_nome_parecido"] == 411
    assert (mv["linhas_a_menos"]["total"], mv["sairam"]["total"], mv["entraram"]["total"]) == (232, 190, 44)
    assert mv["linhas_a_menos"]["total"] - mv["entraram"]["total"] == 6778 - 6590
    assert mv["linhas_repetidas_retiradas"] == {"C": 0, "P": 0, "I": 42}
    sf, ef = mv["sairam"]["por_faixa"], mv["entraram"]["por_faixa"]
    assert (sf["C"], sf["P"]) == (135, 52) and (ef["C"], ef["P"]) == (29, 11) and 0 < sf["I"] < 5 and 0 < ef["I"] < 5      # contagem pequena não fica escrita no teste
    assert mv["trocaram_de_faixa"] == {}
    assert mv["sairam"]["por_situacao_na_base"]["C"] == {"ativo": 44, "inadimplente": 18, "encerrado": 37, "sem_contrato": 36}      # A70
    assert mv["entraram"]["por_situacao_na_base"]["C"]["encerrado"] + mv["entraram"]["por_situacao_na_base"]["C"]["sem_contrato"] == 24
    assert o["de_2025_para_oficial"] == {"C": {"seguem": 872, "sairam": 1212}, "P": {"seguem": 582, "sairam": 500}, "I": {"seguem": 2942, "sairam": 54}}
    assert o["ativos_nov2025"]["C"]["na_2025_e_fora_da_oficial"] == 959
    # auditoria de 28/11/2026: A71 (cobertura da base depois do caderno), A72 (nomes repetidos), A65 por linha, A62 por categoria
    cb = o["cobertura_pos_caderno"]
    assert cb["ultima_admissao_no_caderno"] == "2023-12-16"
    assert cb["contribuintes_do_caderno_admitidos_jan_a_nov_2023"] == {"admitidos": 4270, "fora_da_base": 88}
    assert cb["contribuintes_do_caderno_admitidos_1_a_16_dez_2023"] == {"admitidos": 24, "fora_da_base": 18}
    assert cb["contribuintes_ativos_na_base"] == {"nomes": 2316, "no_caderno_2024": 2186, "fora_do_caderno_2024": 130}
    sc = cb["sem_contrato_entre_contribuintes_da_oficial"]
    assert sc == {"fora_de_2024_e_2025": {"n": 848, "sem_contrato": 464}, "no_caderno_ou_na_lista_2025": {"n": 1226, "sem_contrato": 9}}
    assert o["nomes_repetidos_retirados"] == {"nomes": 42, "com_dois_ou_mais_cpfs_em_titulo_isento_ativo_na_base": 41,
                                              "em_duas_linhas_na_lista_2025": 38, "em_duas_linhas_na_lista_2025_com_cpfs_diferentes": 38}
    assert o["sem_contrato_por_categoria"]["REMIDO"] == {"n": 1699, "sem_contrato": 53}
    assert sum(v["sem_contrato"] for k, v in o["sem_contrato_por_categoria"].items() if k not in ("PATRIMONIAIS", "CONTRIBUINTES")) == 87
    assert {f: v["sairam"] for f, v in o["de_2025_para_oficial_por_linha"].items()} == {"C": 1212, "P": 503, "I": 94}
    assert o["linhas_e_nomes"] == {"caderno_2024": {"linhas": 13535, "nomes_distintos": 13407}, "lista_2025": {"linhas": 6163, "nomes_distintos": 6115},
                                   "listagem_0411": {"linhas": 6778, "nomes_distintos": 6732}, "lista_oficial": {"linhas": 6590, "nomes_distintos": 6586}}
    if isinstance(o["chapas_2026"], dict):
        assert (o["chapas_2026"]["chapa10"]["na_lista_oficial"], o["chapas_2026"]["chapa20"]["na_lista_oficial"]) == (164, 164)


def test_isentos_oficial():
    """A69: Isentos na lista oficial de 27/11/2026."""
    import carregar, isentos
    if not (carregar.FONTES / "lista_oficial_2026.csv").exists(): pytest.skip("fonte fora do repositório")
    r = isentos.main(oficial=True); f = r["fluxo_2025_2026"]
    assert r["linhas_e_nomes_2026"] == {"linhas": 3324, "nomes_distintos": 3323}
    assert (r["nomes_novos_2026"], r["sem_titulo_isento_na_base"]) == (193, 153)
    assert r["nomes_novos_por_classe"] == {"sem_contrato": 86, "so_contrato_pagante": 67, "titulo_isento_na_base": 40}
    assert (f["linhas_com_nome_ausente_em_2025"], f["nomes_que_sairam"]) == (422, 54)       # unidades diferentes: não fecham com o estoque; a conta que fecha vem abaixo
    # auditoria de 28/11/2026, achado 4: o fluxo fecha na mesma unidade, em linhas e em nomes
    u = r["fluxo_na_mesma_unidade"]
    assert u["em_linhas"] == {"isentos_2025": 2996, "seguem": 2902, "entraram": 422, "sairam": 94, "isentos_2026": 3324}
    assert u["em_nomes"] == {"isentos_2025": 2955, "seguem": 2901, "entraram": 422, "sairam": 54, "isentos_2026": 3323}
    for v in u.values(): assert v["isentos_2025"] + v["entraram"] - v["sairam"] == v["isentos_2026"]
    assert r["participacao_em_nomes"] == {"2024": {"aptos": 13407, "isentos": 3260}, "2025": {"aptos": 6115, "isentos": 2955}, "2026": {"aptos": 6586, "isentos": 3323}}
    assert r["sem_titulo_por_categoria"]["Remido"] == 103
    assert r["categorias_2026"] == {"Benemérito": 164, "Subscritor": 1238, "Remido": 1699, "Proprietário": 223}


def test_listas_2018():
    """A74 a A78: listas de sócios de 2018 contra a lista oficial, a idade pelo nascimento de 2018 e a marca de falecido escrita no nome."""
    import carregar, listas_2018
    if not all((carregar.FONTES / a).exists() for a in carregar.ARQUIVOS_2018 + ("lista_oficial_2026.csv",)): pytest.skip("fonte fora do repositório")
    r = listas_2018.main(); l, of, f = r["listas_2018"], r["lista_oficial_nas_listas_de_2018"], r["marca_de_falecido_no_nome"]
    assert (l["linhas_sem_repetir_titulo"], l["nomes_distintos"], l["ultima_admissao"]) == (57156, 54901, "2017-12-16")      # A75
    assert l["por_faixa"] == {"C": 17497, "P": 36225, "I": 3434} and l["isentos_por_categoria"] == {"Remido": 1695, "Subscritor": 1224, "Proprietário": 358, "Benemérito": 157}
    assert [tuple(r["controle_pelo_caderno_2024"][k].values()) for k in "IPC"] == [(2897, 2715), (2327, 1742), (1242, 884)]
    assert of["por_faixa"]["I"] == {"linhas": 3324, "com_o_nome_em_2018": 2903}                                                 # A76
    cat = of["isentos_por_categoria"]
    assert {k: (v["linhas"], v["com_o_nome_em_2018"], v["fora_das_listas_de_2018"]) for k, v in cat.items()} == {"Remido": (1699, 1440, 259), "Subscritor": (1238, 1119, 119), "Proprietário": (223, 190, 33), "Benemérito": (164, 154, 10)}
    assert of["isentos_em_2018_so_como_pagante"] == {"Remido": 65, "Subscritor": 24, "Proprietário": 10}      # sem Benemérito e sem total: a contagem pequena não sai por subtração
    rem = of["remidos_fora_de_2018_com_admissao_posterior"]
    assert rem["n"] == 93 and rem["por_ano_de_admissao_no_caderno"] == {"2018_a_2020": 25, "2021": 11, "2022": 22, "2023": 35}
    assert rem["no_dia_de_pico_de_2021"] == {"dia": "2021-02-15", "admissoes_de_isentos_no_dia": 124, "remidos_do_grupo": 0}
    assert (rem["na_lista_de_2025"], rem["com_titulo_isento_na_base"], rem["so_com_contrato_pagante_na_base"]) == (74, 86, 7)
    fora = of["isentos_fora_das_listas_de_2018"]
    assert fora["linhas"] == 421 and fora["por_admissao_no_caderno_2024"] == {"caderno_diz_admissao_ate_o_corte": 162, "caderno_diz_admissao_depois_do_corte": 141, "fora_do_caderno_2024": 118}
    assert fora["por_categoria_e_admissao"]["Remido"] == {"caderno_diz_admissao_ate_o_corte": 84, "caderno_diz_admissao_depois_do_corte": 93, "fora_do_caderno_2024": 82}
    assert (fora["com_nome_parecido_em_2018"], fora["sem_nome_parecido_em_2018"], fora["taxa_de_nome_parecido_no_controle"]) == (108, 313, .115)
    g = of["isentos_sem_titulo_isento_na_base"]; e = of["nomes_isentos_que_entraram_desde_2025"]                              # A77
    assert (g["n"], g["fora_das_listas_de_2018"], g["so_como_pagante"], g["ja_isento_em_2018"]) == (153, 103, 37, 13)
    assert (e["n"], e["ja_isento_em_2018"], e["so_como_pagante"], e["fora_das_listas_de_2018"]) == (422, 202, 49, 171)
    assert of["contribuintes"] == {"fora_de_2024_e_2025": {"n": 848, "com_o_nome_em_2018": 187}, "sem_contrato_na_base": {"n": 473, "com_o_nome_em_2018": 53}}
    assert of["patrimoniais"]["fora_de_2024_e_2025"] == {"n": 326, "com_o_nome_em_2018": 185}
    i = r["idade_dos_isentos_da_oficial"]                                                                                    # A78
    assert (i["linhas_de_isentos"], i["com_nascimento_unico_em_2018"], i["menos_de_18"]) == (3324, 1932, 0)
    assert i["por_idade"] == {"ate_89": 1754, "de_90_a_99": 127, "de_100_a_109": 41, "110_ou_mais": 10}
    assert i["com_100_ou_mais"] == {"n": 51, "no_caderno_2024": 51, "com_data_em_01_01": 0, "com_ano_1900": 0}
    assert i["isentos_das_listas_de_2018"] == {"nomes_com_nascimento_unico": 2335, "com_100_ou_mais": 64}
    m = f["linhas_com_a_marca"]                                                                                               # A74: a contagem é menor que 5 e não se escreve
    assert 0 < m["caderno_2024"] == m["lista_2025"] == m["listagem_0411"] < 5 and m["lista_oficial"] == 0 and f["mesmas_linhas_em_2024_2025_e_0411"]
    s = f["mesmo_nome_sem_a_marca"]
    assert (s["caderno_2024"], s["lista_2025"], s["listagem_0411"]) == (0, 0, 0) and s["lista_oficial"] == m["listagem_0411"]
    assert f["na_oficial_com_a_mesma_categoria_de_0411"] and f["conta_como_saida_e_entrada_de_0411_para_2711"] and set(f["faixa_na_listagem_0411"]) == {"I"}
    assert f["nas_listas_de_2018"]["das_que_estao_nas_listas_de_votantes"] == m["listagem_0411"] and f["nas_listas_de_2018"]["mesmo_nome_sem_a_marca"] == 0
    b = f["na_base_de_29_11_2025"]
    assert (b["linhas_com_a_marca"], b["nomes_com_a_marca"], b["mesmo_nome_sem_a_marca"]) == (11, 8, 0) and b["dessas_com_titulo_isento_ativo"] == b["das_que_estao_nas_listas_de_votantes"] == m["listagem_0411"]
    assert carregar.mascarar(r) == json.loads((RAIZ / "dados" / "listas_2018.json").read_text(encoding="utf-8"))


def test_idade_minima():
    """A80: a base não permite medir a regra dos 18 anos no dia da eleição (A79)."""
    import carregar, idade_minima
    if not (carregar.FONTES / "lista_oficial_2026.csv").exists(): pytest.skip("fonte fora do repositório")
    r = idade_minima.main()
    assert r["base"] == {"contratos": 65065, "com_nascimento": 1599, "todos_nascidos_de_2000_em_diante": True}
    assert r["isentos_da_lista_oficial"] == {"linhas": 3324, "nome_com_nascimento_na_base": 95, "que_daria_menos_de_18": 82, "desses_com_admissao_no_caderno_2024_anterior_ao_nascimento": 75}
    assert carregar.mascarar(r) == json.loads((RAIZ / "dados" / "idade_minima.json").read_text(encoding="utf-8"))


def test_csv_em_dia():
    """dados/csv/ tem de ser exatamente o que src/exportar_csv.py gera a partir dos JSON."""
    import carregar, exportar_csv
    for nome, linhas in exportar_csv.tabelas().items():
        assert (carregar.RAIZ / "dados" / "csv" / f"{nome}.csv").read_text(encoding="utf-8") == exportar_csv.texto(linhas), nome


def test_unidades_fluxo_preliminar_e_csv():
    """Ausência de nome e fluxo de linhas por multiconjunto são operações diferentes."""
    import exportar_csv
    d = json.loads((RAIZ / "dados" / "isentos.json").read_text())
    legado = d["fluxo_2025_2026"]; linhas = d["fluxo_na_mesma_unidade"]["em_linhas"]
    assert legado["linhas_com_nome_ausente_em_2025"] == 420
    assert linhas["entraram"] == 424 and linhas["sairam"] == 55
    assert linhas["isentos_2025"] + linhas["entraram"] - linhas["sairam"] == linhas["isentos_2026"]
    tabela = exportar_csv.tabelas()["isentos_titular_novo"]
    assert tabela[0] == ["grupo", "valor", "unidade"]
    assert tabela[-2][1:] == [420, "linhas"] and tabela[-1][1:] == [53, "nomes distintos"]


def test_chapa20_2022(monkeypatch):
    """A83: distingue linhas, nomes e os dois blocos que o cabeçalho chama de titulares, e não deixa contagem de 1 a 4 sair por subtração."""
    import carregar, chapa20_2022
    if not (carregar.FONTES / "chapa20_2022_final.csv").exists(): pytest.skip("fonte fora do repositório")
    r = chapa20_2022.main()                                     # confere UNIVERSOS contra a fonte e só devolve se nada for recuperável
    assert r["nomes_distintos"] == 202 and "registros" not in r and "por_secao_em_linhas" not in r
    s = {k: v["nomes"] for k, v in r["por_secao_em_nomes"].items()}
    assert s == {"direcao_e_natos": 19, "titular": 133, "bloco_final": 50} and sum(s.values()) == r["nomes_distintos"]
    assert carregar.mascarar(r) == r and chapa20_2022.recuperaveis(r) == []
    rc, cs = r["relacao_completa"], r["conselho_sem_direcao_e_natos"]
    assert rc["nomes"] == 202 and cs["nomes"] == 183
    assert rc["com_correspondencia"] == {"listas_2018": 157, "caderno_2024": 158, "lista_oficial_2026": 102, "chapa10_2026_completa": 37, "chapa20_2026_completa": 46}
    # o Conselho e os seus blocos só contra os cargos eletivos; a faixa só contra 2018 e a oficial, e a faixa Isentos não sai
    assert cs["com_correspondencia"] == {"chapa10_2026_eletivos": 19, "chapa20_2026_eletivos": 27}
    assert {k: v["com_correspondencia"] for k, v in r["por_secao_em_nomes"].items()} == \
        {"direcao_e_natos": {}, "titular": {"chapa10_2026_eletivos": 14, "chapa20_2026_eletivos": 19}, "bloco_final": {"chapa10_2026_eletivos": 5, "chapa20_2026_eletivos": 8}}
    assert {k: (v["nomes"], v["com_correspondencia"]) for k, v in r["por_faixa_no_caderno_2024"].items()} == \
        {"C": (58, {"listas_2018": 42, "lista_oficial_2026": 25}), "I": (45, {}), "P": (55, {"listas_2018": 47, "lista_oficial_2026": 26})}
    assert [(x["recorte"], x["alvo"]) for x in r["suprimido"]] == [("faixa_I", "listas_2018"), ("faixa_I", "lista_oficial_2026")]
    assert [r["modo_da_correspondencia"][k]["exato"] for k in ("listas_2018", "caderno_2024", "lista_oficial_2026")] == [124, 128, 80]
    # unidade: nome de 2022 com pelo menos uma correspondência; o mesmo nome do alvo serve a mais de um em quatro dos cinco alvos
    assert r["unidade"].startswith("nomes de 2022 com pelo menos uma correspondência")
    assert r["alvo_serve_a_mais_de_um_nome"] == {"listas_2018": True, "caderno_2024": False, "lista_oficial_2026": True, "chapa10_2026_completa": True, "chapa20_2026_completa": True}
    # o que existe na fonte e não sai: a direção sozinha, e o total de linhas, que difere dos nomes por menos de 5.
    # Os números vêm da fonte na hora do teste; nenhum deles está escrito aqui nem em arquivo versionado da A83.
    tipos = [x["tipo"] for x in chapa20_2022.registros()]
    assert 0 < tipos.count("direcao") < 5 and 0 < len(tipos) - r["nomes_distintos"] < 5
    total_linhas, linhas_dn = len(tipos), tipos.count("direcao") + tipos.count("nato")
    raiz = carregar.RAIZ
    painel = (raiz / "painel" / "index.html").read_text(encoding="utf-8")
    fontes_md = (raiz / "docs" / "fontes.md").read_text(encoding="utf-8")
    saidas = {"dados/chapa20_2022.json": (raiz / "dados" / "chapa20_2022.json").read_text(encoding="utf-8"),
              "dados/csv": (raiz / "dados" / "csv" / "chapa20_2022_comparacao.csv").read_text(encoding="utf-8"),
              "registro": next(l for l in (raiz / "afirmacoes" / "afirmacoes.csv").read_text(encoding="utf-8").splitlines() if l.startswith("A83,")),
              "painel, cartão": painel[painel.index("Chapa 20 Sport do Futuro (A83)"):].split("</section>")[0],
              "painel, quadro de mudanças": next(l for l in painel.splitlines() if 'data-af="A83"' in l),
              "painel, registro embutido": re.search(r'\["A83".*?\]', painel).group(0),
              "docs/fontes.md": fontes_md[fontes_md.index("Chapa 20 Sport do Futuro (A83)"):].split("\n## ")[0],
              "fontes/MANIFESTO.csv": "\n".join(l for l in (raiz / "fontes" / "MANIFESTO.csv").read_text(encoding="utf-8").splitlines() if "2022" in l)}
    for nome, saida in saidas.items():
        assert not re.search(rf"(?<![\d.,/]){total_linhas}(?![\d.,/])", saida), nome
        assert not re.search(rf"natos\D{{0,25}}{linhas_dn}\b|\b{linhas_dn} (linhas|registros)", saida), nome
    # controle com a fonte: com as comparações da v8 de volta, o gerador acha a contagem pequena e se recusa a gravar
    for recortes in (("conselho_sem_direcao_e_natos",), ("faixa_C", "faixa_I", "faixa_P")):
        with monkeypatch.context() as mp:
            for u in recortes: mp.setitem(chapa20_2022.ALVOS, u, chapa20_2022.COMPLETOS)
            with pytest.raises(RuntimeError, match="recuperável por subtração"): chapa20_2022.main()
