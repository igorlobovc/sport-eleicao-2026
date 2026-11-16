# Grill de 16/11/2026: validação do trabalho feito até 13/11

Autor: Claude. Rodado sobre o painel de 13/11 (versão 7) e os cruzamentos.

## Retirado

| Afirmação | Por quê |
|---|---|
| "Excesso de 196 votantes do Contribuinte em 2025" (A20) | A urna 9 é voto em separado. Somei os 251 votos dela a quem estava na lista. Com o denominador certo, o Contribuinte votou 24,7% na lista e cerca de 27,8% contando quem estava fora dela |
| Comparecimento de 2025 por bloco, 22,5% e 36,8% (A21) | Mesmo erro, com as urnas 3 e 9 |
| Repartição estimada Isentos 15,9% e Patrimoniais 40,8% | Com as seções certas dá para medir: Isentos 11,8%, Patrimoniais 24,1% |
| Projeção de 13/11 (1.675 votantes, oposição +208) | Montada sobre o "excesso". Nova: 1.307 votantes, oposição +91 |
| "As urnas 3 e 9 de 2024 não têm explicação" | Têm: Portaria 061/2024, voto em separado |

## Rebaixado

| Afirmação | Por quê |
|---|---|
| "857 fora das listas de 2025 e 2024" como indício (A22) | A lista de 2025 foi interseção com o caderno de 2024, e a de 2024 usava um ano de casa. Estar fora das duas não prova nada |
| "1.240 sem plano ativo" como indício de falta de pagamento (A06) | A situação na base é de 29/11/2025; o prazo de regularização de 2025 era 30/11. O parecer do clube fala em 6.553 em dia em dez/2025 contra 4.123 nomes ativos na base. Muita gente regularizou depois do retrato |
| Fluxo "1.700 saíram, 2.300 entraram" | Parte de quem "entrou" já votava em 2025, em separado |

## Confirmado

| Afirmação | Teste |
|---|---|
| Cruzamento por nome é confiável entre bases do clube: 5.844 pares, 100% com o mesmo CPF mascarado; 6.120 pares, 100% com o mesmo dia e mês de nascimento (A05) | `test_validacao_nome` |
| 496 Contribuintes sem nenhum contrato em 29/11/2025; piso de 420 descontando grafia e cobertura da base (A07) | `test_sem_registro` |
| Contagens da listagem, das listas e dos fluxos | `test_listas`, `test_situacao_2026` |
| Somas da apuração por urna, 2021 a 2025 | `test_totais_oficiais` |

## Achado novo

| Achado | Fonte |
|---|---|
| 556 votos em separado em 2025 (33%) contra 26 em 2024. Margem da Chapa 20: +2 na lista, +56 no separado (A10 a A12) | Apuração; portarias de mesários |
| Art. 107 §2º e art. 65 §2º do Estatuto: vedação de anistia em ano eleitoral (A13) | Estatuto |
| Proibição de pagamento por terceiros existia em 2024 e sumiu (A14) | Portarias 050/2024, 001/2025-CD, 047/2026 |
| Portaria 002: nove competências no lugar de doze (A15) | Portaria 002/2026-CE |
| As contas do parecer não fecham: 6.028 faturas, 4.965 explicadas (A16) | Parecer |
| 928 Contribuintes que pagavam e votavam em 2025 saíram da listagem (A09) | Cruzamento |
| A lista de 2024 usou um ano de casa (admissão até 16/12/2023) | Lista de 2024 |
| 153 linhas deslocadas no CSV de contratos; eu perdia 149 nomes | Leitura do arquivo |

## Teste lógico da tese

Requisitos de 2026 (Portaria 047, art. 7º) e o que os dados conseguem provar:

| Requisito | O dado prova a violação? |
|---|---|
| Sócio desde 12/12/2024 | Sim para quem não tem nenhum contrato em 29/11/2025 (420 a 496 Contribuintes), se a base estiver completa. A base cobre 97,8% dos Contribuintes do caderno de 2024 |
| Doze competências pagas | Não. Não há dado de pagamento. Só o clube tem |
| Débito quitado até 13/10 | Não, pelo mesmo motivo |
| Sem anistia depois de 30/06 | Em parte: 1.737 faturas anuladas e a nota de 12/10 estão documentadas; faltam data e motivo |
| Quem pagou | Não. Nenhuma base liga pagamento a pessoa |

## O que continua frágil

- A listagem de 2026 só tem nome e categoria. Sem CPF, homônimo (46 nomes repetidos) não se resolve.
- A base de contratos é de 29/11/2025, um dia antes do prazo de regularização daquele ano.
- A projeção usa um ano só (2025) e supõe que os votos de Paulo Bivar e Severino Otávio se somam.
- Não sei quem votou em separado em 2025 nem por quê.
