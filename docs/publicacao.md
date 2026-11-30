# Atualizar o painel, o dossiê e o PDF

O painel e o dossiê são derivados de `dados/` e de `afirmacoes/afirmacoes.csv`. Muda-se o número primeiro, depois as duas peças, no mesmo commit.

## Onde está cada peça

| Peça | Fonte no repositório | Publicado em |
|---|---|---|
| Painel | `painel/index.html` (um arquivo; dados nas constantes `AF`, `Q`, `HS`, `CM`, `ST`, `G`, `COMP`, `LB` e `A`) | https://claude.ai/artifact/U8LaaQ4ZcFX3ceyCgksKwj |
| Dossiê | `dossie/project/deck.json` (ordem), `dossie/project/deck.css`, `dossie/project/slides/<id>.html` | https://claude.ai/artifact/7cEWDdmCnghskERcgEse6t |
| PDF do dossiê | gerado por `dossie/montar_pdf.py` em `dossie/saida/` (fora do Git) | Drive, pasta `02 Dossiê` |
| Painel no site com senha | o mesmo `painel/index.html`, sem o esqueleto da página (do `<title>` ao último `</script>`), por envio assinado | https://painel-s26.operacao-2026-report.workers.dev/ |

## Passos

1. Refazer os números: os scripts de `src/`, na ordem de `AGENTS.md`, seção 7. Atualizar `afirmacoes.csv`, o teste e `docs/mudancas.md`.
2. Painel: corrigir `painel/index.html`. O registro `AF` é cópia do CSV; `Q` e `HS` vêm de `dados/modelo.json`, bloco `lista_oficial`. Trocar a data do cabeçalho ("atualizado em").
3. Dossiê: corrigir os slides em `dossie/project/slides/`. Um slide novo é um arquivo novo e o id dele em `order`, no `deck.json`. Nenhuma fonte abaixo de 24 px.
4. Conferir:

```
python3 -m pytest -q testes                 # test_publicacao.py compara painel e dossiê com dados/
pip install -r requirements-publicacao.txt && playwright install chromium   # uma vez
python3 painel/conferir.py                  # abre as 10 abas em 1100 e 390 px
python3 dossie/montar_pdf.py                # gera o PDF e dossie/saida/contato.png; olhar a folha de contato
```

5. Commit na branch do assunto, com o painel e o dossiê no mesmo commit do número.
6. Publicar. Só com pedido do Igor (`AGENTS.md`, seção 6):
   - Painel: publicar `painel/index.html` como `index.html` do artefato do painel.
   - Dossiê: publicar os arquivos alterados de `dossie/project/` nos mesmos caminhos (`project/deck.json`, `project/slides/<id>.html`) do artefato do dossiê.
   - PDF: subir `dossie/saida/Dossie_Sport_2026.pdf` à pasta `02 Dossiê` do Drive com a data no nome e mover o anterior para `05 Arquivo · versões anteriores`.
   - Depois de subir o PDF: trocar em `painel/index.html` a linha "Dossiê em PDF" (data e id do arquivo no Drive) e publicar o painel de novo. Se a troca for feita só no artefato, igualar o repositório no commit seguinte.
   - Registrar a publicação em `docs/mudancas.md` e na tabela abaixo: data, commit de origem e o que ficou sem atualizar.
   - Sem ferramenta de artefatos ou de Drive na sessão, parar depois do commit e do `git push` e pedir a publicação no projeto Sport ELEICOES do claude.ai: "Publique o painel e o dossiê da branch <nome> e suba o PDF ao Drive."

## Publicações

| Data | Commit de origem | O que foi publicado | Ficou sem atualizar |
|---|---|---|---|
| 29/11/2026, 11h25 | `54b29e5` | Painel, dossiê (15 slides alterados) e PDF de 29/11 no Drive | GitHub (sem push), planilha da fonte da verdade, documento do projeto e índice do Drive |
| 29/11/2026, 16h25 | `3595361` | Painel no artefato e no site com senha (painel inteiro, por decisão do Igor) | Dossiê, PDF, GitHub, planilha da fonte da verdade, documento do projeto e índice do Drive |
| 29/11/2026, 19h15 | branch `dossie/tese-por-gravidade` | Dossiê de 20 slides (sumário, tese por gravidade, faturas anuladas, cadastro de Isentos), PDF no Drive e painel com a linha do PDF nova, no artefato e no site | GitHub (sem push), planilha da fonte da verdade, documento do projeto e índice do Drive |
| 30/11/2026, 9h05 | branch `dossie/duas-pontas` (`f121703` e o commit do registro) | Dossiê corrigido pelas revisões do Claude Code e do Codex, PDF no Drive, painel com a aba Tese pelas cinco frentes e a A83 só em nomes, no artefato e no site com senha | GitHub (sem push), planilha da fonte da verdade, documento do projeto e índice do Drive |

## O que os testes cobrem e o que não cobrem

`testes/test_publicacao.py` confere: o registro de afirmações do painel contra o CSV; aptos, grupo e histograma da projeção contra `dados/modelo.json`; os contadores (afirmações, confirmadas, testes, tabelas); e, no dossiê, projeção, virada, grade de saldo, situação dos Contribuintes e totais da lista oficial.

Não confere os textos corridos nem os gráficos das abas Tese e Quadro (`CM`, `ST`, `G`, `COMP`): esses números são conferidos à mão contra `dados/lista_oficial_2026.json` e `dados/isentos_oficial.json`.


## Conferência e entrega local sem publicação

Se a rede retiver o carregamento de fontes Google, `python3 painel/conferir.py --offline` confere as abas/larguras com as fontes de sistema já previstas no CSS. O modo é explícito e não certifica o desenho com as fontes remotas; erros de script e largura continuam sendo verificados. Não abre janela gráfica.

Entrega local de 29/11: `Painel_Sport_2026_v5.html`, `Dossie_Sport_2026_v5.pdf` e `Contato_Dossie_Sport_2026_v5.png` em Downloads, sem abrir e sem publicar. A cópia HTML local liga para o PDF local, mantendo o repositório e os artefatos online separados. Bundle e patch `_v6` transportam os commits; o patch compara `origin/dados/lista-oficial-2026` com o HEAD da entrega. Fontes nominais e planilhas manuais permanecem somente em fontes/, não entram no bundle/patch. O histórico Git conserva seu conteúdo anterior; não houve limpeza ou reescrita.
