# Fontes

Os arquivos brutos têm nome, CPF mascarado e e-mail de sócios e **não entram no repositório**.
`MANIFESTO.csv` diz quais são, de onde vêm e o SHA-256 de cada um. Quem tiver os arquivos coloca nesta pasta com o mesmo nome e roda:

```
python3 src/extrair_lista_oficial.py   # lista oficial de 27/11: PDF -> fontes/lista_oficial_2026.csv, conferindo o SHA-256 de cada página
python3 src/lista_oficial.py           # refaz dados/lista_oficial_2026.json
python3 src/listas_2018.py             # listas de sócios de 2018 contra a lista oficial: refaz dados/listas_2018.json
python3 src/idade_minima.py            # o que a base diz sobre a regra dos 18 anos: refaz dados/idade_minima.json
python3 src/construir.py   # refaz dados/cruzamentos.json
python3 src/modelo.py      # refaz dados/modelo.json
python3 -m pytest -q testes
```

Se o SHA-256 não bater com o manifesto, o arquivo não é o mesmo e os testes podem falhar.

## Planilhas de sócios de 2018

Cinco planilhas internas do clube, recebidas em 28/11/2026, com título, nome, categoria, admissão e nascimento. **Não estão no `fontes_sport_2026.zip`**: quem for refazer A74 a A78 precisa recebê-las à parte e gravá-las aqui com estes nomes. Sem elas, `test_listas_2018` é pulado (33 testes passam e 1 é pulado).

| Arquivo | Início do SHA-256 | Linhas de sócio |
|---|---|---|
| `socios_2018_geral.xlsx` | `5ce138a11b83` | 20.931 |
| `socios_2018_especiais.xlsx` | `b2b6da9d97a5` | 3.434 |
| `socios_2018_patrimonial_1.xlsx` | `14f91d073e25` | 14.755 |
| `socios_2018_patrimonial_2.xlsx` | `6216ca4a70c3` | 14.753 |
| `socios_2018_patrimonial_3.xlsx` | `6ac465e46b15` | 6.717 |

A planilha de especiais repete os Isentos da geral. Origem não validada pelo jurídico (limite de A75).
