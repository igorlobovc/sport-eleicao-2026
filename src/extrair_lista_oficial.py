"""Lista oficial de sócios aptos de 27/11/2026 (documento LAV-F1444BED5E) -> fontes/lista_oficial_2026.csv.

O PDF não tem camada de texto: cada caractere é um desenho vetorial (Form XObject) com nome
FormXob.<estilo><código>. O código segue uma regra fixa (ver `caractere`). O texto é remontado pela
posição de cada desenho e conferido com o SHA-256 que o clube imprime em cada página e no termo de
verificação da última página. Se uma página não fecha com o hash publicado, a extração falha.

Uso: python3 src/extrair_lista_oficial.py [caminho do PDF]
O código do documento, o encadeamento inicial e a raiz são lidos do próprio PDF: serve para a lista definitiva.
A saída tem nome de sócio e fica em fontes/, fora do Git. Nada é impresso além de contagens."""
from __future__ import annotations
import csv, hashlib, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import carregar as c

PDF = c.FONTES / "lista_oficial_2026-11-27.pdf"
CSV = c.FONTES / "lista_oficial_2026.csv"
# Identidade da lista de 27/11/2026, como impressa na capa e no termo de verificação. Uma lista nova traz outra:
# `identidade` lê do próprio PDF, e o teste confere que a de 27/11 é esta.
DOC = "LAV-F1444BED5E"
INICIAL = "857329bc548c5c89f820d6ce4efdf80900883379a24ef90bbef3ec6c8af7e160"
RAIZ = "d115b59467b852dd7f5a8b38cca0178e62f7f81f02bb40174a942aef7d133d5d"
ACENTOS = "ÀÁÂÃÇÉÊÍÓÔÕÚàáâãçéêíóôõú"                                           # códigos 98 a 121
NUM = r"-?\d*\.?\d+"
DESENHO = re.compile(rf"({NUM}) {NUM} {NUM} {NUM} ({NUM}) ({NUM}) cm\s+/(FormXob\.([BRNX])(\d+)) Do")
CATEGORIAS = ("BENEMÉRITO", "SUBSCRITOR", "REMIDO", "PROPRIETÁRIO", "PATRIMONIAIS", "CONTRIBUINTES")
CATEGORIA = re.compile(" (" + "|".join(" ?".join(k) for k in CATEGORIAS) + ")$")   # tolera espaço falso dentro da palavra
COLUNAS = ((38, 70, 331), (436, 470, 730))      # x do nº, do nome e da categoria em cada metade da página


def caractere(k: int) -> str:
    """Código do desenho -> caractere: 0 a 93 é ASCII menos 33; 97 é º; 98 a 121 são os acentuados."""
    return chr(k + 33) if k <= 93 else ("º" if k == 97 else ACENTOS[k - 98])


def _largura(doc, xref: int) -> tuple[float, float]:
    """Menor e maior x do contorno, em fração do corpo (o desenho está em unidades de 1/2048)."""
    s = doc.xref_stream(xref).decode("latin1")
    xs = [float(a) for a, _ in re.findall(rf"({NUM}) ({NUM}) [ml]\b", s)]
    xs += [float(g.split()[4]) for g in re.findall(rf"((?:{NUM} ){{6}})c\b", s)]
    return (min(xs) / 2048, max(xs) / 2048) if xs else (0.0, 0.0)


def linhas(doc, pg, larg: dict) -> list[tuple]:
    """[(y, x inicial, estilo, texto)]: desenhos agrupados por linha. Há espaço onde a folga entre dois contornos
    passa de 0,2 do corpo (negrito, usado nos nomes) ou 0,235 (regular: o I tem margens largas)."""
    its = []
    for tam, x, y, nome, est, k in DESENHO.findall(pg.read_contents().decode("latin1")):
        if nome not in larg:
            larg[nome] = _largura(doc, next(r[0] for r in pg.get_xobjects() if r[1] == nome))
        its.append((float(y), float(x), float(tam), est, caractere(int(k)), larg[nome]))
    its.sort(key=lambda t: (-t[0], t[1]))
    grupos, atual = [], []
    for it in its:
        if atual and abs(atual[-1][0] - it[0]) > 2.2: grupos.append(atual); atual = []
        atual.append(it)
    if atual: grupos.append(atual)
    out = []
    for g in grupos:
        g.sort(key=lambda t: t[1])
        txt, x0, ant = "", g[0][1], None
        for y, x, tam, est, ch, (xmin, xmax) in g:
            if ant is not None:
                folga = (x + xmin * tam) - (ant[1] + ant[5][1] * ant[2])
                if folga > 6 * tam or (est != ant[3] and folga > 1.2 * tam):      # outro bloco na mesma linha
                    out.append((g[0][0], x0, ant[3], txt)); txt, x0 = "", x
                elif folga > (0.2 if est == "B" else 0.235) * tam: txt += " "
            txt += ch; ant = (y, x, tam, est, ch, (xmin, xmax))
        out.append((g[0][0], x0, ant[3], txt))
    return out


