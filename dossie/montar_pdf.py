"""Dossiê em slides -> PDF (uma página de 1920x1080 por slide) e folha de contato para conferência.

Fonte: dossie/project/deck.json (ordem), dossie/project/deck.css e dossie/project/slides/<id>.html.
Uso: python3 dossie/montar_pdf.py [saída.pdf]      # padrão: dossie/saida/Dossie_Sport_2026.pdf
Precisa de playwright (pip install playwright && playwright install chromium). A saída fica fora do Git."""
from __future__ import annotations
import asyncio, json, sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
PROJ, SAIDA = AQUI / "project", AQUI / "saida"
BASE = ("body{margin:0}h1,h2,h3,p,ul{margin:0}aside{display:none}"
        "section{position:relative;box-sizing:border-box;width:1920px;height:1080px;overflow:hidden}"
        "table{border-collapse:collapse;width:100%}td,th{padding:.55em .6em;border-bottom:1px solid #ccc;text-align:left;line-height:1.3}th{font-weight:700}")
PAGINA = ("@page{size:1920px 1080px;margin:0}html,body{margin:0;background:none}"
          "section{margin:0!important;break-after:page}section:last-of-type{break-after:auto}")


def html() -> tuple[str, list[str]]:
    idx = json.loads((PROJ / "deck.json").read_text(encoding="utf-8"))
    fontes = "".join(f'<link rel="stylesheet" href="{h}">' for h in sorted({f["href"] for f in idx.get("faces", {}).values() if "href" in f}))
    corpo = "".join((PROJ / "slides" / f"{k}.html").read_text(encoding="utf-8") for k in idx["order"])
    css = (PROJ / "deck.css").read_text(encoding="utf-8")
    return f'<!doctype html><html><head><meta charset="utf-8">{fontes}<style>{BASE}{css}</style><style>{PAGINA}</style></head><body>{corpo}</body></html>', idx["order"]


async def main(destino: Path) -> None:
    from playwright.async_api import async_playwright
    SAIDA.mkdir(exist_ok=True); destino.parent.mkdir(parents=True, exist_ok=True)
    doc, ordem = html()
    (SAIDA / "print.html").write_text(doc, encoding="utf-8")
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 1920, "height": 1080})
        await pg.goto((SAIDA / "print.html").as_uri()); await pg.wait_for_timeout(800)
        # conteúdo que passa da área do slide (o rodapé fixo fica em y 996 a 1020)
        estouro = await pg.evaluate("""() => [...document.querySelectorAll('section')].map(s => { const r = s.getBoundingClientRect();
            const f = s.querySelector('.foot'); const lim = f ? f.getBoundingClientRect().top : r.bottom;
            const baixo = Math.max(...[...s.children].filter(c => c !== f && c.tagName !== 'ASIDE').map(c => c.getBoundingClientRect().bottom));
            return [s.id, Math.round(baixo - lim), s.scrollWidth > s.clientWidth + 1]; }).filter(x => x[1] > 0 || x[2])""")
        await pg.pdf(path=str(destino), width="1920px", height="1080px", print_background=True)
        await pg.screenshot(path=str(SAIDA / "contato.png"), full_page=True)
        await b.close()
    print(f"{len(ordem)} slides -> {destino}")
    print("slides com conteúdo sobre o rodapé ou fora da largura:", estouro or "nenhum")


if __name__ == "__main__":
    asyncio.run(main(Path(sys.argv[1]) if len(sys.argv) > 1 else SAIDA / "Dossie_Sport_2026.pdf"))
