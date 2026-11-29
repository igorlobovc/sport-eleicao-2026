"""Frente 11: frases do painel, do dossie, dos pedidos e do registro que atribuem ato a alguem ou tratam
'sem contrato na base' como irregularidade. Imprime arquivo, termo e contagem; o texto e do proprio repositorio."""
import html, re
from pathlib import Path
RAIZ = Path(__file__).resolve().parents[2]
TERMOS = {"voto fabricado / socio fabricado": r"fabricad", "pagavam / pagava (situacao na base lida como pagamento)": r"\bpagava", "grupo de risco": r"grupos? de risco",
          "voto dirigido": r"voto dirigido", "entrada em massa / quitar em lote": r"entrada em massa|quitar em lote", "criar / criou (Isentos, categoria)": r"mais barata de criar|criou Isentos",
          "titular novo (afirmado)": r"com titular novo", "anistia": r"[Aa]nistia", "irregular / fraude / beneficiad": r"irregular|fraud|beneficiad", "pagou / pago por terceiro": r"pagou|por terceiro"}
arqs = [RAIZ / "painel" / "index.html", RAIZ / "docs" / "pedidos.md", RAIZ / "docs" / "auditoria.md", RAIZ / "afirmacoes" / "afirmacoes.csv", RAIZ / "README.md"] + sorted((RAIZ / "dossie" / "project" / "slides").glob("*.html"))
for a in arqs:
    t = a.read_text(encoding="utf-8")
    if a.name == "index.html":
        i, k = t.index("const AF="), t.index("const rd="); t = t[:i] + t[k:]
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    ach = {k_: len(re.findall(rx, t)) for k_, rx in TERMOS.items()}
    ach = {k_: v for k_, v in ach.items() if v}
    if ach: print(f"{a.relative_to(RAIZ)}: {ach}")
