"""Conselho da Chapa 20 de 2024 (análise de requisitos da Comissão, lida por OCR): quantos integrantes
seguem aptos na lista de 2025 e na listagem de 2026. Entradas em fontes/ (fora do Git).
Grava dados/chapa20_2024.json só com contagens. Precisa de python-docx e rapidfuzz."""
from __future__ import annotations
import collections, json, re, warnings
import carregar as c, aproximado

RUIDO = re.compile(r"CHAPA|CONSELHO|SPORT|ELEI|CLUB|CARGO|NOME|SITUA|CATEG|COMISS|REQUISIT|CANDIDAT|TITULAR|SUPLENTE|NATO|ANALISE|BIENIO")
CATS = ("PATRIMONIAL", "CONTRIBUINTE", "REMIDO", "SUBSCRITOR", "PROPRIETARIO", "BENEMERITO")
SUFIXOS = ("FILHO", "JUNIOR", "NETO", "SOBRINHO", "SEGUNDO")


def _nome(s) -> bool:
    return isinstance(s, str) and len(s.split()) >= 2 and not RUIDO.search(c.norm(s)) and c.norm(s) not in CATS


def integrantes() -> dict:
    """{(tipo, número): [leituras do nome]}: as três leituras do mesmo PDF se completam."""
    import docx, openpyxl
    warnings.filterwarnings("ignore")
    k = collections.defaultdict(list)
    for arq in ("chapa20_titulares.docx", "chapa20_suplentes.docx"):
        for i, t in enumerate(docx.Document(c.FONTES / arq).tables):
            for row in t.rows:
                v = [x.text.strip() for x in row.cells]
                tipo = "SUPLENTE" if (arq.endswith("suplentes.docx") and i > 0) or "SUPLENTE" in c.norm(v[1]) else "TITULAR"
                if v[0].isdigit() and _nome(v[3]): k[(tipo, int(v[0]))].append(c.norm(v[3]))
    for row in openpyxl.load_workbook(c.FONTES / "chapa20_2024.xlsx", read_only=True, data_only=True).active.iter_rows(values_only=True):
        v = [str(x).strip() if x is not None else "" for x in row]
        nomes, j = [x for x in v[1:] if _nome(x)], c.norm(" ".join(v))
        tipo = next((t for t in ("SUPLENTE", "NATO", "TITULAR") if t in j), None)
        if v[0].isdigit() and nomes and tipo: k[(tipo, int(v[0]))].append(c.norm(max(nomes, key=len)))
    return {ch: list(dict.fromkeys(ns)) for ch, ns in k.items()}


def main() -> dict:
    from rapidfuzz import fuzz, process
    cad, listas = c.caderno_2024(), {"2024": c.caderno_2024(), "2025": c.lista_2025(), "2026": c.listagem_2026()}
    nomes = {a: list({r["nome"] for r in rs}) for a, rs in listas.items()}
    colado = {a: [n.replace(" ", "") for n in ns] for a, ns in nomes.items()}
    conj = {a: set(ns) for a, ns in nomes.items()}

    def ger(n):
        return {t for t in n.split() if t in aproximado.GERACAO} or {x for x in SUFIXOS if n.replace(" ", "").endswith(x)}

    def acha(n, ano):  # exato; ou aproximado sem espaços, mesma geração: >= 92, ou >= 85 com folga de 5 sobre o segundo
        if n in conj[ano]: return n
        cs = [(nomes[ano][i], s) for _, s, i in process.extract(n.replace(" ", ""), colado[ano], scorer=fuzz.ratio, limit=5, score_cutoff=80) if ger(nomes[ano][i]) == ger(n)]
        if cs and (cs[0][1] >= 92 or (cs[0][1] >= 85 and cs[0][1] - (cs[1][1] if len(cs) > 1 else 0) >= 5)): return cs[0][0]
        return None
    f24 = {}
    for r in sorted(cad, key=lambda r: r["urna"]): f24.setdefault(r["nome"], r["faixa"])
    R = []
    for (tipo, _), ns in integrantes().items():
        c24 = next((m for m in (acha(n, "2024") for n in ns) if m), None)
        tenta = ([c24] if c24 else []) + ns
        R.append(dict(tipo=tipo, faixa=f24.get(c24), em={a: any(acha(n, a) for n in tenta) for a in listas}))
    ok = [r for r in R if r["em"]["2024"]]
    cont = lambda rs: dict(n=len(rs), na_lista_2025=sum(r["em"]["2025"] for r in rs), na_listagem_2026=sum(r["em"]["2026"] for r in rs))
    out = dict(lidos=len(R), localizados_no_caderno_2024=cont(ok),
               por_tipo={t: cont([r for r in ok if r["tipo"] == t]) for t in ("NATO", "TITULAR", "SUPLENTE")},
               por_faixa_2024={f: cont([r for r in ok if r["faixa"] == f]) for f in "CPI"})
    (c.RAIZ / "dados" / "chapa20_2024.json").write_text(json.dumps(c.mascarar(out), ensure_ascii=False, indent=1), encoding="utf-8")
    return out


if __name__ == "__main__":
    for k, v in main().items(): print(k, v)
