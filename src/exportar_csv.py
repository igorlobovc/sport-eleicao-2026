"""Área de dados comparativos: grava em dados/csv/ as tabelas conferidas, uma medida por linha.
Lê só os JSON de dados/ (agregados, sem dado pessoal). testes/test_cruzamentos.py::test_csv_em_dia garante que estão em dia."""
from __future__ import annotations
import csv, io, json
import carregar as c

D = c.RAIZ / "dados"
FX = {"C": "Contribuinte", "P": "Patrimonial", "I": "Isento"}
L26 = lambda a: "2026 (listagem de 04/11)" if a == "2026" else a      # auditoria de 28/11/2026, achado 6: a lista que vale é a oficial


def tabelas() -> dict[str, list[list]]:
    j = lambda n: json.loads((D / n).read_text(encoding="utf-8"))
    cmp_, flx, ise, ch, le, cr, c26 = j("comparacao_listas.json"), j("fluxo_2025_2026.json"), j("isentos.json"), j("chapa20_2024.json"), j("lealdade_2022.json"), j("cruzamentos.json"), j("chapas_2026.json")
    t = {}
    t["aptos_por_lista_e_faixa"] = [["lista", "faixa", "aptos", "sem_contrato_na_base_29_11_2025"]] + [[L26(a), FX[f], v["aptos"], v["sem_contrato"]] for a, d in cmp_.items() for f, v in d["por_faixa"].items()]
    t["fluxo_2025_2026"] = [["faixa_em_2025", "seguem_na_listagem_de_04_11_2026", "sairam"]] + [[FX[f], v["seguem"], v["sairam"]] for f, v in flx["aptos_2025"].items()]
    t["origem_aptos_2026"] = [["faixa_na_listagem_de_04_11_2026", "origem", "aptos"]] + [[FX[f], o, n] for f, d in flx["aptos_2026_por_origem"].items() for o, n in d.items()]
    t["novos_2026_situacao_na_base"] = [["faixa_na_listagem_de_04_11_2026", "situacao_em_29_11_2025", "aptos"]] + [[FX[f], s, n] for f, d in flx["nem_2024_nem_2025_por_situacao_na_base"].items() for s, n in d.items()]
    t["isentos_categorias"] = [["lista", "categoria", "aptos"]] + [[L26(a), k, n] for a in ("2024", "2026") for k, n in sorted(ise[f"categorias_{a}"].items())]
    t["isentos_admissao_por_ano"] = [["ano_de_admissao", "isentos_aptos_em_2024"]] + [[a, n] for a, n in ise["admissao_por_ano"].items()]
    p = ise["fluxo_2025_2026"]
    t["isentos_participacao"] = [["lista", "aptos", "isentos"]] + [[L26(a), v["aptos"], v["isentos"]] for a, v in p["participacao"].items()]
    t["isentos_titular_novo"] = [["grupo", "valor", "unidade"]] + [["isentos na listagem de 04/11/2026 que não eram isentos em 2024", ise["nomes_novos_2026"], "linhas"]] + [[k, n, "linhas"] for k, n in ise["nomes_novos_por_classe"].items()] + [["linhas com nome ausente entre os Isentos de 2025", p["linhas_com_nome_ausente_em_2025"], "linhas"], ["nomes que saíram desde a lista de 2025", p["nomes_que_sairam"], "nomes distintos"]]
    t["conselhos"] = [["conselho", "faixa_no_caderno_2024", "localizados_no_caderno_2024", "na_lista_2025", "na_listagem_2026"]] \
        + [["Chapa 20 de 2024", FX[f], v["n"], v["na_lista_2025"], v["na_listagem_2026"]] for f, v in ch["por_faixa_2024"].items()] \
        + [["Lealdade ao Sport de 2022", FX[f], v["n"], v["na_lista_2025"], v["na_listagem_2026"]] for f, v in le["por_faixa_2024"].items()]
    REF = (("no_conselho_atual", "Conselho atual (Chapa 20 de 2024, eleita)"), ("na_chapa10_2024", "Chapa 10 de 2024 (derrotada)"), ("na_lealdade_2022", "Lealdade ao Sport de 2022 (derrotada)"))
    t["chapas_2026_semelhanca"] = [["chapa_de_2026", "eletivos", "referencia", "em_comum"]] \
        + [[f"Chapa {k}", v["eletivos"], rot, v[ch_]["total"]] for k, v in c26["chapas"].items() for ch_, rot in REF] \
        + [[f"Chapa {k}", v["eletivos"], "Alguma das três", v["em_alguma_chapa_anterior"]] for k, v in c26["chapas"].items()] \
        + [[f"Chapa {k}", v["eletivos"], "Nenhuma das três", v["em_nenhuma"]] for k, v in c26["chapas"].items()]
    t["chapas_2026_composicao"] = [["chapa_de_2026", "medida", "valor"]] \
        + [[f"Chapa {k}", f"cargo: {a}", n] for k, v in c26["chapas"].items() for a, n in v["por_cargo"].items()] \
        + [[f"Chapa {k}", f"categoria declarada: {FX.get(a, 'sem categoria')}", n] for k, v in c26["chapas"].items() for a, n in v["categoria_declarada"].items()] \
        + [[f"Chapa {k}", f"localizados por nome: {a}", n] for k, v in c26["chapas"].items() for a, n in v["nas_listas_de_aptos"].items()]
    CG = dict(ca="Conselho de Administração", mesa="Mesa do Conselho Deliberativo", nato="Conselheiro nato", titular="Conselheiro titular", suplente="Conselheiro suplente")
    t["candidatos_2025_em_2026"] = [["candidato_de_2025", "na_chapa_10_de_2026", "na_chapa_20_de_2026"]] \
        + [[p_, *[" e ".join(CG[x] for x in v[f"chapa{k}_2026"]) or "não está" for k in ("10", "20")]] for p_, v in c26["candidatos_2025"].items()]
    t["chapas_anteriores_destino"] = [["chapa_anterior", "membros", "na_chapa_10_de_2026", "na_chapa_20_de_2026", "em_nenhuma"]] \
        + [[rot, d["membros"], d["na_chapa10_2026"], d["na_chapa20_2026"], d["em_nenhuma"]] for a, rot in (("cd_atual", REF[0][1]), ("chapa10_2024", REF[1][1]), ("lealdade_2022", REF[2][1])) for d in [c26["destino_das_chapas_anteriores"][a]]]
    of = j("lista_oficial_2026.json"); mv = of["de_0411_para_2711"]; lo = of["lista_oficial"]
    t["lista_oficial_2026_categorias"] = [["categoria", "aptos"]] + [[k.capitalize(), n] for k, n in of["documento"]["por_categoria"].items()] + [["Total", of["documento"]["linhas"]]]
    t["lista_oficial_2026_origem_e_situacao"] = [["faixa", "medida", "aptos"]] \
        + [[FX[f], f"origem: {o}", n] for f, d in lo["por_origem"].items() for o, n in d.items()] \
        + [[FX[f], f"situação na base de 29/11/2025: {o}", n] for f, d in lo["por_situacao_na_base"].items() for o, n in d.items()] \
        + [[FX[f], f"fora de 2024 e de 2025, situação na base: {o}", n] for f, d in lo["nem_2024_nem_2025_por_situacao_na_base"].items() for o, n in d.items()]
    t["listagem_0411_para_lista_oficial"] = [["faixa", "linhas_a_menos", "das_quais_nome_repetido", "nomes_que_sairam", "nomes_que_entraram"]] \
        + [[FX[f], mv["linhas_a_menos"]["por_faixa"][f], mv["linhas_repetidas_retiradas"][f], mv["sairam"]["por_faixa"][f], mv["entraram"]["por_faixa"][f]] for f in "CPI"]
    t["lista_2025_para_lista_oficial"] = [["faixa_em_2025", "seguem_na_lista_oficial", "sairam"]] + [[FX[f], v["seguem"], v["sairam"]] for f, v in of["de_2025_para_oficial"].items()]
    t["resultado_2025"] = [["fonte", "total", "validos", "nulos", "brancos", "chapa_20", "chapa_30", "chapa_10"],
                           ["Ata de Proclamação de 15/12/2025", 1683, 1670, 13, 0, 795, 737, 138],
                           ["Nota do clube de 15/12/2025", 1683, 1670, 13, 2, 795, 737, 138],
                           ["NE45 de 15/12/2025", 1683, 1670, 13, 2, 795, 737, 138]]
    v = cr["validacao_nome"]
    t["validacao_do_metodo"] = [["teste", "pares_comparaveis", "conferem"],
                                ["lista de 2025 x base: CPF mascarado igual", v["lista2025_x_base"]["pares_comparaveis"], v["lista2025_x_base"]["cpf_confere"]],
                                ["lista de 2025 x caderno de 2024: dia e mês de nascimento iguais", v["lista2025_x_caderno2024"]["pares_comparaveis"], v["lista2025_x_caderno2024"]["dia_mes_nascimento_confere"]],
                                ["caderno de 2024: nomes presentes na base", v["cobertura_da_base"]["de"], v["cobertura_da_base"]["caderno_2024"]],
                                ["lista de 2025: nomes presentes na base", v["cobertura_da_base"]["de_2025"], v["cobertura_da_base"]["lista_2025"]],
                                ["listagem de 2026: nomes presentes na base", v["cobertura_da_base"]["de_2026"], v["cobertura_da_base"]["listagem_2026"]]]
    novo = json.loads((c.RAIZ / "dados" / "chapa20_2022.json").read_text(encoding="utf-8"))
    # A unidade é o nome de 2022 com pelo menos uma correspondência no alvo; o mesmo nome do alvo pode servir a mais de um.
    t["chapa20_2022_comparacao"] = [["universo", "nomes_de_2022", "alvo", "com_pelo_menos_uma_correspondencia", "unidade"]]
    for universo in ("relacao_completa", "conselho_sem_direcao_e_natos"):
        t["chapa20_2022_comparacao"] += [[universo, novo[universo]["nomes"], alvo, n, novo["unidade"] + "; exata ou aproximada"] for alvo, n in novo[universo]["com_correspondencia"].items()]
    return t


def texto(linhas) -> str:
    o = io.StringIO(); csv.writer(o, lineterminator="\n").writerows(linhas); return o.getvalue()


def main() -> dict:
    (D / "csv").mkdir(exist_ok=True)
    t = tabelas()
    for nome, linhas in t.items(): (D / "csv" / f"{nome}.csv").write_text(texto(linhas), encoding="utf-8")
    return {k: len(v) - 1 for k, v in t.items()}


if __name__ == "__main__":
    print(main())
