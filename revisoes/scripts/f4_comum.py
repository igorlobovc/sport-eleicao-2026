"""Leitura independente das listas para as frentes 4, 9, 10 e 11. Nao imprime dado pessoal.
Normalizacao propria (nao usa carregar.norm). A base de contratos e lida por carregar.base_contratos
(so leitura; o campo 'nome' dela vem de carregar.norm) e tambem por leitura crua, para comparar."""
from __future__ import annotations
import csv, re, sqlite3, sys, unicodedata
from pathlib import Path
RAIZ = Path(__file__).resolve().parents[2]
F = RAIZ / "fontes"
sys.path.insert(0, str(RAIZ / "src"))


def norm(s) -> str:
    s = unicodedata.normalize("NFD", str(s or ""))
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn").upper()
    return "".join(ch for ch in s if "A" <= ch <= "Z")


def faixa(cat: str) -> str:
    c = norm(cat)
    if "CONTRIBUINTE" in c: return "C"
    if "PATRIMONIA" in c: return "P"
    if c[:5] in ("REMID", "SUBSC", "PROPR", "BENEM"): return "I"
    return "?"


def db():
    return sqlite3.connect(f"file:{F / 'checagem.sqlite'}?mode=ro", uri=True)


def l0411():
    return [dict(nome=norm(n), bruto=n, cat=norm(c)[:5], faixa=faixa(c), pag=p) for n, c, p in db().execute("select nome, categoria, pagina from socios_2026 order by id")]


def l2025():
    return [dict(nome=norm(n), cpf=re.sub(r"\D", "", c or ""), nasc=(d or "")[:10]) for n, c, d in db().execute("select nome, cpf_masc, nascimento from aptos_2025 order by seq")]


def oficial(caminho=None):
    with open(caminho or F / "lista_oficial_2026.csv", encoding="utf-8", newline="") as f:
        return [dict(nome=norm(r["nome"]), bruto=r["nome"], cat=norm(r["categoria"])[:5], faixa=faixa(r["categoria"])) for r in csv.DictReader(f, delimiter=";")]


def base():
    import carregar
    return carregar.base_contratos()


def caderno():
    import carregar
    return carregar.caderno_2024()


def m(n: int):
    """Regra do AGENTS.md: contagem de 1 a 4 vira 'menos de 5'."""
    return "menos de 5" if isinstance(n, int) and 0 < n < 5 else n


# ---- estatistica sem scipy
import math as _m


def chi2_sf(x: float, gl: int) -> float:
    if gl == 1: return _m.erfc(_m.sqrt(x / 2))
    if gl == 2: return _m.exp(-x / 2)
    if gl == 3: return _m.erfc(_m.sqrt(x / 2)) + _m.sqrt(2 * x / _m.pi) * _m.exp(-x / 2)
    raise ValueError(gl)


def binom_p(k: int, n: int, p: float) -> float:
    """Teste binomial exato bilateral (soma das probabilidades <= a observada)."""
    pmf = [_m.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(n + 1)]
    return min(1.0, sum(v for v in pmf if v <= pmf[k] * (1 + 1e-9)))
