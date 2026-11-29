"""O painel (painel/index.html) e o dossiê (dossie/project/) têm de bater com dados/ e afirmacoes/. Não precisa de fontes/."""
import csv, json, re, sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "src"))
import modelo as m

PAINEL = (RAIZ / "painel" / "index.html").read_text(encoding="utf-8")
AF = {r["id"]: r for r in csv.DictReader(open(RAIZ / "afirmacoes" / "afirmacoes.csv", encoding="utf-8", newline=""))}
MOD = json.loads((RAIZ / "dados" / "modelo.json").read_text(encoding="utf-8"))["lista_oficial"]
N_TESTES = sum(len(re.findall(r"^def test_", p.read_text(encoding="utf-8"), re.M)) for p in (RAIZ / "testes").glob("test_*.py"))
br = lambda n: f"{n:,}".replace(",", ".")
slide = lambda k: (RAIZ / "dossie" / "project" / "slides" / f"{k}.html").read_text(encoding="utf-8")


def test_painel_afirmacoes():
    """O registro embutido no painel é o mesmo do CSV: id, texto, valor, situação, limite e tipo."""
    no_painel = json.loads(re.search(r"const AF=(\[\[.*?\]\]);\nconst rd=", PAINEL, re.S).group(1))
    assert [r[0] for r in no_painel] == list(AF)
    for i, afirmacao, valor, situacao, limite, tipo in no_painel:
        a = AF[i]
        assert (afirmacao, valor, situacao, limite, tipo) == (a["afirmacao"], a["valor"], a["situacao"], a["limite"], a["tipo"]), i
    assert f"{len(AF)} afirmações registradas e {N_TESTES} testes" in PAINEL
    # bloco "O que mudou em 29/11": uma linha por afirmação nova ou alterada, com a situação do registro e o aviso das listas de 2018
    nm = {"nao verificada": "não verificada"}
    linhas = dict(re.findall(r'<tr data-af="(A\d+)">(.*?)</tr>', PAINEL))
    assert list(linhas) == ["A62", "A64"] + [f"A{n}" for n in range(71, 84)]
    for i, t in linhas.items():
        assert f"</i>{nm.get(AF[i]['situacao'], AF[i]['situacao'])}</span>" in t, i
        assert ("origem não validada" in t) == (i in {"A75", "A76", "A77", "A78"}), i


def test_painel_modelo():
    """A projeção do painel usa os aptos e o grupo da lista oficial, e o histograma é o de dados/modelo.json."""
    q = re.search(r"const Q=\{I:\{n:(\d+),.*?P:\{n:(\d+),.*?C:\{n:(\d+),.*?G:(\d+),", PAINEL, re.S)
    assert tuple(map(int, q.groups())) == (m.OFICIAL_2026["I"], m.OFICIAL_2026["P"], m.OFICIAL_2026["C"], m.GRUPO_OFICIAL)
    hs = json.loads(re.search(r"const HS=(\[[\d,]+\])", PAINEL).group(1))
    assert hs == MOD["simulacao_sem_mobilizacao"]["histograma_de_menos400_passo50"]
    sim = MOD["simulacao_sem_mobilizacao"]
    assert f"Mediana +{sim['saldo_p50']}; 80% entre −{-sim['saldo_p10']} e +{sim['saldo_p90']}" in PAINEL


def test_dossie_formato():
    """Cada slide é um arquivo com uma seção, o id do arquivo e nenhuma fonte abaixo de 24 px; a ordem cobre todos."""
    idx = json.loads((RAIZ / "dossie" / "project" / "deck.json").read_text(encoding="utf-8"))
    arquivos = {p.stem for p in (RAIZ / "dossie" / "project" / "slides").glob("*.html")}
    assert set(idx["order"]) == arquivos and len(idx["order"]) == len(arquivos)
    for k in idx["order"]:
        t = slide(k)
        assert t.count("<section") == 1 and t.strip().endswith("</section>") and f'<section id="{k}"' in t, k
        assert all(int(x) >= 24 for x in re.findall(r"font-size:(\d+)px", t)), k


