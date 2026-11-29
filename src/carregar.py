"""Leitura e normalização das fontes. Nenhuma função deste módulo imprime dado pessoal."""
from __future__ import annotations
import csv, json, os, re, sqlite3, unicodedata
from datetime import date, datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
FONTES = RAIZ / "fontes"
STATUS = {"Inativo-inadimplente", "Finalizado", "Cancelado", "Ativo", "Permuta",
          "Inativo-não-renovado", "Desligado", "Ativo-não-renovado", "Upgrade", "Downgrade"}
ATIVOS = {"Ativo", "Ativo-não-renovado", "Permuta"}
PARTICULAS = {"DE", "DA", "DO", "DAS", "DOS", "E"}


def norm(nome) -> str:
    """Nome em maiúsculas ASCII, só letras, sem espaços (chave de cruzamento exato)."""
    s = unicodedata.normalize("NFKD", str(nome or "")).encode("ascii", "ignore").decode().upper()
    return re.sub(r"[^A-Z]", "", s)


def tokens(nome) -> list[str]:
    s = unicodedata.normalize("NFKD", str(nome or "")).encode("ascii", "ignore").decode().upper()
    return [t for t in re.sub(r"[^A-Z ]", " ", s).split() if t]


def faixa(cat: str) -> str | None:
    c = norm(cat)
    if "CONTRIBUINTE" in c: return "C"
    if "PATRIMONIA" in c: return "P"
    if any(c.startswith(k) for k in ("REMID", "SUBSCRITOR", "PROPRIETARI", "BENEMERIT")): return "I"
    return None


def _data(s) -> date | None:
    if isinstance(s, datetime): return s.date()
    if isinstance(s, date): return s
    s = str(s or "").strip()[:10]
    for f in ("%Y-%m-%d", "%d/%m/%Y"):
        try: return datetime.strptime(s, f).date()
        except ValueError: pass
    return None


def base_contratos(caminho: Path | None = None) -> list[dict]:
    """Base de contratos de 29/11/2025. Trata as linhas em que a coluna de situação veio vazia e o resto deslocou."""
    caminho = caminho or FONTES / "contratos_nov2025.csv"
    csv.field_size_limit(10**9)
    out = []
    with open(caminho, encoding="utf-8", errors="replace", newline="") as f:
        rd = csv.reader(f); next(rd)
        for x in rd:
            if len(x) != 7: continue
            if x[2] in STATUS:
                plano, contrato, st, nome, cpf, _email, nasc = x; torta = False
            elif faixa(x[0]) or x[0]:
                plano, contrato, nome, cpf = x[0], x[1], x[2], x[3]; st, nasc, torta = "", "", True
            else:
                continue
            dig = re.sub(r"\D", "", cpf)
            out.append(dict(nome=norm(nome), tok=tokens(nome), faixa=faixa(plano), status=st, ativo=st in ATIVOS,
                            cpf_meio=dig if len(dig) >= 5 else "", nasc=_data(nasc), torta=torta))
    return out


def caderno_2024(caminho: Path | None = None) -> list[dict]:
    import openpyxl
    caminho = caminho or FONTES / "caderno_2024.xlsx"
    wb = openpyxl.load_workbook(caminho, read_only=True)
    out = []
    for i, ws in enumerate(wb.worksheets):
        for r in ws.iter_rows(values_only=True):
            if not r or not isinstance(r[0], (int, float)): continue
            if i == 0: _seq, cod, nome, cpf, adm, cat, urna, dn = r[:8]
            else: _seq, cod, nome, cpf, dn, adm, cat, urna = r[:8]
            try: urna = int(float(urna))
            except (TypeError, ValueError): continue
            m = re.match(r"(\d{2})/(\d{2})", str(dn or ""))
            out.append(dict(nome=norm(nome), tok=tokens(nome), urna=urna, faixa="I" if urna <= 2 else "P" if urna <= 8 else "C",
                            cat=str(cat or "").strip().upper(), adm=_data(adm), ddmm=(m.group(1), m.group(2)) if m else None))
    return out


def _db(caminho: Path | None = None):
    return sqlite3.connect(caminho or FONTES / "checagem.sqlite")


