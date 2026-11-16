# Mudanças de resultado

- 2026-11-16: grill completo. Retiradas A20 e A21; rebaixadas A06 e A22; novas A09 a A17, A24, A25. Projeção refeita (A18, A19). Ver `docs/grill_2026-11-16.md`.

## 2026-11-16 · painel

- Painel publicado com a validação: aba Tese refeita, abas Regras e Verificação novas, urnas 3 e 9 marcadas como voto em separado, projeção no modelo v3.
- `painel/index.html` é a cópia publicada. A aba Verificação é gerada de `afirmacoes/afirmacoes.csv`.
- Registro de afirmações: três linhas tinham vírgula sem aspas; corrigidas e cobertas por teste de formato.

## 2026-11-16 · Isentos

- `src/isentos.py` e `dados/isentos.json`: admissões de Isentos por ano no caderno de 2024 e nomes novos na listagem de 2026, classificados pela base de 29/11/2025.
- Afirmações A26 a A30. A30 (ritmo da gestão atual) fica como não verificada: falta data de admissão de 2024 em diante.
- Estatuto, art. 10: Remido, Subscritor e Proprietário não admitem sócios novos; art. 34 §3º: o título passa só a descendente, até o segundo grau; art. 19: Benemérito depende do Conselho Deliberativo.
