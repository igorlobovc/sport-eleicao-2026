# Fontes

Os arquivos brutos têm nome, CPF mascarado e e-mail de sócios e **não entram no repositório**.
`MANIFESTO.csv` diz quais são, de onde vêm e o SHA-256 de cada um. Quem tiver os arquivos coloca nesta pasta com o mesmo nome e roda:

```
python3 src/extrair_lista_oficial.py   # lista oficial de 27/11: PDF -> fontes/lista_oficial_2026.csv, conferindo o SHA-256 de cada página
python3 src/lista_oficial.py           # refaz dados/lista_oficial_2026.json
python3 src/construir.py   # refaz dados/cruzamentos.json
python3 src/modelo.py      # refaz dados/modelo.json
python3 -m pytest -q testes
```

Se o SHA-256 não bater com o manifesto, o arquivo não é o mesmo e os testes podem falhar.