def lista_2025(caminho: Path | None = None) -> list[dict]:
    out = []
    for nome, cpf, nasc in _db(caminho).execute("select nome, cpf_masc, nascimento from aptos_2025 order by seq"):
        out.append(dict(nome=norm(nome), tok=tokens(nome), cpf_meio=re.sub(r"\D", "", cpf or ""), nasc=_data(nasc)))
    return out


def listagem_2026(caminho: Path | None = None) -> list[dict]:
    return [dict(nome=norm(n), tok=tokens(n), faixa=faixa(c), cat=c) for n, c in _db(caminho).execute("select nome, categoria from socios_2026 order by id")]


def lista_oficial_2026(caminho: Path | None = None) -> list[dict]:
    """Lista oficial de 27/11/2026 (6.590 nomes), gravada por src/extrair_lista_oficial.py depois de conferir o hash de cada página."""
    with open(caminho or FONTES / "lista_oficial_2026.csv", encoding="utf-8", newline="") as f:
        return [dict(nome=norm(r["nome"]), tok=tokens(r["nome"]), faixa=faixa(r["categoria"]), cat=r["categoria"]) for r in csv.DictReader(f, delimiter=";")]


ARQUIVOS_2018 = ("socios_2018_geral.xlsx", "socios_2018_especiais.xlsx", "socios_2018_patrimonial_1.xlsx",
                 "socios_2018_patrimonial_2.xlsx", "socios_2018_patrimonial_3.xlsx")


def socios_2018(pasta: Path | None = None, repetidas: bool = False) -> list[dict]:
    """Listas de sócios de 2018 (título, nome, categoria, admissão, nascimento), com admissões até 16/12/2017.
    A planilha de especiais repete os títulos da geral: por padrão sai uma linha por título + nome.
    Linha sem categoria de sócio é cabeçalho repetido dentro da planilha e fica de fora."""
    import openpyxl
    out, visto = [], set()
    for arq in ARQUIVOS_2018:
        ws = openpyxl.load_workbook((pasta or FONTES) / arq, read_only=True, data_only=True).worksheets[0]
        col = None
        for r in ws.iter_rows(values_only=True):
            if col is None:
                cab = [norm(v) for v in r]
                if "NOME" in cab: col = {k: cab.index(k) if k in cab else next(i for i, v in enumerate(cab) if v.startswith(k)) for k in ("TITULO", "NOME", "CATEGORIA", "ADMISS", "NASC")}
                continue
            nome = r[col["NOME"]]
            cat = str(r[col["CATEGORIA"]] or "").strip().upper()
            if not nome or faixa(cat) is None: continue
            chave = (str(r[col["TITULO"]]).strip(), norm(nome))
            if chave in visto and not repetidas: continue
            visto.add(chave)
            out.append(dict(nome=norm(nome), tok=tokens(nome), cat=cat, faixa=faixa(cat), adm=_data(r[col["ADMISS"]]), nasc=_data(r[col["NASC"]]), arquivo=arq))
    return out


def mascarar(o):
    """Regra do AGENTS.md: contagem de pessoas entre 1 e 4 não vai para dados/. Vira 'menos de 5'."""
    if isinstance(o, dict): return {k: mascarar(v) for k, v in o.items()}
    if isinstance(o, list): return [mascarar(v) for v in o]
    if isinstance(o, int) and not isinstance(o, bool) and 0 < o < 5: return "menos de 5"
    return o


def gravar(nome: str, out, mascara: bool = True) -> None:
    """Grava dados/<nome>. Com SPORT_SO_CONFERIR=1 (é como os testes rodam) não grava nada:
    confere se o que seria gravado é o que já está no arquivo e acusa dados/ desatualizado."""
    texto = json.dumps(mascarar(out) if mascara else out, ensure_ascii=False, indent=1)
    arq = RAIZ / "dados" / nome
    if os.environ.get("SPORT_SO_CONFERIR") == "1":
        assert arq.exists() and json.loads(arq.read_text(encoding="utf-8")) == json.loads(texto), f"dados/{nome} não é o que o script gera: rode o script de src/ e confira"
        return
    arq.write_text(texto, encoding="utf-8")
