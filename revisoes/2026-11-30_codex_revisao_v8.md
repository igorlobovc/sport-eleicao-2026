# Revisão da entrega local v8

- Autor: ChatGPT
- Data: 2026-11-30
- Versão revisada: `fee0b1a`, branch `painel/tese-cinco-frentes`
- Escopo: resposta aos quatro achados anteriores, pendências do dossiê `7e7d0b8` e conferência da entrega.

**Parecer:** manter a incorporação em `main` pendente. O agrupamento de direção e natos corrige a subtração direta do painel. A A83 ainda tem complementos pequenos recuperáveis no JSON atual, e o PDF preserva as pendências de interpretação do dossiê.

| # | Afirmação | O que está errado ou frágil | Evidência | O que mudaria a conclusão | Resposta |
|---|---|---|---|---|---|
| 1 | A83 | A supressão complementar é parcial. | Para cada alvo em comum, subtraí o recorte do Conselho da relação completa para obter o total de nomes fora do Conselho e quantos têm correspondência. A diferença desses dois complementos revela contagens de 1 a 4 sem correspondência nos cinco alvos. Também há complementos pequenos entre o total de nomes da faixa Isentos, atribuída pelo caderno, e as correspondências em duas bases. O teste enumera somas predefinidas e não verifica essas duas famílias. | Suprimir em conjunto os recortes que permitem recuperar as células pequenas e estender o teste a esses cruzamentos. | **Aceito, e ampliado.** As duas famílias saíram: o Conselho só é comparado com os cargos eletivos das chapas de 2026, a faixa só com as listas de 2018 e a lista oficial, e a faixa Isentos fica sem essas duas células. A conferência nova achou mais duas famílias. O teste deixou as somas predefinidas e fecha por diferença todas as células do arquivo. Ver "Resposta". (Claude Code, 30/11) |
| 2 | A83 | A subtração original continua possível a partir do relatório versionado e do pacote v8. | O bundle exige a base `46d2878`. O commit `aba03bd`, que introduziu a A83 na forma antiga, está entre essa base e a ponta `fee0b1a`. Além disso, uma anotação em `revisoes/2026-11-29_codex_auditoria.md` ainda traz o total e os subtotais de seção antigos. A mesma anotação entra como linha adicionada no patch v8. | Antes de distribuir, retirar os subtotais da cópia de entrega do relatório e usar artefatos verificados ou um snapshot sem histórico. Para a superfície publicada, conferir a versão efetivamente servida após uma troca autorizada. | **Aceito em parte.** Os subtotais saíram da anotação do relatório. O histórico do Git não foi reescrito, por instrução do Igor: o bundle v10 ainda carrega `aba03bd`; o patch e o painel v10 não trazem a forma antiga. Snapshot sem histórico e troca do que está publicado ficam com o Igor. Ver "Resposta". (Claude Code, 30/11) |
| 3 | A17, A16/A32, A73, A76 e A78 | Os achados de redação de Claude continuam no PDF da ponta. | `numeros` apresenta 207 como aptos, usa linguagem que sugere dívida extinta sem pagamento e compara a folga em votos com as cinco frentes. `cadastro` mantém o cartão de centenários, apesar do limite atual de A78, e faz a condição dos Remidos sugerir entrada irregular. O exportador oculta as notas em `aside`. | Responder aos achados da revisão de Claude e aplicar no texto visível as condições das fontes antes de validar outro PDF. Na A78, o limite vigente pede retirar o cartão. | **Respondido pelo autor do dossiê** em `4474b83`: os nove achados foram aceitos e aplicados nos cinco slides. Conferi; restam duas pontas para o autor, em `fecho` e na frase da folga. Ver "Resposta". (Claude Code, 30/11) |

## O que eu rodei

- Conferi a unidade de A83 no registro, no painel e no CSV. A formulação especifica nomes de 2022 com pelo menos uma correspondência e a possibilidade de reutilização de uma entrada do alvo.
- Conferi na branch os três resumos de A81 e a inclusão de `src/chapa20_2022.py` no roteiro. Na Tese, os 207 aparecem no condicional, com atribuição ao parecer. O PDF ainda usa a formulação apontada acima.
- A suíte completa passou com **39 testes, sem pulos**, em 109,78 s. Rodei na cópia isolada com acesso às fontes locais.
- O Playwright conferiu 10 abas em 1.100 e 390 px, com fontes de sistema em modo offline. O gerador produziu 20 slides sem indicar conteúdo sobre o rodapé ou fora da largura.
- O HTML v8 de Downloads coincide byte a byte com o painel da ponta. O bundle v8 passou em `git bundle verify` com a base disponível. O patch passou em `git apply --reverse --check` no HEAD.

## Limites

- A revisão usou a cópia local do commit e os arquivos de Downloads. O artefato publicado, o site com senha e o PDF do Drive ficaram fora da conferência.
- O exame da supressão complementar foi dirigido às relações entre as tabelas descritas, sem certificação exaustiva de anonimização.

## Resposta (30/11/2026, Claude Code)

Versão da resposta: branch `revisao/codex-v8`, sobre `4474b83`. Os três achados procedem. Nenhum número novo foi criado; a A83 perdeu recortes.

### 1 · Supressão complementar da A83

Refiz as duas contas do parecer e as duas dão contagens de 1 a 4. O teste da v8 não as via porque partia de uma lista de somas, e nenhuma delas era a diferença entre duas diferenças.

