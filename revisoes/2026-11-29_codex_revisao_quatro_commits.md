# Revisão dos quatro commits da entrega local

- Autor: ChatGPT
- Data: 2026-11-29
- Versão revisada: `3595361`, branch `painel/entrega-local-v5`, a partir de `1c5db4d`

**Parecer:** a entrega local é reproduzível. A incorporação em `main` fica pendente dos achados abaixo e da revisão de Claude ou Igor, prevista em `AGENTS.md`.

| # | Afirmação | O que está errado ou frágil | Evidência | O que mudaria a conclusão | Resposta |
|---|---|---|---|---|---|
| 1 | A83 | A publicação permite deduzir a contagem marcada como “menos de 5”. | O total de registros e os demais subtotais de seção estão no painel, no slide 13, em `docs/fontes.md`, no registro de afirmações e no JSON. O teste também exige que a soma das seções feche, o que explicita a relação. | Suprimir ou agrupar pelo menos mais um subtotal e testar a possibilidade de recuperação cruzando todas as saídas. Conferir também os recortes derivados no JSON. | em aberto |
| 2 | A83 | Um mesmo nome no alvo pode sustentar mais de uma correspondência da relação de 2022. O rótulo “nomes localizados” deixa ambíguo qual lado está sendo contado. | Tecnicamente, `src/chapa20_2022.py` conta nomes da referência, cada um consultado separadamente. A reexecução identificou reutilização de alvos nas listas de 2018, na lista oficial de 2026 e nas relações completas das duas chapas. As contagens exatas e as contagens publicadas foram reproduzidas. | Rotular a unidade como “nomes de 2022 com pelo menos uma correspondência” e explicitar a reutilização de alvos. Para alegar sobreposição entre pessoas ou nomes distintos nos dois lados, exigir correspondência um a um e verificar os casos ambíguos. | em aberto |
| 3 | A81 | O painel ainda resume o critério com formulações incompletas. | Em `painel/index.html`, a linha A81 de “O que mudou” só menciona a nota de 12/10. O resumo da aba Pedidos pede o início do plano, e a tabela da Tese pergunta se os Contribuintes são sócios “desde 12/12/2024”. O pedido 1 em `docs/pedidos.md` já pede início e fim dos vínculos e esclarecimento da adimplência anterior. | Alinhar os resumos ao tempo total somado, aos intervalos de cada vínculo e à condição explicitada em 24/09 e omitida em 12/10. A regra material aplicada continua dependente de esclarecimento da Comissão. | em aberto |
| 4 | A83 | O roteiro de atualização omite o gerador do agregado de 2022. | A sequência de `AGENTS.md` termina em `src/exportar_csv.py` sem passar por `src/chapa20_2022.py`. O exportador lê o JSON versionado e pode exportar dados antigos se a leitura OCR for atualizada. | Incluir o gerador antes do exportador no roteiro. | em aberto |

## O que eu rodei

- `4fd7b1a`. A69 diferencia 420 linhas com nomes ausentes de 424 entradas no fluxo por multiconjunto e o CSV declara a unidade. A50 dá −0,26 ponto percentual (separado menos lista), com intervalo de −7,68 a +7,16 pela fórmula usada. A73 mantém saldo positivo com 46 trocas e passa a negativo com 47.
- `42f805b`. As extrações locais das notas de 24/09 e 12/10 sustentam a distinção de A81. Conferi, nas extrações de A82, os trechos sobre os quantitativos do Conselho e as referências ao sistema e à aba de validação. O texto introdutório de `docs/pedidos.md` ainda usa “voto de sócio fabricado” apesar do título revisto, pendência editorial já reservada ao Igor.
- `aba03bd`. Os hashes e tamanhos do PDF arquivado e do CSV OCR coincidem com o manifesto. Recontei 203 registros, 202 nomes normalizados e 183 nomes no recorte do Conselho. Recalculei as coincidências exatas por interseção e reproduzi as aproximações com o casador existente. Inspecionei o slide 13 renderizado.
- `3595361`. O Playwright conferiu 10 abas em 1.100 e 390 px, com fontes de sistema em modo offline. O gerador produziu 18 slides sem apontar conteúdo sobre o rodapé ou fora da largura. Os dois PDFs em Downloads têm as mesmas 18 páginas e o mesmo texto do PDF regenerado. As três folhas de contato são idênticas. O HTML de Claude é igual ao do commit e o do Codex troca uma linha para apontar ao PDF local. O bundle v6 contém `3595361` e passou em `git bundle verify`. O patch v6 passou em `git apply --reverse --check` no HEAD.
- `python3 -m pytest -q testes`, com as fontes locais montadas na cópia de `3595361`. **36 testes passaram**, sem pulos. A execução ocorreu em uma cópia isolada.

## O que não consegui verificar

- A identidade das pessoas no cruzamento, a origem das listas recebidas como de 2018 e a transcrição página a página do OCR de 2022.
- O critério efetivamente aplicado pela Comissão, os registros de validação individual e a Portaria 001/2026-CE.
- A aparência do painel com fontes remotas e a equivalência com os artefatos publicados. A comparação foi entre o commit e os arquivos locais.
