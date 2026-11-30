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


def test_recuperaveis_acusa_subtracao():
    """carregar.recuperaveis, com números inventados: acusa a contagem de 1 a 4 que sai por uma subtração, por duas em cadeia,
    pela diferença entre dois recortes comparados com a mesma fonte e por um alvo contido em outro; não acusa o que não se monta."""
    import carregar, pytest
    U = {"tudo": {"a", "b", "c"}, "parte": {"a", "b"}, "a": {"a"}, "b": {"b"}}
    limpo = {("tudo", "*"): 100, ("parte", "*"): 80, ("tudo", "x"): 60}
    assert carregar.recuperaveis(limpo, U) == []
    assert carregar.recuperaveis({**limpo, ("parte", "*"): 97}, U)                              # total menos parcela
    assert carregar.recuperaveis({("tudo", "*"): 100, ("a", "*"): 50, ("b", "*"): 47}, U)       # total menos duas parcelas
    assert carregar.recuperaveis({**limpo, ("parte", "x"): 42}, U)                              # 20 nomes fora da parte, 18 com correspondência
    com_sub = {**limpo, ("tudo", "x_estreito"): 57}
    assert carregar.recuperaveis(com_sub, U, {"x_estreito": "x"}) and carregar.recuperaveis(com_sub, U) == []
    with pytest.raises(AssertionError): carregar.recuperaveis({("tudo", "*"): 10, ("parte", "*"): 11}, U)


def test_a83_sem_complemento():
    """A83: nenhuma contagem de 1 a 4 sai de dados/, do CSV, do registro, do painel ou de docs/, nem escrita nem por subtração.
    Lê o que está versionado, que é o que o leitor tem. Não parte de somas escolhidas: toma todas as células do arquivo e fecha a
    família por diferença (carregar.recuperaveis), com a estrutura dos recortes declarada em src/chapa20_2022.py, que o gerador
    confere contra a fonte. Exceção declarada: linhas e nomes são unidades diferentes (203 e 202), e a diferença é a repetição
    de um nome num documento público, não uma contagem de pessoas."""
    import carregar, chapa20_2022 as g
    d = json.loads((RAIZ / "dados" / "chapa20_2022.json").read_text(encoding="utf-8"))
    texto = json.dumps(d, ensure_ascii=False)
    assert "menos de 5" not in texto and '"direcao"' not in texto and '"nato"' not in texto     # direção e natos só juntos
    inteiros = lambda o: [x for v in (o.values() if isinstance(o, dict) else o if isinstance(o, list) else ()) for x in inteiros(v)] or \
        ([o] if isinstance(o, int) and not isinstance(o, bool) else [])
    assert not any(0 < x < 5 for x in inteiros(d))
    # todo número do arquivo entra na conferência: bloco novo no arquivo acusa aqui antes de sair sem ser conferido
    tabelas = ("relacao_completa", "conselho_sem_direcao_e_natos", "por_secao_em_nomes", "por_faixa_no_caderno_2024")
    assert set(d) == {"fonte", "unidade", "registros", "nomes_distintos", "por_secao_em_linhas", "modo_da_correspondencia",
                      "alvo_serve_a_mais_de_um_nome", "suprimido", "limite", *tabelas}
    cel = g.celulas(d)
    assert {u for u, _ in cel} <= set(g.UNIVERSOS) and set(g.ALVOS) == set(g.UNIVERSOS)
    assert sum(len(inteiros(d[t])) for t in tabelas) == sum(1 for (u, a) in cel if "#" not in a)
    assert g.recuperaveis(d) == []
    # o que o gerador suprimiu não está no arquivo, e cada recorte só traz os alvos que o desenho permite
    assert all((s["recorte"], s["alvo"]) not in cel for s in d["suprimido"])
    assert all(a == "*" or a.split("#")[0] in g.ALVOS[u] for u, a in cel)
    # as linhas, na sua unidade: as seções somam o total e nenhuma parcela sai por subtração
    linhas = d["por_secao_em_linhas"]
    assert set(linhas) == {"direcao_e_natos", "titular", "bloco_final"} and sum(linhas.values()) == d["registros"]
    assert carregar.recuperaveis({("linhas", "*"): d["registros"], **{(s, "*"): n for s, n in linhas.items()}},
                                 {"linhas": set(linhas), **{s: {s} for s in linhas}}) == []
    assert d["nomes_distintos"] == cel[("relacao_completa", "*")]
    # as outras saídas: tabela em CSV, registro, cartão do painel e docs/fontes.md
    tabela = list(csv.DictReader((RAIZ / "dados" / "csv" / "chapa20_2022_comparacao.csv").open(encoding="utf-8", newline="")))
    assert {(r["universo"], r["alvo"]): int(r["com_pelo_menos_uma_correspondencia"]) for r in tabela} == \
        {(u, a): n for u in ("relacao_completa", "conselho_sem_direcao_e_natos") for a, n in d[u]["com_correspondencia"].items()}
    assert all(int(r["nomes_de_2022"]) == d[r["universo"]]["nomes"] for r in tabela)
    reg = next(r for r in csv.DictReader((RAIZ / "afirmacoes" / "afirmacoes.csv").open(encoding="utf-8", newline="")) if r["id"] == "A83")
    painel = (RAIZ / "painel" / "index.html").read_text(encoding="utf-8")
    cartao = painel[painel.index("Chapa 20 Sport do Futuro (A83)"):]; cartao = re.sub(r"<[^>]+>", " ", cartao[:cartao.index("</section>")])
    fontes = (RAIZ / "docs" / "fontes.md").read_text(encoding="utf-8")
    fontes = next(l for l in fontes[fontes.index("Chapa 20 Sport do Futuro (A83)"):].splitlines() if l.startswith("- 203 registros"))
    # nesses textos, todo número é uma célula conferida acima, ou é ano, data, número de chapa, o 5 do limite ou o 83 do código
    publicados = set(cel.values()) | set(linhas.values()) | {d["registros"]}
    fora_de_conta = {2018, 2022, 2024, 2026, 10, 20, 5, 83}
    for nome, saida in (("registro", reg["valor"] + " " + reg["limite"]), ("painel", cartao), ("docs/fontes.md", fontes)):
        numeros = {int(x) for x in re.findall(r"\d+", re.sub(r"\d{1,2}/\d{1,2}(/\d{4})?", " ", saida))}
        assert numeros <= publicados | fora_de_conta, (nome, sorted(numeros - publicados - fora_de_conta))
        assert not re.search(r"dire[cç][aã]o:? menos de 5", saida.lower()), nome
        assert f"{linhas['direcao_e_natos']}" in saida and "pelo menos uma correspondência" in saida, nome
    assert "localizados" not in reg["valor"] and "pode servir a mais de um" in reg["limite"] and "pode servir a mais de um" in cartao


