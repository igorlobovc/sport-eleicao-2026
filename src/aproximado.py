"""Busca de nome escrito de outro jeito (truncado, abreviado, nome do meio omitido, grafia próxima).
Usada só como teste de sensibilidade: os cruzamentos oficiais são por nome exato."""
from __future__ import annotations
import collections, difflib
from carregar import PARTICULAS

GERACAO = {"FILHO", "JUNIOR", "JR", "NETO", "SOBRINHO", "SEGUNDO", "FILHA", "NETA", "II", "III"}


def indice(registros) -> dict:
    idx = collections.defaultdict(dict)
    for r in registros:
        if r["tok"]: idx[r["tok"][0]].setdefault(r["nome"], r["tok"])
    return idx


def vizinho(x: dict, idx: dict) -> str | None:
    tx = [t for t in x["tok"] if t not in PARTICULAS]
    if len(tx) < 2: return None
    gx = {t for t in tx if t in GERACAO}
    achado = None
    for n, tok in idx.get(x["tok"][0], {}).items():
        if n == x["nome"]: continue
        tb = [t for t in tok if t not in PARTICULAS]
        if len(tb) < 2 or {t for t in tb if t in GERACAO} != gx: continue   # pai e filho não são a mesma pessoa
        if (n.startswith(x["nome"]) or x["nome"].startswith(n)) and min(len(tb), len(tx)) >= 3: return "truncado"
        if tb[0] == tx[0] and tb[-1] == tx[-1]:
            a, b = (tx, tb) if len(tx) <= len(tb) else (tb, tx)
            it = iter(b[1:-1])
            casa = all(any(m == t or (len(m) == 1 and t.startswith(m)) or (len(t) == 1 and m.startswith(t)) for t in it) for m in a[1:-1])
            if casa and len(a) >= 3 and any(len(m) == 1 for m in a[1:-1] + b[1:-1]): achado = achado or "abreviado"
            elif casa and len(a) >= 3 and len(a) < len(b): achado = achado or "nome do meio omitido"
            if difflib.SequenceMatcher(None, n, x["nome"]).ratio() >= .93: achado = achado or "grafia"
    return achado
