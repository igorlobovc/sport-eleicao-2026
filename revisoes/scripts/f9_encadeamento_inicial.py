"""Frente 9: o termo diz que o encadeamento comeca em SHA-256("DOCUMENTO|base ...|emissao ...|N socios|T paginas").
Tenta reproduzir o encadeamento inicial com o que a capa informa. Nao le dado de socio."""
import hashlib, itertools, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
import extrair_lista_oficial as e
docs = [e.DOC, "DOCUMENTO " + e.DOC, "documento " + e.DOC]
bases = ["25/11/2026", "2026-11-25", "pagamentos registrados até 25/11/2026", "pagamentos registrados ate 25/11/2026", "25/11/2026 23h59", "2026-11-25T23:59:59"]
emis = ["27/11/2026 19h23", "27/11/2026 19:23", "2026-11-27 19:23", "2026-11-27T19:23", "2026-11-27T19:23:16", "2026-11-27 19:23:16", "27/11/2026", "2026-11-27", "27/11/2026 19h23min", "27/11/2026 16h23", "2026-11-27T16:23:16", "20261127192316"]
ns = ["6590", "6.590"]; ts = ["102", "100"]
n = 0; ach = []
for d, b, em, s, t in itertools.product(docs, bases, emis, ns, ts):
    for pb, pe, ss, st in itertools.product(("base ", "", "base: ", "base de dados: "), ("emissão ", "", "emissao ", "emissão: ", "emitido em "), (" sócios", "", " socios"), (" páginas", "", " paginas")):
        txt = f"{d}|{pb}{b}|{pe}{em}|{s}{ss}|{t}{st}"; n += 1
        if hashlib.sha256(txt.encode()).hexdigest() == e.INICIAL: ach.append(txt)
print("formatos tentados:", n, "| reproduzem o encadeamento inicial:", len(ach))
for a in ach: print("  ", a)
