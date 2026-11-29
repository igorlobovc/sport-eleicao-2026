"""Abre painel/index.html em 1100 e 390 px, passa por todas as abas e acusa erro de script ou conteúdo fora da largura.

Uso: python3 painel/conferir.py [--fotos] [--offline]     # --fotos grava painel/saida/<aba>_<largura>.png
Precisa de playwright (pip install playwright && playwright install chromium). Sai com código 1 se achar problema."""
from __future__ import annotations
import asyncio, re, sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
PAGINA = AQUI / "index.html"


async def main(fotos: bool, offline: bool = False) -> int:
    from playwright.async_api import async_playwright
    abas = re.findall(r'data-tab="([a-z]+)"', PAGINA.read_text(encoding="utf-8"))
    problemas: list[str] = []
    if fotos: (AQUI / "saida").mkdir(exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for largura in (1100, 390):
            pg = await b.new_page(viewport={"width": largura, "height": 900})
            if offline:
                async def fonte_local(route):
                    await route.fulfill(status=200, content_type="text/css", body="/* Verificação offline: usa fontes de sistema já previstas no painel. */")
                await pg.route("https://fonts.googleapis.com/**", fonte_local)
            pg.on("pageerror", lambda e: problemas.append(f"erro de script: {e}"))
            pg.on("console", lambda m: problemas.append(f"console: {m.text}") if m.type == "error" else None)
            for aba in abas:
                await pg.goto(f"{PAGINA.as_uri()}#{aba}", wait_until="domcontentloaded" if offline else "load"); await pg.wait_for_timeout(250)
                sobra = await pg.evaluate("document.documentElement.scrollWidth - window.innerWidth")
                visivel = await pg.evaluate('[...document.querySelectorAll("[role=tabpanel]")].filter(x => !x.hidden).map(x => x.id).join(",")')
                if sobra > 0: problemas.append(f"{aba} em {largura}px: {sobra}px fora da largura")
                if visivel != f"p-{aba}": problemas.append(f"{aba} em {largura}px: painel visível é '{visivel}'")
                if fotos: await pg.screenshot(path=str(AQUI / "saida" / f"{aba}_{largura}.png"), full_page=True)
            await pg.close()
        await b.close()
    print(f"{len(abas)} abas em duas larguras" + (" (offline, fontes de sistema)" if offline else "") + ":", "sem problemas" if not problemas else "")
    for x in problemas: print(" -", x)
    return 1 if problemas else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main("--fotos" in sys.argv, "--offline" in sys.argv)))
