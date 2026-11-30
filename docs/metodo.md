# Método, e como ele foi conferido

Versão de 16/11/2026, revista em 28/11/2026 (lista oficial e auditoria matemática).

## Cruzamento
- Chave: nome em maiúsculas, sem acento e sem espaço (`carregar.norm`). É a única chave comum às quatro fontes; a listagem de 2026 só traz nome e categoria.
- Fontes: caderno de 2024 (13.535 linhas, 13.407 nomes distintos), lista de 2025 (6.163 e 6.115), listagem de 04/11/2026 (6.778 e 6.732), lista oficial de 27/11/2026 (6.590 e 6.586) e base de contratos de 29/11/2025 (65.065 contratos, 48.564 nomes). A lista que vale é a oficial; a de 04/11 fica para comparação.
- Unidade: todo cruzamento entre listas é por nome e funde nomes repetidos. Onde a diferença pesa (Isentos), o número sai em linhas e em nomes (A65, A69, A72).
- Faixa: Contribuinte, Patrimonial ou Isento (Remido, Subscritor, Proprietário, Benemérito). A lista de 2025 não traz categoria: a faixa vem do caderno de 2024 e, na falta, da base.

## Conferência do cruzamento por nome
- Lista de 2025 contra a base, onde as duas têm CPF mascarado: 5.844 pares, 5.844 com o mesmo CPF.
- Lista de 2025 contra o caderno de 2024, pelo dia e mês de nascimento: 6.120 pares, 6.120 iguais.
- Cobertura da base: 13.284 de 13.535 nomes de 2024; 6.162 de 6.163 de 2025; 6.097 de 6.778 de 2026.
- Nome escrito de outro jeito: `aproximado.py` mede quantos "sem contrato" têm vizinho de grafia. É teste de sensibilidade; os números oficiais são por nome exato. O número sem vizinho (435 em 04/11, 411 na oficial) não é piso: o detector não acha toda grafia divergente.
- O que a conferência não cobre: a base só foi conferida contra admitidos até 16/12/2023 (caderno de 2024 e lista de 2025). Para quem entrou depois, os dados indicam que a base não guarda o contrato (A71).

## Listas de conselho
- Fontes digitadas ou lidas por OCR. Correspondência em três passos: exata; de grafia (semelhança de 92 ou mais, ou de 85 com folga de 5 sobre o segundo candidato, e mesma geração, para não casar pai e filho); e parcial (sobrenome omitido, mesmo primeiro e último nome, candidato único).
- O resultado é estimativa (A43, A45). O modo de cada correspondência fica em `dados/lealdade_2022.json`.

## Definições
- **Situação em 29/11/2025**: `ativo` (Ativo, Ativo-não-renovado, Permuta), `inadimplente` (Inativo-inadimplente), `encerrado` (Cancelado, Finalizado, Inativo-não-renovado, Desligado), `sem_contrato`.
- **Sensibilidade de nome**: busca de nome truncado, abreviado ou com grafia próxima, com grupo de controle para descontar vizinhos falsos (`src/aproximado.py`).
- **Seções**: 1 Remido; 2 Proprietário, Subscritor e Benemérito; 3 voto em separado Patrimonial; 4 a 8 Patrimonial; 9 voto em separado Contribuinte; 10 a 18 Contribuinte.
- **Projeção**: taxa de comparecimento de 2025 por faixa aplicada à lista oficial de 2026 (A67); voto de 2025 por faixa, com oposição = Chapa 10 + Chapa 30 e situação = Chapa 20. A taxa varia entre "só quem estava na lista" e "lista mais voto em separado". Simulação desloca o voto com desvio de 5 pontos, que é premissa sem base empírica: a parte de simulações com a oposição à frente vai de 93% a 62% conforme o desvio vá de 2 a 12 pontos (A73). O resultado não é probabilidade.

## Garantias
- Cada número publicado está em `afirmacoes/afirmacoes.csv`, com fonte, teste, situação e limite.
- 37 testes refazem os cruzamentos e o modelo e comparam painel e dossiê com `dados/` a cada mudança. Os testes não gravam em `dados/`: acusam se um arquivo de lá não for o que o script de `src/` gera.
- Sem base nominal privada de sócios no repositório; nomes de candidatos em atos/apuração públicos permanecem com tratamento normativo pendente, e a análise não atesta limpeza do histórico; contagem de 1 a 4 pessoas vira "menos de 5".
- CSV comparativos em `dados/csv/`, com teste de sincronia.
