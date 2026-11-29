"""Frente 9 (A60): o que o encadeamento de SHA-256 da lista oficial impede e o que nao impede.
Trabalha sobre uma COPIA do PDF em diretorio temporario; nada e gravado em fontes/. So contagens e veredictos."""
from __future__ import annotations
import copy, csv, hashlib, re, shutil, sys, tempfile
from pathlib import Path
RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "src"))
import pymupdf
import extrair_lista_oficial as e

ORIG = RAIZ / "fontes" / "lista_oficial_2026-11-27.pdf"
tmp = Path(tempfile.mkdtemp(prefix="f9_"))
copia = tmp / "copia.pdf"; shutil.copy(ORIG, copia)
print("copia em diretorio temporario; sha256 da copia == manifesto:", hashlib.sha256(copia.read_bytes()).hexdigest() == "49c0ef7233fb682e4bc2e1cf3339a39f743bcdc09c409b6c314e7c3a9bb932f4")

P, ident = e.extrair(copia, com_identidade=True)
print("1. extracao da copia intacta: paginas", len(P), "registros", sum(len(p["registros"]) for p in P), "| nao fecham:", e.confere(P, ident))

print("2. o metodo do termo, lido do PDF (so linhas sobre o metodo; hashes truncados):")
doc = pymupdf.open(copia); larg = {}
for i in (0, doc.page_count - 1):
    for *_, t in e.linhas(doc, doc[i], larg):
        if re.search(r"SHA-256|ncadeamento|hash|site|divulg|integridade|verific", t, re.I):
            print("   p%d: %s" % (i + 1, re.sub(r"[0-9a-f]{64}", lambda m_: m_.group(0)[:8] + "...", t)[:230]))
print("   assinatura digital no PDF:", any(w.field_type == pymupdf.PDF_WIDGET_TYPE_SIGNATURE for p in doc for w in p.widgets()), "| produtor:", doc.metadata.get("producer"), "| cifragem:", doc.metadata.get("encryption"))

print("3. letra trocada NO PDF (copia): troca-se o desenho de um caractere de nome por outro do mesmo estilo e reextrai-se")
def troca_glifo(pagina: int) -> str:
    """Procura um desenho de letra cuja troca altere exatamente um registro da pagina e diz o que a conferencia acusa."""
    base_regs = [(r["n"], r.get("nome"), r.get("cat")) for r in P[pagina - 1]["registros"]]
    for ordem in range(40, 400, 37):
        d = pymupdf.open(copia); pg = d[pagina]
        xr = pg.get_contents()
        dados = b"".join(d.xref_stream(x) for x in xr).decode("latin1")
        ms = [m_ for m_ in e.DESENHO.finditer(dados) if m_.group(5) == "B" and 60 < float(m_.group(3)) < 500 and int(m_.group(6)) + 33 in range(65, 91)]
        if ordem >= len(ms): break
        alvo = ms[ordem]; k = int(alvo.group(6))
        outro = next(int(m_.group(6)) for m_ in ms if int(m_.group(6)) != k)   # outra letra maiuscula em negrito ja presente na pagina
        novo = dados[:alvo.start(4)] + f"FormXob.B{outro}" + dados[alvo.end(4):]
        d.update_stream(xr[0], novo.encode("latin1"))
        for x in xr[1:]: d.update_stream(x, b"")
        saida = tmp / f"mut_{pagina}.pdf"; d.save(saida, encryption=pymupdf.PDF_ENCRYPT_NONE); d.close()
        P2, id2 = e.extrair(saida, com_identidade=True)
        regs2 = [(r["n"], r.get("nome"), r.get("cat")) for r in P2[pagina - 1]["registros"]]
        mud = sum(a != b for a, b in zip(base_regs, regs2)) + abs(len(base_regs) - len(regs2))
        if mud >= 1:
            return f"pagina {pagina + 1} do PDF: {mud} registro(s) alterado(s) pela troca de um desenho; conferencia acusa {e.confere(P2, id2)}"
    return f"pagina {pagina + 1}: nenhuma troca alterou registro"
for pagina in (1, 41, 57, 100):
    try: print("  ", troca_glifo(pagina))
    except Exception as ex: print("   pagina", pagina + 1, "erro:", type(ex).__name__, str(ex)[:80])

print("4. mutacoes em memoria (uma por vez) e o que confere() acusa")
def muta(nome, f):
    Q = copy.deepcopy(P); f(Q); print(f"   {nome}: {e.confere(Q, ident)}")
