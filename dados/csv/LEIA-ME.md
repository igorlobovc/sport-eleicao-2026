# CSV conferidos para análise comparativa

Uma medida por linha, só agregados. Cada arquivo sai de `src/exportar_csv.py`, que lê os JSON de `dados/`; o teste `test_csv_em_dia` falha se algum CSV ficar diferente do que o código gera. Contagem de pessoas entre 1 e 4 aparece como "menos de 5".

| Arquivo | O que traz | De onde sai | Teste ou afirmação |
|---|---|---|---|
| `aptos_por_lista_e_faixa.csv` | Aptos por lista (2024, 2025, 2026) e faixa, e quantos não têm contrato na base de 29/11/2025 | src/comparacao.py | test_comparacao_das_tres_listas |
| `fluxo_2025_2026.csv` | Aptos de 2025 que seguem e que saíram em 2026, por faixa | src/fluxo.py | test_fluxo_2025_2026 |
| `origem_aptos_2026.csv` | Aptos de 2026 por onde já apareciam: lista de 2025, só caderno de 2024, nenhum dos dois | src/fluxo.py | test_fluxo_2025_2026 |
| `novos_2026_situacao_na_base.csv` | Aptos de 2026 fora de 2024 e de 2025, pela situação na base de 29/11/2025 | src/fluxo.py | test_fluxo_2025_2026 |
| `isentos_categorias.csv` | Isentos por categoria em 2024 e 2026 | src/isentos.py | test_isentos |
| `isentos_admissao_por_ano.csv` | Admissões de Isentos por ano entre os aptos de 2024 | src/isentos.py | test_isentos |
| `isentos_participacao.csv` | Aptos e Isentos em cada lista | src/isentos.py | test_isentos |
| `isentos_titular_novo.csv` | Nomes isentos na listagem de 04/11/2026 que não eram Isentos em 2024, pela situação na base de 29/11/2025; linhas com nome ausente entre os Isentos de 2025 e nomes que saíram desde a lista de 2025 (unidades diferentes) | src/isentos.py | test_isentos |
| `conselhos.csv` | Integrantes de dois conselhos que seguem aptos, por faixa | src/chapa20_2024.py e src/lealdade_2022.py | test_chapa20_2024 e test_lealdade_2022 |
| `lista_oficial_2026_categorias.csv` | Lista oficial de 27/11/2026 por categoria | src/lista_oficial.py | test_lista_oficial |
| `lista_oficial_2026_origem_e_situacao.csv` | Aptos da lista oficial por origem e por situação na base de 29/11/2025 | src/lista_oficial.py | test_lista_oficial |
| `listagem_0411_para_lista_oficial.csv` | De 04/11 a 27/11: linhas a menos, nomes repetidos, quem saiu e quem entrou, por faixa | src/lista_oficial.py | test_lista_oficial |
| `lista_2025_para_lista_oficial.csv` | Aptos de 2025 que seguem e que saíram na lista oficial, por faixa | src/lista_oficial.py | test_lista_oficial |
| `resultado_2025.csv` | Resultado de 15/12/2025 em três fontes | leitura da Ata, da nota do clube e do NE45 | A35 |
| `validacao_do_metodo.csv` | Conferência do cruzamento por nome contra CPF mascarado e data de nascimento | src/construir.py | test_validacao_nome |
| `../apuracao_urnas.csv` | Votos por urna e candidato, de 2021 a 2025 | apurações oficiais | test_modelo.py |

Nos comparativos de listas explicitamente rotulados como preliminares, "2026" é a listagem preliminar de 04/11/2026; a lista oficial de 27/11 está nos arquivos `lista_oficial_2026_*`, `listagem_0411_para_lista_oficial.csv` e `lista_2025_para_lista_oficial.csv`.

Método em `docs/metodo.md`; premissas em `docs/premissas.md`.

- `chapa20_2022_comparacao.csv`: nomes da referência de 2022 com pelo menos uma correspondência automática em cada alvo (um mesmo nome do alvo pode servir a mais de um), na relação completa (fontes inteiras) e no Conselho sem direção e natos (só cargos eletivos das chapas de 2026); os dois recortes nunca saem contra a mesma fonte; A83.
