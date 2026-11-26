"""Chapas de 2026 (relações finais deferidas em 25/11/2026): composição e semelhança com chapas anteriores.
Entradas em fontes/ (fora do Git): chapa10_2026.pdf, chapa20_2026.pdf, chapa10_2024_final.txt, chapa20_2024_final.txt,
lealdade_2022.csv, candidatos_2025.csv. Grava dados/chapas_2026.json só com contagens. Precisa de pdftotext e rapidfuzz.
O PDF da Chapa 10 traz CPF: nada além de nome, cargo e categoria é lido."""
from __future__ import annotations
import collections, csv, json, re, subprocess
import carregar as c, aproximado

CATS = ("REMIDO", "BENEMERITO", "PROPRIETARIO", "SUBSCRITOR", "PATRIMONIAL", "CONTRIBUINTE")
CARGOS = (("VICE-PRESIDENTE DO CONSELHO DE ADMINISTRACAO", "ca"), ("PRESIDENTE DO CONSELHO DE ADMINISTRACAO", "ca"),
          ("MEMBRO DO CONSELHO DE ADMINISTRACAO", "ca"), ("CONSELHEIRO NATO", "nato"),
          ("VICE-PRESIDENTE DO CONSELHO DELIBERATIVO", "mesa"), ("PRESIDENTE DO CONSELHO DELIBERATIVO", "mesa"),
          ("PRIMEIRO SECRETARIO", "mesa"), ("SEGUNDO SECRETARIO", "mesa"),
          ("CONSELHEIRO TITULAR", "titular"), ("CONSELHEIRO SUPLENTE", "suplente"))
ELETIVOS = ("ca", "mesa", "titular", "suplente")
_CPF = re.compile(r"\d{3}\.?\d{3}\.?\d{3}[-.]?\d{2}")


def _sem_acento(s: str) -> str:
    import unicodedata
    return "".join(ch for ch in unicodedata.normalize("NFD", s.upper()) if unicodedata.category(ch) != "Mn")


def relacao_2026(arq) -> list[dict]:
    """[{tipo, categoria, nome (chave), tok}] de uma relação final de 2026."""
    txt = subprocess.run(["pdftotext", "-layout", str(arq), "-"], capture_output=True, text=True, check=True).stdout
    out = []
    for l in txt.replace("\f", "\n").split("\n"):
        s = re.sub(r"\s+", " ", l).strip()
        u = _sem_acento(s)
        cg = next(((k, t) for k, t in CARGOS if k in u), None)
        if not cg: continue
        i = u.index(cg[0])
        antes, depois = u[:i], s[i + len(cg[0]):]
        m = _CPF.search(depois)
        nome = re.split(r"\s(?=\d)", depois[:m.start()] if m else depois)[0].strip()
        if len(nome.split()) < 2: continue
        out.append(dict(tipo=cg[1], categoria=next((x for x in CATS if x in antes), ""), nome=c.norm(nome), tok=c.tokens(nome)))
    return out


def relacao_2024(arq) -> list[dict]:
    out = []
    for l in open(arq, encoding="utf-8"):
        if l.startswith("#") or not l.strip(): continue
        tipo, _, cat, nome = l.rstrip("\n").split(";", 3)
        out.append(dict(tipo=tipo.lower(), categoria=_sem_acento(cat), nome=c.norm(nome), tok=c.tokens(nome)))
    return out


