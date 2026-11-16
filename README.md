# Sport Club do Recife: eleição de 12/12/2026

Base de dados e análise do colégio eleitoral, mantida por Igor (SHRK Tech) para a chapa de oposição (Paulo Bivar com Severino Otávio).
Serve a três coisas: guardar os números com fonte, deixar qualquer pessoa ou IA refazer a conta, e registrar críticas e correções.

## O que tem aqui

| Pasta | Conteúdo |
|---|---|
| `afirmacoes/afirmacoes.csv` | Cada número ou tese do painel, com fonte, teste que a verifica, situação e limite |
| `dados/` | Só agregados: cruzamentos, apuração por urna, saída do modelo. Sem dado pessoal |
| `src/` | Código que gera `dados/` a partir das fontes |
| `testes/` | Testes que recalculam cada afirmação |
| `docs/` | Método, regras comparadas entre eleições, relatórios de grill, índice de fontes |
| `revisoes/` | Críticas de IA ou de pessoa, uma por arquivo |
| `painel/` | O painel publicado |
| `fontes/` | Só o manifesto. Os arquivos brutos ficam fora (dados pessoais) |

## Regras

Quem contribui, humano ou IA, segue `AGENTS.md`. Resumo: nada de dado pessoal no repositório, nenhum número sem fonte e teste, toda mudança por pull request com a revisão do outro lado.

## Situação

Ver `docs/grill_2026-11-16.md` para o que foi confirmado, corrigido e retirado na última validação.
