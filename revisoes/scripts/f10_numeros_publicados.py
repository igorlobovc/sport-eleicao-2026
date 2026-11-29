"""Frente 10: numeros do painel (texto corrido e constantes de grafico) e do dossie que nao aparecem em dados/ nem em afirmacoes.csv.
Heuristica: lista os inteiros >= 20 e as porcentagens de cada peca que nao estao no conjunto de numeros de dados/*.json,
dados/csv, afirmacoes.csv (coluna valor e limite) nem sao soma/diferenca/razao simples de dois deles. Revisao manual depois."""
from __future__ import annotations
import csv, html, itertools, json, re
from pathlib import Path
RAIZ = Path(__file__).resolve().parents[2]
def nums(t):
    out = set()
    for m_ in re.finditer(r"(?<![\w,.])(\d{1,3}(?:\.\d{3})+|\d+)(?:,(\d+))?(%?)", t):
        i = int(m_.group(1).replace(".", ""))
        out.add((float(f"{i}.{m_.group(2)}") if m_.group(2) else i, m_.group(3) == "%"))
    return out
pool = set()
def junta(o):
    if isinstance(o, dict): [junta(v) for v in o.values()]
    elif isinstance(o, list): [junta(v) for v in o]
    elif isinstance(o, (int, float)) and not isinstance(o, bool): pool.add(round(o, 4))
for p in (RAIZ / "dados").glob("*.json"): junta(json.loads(p.read_text(encoding="utf-8")))
for p in list((RAIZ / "dados" / "csv").glob("*.csv")) + [RAIZ / "dados" / "apuracao_urnas.csv"]:
    for v, _ in nums(p.read_text(encoding="utf-8").replace(",", " ")): pool.add(v)
for r in csv.DictReader(open(RAIZ / "afirmacoes" / "afirmacoes.csv", encoding="utf-8", newline="")):
    for v, _ in nums(r["valor"] + " " + r["limite"] + " " + r["afirmacao"]): pool.add(v)
ints = sorted(v for v in pool if isinstance(v, int) or float(v).is_integer())
deriv = set()
for a, b in itertools.combinations(ints, 2):
    if a < 20000 and b < 20000: deriv.add(a + b); deriv.add(abs(a - b))
ratios = set()
pos = [a for a in ints if 0 < a < 20000]
for a in pos:
    for b in pos:
        if b > a: ratios.add(round(100 * a / b, 1)); ratios.add(float(round(100 * a / b)))
def conhecido(v, pct):
    if v in pool or v in deriv: return True
    return (pct or isinstance(v, float)) and float(v) in ratios
def texto(h):
    h = re.sub(r"<style.*?</style>", "", h, flags=re.S); h = re.sub(r"<[^>]+>", " ", h); return html.unescape(h)
painel = (RAIZ / "painel" / "index.html").read_text(encoding="utf-8")
i, k = painel.index("const AF="), painel.index("const rd=")
pecas = {"painel (HTML e scripts, sem o registro AF)": texto(painel[:i] + painel[k:])}
for p in sorted((RAIZ / "dossie" / "project" / "slides").glob("*.html")): pecas[f"dossie/{p.stem}"] = texto(p.read_text(encoding="utf-8"))
for nome, t in pecas.items():
    t = re.sub(r"\d{1,2}/\d{1,2}(/\d{2,4})?|\d{1,2}h\d{2}|art\.? ?\d+|arts\. ?\d+( e \d+)?|§+ ?\d+|Portaria \d+(/\d+)?|\d{3}/20\d\d|20[12]\d|#[0-9a-fA-F]{3,6}|\d+px|T\d", " ", t)
    fora = sorted({(v, pct) for v, pct in nums(t) if (v >= 20 or pct) and not conhecido(v, pct)}, key=lambda x: x[0])
    if nome.startswith("painel"): fora = [x for x in fora if x[0] < 100000]
    print(f"{nome}: {len(fora)} sem correspondencia ->", ", ".join((str(v).replace('.', ',') + ('%' if pct else '')) for v, pct in fora)[:900])