def pagina(doc, pg, larg: dict) -> dict:
    L = linhas(doc, pg, larg)
    reg, meta = {}, {}
    corpo = [l for l in L if 60 < l[0] < 500]
    for col, (xn, xnome, xcat) in enumerate(COLUNAS):
        for y, x, est, t in corpo:
            if abs(x - xn) < 6 and est == "R" and re.fullmatch(r"\d{4}", t): reg[(col, round(y))] = {"n": t}
        for y, x, est, t in corpo:
            for (cc, yy), r in reg.items():
                if cc != col or abs(yy - y) >= 2.5: continue
                if abs(x - xnome) < 8:                  # nome longo vem em fonte regular e encosta na categoria
                    m = CATEGORIA.search(t)
                    r["nome"] = t[:m.start()].rstrip() if m else t
                    if m: r["cat"] = m.group(1).replace(" ", "")
                elif abs(x - xcat) < 8 and est == "R": r["cat"] = t.replace(" ", "")
    for y, x, est, t in L:
        if m := re.match(r"SHA-256 desta página: ([0-9a-f]{64})", t): meta["hash"] = m.group(1)
        if m := re.match(r"Encadeamento .*: ([0-9a-f]{64})", t): meta["enc"] = m.group(1)
    meta["registros"] = sorted(reg.values(), key=lambda r: r["n"])
    return meta


def identidade(doc, larg: dict) -> dict:
    """Código do documento, encadeamento inicial e raiz, lidos da capa e do termo de verificação (última página)."""
    capa = " ".join(t for *_, t in linhas(doc, doc[0], larg)); termo = " ".join(t for *_, t in linhas(doc, doc[doc.page_count - 1], larg))
    cod = re.search(r"Documento (LAV-[0-9A-F]+) - Página", capa); raiz = re.search(r"Raiz do encadeamento[^:]*: ([0-9a-f]{64})", capa)
    ini = re.search(r"Encadeamento inicial: ([0-9a-f]{64})", termo); raiz_termo = re.search(r"Raiz do encadeamento: ([0-9a-f]{64})", termo)
    if not (cod and raiz and ini and raiz_termo) or raiz.group(1) != raiz_termo.group(1):
        raise SystemExit("Capa ou termo de verificação fora do formato esperado: confira o PDF e a função identidade.")
    return dict(doc=cod.group(1), inicial=ini.group(1), raiz=raiz.group(1))


def confere(paginas: list[dict], ident: dict | None = None) -> list:
    """Refaz o SHA-256 de cada página e o encadeamento, pelo método do termo de verificação.
    Página = SHA-256 de 'DOC|página|total|encadeamento anterior' + uma linha 'nº;NOME;CATEGORIA' por registro.
    Encadeamento = SHA-256(encadeamento anterior + hash da página). Devolve o que não fecha.
    Sem `ident`, usa a identidade da lista de 27/11/2026."""
    DOC, INICIAL, RAIZ = (ident["doc"], ident["inicial"], ident["raiz"]) if ident else (globals()["DOC"], globals()["INICIAL"], globals()["RAIZ"])
    prev, ruins = INICIAL, []
    for i, p in enumerate(paginas):
        t = f"{DOC}|{i + 2}|{len(paginas) + 2}|{prev}\n" + "\n".join(f"{r['n']};{r.get('nome', '')};{r.get('cat', '')}" for r in p["registros"])
        if hashlib.sha256(t.encode()).hexdigest() != p.get("hash") or hashlib.sha256((prev + p.get("hash", "")).encode()).hexdigest() != p.get("enc"):
            ruins.append(i + 2)
        prev = p.get("enc", "")
    if prev != RAIZ: ruins.append("raiz")
    return ruins


def extrair(caminho: Path = PDF, com_identidade: bool = False):
    import pymupdf
    doc = pymupdf.open(caminho); larg: dict = {}
    P = [pagina(doc, doc[i], larg) for i in range(1, doc.page_count - 1)]
    return (P, identidade(doc, larg)) if com_identidade else P


def main(caminho: Path = PDF) -> dict:
    P, ident = extrair(caminho, com_identidade=True)
    ruins = confere(P, ident)
    if ruins: raise SystemExit(f"Não fecha com o hash publicado: páginas {ruins}. Nada foi gravado.")
    regs = [r for p in P for r in p["registros"]]
    with open(CSV, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter=";"); w.writerow(["n", "nome", "categoria"])
        w.writerows([r["n"], r["nome"], r["cat"]] for r in regs)
    return dict(paginas=len(P), registros=len(regs), paginas_conferidas=len(P), **ident)


if __name__ == "__main__":
    print(main(Path(sys.argv[1]) if len(sys.argv) > 1 else PDF))