def test_roteiro_cita_todos_os_geradores():
    """AGENTS.md, seção 7: todo script de src/ que grava em dados/ está na ordem de execução, antes do exportador, que só lê."""
    agents = (RAIZ / "AGENTS.md").read_text(encoding="utf-8")
    ordem = re.findall(r"`src/(\w+)\.py`", next(l for l in agents.splitlines() if l.startswith("- Com os arquivos de `fontes/MANIFESTO.csv`")))
    geradores = {p.stem for p in (RAIZ / "src").glob("*.py") if re.search(r"\bgravar\(", p.read_text(encoding="utf-8")) and p.stem != "carregar"}
    assert geradores <= set(ordem), sorted(geradores - set(ordem))
    assert ordem[-1] == "exportar_csv" and len(ordem) == len(set(ordem))


def test_painel_tese_e_pedidos():
    """A aba Tese segue as cinco frentes do slide numeros, e nenhum número sob tarja do parecer (A16, A17, A32) entra nos pedidos."""
    tese = PAINEL[PAINEL.index('id="p-sumario"'):]; tese = tese[:tese.index("</section>")]
    assert [x.split(". ", 1)[0] for x in re.findall(r"<h2>(\d\. [^<]+)</h2>", tese)] == list("12345678")
    frentes = re.findall(r'<p class="lab"[^>]*>([^<]+)</p>', slide("numeros"))
    assert len(frentes) == 5
    titulos = re.findall(r"<h2>\d\. ([^<]+)</h2>", tese)[:5]
    chaves = ("anuladas", "Regra mudada", "Isentos", "Contribuintes sem contrato", "separado")      # mesma ordem nas duas peças
    lab = ("anuladas", "Portaria 002", "Isentos", "Contribuintes sem contrato", "separado")
    assert all(k in ti for k, ti in zip(chaves, titulos)) and all(k in f for k, f in zip(lab, frentes))
    assert "apurar a possível fabricação de voto" in slide("pedidos") and "apurar a possível fabricação de voto" in slide("testes")
    aba = PAINEL[PAINEL.index('id="p-pedidos"'):]; aba = aba[:aba.index("</section>")]
    constantes = PAINEL[PAINEL.index("const P=[["):PAINEL.index("const LB=")]
    doc = (RAIZ / "docs" / "pedidos.md").read_text(encoding="utf-8")
    assert "Nove pedidos para apurar a possível fabricação de voto" in aba and doc.startswith("# Pedidos para apurar a possível fabricação de voto\n")
    for nome, texto in (("aba Pedidos", aba), ("pedidos do painel", constantes), ("docs/pedidos.md", doc)):
        assert "voto de sócio fabricado" not in texto, nome
        for n in ("6.028", "1.750", "1.478", "1.737", "1.063", "4.965"):
            assert n not in texto, (nome, n)
        assert not re.search(r"(?<![\d.,/])(207|366)(?![\d.,/])", re.sub(r"<a [^>]*>|\]\([^)]*\)", "", texto)), nome      # fora de endereço de link
