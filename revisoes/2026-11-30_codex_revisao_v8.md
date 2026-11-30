# Revisão da entrega local v8

- Autor: ChatGPT
- Data: 2026-11-30
- Versão revisada: `fee0b1a`, branch `painel/tese-cinco-frentes`
- Escopo: resposta aos quatro achados anteriores, pendências do dossiê `7e7d0b8` e conferência da entrega.

**Parecer:** manter a incorporação em `main` pendente. O agrupamento de direção e natos corrige a subtração direta do painel. A A83 ainda tem complementos pequenos recuperáveis no JSON atual, e o PDF preserva as pendências de interpretação do dossiê.

| # | Afirmação | O que está errado ou frágil | Evidência | O que mudaria a conclusão | Resposta |
|---|---|---|---|---|---|
| 1 | A83 | A supressão complementar é parcial. | Para cada alvo em comum, subtraí o recorte do Conselho da relação completa para obter o total de nomes fora do Conselho e quantos têm correspondência. A diferença desses dois complementos revela contagens de 1 a 4 sem correspondência nos cinco alvos. Também há complementos pequenos entre o total de nomes da faixa Isentos, atribuída pelo caderno, e as correspondências em duas bases. O teste enumera somas predefinidas e não verifica essas duas famílias. | Suprimir em conjunto os recortes que permitem recuperar as células pequenas e estender o teste a esses cruzamentos. | em aberto |
| 2 | A83 | A subtração original continua possível a partir do relatório versionado e do pacote v8. | O bundle exige a base `46d2878`. O commit `aba03bd`, que introduziu a A83 na forma antiga, está entre essa base e a ponta `fee0b1a`. Além disso, uma anotação em `revisoes/2026-11-29_codex_auditoria.md` ainda traz o total e os subtotais de seção antigos. A mesma anotação entra como linha adicionada no patch v8. | Antes de distribuir, retirar os subtotais da cópia de entrega do relatório e usar artefatos verificados ou um snapshot sem histórico. Para a superfície publicada, conferir a versão efetivamente servida após uma troca autorizada. | em aberto |
| 3 | A17, A16/A32, A73, A76 e A78 | Os achados de redação de Claude continuam no PDF da ponta. | `numeros` apresenta 207 como aptos, usa linguagem que sugere dívida extinta sem pagamento e compara a folga em votos com as cinco frentes. `cadastro` mantém o cartão de centenários, apesar do limite atual de A78, e faz a condição dos Remidos sugerir entrada irregular. O exportador oculta as notas em `aside`. | Responder aos achados da revisão de Claude e aplicar no texto visível as condições das fontes antes de validar outro PDF. Na A78, o limite vigente pede retirar o cartão. | em aberto |

## O que eu rodei

- Conferi a unidade de A83 no registro, no painel e no CSV. A formulação especifica nomes de 2022 com pelo menos uma correspondência e a possibilidade de reutilização de uma entrada do alvo.
- Conferi na branch os três resumos de A81 e a inclusão de `src/chapa20_2022.py` no roteiro. Na Tese, os 207 aparecem no condicional, com atribuição ao parecer. O PDF ainda usa a formulação apontada acima.
- A suíte completa passou com **39 testes, sem pulos**, em 109,78 s. Rodei na cópia isolada com acesso às fontes locais.
- O Playwright conferiu 10 abas em 1.100 e 390 px, com fontes de sistema em modo offline. O gerador produziu 20 slides sem indicar conteúdo sobre o rodapé ou fora da largura.
- O HTML v8 de Downloads coincide byte a byte com o painel da ponta. O bundle v8 passou em `git bundle verify` com a base disponível. O patch passou em `git apply --reverse --check` no HEAD.

## Limites

- A revisão usou a cópia local do commit e os arquivos de Downloads. O artefato publicado, o site com senha e o PDF do Drive ficaram fora da conferência.
- O exame da supressão complementar foi dirigido às relações entre as tabelas descritas, sem certificação exaustiva de anonimização.
