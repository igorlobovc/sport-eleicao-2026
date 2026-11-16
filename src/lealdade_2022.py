"""Conselho da chapa Lealdade ao Sport (2022): quantos integrantes estão no caderno de 2024, na lista de 2025,
na listagem de 2026 e na base de 29/11/2025. Entrada em fontes/ (fora do Git; tem telefone).
Grava dados/lealdade_2022.json só com contagens. Precisa de rapidfuzz."""
from __future__ import annotations
import collections, csv, json
import carregar as c, aproximado


def main() -> dict:
    from rapidfuzz import fuzz, process
    rows = [r for r in csv.reader(open(c.FONTES / "lealdade_2022.csv", encoding="utf-8")) if r and r[0].strip() and c.norm(r[0]) != "NOME"]
    TOK = {c.norm(r[0]): c.tokens(r[0]) for r in rows}
    cad, base = c.caderno_2024(), c.base_contratos()
    listas = {"2024": cad, "2025": c.lista_2025(), "2026": c.listagem_2026(), "base": base}
    tok = {a: {r["nome"]: r["tok"] for r in rs if r["tok"]} for a, rs in listas.items()}
    nomes = {a: list(t) for a, t in tok.items()}
    prim = {a: collections.defaultdict(list) for a in tok}
    for a, t in tok.items():
        for n, tk in t.items(): prim[a][tk[0]].append(n)
    PART, GER = c.PARTICULAS, aproximado.GERACAO

    def sub(x, y):  # tokens de x aparecem em ordem em y
        it = iter(y); return all(t in it for t in x)

    def acha(n, ano, tk=None):
        """exato; grafia (>= 92, ou >= 85 com folga de 5, mesma geração); parcial (sobrenome omitido, candidato único)."""
        if n in tok[ano]: return n, "exato"
        tk = tk or TOK.get(n) or []
        g = {t for t in tk if t in GER}
        cs = [(nomes[ano][i], s) for _, s, i in process.extract(n, nomes[ano], scorer=fuzz.ratio, limit=5, score_cutoff=80) if {t for t in tok[ano][nomes[ano][i]] if t in GER} == g]
        if cs and (cs[0][1] >= 92 or (cs[0][1] >= 85 and cs[0][1] - (cs[1][1] if len(cs) > 1 else 0) >= 5)): return cs[0][0], "grafia"
        t = [x for x in tk if x not in PART]
        if len(t) >= 3:
            ps = []
            for m in prim[ano].get(t[0], []):
                mt = [x for x in tok[ano][m] if x not in PART]
                if {x for x in mt if x in GER} == g and mt[-1] == t[-1] and (sub(t, mt) or sub(mt, t)): ps.append(m)
            if len(ps) == 1: return ps[0], "parcial"
        return None, None
    f24 = {}
    for r in sorted(cad, key=lambda r: r["urna"]): f24.setdefault(r["nome"], r["faixa"])
    porb = collections.defaultdict(list)
    for r in base: porb[r["nome"]].append(r)
    R = []
    for n in TOK:
        m = {a: acha(n, a) for a in listas}
        c24 = m["2024"][0]
        for a in ("2025", "2026", "base"):
            if not m[a][0] and c24: m[a] = acha(c24, a, tok["2024"][c24])
        b = porb.get(m["base"][0], [])
        R.append(dict(m={a: v[1] for a, v in m.items()}, faixa24=f24.get(c24), faixa_base=(([x for x in b if x["ativo"]] or b)[0]["faixa"] if b else None)))
    fora = [r for r in R if not r["m"]["2026"]]
    ok24 = [r for r in R if r["m"]["2024"]]
    out = dict(
        integrantes=len(R),
        presentes={a: sum(bool(r["m"][a]) for r in R) for a in listas},
        modo_da_correspondencia={a: dict(collections.Counter(r["m"][a] for r in R if r["m"][a])) for a in listas},
        por_faixa_2024={f: dict(n=sum(r["faixa24"] == f for r in ok24), na_lista_2025=sum(bool(r["m"]["2025"]) for r in ok24 if r["faixa24"] == f), na_listagem_2026=sum(bool(r["m"]["2026"]) for r in ok24 if r["faixa24"] == f)) for f in "CPI"},
        fora_de_2026=dict(n=len(fora), na_base=sum(bool(r["m"]["base"]) for r in fora), faixa_na_base=dict(collections.Counter(r["faixa_base"] or "nao_localizado" for r in fora))),
    )
    (c.RAIZ / "dados" / "lealdade_2022.json").write_text(json.dumps(c.mascarar(out), ensure_ascii=False, indent=1), encoding="utf-8")
    return out


if __name__ == "__main__":
    for k, v in main().items(): print(k, v)
