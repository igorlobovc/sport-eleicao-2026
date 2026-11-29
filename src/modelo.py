"""Projeção para 12/12/2026 a partir da apuração de 2025 por seção.
Seções (Portaria 001/2025-CD, art. 13): 1 Remido; 2 Proprietário/Subscritor/Benemérito; 3 voto em separado Patrimonial;
4-8 Patrimonial; 9 voto em separado Contribuinte; 10-18 Contribuinte.
Oposição em 2026 = Chapa 10 + Chapa 30 de 2025; situação = Chapa 20.
Uso: python3 src/modelo.py"""
from __future__ import annotations
import csv, json, math, random
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def apuracao(ano: str) -> dict[int, dict[str, int]]:
    out: dict[int, dict[str, int]] = {}
    with open(RAIZ / "dados" / "apuracao_urnas.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["eleicao"] == ano and r["votos"] != "":
                out.setdefault(int(r["urna"]), {})[r["candidato"]] = int(r["votos"])
    return out


def blocos_2025() -> dict:
    U = apuracao("2025")
    def soma(urnas):
        s = dict(sit=0, opp=0, nb=0)
        for u in urnas:
            for k, v in U[u].items():
                if k.startswith("Chapa 20"): s["sit"] += v
                elif k.startswith("Chapa"): s["opp"] += v
                else: s["nb"] += v
        s["votantes"] = s["sit"] + s["opp"] + s["nb"]
        return s
    return dict(isentos=soma([1, 2]), patrimonial_lista=soma(range(4, 9)), patrimonial_separado=soma([3]),
                contribuinte_lista=soma(range(10, 19)), contribuinte_separado=soma([9]))


APTOS_2025 = dict(I=2996, P=1082, C=2084)            # lista final de 2025, faixa pela lista de 2024 (dados/cruzamentos.json)
ATIVOS_FORA_LISTA_2025 = dict(P=758, C=670)          # nomes com plano ativo em 29/11/2025 fora da lista final de 2025
LISTAGEM_2026 = dict(I=3365, P=1233, C=2180)         # listagem preliminar de 04/11/2026
GRUPO = 981                                          # Contribuintes da listagem sem contrato vigente em 29/11/2025 (485 encerrados + 496 sem registro)
OFICIAL_2026 = dict(I=3324, P=1192, C=2074)          # lista oficial de 27/11/2026 (dados/lista_oficial_2026.json)
GRUPO_OFICIAL = 932                                  # o mesmo grupo na lista oficial (459 encerrados + 473 sem registro)
OFICIAL = dict(aptos=OFICIAL_2026, grupo=GRUPO_OFICIAL)


def taxas() -> dict:
    b = blocos_2025()
    P = b["patrimonial_lista"]["votantes"] + b["patrimonial_separado"]["votantes"]
    C = b["contribuinte_lista"]["votantes"] + b["contribuinte_separado"]["votantes"]
    return dict(I=(b["isentos"]["votantes"] / APTOS_2025["I"],) * 2,
                P=(b["patrimonial_lista"]["votantes"] / APTOS_2025["P"], P / (APTOS_2025["P"] + ATIVOS_FORA_LISTA_2025["P"])),
                C=(b["contribuinte_lista"]["votantes"] / APTOS_2025["C"], C / (APTOS_2025["C"] + ATIVOS_FORA_LISTA_2025["C"])))


def voto() -> dict:
    """Parte da situação entre os válidos e parte de válidos entre os votantes, por faixa (lista + separado)."""
    b = blocos_2025(); out = {}
    for f, ks in (("I", ["isentos"]), ("P", ["patrimonial_lista", "patrimonial_separado"]), ("C", ["contribuinte_lista", "contribuinte_separado"])):
        s = sum(b[k]["sit"] for k in ks); o = sum(b[k]["opp"] for k in ks); v = sum(b[k]["votantes"] for k in ks)
        out[f] = dict(sit=s / (s + o), validos=(s + o) / v)
    return out


def projetar(pos: float = .5, x_grupo: float | None = None, y_grupo: float | None = None, separado_c: int = 0, desloc: float = 0.0,
             aptos: dict | None = None, grupo: int | None = None, separado_p: int = 0, transferencia: float = 1.0, perdido_migra: bool = False) -> dict:
    """pos: posição entre a taxa só da lista (0) e a taxa com o voto em separado (1). x_grupo, y_grupo: comparecimento e voto
    na situação do grupo sem contrato vigente em 29/11/2025. separado_c e separado_p: votos em separado de Contribuinte (urna 9)
    e de Patrimonial (urna 3), no padrão de 2025. transferencia: parte do voto de 2025 nas Chapas 10 e 30 que vai para a oposição
    de 2026 (premissa 9); o que se perde se abstém ou, com perdido_migra, vai para a situação.
    aptos e grupo: sem eles, a listagem de 04/11; com **OFICIAL, a lista oficial de 27/11."""
    aptos = aptos or LISTAGEM_2026; grupo = GRUPO if grupo is None else grupo
    T, V = taxas(), voto(); r = {f: T[f][0] + pos * (T[f][1] - T[f][0]) for f in "IPC"}
    S = O = vot = 0.0
    for f in "IP":
        v = aptos[f] * r[f]; val = v * V[f]["validos"]; s = min(1, max(0, V[f]["sit"] + desloc))
        S += val * s; O += val * (1 - s); vot += v
    sc = min(1, max(0, V["C"]["sit"] + desloc))
    v = (aptos["C"] - grupo) * r["C"]; val = v * V["C"]["validos"]; S += val * sc; O += val * (1 - sc); vot += v
    vg = grupo * (r["C"] if x_grupo is None else x_grupo); yg = sc if y_grupo is None else y_grupo
    val = vg * V["C"]["validos"]; S += val * yg; O += val * (1 - yg); vot += vg
    b = blocos_2025()["contribuinte_separado"]; k = separado_c / b["votantes"]
    S += k * b["sit"]; O += k * b["opp"]; vot += separado_c
    b = blocos_2025()["patrimonial_separado"]; k = separado_p / b["votantes"]
    S += k * b["sit"]; O += k * b["opp"]; vot += separado_p
    perdido = O * (1 - transferencia); O -= perdido
    if perdido_migra: S += perdido
    return dict(votantes=vot, situacao=S, oposicao=O, saldo=O - S, grupo=vg, taxas=r)


def simular(n: int = 20000, semente: int = 26, desvio: float = .05, **kw) -> dict:
    rnd = random.Random(semente); saldos = []; vots = []
    for _ in range(n):
        p = projetar(pos=rnd.random(), desloc=rnd.gauss(0, desvio), **kw)
        val = round(p["situacao"] + p["oposicao"]); ps = p["situacao"] / (p["situacao"] + p["oposicao"])
        s = sum(1 for _ in range(val) if rnd.random() < ps) if val < 400 else round(rnd.gauss(val * ps, (val * ps * (1 - ps)) ** .5))
        saldos.append(val - 2 * s); vots.append(p["votantes"])
    saldos.sort(); vots.sort(); q = lambda a, x: a[int(x * (len(a) - 1))]
    hist = [0] * 20
    for s in saldos:
        i = int((s + 400) // 50)
        if 0 <= i < 20: hist[i] += 1
    return dict(n=n, saldo_p10=q(saldos, .1), saldo_p50=q(saldos, .5), saldo_p90=q(saldos, .9), prob_oposicao_frente=sum(1 for s in saldos if s > 0) / n,
                votantes_p10=round(q(vots, .1)), votantes_p50=round(q(vots, .5)), votantes_p90=round(q(vots, .9)), histograma_de_menos400_passo50=hist)


def decomposicao_2025() -> dict:
    """Saldo Chapa 20 menos Chapa 30 por seção, e situação contra oposição somada."""
    U = apuracao("2025")
    def d(urnas): return sum(U[u]["Chapa 20 Matheus Souto Maior"] - U[u]["Chapa 30 Severino Otávio"] for u in urnas)
    b = blocos_2025()
    def placar(fora): return {k: sum(U[u][c] for u in range(1, 19) if u not in fora) for k, c in (("chapa20", "Chapa 20 Matheus Souto Maior"), ("chapa30", "Chapa 30 Severino Otávio"), ("chapa10", "Chapa 10 Paulo Bivar"))}
    so = lambda ks: sum(b[k]["sit"] - b[k]["opp"] for k in ks)
    return dict(situacao_menos_oposicao_somada=dict(lista=so(("isentos", "patrimonial_lista", "contribuinte_lista")), separado=so(("patrimonial_separado", "contribuinte_separado"))),
                placar=dict(todas_as_urnas=placar(()), sem_urna_9=placar((9,)), sem_urna_3=placar((3,)), sem_urnas_3_e_9=placar((3, 9))),
                chapa20_menos_chapa30=dict(isentos=d([1, 2]), patrimonial_lista=d(range(4, 9)), patrimonial_separado=d([3]),
                                           contribuinte_lista=d(range(10, 19)), contribuinte_separado=d([9]), total=d(range(1, 19))),
                votantes=dict(lista=sum(b[k]["votantes"] for k in ("isentos", "patrimonial_lista", "contribuinte_lista")),
                              separado=b["patrimonial_separado"]["votantes"] + b["contribuinte_separado"]["votantes"]), blocos=b)


def virada(y: float, pos: float = .5, **kw) -> float | None:
    a = projetar(pos, 0, y, **kw)["saldo"]; b = projetar(pos, 1, y, **kw)["saldo"]
    return a / (a - b) if b < 0 else None


def zero(f, a: float, b: float) -> float:
    """Raiz de f entre a e b, por bisseção."""
    fa = f(a)
    for _ in range(60):
        m = (a + b) / 2
        if (f(m) > 0) == (fa > 0): a = m
        else: b = m
    return (a + b) / 2


def sensibilidade(**kw) -> dict:
    """Auditoria de 28/11/2026: de que o saldo e os '76%' dependem. kw: aptos e grupo.
    Voto é inteiro: o número de votos que tira a folga é o primeiro inteiro que deixa o saldo em zero ou abaixo (teto, não arredondamento)."""
    c = projetar(.5, **kw); g = kw.get("grupo", GRUPO); V = voto()
    t_abst = zero(lambda t: projetar(.5, transferencia=t, **kw)["saldo"], 0, 1)
    t_migr = zero(lambda t: projetar(.5, transferencia=t, perdido_migra=True, **kw)["saldo"], 0, 1)
    d0 = zero(lambda d: projetar(.5, desloc=d, **kw)["saldo"], 0, .5)
    y0 = zero(lambda y: projetar(.5, None, y, **kw)["saldo"], 0, 1)
    b = blocos_2025(); sep = dict(separado_c=b["contribuinte_separado"]["votantes"], separado_p=b["patrimonial_separado"]["votantes"])
    return dict(
        oposicao_a_frente_por_desvio={str(d): round(simular(desvio=d, **kw)["prob_oposicao_frente"], 3) for d in (.02, .05, .08, .12)},
        transferencia_que_zera_o_saldo=dict(perdido_se_abstem=round(t_abst, 3), votos=math.ceil(c["oposicao"] * (1 - t_abst)),
                                            perdido_vai_para_a_situacao=round(t_migr, 3), votos_que_mudam_de_lado=math.ceil(c["oposicao"] * (1 - t_migr))),
        deslocamento_comum_que_zera_o_saldo=round(d0, 3),
        grupo_no_ponto_central=dict(comparecem=round(c["grupo"]), parte_na_situacao=round(voto()["C"]["sit"], 3),
                                    parte_na_situacao_que_zera_o_saldo=round(y0, 3),
                                    votos_que_mudam_de_lado=math.ceil(c["grupo"] * V["C"]["validos"] * (y0 - V["C"]["sit"]))),
        saldo_por_tamanho_do_grupo={str(n): round(projetar(.5, **{**kw, "grupo": n})["saldo"], 1) for n in (0, g, kw.get("aptos", LISTAGEM_2026)["C"])},
        saldo_com_voto_em_separado_como_em_2025=dict(so_urna_9=round(projetar(.5, separado_c=sep["separado_c"], **kw)["saldo"]),
                                                     urnas_3_e_9=round(projetar(.5, **sep, **kw)["saldo"])))


if __name__ == "__main__":
    base = {k: projetar(p) for k, p in (("so_lista", 0), ("central", .5), ("com_separado", 1))}
    out = dict(taxas_2025=taxas(), voto_2025=voto(), decomposicao_2025=decomposicao_2025(),
               projecao={k: {a: (round(b, 1) if not isinstance(b, dict) else {x: round(y, 4) for x, y in b.items()}) for a, b in v.items()} for k, v in base.items()},
               simulacao_sem_mobilizacao=simular(),
               simulacao_grupo_50_85=simular(x_grupo=.5, y_grupo=.85),
               simulacao_separado_250=simular(separado_c=250),
               virada_pessoas={str(int(y * 100)): (round(virada(y) * GRUPO) if virada(y) else None) for y in (.7, .8, .9, 1.0)},
               grade_saldo={str(y): {str(x): round(projetar(.5, x / 100, y / 100)["saldo"]) for x in (20, 26, 40, 50, 65, 80)} for y in (60, 70, 80, 90)})
    arr = lambda v: {a: (round(b, 1) if not isinstance(b, dict) else {x: round(y, 4) for x, y in b.items()}) for a, b in v.items()}
    out["lista_oficial"] = dict(aptos=OFICIAL_2026, grupo=GRUPO_OFICIAL,
                                projecao={k: arr(projetar(p, **OFICIAL)) for k, p in (("so_lista", 0), ("central", .5), ("com_separado", 1))},
                                simulacao_sem_mobilizacao=simular(**OFICIAL),
                                simulacao_grupo_50_85=simular(x_grupo=.5, y_grupo=.85, **OFICIAL),
                                simulacao_separado_250=simular(separado_c=250, **OFICIAL),
                                virada_pessoas={str(int(y * 100)): (round(virada(y, **OFICIAL) * GRUPO_OFICIAL) if virada(y, **OFICIAL) else None) for y in (.7, .8, .9, 1.0)},
                                grade_saldo={str(y): {str(x): round(projetar(.5, x / 100, y / 100, **OFICIAL)["saldo"]) for x in (20, 26, 40, 50, 65, 80)} for y in (60, 70, 80, 90)},
                                sensibilidade=sensibilidade(**OFICIAL))
    (RAIZ / "dados" / "modelo.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: out[k] for k in ("taxas_2025", "voto_2025", "projecao", "virada_pessoas", "grade_saldo")}, ensure_ascii=False, indent=1))
    print(json.dumps(out["decomposicao_2025"]["chapa20_menos_chapa30"]), out["decomposicao_2025"]["votantes"])
    for k in ("simulacao_sem_mobilizacao", "simulacao_grupo_50_85", "simulacao_separado_250"): print(k, {a: b for a, b in out[k].items() if a != "n"})
    print("lista oficial", json.dumps({k: v for k, v in out["lista_oficial"].items() if not k.startswith("simul")}, ensure_ascii=False))
    for k in ("simulacao_sem_mobilizacao", "simulacao_grupo_50_85", "simulacao_separado_250"): print(k, {a: b for a, b in out["lista_oficial"][k].items() if a != "n"})