class Casador:
    """Acha um nome numa lista: exato; grafia (>= 92, ou >= 85 com folga de 5, mesma geração);
    parcial (sobrenome omitido ou abreviado, mesmo primeiro e último nome, candidato único)."""

    def __init__(self, registros):
        self.tok = {r["nome"]: r["tok"] for r in registros if r["tok"]}
        self.nomes = list(self.tok)
        self.prim = collections.defaultdict(list)
        for n, tk in self.tok.items(): self.prim[tk[0]].append(n)

    def acha(self, nome: str, tk: list[str]):
        from rapidfuzz import fuzz, process
        if nome in self.tok: return nome, "exato"
        G, P = aproximado.GERACAO, c.PARTICULAS
        g = {t for t in tk if t in G}
        cs = [(self.nomes[i], s) for _, s, i in process.extract(nome, self.nomes, scorer=fuzz.ratio, limit=5, score_cutoff=80)
              if {t for t in self.tok[self.nomes[i]] if t in G} == g]
        if cs and (cs[0][1] >= 92 or (cs[0][1] >= 85 and cs[0][1] - (cs[1][1] if len(cs) > 1 else 0) >= 5)): return cs[0][0], "grafia"
        t = [x for x in tk if x not in P]
        if len(t) >= 3:
            def meio(a, b):  # cada nome do meio de a aparece em b, inteiro ou pela inicial, em ordem
                it = iter(b)
                return all(any(x == y or (len(x) == 1 and y.startswith(x)) or (len(y) == 1 and x.startswith(y)) for y in it) for x in a)
            ps = []
            for m in self.prim.get(t[0], []):
                mt = [x for x in self.tok[m] if x not in P]
                if {x for x in mt if x in G} == g and len(mt) >= 3 and mt[-1] == t[-1] and (meio(t[1:-1], mt[1:-1]) or meio(mt[1:-1], t[1:-1])): ps.append(m)
            if len(ps) == 1: return ps[0], "parcial"
        return None, None


def _pessoas(regs, tipos) -> dict:
    """{nome: registro} sem repetir a mesma pessoa (ex.: nato que também está na mesa)."""
    d = {}
    for r in regs:
        if r["tipo"] in tipos: d.setdefault(r["nome"], r)
    return d