def test_dossie_numeros():
    """Os números de destaque do dossiê saem de dados/ e do registro de afirmações."""
    lo = json.loads((RAIZ / "dados" / "lista_oficial_2026.json").read_text(encoding="utf-8"))
    c = MOD["projecao"]["central"]; sim = MOD["simulacao_sem_mobilizacao"]; vir = MOD["virada_pessoas"]
    sit = lo["lista_oficial"]["por_situacao_na_base"]["C"]
    pj = slide("projecao")
    assert f"sai {round(c['saldo'])} votos à frente" in pj and f">{round(c['oposicao'])}<" in pj and f">{round(c['situacao'])}<" in pj
    assert f"{round(100 * sim['prob_oposicao_frente'])}% das simulações" in pj
    se = MOD["sensibilidade"]; g = se["grupo_no_ponto_central"]            # A73: os 76% com o desvio que os produz, e o que zera o saldo
    assert f"{round(100 * se['oposicao_a_frente_por_desvio']['0.12'])}%" in pj
    assert all(f"<td>{br(m.OFICIAL_2026[f])}</td>" in pj for f in "IPC")
    v = slide("virada")
    assert "Bastam" not in v and f"{g['comparecem']} dos {m.GRUPO_OFICIAL}" in v and f"{g['votos_que_mudam_de_lado']} votos" in v and f"dos {m.GRUPO_OFICIAL} Contribuintes" in v
    num = lambda x: ("+" if x > 0 else "−") + str(abs(x))
    assert all(f">{num(x)}</p>" in v for linha in MOD["grade_saldo"].values() for x in linha.values())
    assert f"A folga é de {round(c['saldo'])} votos.<br>{g['votos_que_mudam_de_lado']} votos que mudem de lado a invertem" in slide("fecho")
    cmp24 = json.loads((RAIZ / "dados" / "comparacao_listas.json").read_text(encoding="utf-8"))["2024"]["por_faixa"]["C"]
    pct = lambda a, b: f"{100 * a / b:.1f}%".replace(".", ",")
    assert "0 → " not in slide("numeros")                     # o zero de 2025 é de construção (A31)
    assert f"{pct(cmp24['sem_contrato'], cmp24['aptos'])} → {pct(sit['sem_contrato'], m.OFICIAL_2026['C'])}</p>" in slide("numeros")
    assert "556 de 1.683" not in slide("canal") and "556 de 1.685" in slide("canal")      # A10: soma das urnas
    assert f"{sit['ativo']} com plano ativo · {sit['inadimplente']} inadimplentes · {sit['encerrado']} com contrato encerrado · {sit['sem_contrato']} sem nenhum contrato" in slide("listagem")
    l18 = json.loads((RAIZ / "dados" / "listas_2018.json").read_text(encoding="utf-8"))["lista_oficial_nas_listas_de_2018"]["isentos_sem_titulo_isento_na_base"]
    an = slide("anuladas")                                    # faturas de regularização do parecer (A16, A32)
    assert "Só 1.750 das 6.028 faturas" in an and 1750 + 1478 + 1737 + 1063 == 6028
    assert all(f"<b>{x}</b>" in an for x in ("1.750", "1.478", "1.737", "1.063"))
    ordem = json.loads((RAIZ / "dossie" / "project" / "deck.json").read_text(encoding="utf-8"))["order"]
    assert ordem.index("anuladas") < ordem.index("regras") < ordem.index("cadastro") < ordem.index("listagem") < ordem.index("separado") < ordem.index("projecao")
    su = slide("sumario")                                     # o sumário aponta a página certa de cada parte
    assert all(f"p. {ordem.index(k) + 1}" in su for k in ("numeros", "anuladas", "regras", "contra", "metodo"))
    todos = "".join(p.read_text(encoding="utf-8") for p in (RAIZ / "dossie" / "project" / "slides").glob("*.html"))
    registro = (RAIZ / "afirmacoes" / "afirmacoes.csv").read_text(encoding="utf-8")
    for frase in ("é o esperado", "mais provável é grafia",                  # auditoria de 28/11: inferência sem fonte, em slide, nota, painel e registro
                  "esma composição", "volume veio do Contribuinte", "defesa antecipada", "(46 votos)", "46 votos mud", "46 votos que mud"):   # auditoria do Codex de 29/11, em slide, nota, painel e registro
        assert frase not in todos and frase not in PAINEL and frase not in registro, frase
    assert f"Dos {l18['n']}, {l18['fora_das_listas_de_2018']} não aparecem nas listas de sócios de 2018 (origem não validada)" in slide("isentos")   # A77
    of = slide("oficial")
    assert f"<b>{br(lo['documento']['linhas'])}</b>" in of and f"<b>{sit['encerrado'] + sit['sem_contrato']}</b>" in of
    me = slide("metodo")
    confirmadas = sum(1 for a in AF.values() if a["situacao"] == "confirmada")
    tabelas = len(list((RAIZ / "dados" / "csv").glob("*.csv")))
    assert [int(x) for x in re.findall(r'<p class="num">(\d+)</p>', me)] == [len(AF), confirmadas, N_TESTES, tabelas]
