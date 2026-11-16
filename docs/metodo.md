# Método

- **Cruzamento**: por nome normalizado (maiúsculas, sem acento, só letras). Validado onde há segunda chave (CPF mascarado, dia e mês de nascimento): sem divergência.
- **Faixa**: Isentos (Remido, Subscritor, Proprietário, Benemérito), Patrimoniais, Contribuintes. Em 2025 a lista não traz categoria: usa a da lista de 2024 e, na falta, o plano na base de contratos.
- **Situação em 29/11/2025**: `ativo` (Ativo, Ativo-não-renovado, Permuta), `inadimplente` (Inativo-inadimplente), `encerrado` (Cancelado, Finalizado, Inativo-não-renovado, Desligado), `sem_contrato`.
- **Sensibilidade de nome**: busca de nome truncado, abreviado ou com grafia próxima, com grupo de controle para descontar vizinhos falsos (`src/aproximado.py`).
- **Seções**: 1 Remido; 2 Proprietário, Subscritor e Benemérito; 3 voto em separado Patrimonial; 4 a 8 Patrimonial; 9 voto em separado Contribuinte; 10 a 18 Contribuinte.
- **Projeção**: taxa de comparecimento de 2025 por faixa aplicada à listagem de 2026; voto de 2025 por faixa, com oposição = Chapa 10 + Chapa 30. A taxa varia entre "só quem estava na lista" e "lista mais voto em separado". Simulação desloca o voto com desvio de 5 pontos (dispersão entre urnas em 2025).