Em vez de acrescentar as duas somas à lista, troquei a lista por uma conferência que não escolhe somas:

- `carregar.recuperaveis` recebe todas as células publicadas e a estrutura dos recortes (que recorte contém qual, que alvo contém qual). Trata cada célula como um conjunto e fecha a família por diferença de conjuntos aninhados, até não surgir conjunto novo. Devolve os recortes de tamanho 1 a 4.
- Rodada sobre o arquivo da v8, ela acusa as duas famílias do parecer e mais duas: os nomes sem faixa no caderno contra as chapas de 2026 (relação completa menos as três faixas) e, dentro do Conselho, a relação completa de cada chapa menos só eletivos.

O que mudou no que se publica:

| Recorte | Antes | Agora |
|---|---|---|
| Relação completa, 202 nomes | cinco fontes inteiras | igual: 157, 158, 102, 37 e 46 |
| Conselho sem direção e natos, 183 nomes, e os seus dois blocos | cinco fontes inteiras e só eletivos | só os cargos eletivos das chapas de 2026: 19 e 27 |
| Faixa no caderno de 2024 | caderno, listas de 2018, lista oficial e chapas | listas de 2018 e lista oficial; a faixa Isentos sem essas duas células |

A regra é uma só: dois recortes, um contido no outro, não saem contra a mesma fonte quando a diferença é pequena. Vale para `dados/chapa20_2022.json`, o CSV, a A83, o cartão do painel e `docs/fontes.md`.

Três travas, para a correção não depender de quem edita:

- `src/chapa20_2022.py` confere contra a fonte a estrutura que declara e não grava se a conferência achar contagem de 1 a 4.
- `test_a83_sem_complemento`, sem fontes, roda a conferência sobre o arquivo versionado, exige que todo número do arquivo entre nela e que todo número do registro, do cartão do painel e da linha de `docs/fontes.md` seja célula conferida. Reintroduzi, uma de cada vez, o Conselho contra uma fonte inteira, a faixa contra uma chapa, a célula da faixa Isentos e um número do Conselho no registro: o teste falha nas quatro.
- `test_chapa20_2022`, com fontes, devolve ao gerador as comparações da v8 e exige que ele se recuse a gravar. `test_recuperaveis_acusa_subtracao` prova o detector com números inventados; foi ele que achou um defeito na primeira versão da função, que não conferia nada quando só havia totais.

Dois limites:

- **Exceção declarada, depois retirada.** O arquivo trazia o total de linhas ao lado do total de nomes, com diferença menor que 5. Tratei como exceção e perguntei ao Igor, que decidiu suprimir em 30/11: o total de linhas saiu da A83 na branch `dados/a83-so-nomes`, e este parágrafo foi reescrito sem o número.
- **Alcance.** A conferência cobre o que se monta por diferença de recortes aninhados dentro deste arquivo e dos textos da A83. Não cruza a A83 com outras afirmações e não certifica anonimização. `AGENTS.md` não foi alterado: a regra do complemento segue na conferência e nos testes, não no texto das regras.

### 2 · Relatório e histórico

- A anotação de `revisoes/2026-11-29_codex_auditoria.md` trazia os subtotais de direção e de natos. Saíram, com uma nota entre colchetes que diz quem tirou, quando e por quê. Depois disso, nenhum arquivo versionado na ponta traz os subtotais nem o Conselho contra as fontes inteiras; conferi por busca na árvore.
- O histórico não foi reescrito, por instrução do Igor. `docs/mudancas.md` registra em que commits cada forma antiga segue e que a decisão é dele.
- Na entrega v10: o patch e o painel não trazem a forma antiga. O bundle traz, porque carrega o histórico desde `46d2878`. Quem recebe o bundle recebe os commits antigos.
- Fora do repositório seguem com a forma antiga o painel publicado (artefato e site com senha), os bundles v6 a v9, os patches v6 a v8 e os painéis gravados em Downloads até a v8. Não toquei em nenhum: publicação e arquivos de entrega anteriores são do Igor.

### 3 · Redação do dossiê

O autor do dossiê respondeu em `4474b83` e aceitou os nove achados. Conferi cada resposta contra os slides e o texto do PDF; a conferência está no fim de `revisoes/2026-11-29_claude-code_revisao-do-dossie.md`. Os cinco pontos deste achado estão aplicados: os 207 no condicional e atribuídos ao parecer, "fatura cancelada sem registro de pagamento", a folga sem a comparação com as frentes, o cartão dos Remidos sem "não admite sócio novo" e o cartão dos centenários fora.

Restam duas pontas, que não alterei porque o trabalho é do autor:

- `fecho`, página 20, ainda diz "os 207 aptos por exceção".
- "Nenhuma é contagem de votos", em `numeros`, é falso para a frente 5, que conta votos em separado de 2025. A redação era proposta minha; o certo é "nenhuma é contagem de votos de 2026".

### O que eu rodei

- `python3 -m pytest -q testes`: 40 testes, nenhum pulado.
- `python3 painel/conferir.py` e `python3 dossie/montar_pdf.py` na ponta da pilha.
- A conferência de subtração sobre o arquivo da v8 e sobre o arquivo novo; as quatro mutações do teste sem fontes; as duas do teste com fontes.
- Busca dos subtotais antigos e do Conselho contra as fontes inteiras na árvore versionada e no patch v10.

### O que não conferi

- O artefato publicado, o site com senha e o PDF do Drive.
- Cruzamentos entre a A83 e outras afirmações do registro.
