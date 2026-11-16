# Roteiro de auditoria

Versão de 16/11/2026. Foco: o que mudou na base de sócios desde a posse da gestão atual (19/12/2025).
Texto completo dos pedidos no documento do Igor; aqui ficam a lógica e os testes.

## Linha de base

| Marco | Data | Fonte |
|---|---|---|
| Contrato com a BaladApp assinado pela gestão anterior; Imply avisada do fim em 31/12/2025 | 26/11/2025 | nota do clube de 27/11/2025 (A34) |
| Base de contratos do clube | 29/11/2025 | arquivo em `fontes/` (ver MANIFESTO) |
| Posse da gestão atual | 19/12/2025 | imprensa |
| Transição Imply para BaladApp | 13/01/2026 | Portaria 002/2026-CE |
| Último pagamento na Imply | 20/01/2026, 6h30 | parecer de 19/10/2026, item 2 |
| Exportação da Imply entregue ao clube | 05/02/2026 | parecer, item 1 |
| Contratos criados no BaladApp; faturas de regularização emitidas | 17/03/2026 | parecer, itens 2 e 4 |
| Posição das 6.028 faturas: 1.750 pagas, 1.478 em aberto, 1.737 anuladas. Sob tarja no PDF publicado: uso interno, fora dos pedidos | 14/10/2026 | parecer, item 4 (A32) |

O alvo é a operação de 2026 (quem entrou na lista, quem pagou, quem vota em separado), não a escolha do fornecedor.
O que está no sistema novo e não está na Imply nasceu depois da posse.

## Pedidos a fornecedores

| Nº | A quem | Pedido |
|---|---|---|
| I1 | Imply | Preservar bases, cópias de segurança e trilhas de auditoria até o fim dos recursos |
| I2 | Imply | Autenticar a exportação de 05/02/2026: arquivos, número de registros e hash SHA-256 |
| I3 | Imply | Totais por categoria em 12/12/2024, 29/11/2025, 19/12/2025 e 20/01/2026, sem dado pessoal |
| I4 | Imply | Data de término do contrato, último pagamento, recebimentos depois de 20/01/2026 |
| I5 | Imply | Acessos administrativos e exportações entre 19/12/2025 e o desligamento |
| I6 | Imply | Disponibilidade de entregar a base nominal mascarada à Comissão, ao auditor ou ao juízo |
| B1 | BaladApp, pela Comissão | Data de criação e origem de cada cadastro e contrato |
| B2 | BaladApp, pela Comissão | Trilha de alteração de admissão, categoria, situação e marca de apto |
| B3 | BaladApp, pela Comissão | As faturas de regularização com histórico; das anuladas, usuário, data, hora e motivo |
| B4 | BaladApp, pela Comissão | Pagamentos com identificador, meio, NSU ou Pix, pagador mascarado, maquininha ou IP, operador |
| B5 | BaladApp, pela Comissão | Baixas manuais com usuário, data, valor e documento de suporte |
| B6 | BaladApp, pela Comissão | Regra de aptidão aplicada a cada apto: admissão e nove competências |
| B7 | BaladApp, pela Comissão | Versões da lista (04/11, 27/11, 12/12) com data, hora e hash |

## Testes

Cada teste roda sobre todos os registros e devolve contagem, sem nome. Limiares são ponto de partida.

| Nº | Teste | Sinal de alerta | O que afasta |
|---|---|---|---|
| T1 | Existência na linha de base | Apto sem registro na Imply, ou admitido depois de 12/12/2024 | Registro com admissão até 12/12/2024 |
| T2 | Data de admissão | Data mais antiga no sistema novo, ou campo alterado depois de 17/03/2026 | Datas iguais, sem alteração |
| T3 | Plano refeito | Intervalo sem contrato somado como tempo de sócio | Contrato contínuo, só migrado |
| T4 | Nove competências | Débito até setembro pago depois de 13/10; três ou mais competências no mesmo dia entre 01 e 13/10 | Pagamento no mês de cada competência |
| T5 | Pagador diferente do titular | Mesmo pagador, cartão ou conta Pix para três ou mais titulares | Pagador igual ao titular |
| T6 | Concentração por meio | Quitações em sequência na mesma maquininha ou IP, em 30 minutos | Distribuição igual à dos outros meses |
| T7 | Baixa sem dinheiro | Baixa sem NSU nem Pix; espécie acima do padrão | Crédito de mesmo valor e data no extrato |
| T8 | Anulações | Fatura anulada depois de 30/06 de titular apto; anulação em lote | Duplicidade, com a substituta paga |
| T9 | Fecho das faturas | As 1.063 fora das três posições do parecer | Todas classificadas, com o parecer sem tarja |
| T10 | Entradas tardias | Nome que entra depois de 27/11 sem motivo | Comprovante datado até o prazo |
| T11 | Voto e atendimento em separado | Voto de quem não consta em nenhuma versão da lista | Envelope ligado a matrícula apta |
| T12 | Títulos isentos | Titular novo sem processo de transferência | Processo com parecer e data |

Resultado parcial de T1 com o que temos (A31): contra a base de 29/11/2025, ficam sem registro
496 Contribuintes, 102 Patrimoniais e 83 Isentos da listagem de 2026. No caderno de 2024 eram
162, 60 e 29; na lista de 2025, nenhum.

## Retratos e janelas (16/11/2026)

Pedidos T1 a T7 em `docs/pedidos.md`. Três retratos fixam o quadro: 15/12/2025 (aptos de 2025), 20/01/2026 (última posição da Imply) e 17/03/2026 (primeira posição da BaladApp). As alterações e os pagamentos são lidos em seis janelas:

| Período | Por que olhar |
|---|---|
| 21/01 a 17/03/2026 | 56 dias sem canal de pagamento: qualquer baixa aqui é manual |
| 18/03 a 30/06/2026 | Regularização antes do limite do art. 107, §2º |
| 01/07 a 13/10/2026 | Depois do limite de anistia, até o prazo de regularização |
| 14/10 a 04/11/2026 | Entre a base do parecer e a listagem provisória; Portaria 002 em 19/10 |
| 05/11 a 27/11/2026 | Da provisória à lista oficial |
| 28/11 a 12/12/2026 | Da lista oficial ao voto |