def main() -> dict:
    F = c.FONTES
    ch = {"10": relacao_2026(F / "chapa10_2026.pdf"), "20": relacao_2026(F / "chapa20_2026.pdf")}
    ant = {"cd_atual": [r for r in relacao_2024(F / "chapa20_2024_final.txt") if r["tipo"] in ("titular", "suplente")],
           "chapa10_2024": [r for r in relacao_2024(F / "chapa10_2024_final.txt") if r["tipo"] in ("titular", "suplente")],
           "lealdade_2022": [dict(tipo="membro", categoria="", nome=c.norm(r[0]), tok=c.tokens(r[0]))
                             for r in csv.reader(open(F / "lealdade_2022.csv", encoding="utf-8")) if r and r[0].strip() and c.norm(r[0]) != "NOME"]}
    natos24 = [r for r in relacao_2024(F / "chapa20_2024_final.txt") if r["tipo"] == "nato"]
    listas = {"caderno_2024": c.caderno_2024(), "lista_2025": c.lista_2025(), "listagem_2026": c.listagem_2026()}
    cas = {k: Casador(v) for k, v in {**ant, **listas}.items()}
    f26 = {}
    for r in listas["listagem_2026"]: f26.setdefault(r["nome"], r["faixa"])
    out = dict(fontes=dict(chapa10_2026="Relação final de membros, Chapa 10 Raça e Tradição, publicada em 25/11/2026",
                           chapa20_2026="Relação final de membros deferida, Chapa 20 Pelo Sport Todos, publicada em 25/11/2026",
                           cd_atual="Chapa 20 de 2024 consolidada em 17/12/2024: 133 titulares e 50 suplentes eleitos para 2025-2026",
                           chapa10_2024="Chapa 10 de 2024 consolidada (Leões pela Mudança), derrotada em 16/12/2024",
                           lealdade_2022="Conselho da chapa Lealdade ao Sport, derrotada em 2022"),
               tamanho_das_referencias={k: len(_pessoas(v, {r["tipo"] for r in v})) for k, v in ant.items()}, chapas={})
    elet = {k: _pessoas(v, ELETIVOS) for k, v in ch.items()}
    achados = {}
    for k, regs in ch.items():
        E = elet[k]
        m = {a: {n: cas[a].acha(n, r["tok"]) for n, r in E.items()} for a in cas}
        achados[k] = m
        em = lambda a, tipos=ELETIVOS: sum(bool(m[a][n][0]) for n, r in E.items() if r["tipo"] in tipos)
        tipo_ant = {a: {r["nome"]: r["tipo"] for r in ant[a]} for a in ant}
        alguma = sum(any(m[a][n][0] for a in ant) for n in E)
        out["chapas"][k] = dict(
            registros=len(regs), por_cargo=dict(collections.Counter(r["tipo"] for r in regs)),
            eletivos=len(E), natos=len(_pessoas(regs, ("nato",))),
            eletivos_que_tambem_sao_natos=sum(n in _pessoas(regs, ("nato",)) for n in E),
            categoria_declarada=dict(collections.Counter(c.faixa(r["categoria"]) or "sem_categoria" for r in E.values())),
            no_conselho_atual=dict(total=em("cd_atual"), titulares_da_chapa=em("cd_atual", ("titular",)), suplentes_da_chapa=em("cd_atual", ("suplente",)),
                                   direcao_da_chapa=em("cd_atual", ("ca", "mesa")),
                                   eram_titulares_em_2024=sum(tipo_ant["cd_atual"].get(m["cd_atual"][n][0]) == "titular" for n in E),
                                   eram_suplentes_em_2024=sum(tipo_ant["cd_atual"].get(m["cd_atual"][n][0]) == "suplente" for n in E)),
            na_chapa10_2024=dict(total=em("chapa10_2024"), titulares_da_chapa=em("chapa10_2024", ("titular",)), suplentes_da_chapa=em("chapa10_2024", ("suplente",)),
                                 direcao_da_chapa=em("chapa10_2024", ("ca", "mesa"))),
            na_lealdade_2022=dict(total=em("lealdade_2022")),
            em_alguma_chapa_anterior=alguma, em_nenhuma=len(E) - alguma,
            nas_listas_de_aptos={a: em(a) for a in listas},
            fora_da_listagem_2026=dict(total=len(E) - em("listagem_2026"), por_cargo=dict(collections.Counter(r["tipo"] for n, r in E.items() if not m["listagem_2026"][n][0]))),
            faixa_na_listagem_2026=dict(collections.Counter(f26[m["listagem_2026"][n][0]] for n in E if m["listagem_2026"][n][0])),
            modo_da_correspondencia={a: dict(collections.Counter(v[1] for v in m[a].values() if v[1])) for a in cas},
        )
    # candidatos a presidente e vice de 15/12/2025 (Ata de Proclamação): cargo em cada relação de 2026, natos incluídos
    todos = {k: Casador(v) for k, v in ch.items()}
    out["candidatos_2025"] = {}
    for papel, nome in list(csv.reader(open(F / "candidatos_2025.csv", encoding="utf-8")))[1:]:
        out["candidatos_2025"][papel] = {}
        for k in ch:
            a = todos[k].acha(c.norm(nome), c.tokens(nome))[0]
            out["candidatos_2025"][papel][f"chapa{k}_2026"] = sorted({r["tipo"] for r in ch[k] if r["nome"] == a}) if a else []
    out["mesmo_nome_nas_duas_chapas_de_2026"] = len(set(elet["10"]) & set(elet["20"]))
    # leitura inversa: para onde foi cada grupo anterior
    out["destino_das_chapas_anteriores"] = {}
    for a in ant:
        P = _pessoas(ant[a], {r["tipo"] for r in ant[a]})
        em10 = {achados["10"][a][n][0] for n in elet["10"]} - {None}
        em20 = {achados["20"][a][n][0] for n in elet["20"]} - {None}
        out["destino_das_chapas_anteriores"][a] = dict(membros=len(P), na_chapa10_2026=len(em10), na_chapa20_2026=len(em20), nas_duas=len(em10 & em20), em_nenhuma=len(set(P) - em10 - em20))
    n26 = {k: set(_pessoas(v, ("nato",))) for k, v in ch.items()}
    cn = Casador(natos24)
    out["natos"] = dict(em_2026=len(n26["10"]), iguais_nas_duas_relacoes=len(n26["10"] & n26["20"]), em_2024=len(natos24),
                        de_2026_que_ja_eram_em_2024=sum(bool(cn.acha(r["nome"], r["tok"])[0]) for r in _pessoas(ch["10"], ("nato",)).values()),
                        categoria_declarada_diferente_entre_as_relacoes=sum(
                            _pessoas(ch["10"], ("nato",))[n]["categoria"] != _pessoas(ch["20"], ("nato",))[n]["categoria"] for n in n26["10"] & n26["20"]))
    (c.RAIZ / "dados" / "chapas_2026.json").write_text(json.dumps(c.mascarar(out), ensure_ascii=False, indent=1), encoding="utf-8")
    return out


if __name__ == "__main__":
    print(json.dumps(main(), ensure_ascii=False, indent=1))