def sub_letra(Q):
    r = Q[40]["registros"][3]; s = r["nome"]; i = next(j for j, ch in enumerate(s) if ch.isalpha()); r["nome"] = s[:i] + ("B" if s[i] != "B" else "C") + s[i + 1:]
muta("substituir uma letra (pagina 42)", sub_letra)
muta("trocar a categoria de um registro (pagina 10)", lambda Q: Q[8]["registros"][0].__setitem__("cat", "REMIDO" if Q[8]["registros"][0]["cat"] != "REMIDO" else "SUBSCRITOR"))
muta("tirar um registro (pagina 77)", lambda Q: Q[75]["registros"].pop(5))
muta("trocar dois registros vizinhos de lugar (pagina 30)", lambda Q: Q[28]["registros"].__setitem__(slice(0, 2), Q[28]["registros"][1::-1]))
muta("tirar um espaco de um nome (pagina 5)", lambda Q: Q[3]["registros"][0].__setitem__("nome", Q[3]["registros"][0]["nome"].replace(" ", "", 1)))
muta("mover o ultimo registro da pagina 50 para o inicio da 51", lambda Q: Q[49]["registros"].insert(0, Q[48]["registros"].pop()))
muta("tirar a ultima pagina inteira", lambda Q: Q.pop())

print("5. reemissao: muda-se um nome e refaz-se a cadeia com o MESMO codigo e o MESMO encadeamento inicial")
Q = copy.deepcopy(P); sub_letra(Q); prev = ident["inicial"]; mudou = 0
for i, p in enumerate(Q):
    t = f"{ident['doc']}|{i + 2}|{len(Q) + 2}|{prev}\n" + "\n".join(f"{r['n']};{r.get('nome', '')};{r.get('cat', '')}" for r in p["registros"])
    h = hashlib.sha256(t.encode()).hexdigest(); enc = hashlib.sha256((prev + h).encode()).hexdigest()
    mudou += h != p["hash"]; p["hash"], p["enc"] = h, enc; prev = enc
id_f = dict(ident, raiz=prev)
print("   paginas com hash novo:", mudou, "(da pagina alterada ate a ultima) | raiz nova difere da impressa:", prev != ident["raiz"])
print("   confere(lista alterada, identidade com a raiz nova):", e.confere(Q, id_f), "-> documento refeito e internamente coerente")
print("   confere(lista alterada, raiz registrada no repositorio):", e.confere(Q)[-1:], "-> so a raiz guardada fora do documento acusa")

print("6. o encadeamento inicial sai de algo publico?")
cands = {"DOC": ident["doc"], "DOC minusculo": ident["doc"].lower(), "sufixo": ident["doc"].split("-")[1], "vazio": "", "DOC|1|102": f"{ident['doc']}|1|102", "DOC|1|102|": f"{ident['doc']}|1|102|", "DOC|0": f"{ident['doc']}|0",
         "27/11/2026": "27/11/2026", "2026-11-27": "2026-11-27", "DOC|27/11/2026": f"{ident['doc']}|27/11/2026", "DOC|2026-11-27": f"{ident['doc']}|2026-11-27"}
capa = "\n".join(t for *_, t in e.linhas(doc, doc[0], larg))
cands["texto da capa remontado"] = capa
ach = [k for k, v in cands.items() if hashlib.sha256(v.encode()).hexdigest() == ident["inicial"]]
print("   tentativas:", len(cands), "| alguma reproduz o encadeamento inicial:", ach or "nenhuma")
print("   -> a capa (data de emissao, base de pagamentos, observacoes) entra no hash de alguma pagina? formula da pagina = DOC|pagina|total|anterior + registros: nao entra, salvo se o inicial for hash da capa (nao reproduzido aqui).")

print("7. o CSV usado nas analises e o que sai do PDF?")
regs = [r for p in P for r in p["registros"]]
with open(RAIZ / "fontes" / "lista_oficial_2026.csv", encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f, delimiter=";"))
dif = sum(1 for a, b in zip(regs, rows) if (a["n"], a["nome"], a["cat"]) != (b["n"], b["nome"], b["categoria"]))
print("   registros PDF:", len(regs), "| linhas CSV:", len(rows), "| diferentes:", dif)
print("   numeracao: primeiro", regs[0]["n"], "| ultimo", regs[-1]["n"], "| sequencia sem falha:", [int(r["n"]) for r in regs] == list(range(1, len(regs) + 1)))
print("   test_extracao_lista_oficial le o PDF; carregar.lista_oficial_2026 le o CSV. Nenhum teste compara os dois: so o SHA-256 do MANIFESTO.")
shutil.rmtree(tmp)
