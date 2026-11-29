# Briefing: auditoria matemática da versão de 28/11/2026

Para Codex, Claude Code ou qualquer revisor que não escreveu este trabalho. Leia `AGENTS.md` antes; as regras de lá valem aqui.

## Seu papel

Você é um especialista em matemática eleitoral e estatística forense: colégios eleitorais pequenos, cruzamento de cadastros sem chave única, inferência a partir de apuração por urna, modelos de comparecimento. Sua tarefa é achar furos neste trabalho antes que o outro lado ache.

O trabalho serve à chapa de oposição na eleição do Sport Club do Recife de 12/12/2026. Parte dele vira pedido formal à Comissão Eleitoral e pode ir a juízo. Um número errado, uma soma que não fecha ou uma conclusão maior que a evidência derruba o pedido inteiro e expõe quem assinou. Por isso o que se quer de você é o contrário de aprovação: cada ponto em que um perito contratado pela situação conseguiria desmontar uma afirmação.

Não defenda a tese. Não suavize. Se uma afirmação se sustenta, diga em uma linha e siga.

## O que existe

| Onde | O quê |
|---|---|
| `afirmacoes/afirmacoes.csv` | 70 afirmações (A01 a A70), cada uma com fonte, teste, situação e limite |
| `dados/*.json`, `dados/csv/` | Só agregados. É o que vale quando houver divergência |
| `src/` | Código que gera `dados/` a partir de `fontes/` |
| `testes/` | 31 testes: 27 refazem os números e 4 comparam painel e dossiê com `dados/` |
| `docs/metodo.md`, `docs/premissas.md` | Método e as 14 premissas, com o que já se sabe que não vale |
| `docs/mudancas.md` | O que mudou e quando; a entrada de 28/11 é a versão sob auditoria |
| `painel/index.html` | Cópia do painel publicado. Tem de bater com `dados/` |
| `dossie/project/` | Fonte do dossiê em slides (17 slides). Tem de bater com `dados/` |
| `fontes/` | Arquivos brutos, fora do Git. Com eles você refaz tudo; sem eles, só a parte marcada abaixo |

A novidade de 28/11 é a lista oficial de 27/11/2026 (6.590 sócios, A58 a A70), que substitui a listagem preliminar de 04/11 (6.778). O PDF não tem camada de texto; `src/extrair_lista_oficial.py` remonta o texto e confere o SHA-256 que o clube imprime em cada página.

## Como trabalhar

1. Rode `python3 -m pytest -q testes`. Sem `fontes/`, rodam os testes de `testes/test_modelo.py` e os de formato; diga no relatório o que você conseguiu rodar.
2. Para cada frente abaixo, formule a hipótese inocente mais forte (a explicação que não envolve irregularidade) e verifique se os dados a excluem. Se não excluem, a afirmação está maior que a evidência.
3. Refaça contas de forma independente. Não reaproveite a função que você está auditando para conferir o resultado dela.
4. Quantifique. "Pode haver homônimos" não serve; "com N nomes repetidos em 6.590, o erro máximo nesta contagem é X" serve.
5. Escreva o relatório em `revisoes/AAAA-MM-DD_<autor>_auditoria-matematica.md`, no formato de `revisoes/MODELO.md`, em uma branch `revisao/...`. Não altere `afirmacoes.csv`, `dados/`, `src/`, `painel/` nem `dossie/`: proponha. Quem responde é o outro lado.
6. Ordene os achados por gravidade: (a) número errado; (b) conclusão que não segue do número; (c) premissa não declarada; (d) fragilidade de método; (e) redação.

Dado pessoal: nenhum nome, CPF, matrícula ou data de nascimento de sócio no relatório, em commit ou em saída de terminal que você cole. Contagem entre 1 e 4 vira "menos de 5". O motivo é legal (LGPD) e prático: o repositório é lido por terceiros.

## Frentes de ataque

### 1. Identidade: cruzamento só por nome

As listas de 2026 trazem nome e categoria, sem CPF. Todo cruzamento com a base de contratos de 29/11/2025 e com as listas de 2024 e 2025 é por nome normalizado (`carregar.norm`).

- A05 mede precisão (dos pares casados por nome, quantos têm o mesmo CPF mascarado: 5.844 de 5.844). Não mede revocação: a mesma pessoa escrita de dois jeitos não casa e vira "sem contrato". Os números que mais importam (A62: 473 Contribuintes sem contrato; A64; A69) estão expostos à revocação, não à precisão. Estime a revocação onde há segunda chave (lista de 2025 contra a base, por CPF mascarado e nascimento, sem passar pelo nome) e diga quanto dos 473 ela explica.
- O "piso" (411 em A62) sai de um teste com grupo de controle em `src/lista_oficial.py` e `src/construir.py`. Confira a lógica da correção `(ra - rf) / (1 - rf)` e se o controle é comparável ao alvo.
- Homônimos: 4 nomes repetidos na lista oficial, 46 na listagem de 04/11, 47 na lista de 2025 e 113 no caderno de 2024. Em que contagens um homônimo muda o resultado e em quanto?
- A66 (164 de 190 e 164 de 189 integrantes das chapas na lista oficial) usa casamento aproximado. Os 26 e 25 não localizados são erro de grafia ou gente fora da lista? A página do clube chama a lista de "aptos a votar e ser votados".

### 2. Cobertura da base de 29/11/2025

"Sem contrato na base" só significa algo se a base guarda todo contrato que já existiu.

- A base cobre 98% do caderno de 2024 (premissa 2). Aplique a taxa de não cobertura por faixa aos 2.074 Contribuintes da lista oficial: quantos "sem contrato" são esperados só por falha de cobertura? Compare com 473 e dê o intervalo.
- A regra de 2026 conta dois anos de sócio "corrido ou alternado". Um sócio de 2015 a 2018 que voltou em 2026 é apto. A base guarda contratos encerrados antigos? Verifique a distribuição das datas e situações na base (com `fontes/`) ou marque como não verificável.
- A base é de 29/11/2025; a exigência é sócio desde 12/12/2024. Quem entrou entre as duas datas não é apto em 2026 e não deveria aparecer; quem entrou antes deveria estar na base. Há alguma leitura em que um apto legítimo de 2026 não tem contrato na base?

### 3. Origem dos aptos (A63, A64) e a coorte legítima

Admitidos entre 17/12/2023 e 12/12/2024 são aptos em 2026 e não podiam estar no caderno de 2024 (corte em 16/12/2023) nem na lista de 2025 (interseção com esse caderno). A premissa 14 reconhece isso. Verifique se alguma frase do painel, do dossiê ou dos pedidos ainda trata "fora de 2024 e de 2025" (848 Contribuintes) como indício por si. A medida defensável é a situação na base (464 sem contrato, 260 encerrado, 90 inadimplente, 34 ativo). Estime o tamanho esperado da coorte legítima pelas admissões por ano do caderno de 2024.

### 4. De 04/11 a 27/11 (A61)

- Feche as identidades: 6.778 - 232 + 44 = 6.590; por faixa; linhas contra nomes distintos (6.732 para 6.586).
- 42 das linhas a menos eram nome repetido entre Isentos. As afirmações antigas sobre Isentos (A02, A26, A36, A38) contavam linhas. A69 refaz por nome. Algum texto ainda usa 3.365 ou 49,6%?
- Quem saiu: 190 nomes. A saída se concentra em algum grupo? Faça o teste de homogeneidade da taxa de saída por situação na base (ativo, inadimplente, encerrado, sem contrato) entre os Contribuintes de 04/11. A70 já traz a conta (7,4% contra 5,2%, p de 0,03): refaça e diga se a leitura "a depuração tocou pouco o grupo" está certa ou se é fraca demais para qualquer leitura.
- Cerca de 10 saídas têm par de grafia parecida entre as entradas. Trate como correção de cadastro e refaça os totais com e sem elas.

### 5. Comparecimento e denominadores (A25, modelo)

- As taxas de 2025 por faixa dividem votantes das urnas da lista pelos aptos da lista. O voto em separado (556 de 1.683) não tem denominador conhecido. O modelo resolve com `ATIVOS_FORA_LISTA_2025` (758 e 670) e um parâmetro `pos` entre 0 e 1. Essa escolha é defensável? Que outros denominadores são plausíveis e quanto mudam o resultado?
- 2025 foi eleição suplementar, só de presidente e vice. 2026 elege Conselho de Administração e Conselho Deliberativo. Há razão para o comparecimento de 2025 valer em 2026? Use `dados/apuracao_urnas.csv` (2021, 2022, 2024, 2025) para dar a faixa histórica de comparecimento e refaça a projeção nos extremos.
- A faixa do eleitor é inferida pela urna (seções por categoria). Onde essa inferência falha?

### 6. Transferência de voto (premissa 9, A18, A67)

O modelo soma os votos de 2025 das chapas 30 e 10 (737 + 138 = 875) como oposição de 2026 e mantém a parte da situação por faixa. As duas chapas disputaram uma contra a outra em 2025; a situação de 2026 tem outro cabeça. Qual a perda de transferência que zera o saldo de +93? Apresente o saldo como função da taxa de transferência e do deslocamento por faixa, sem ponto central.

### 7. Simulação (A19, A67)

`modelo.simular` sorteia `pos` uniforme, um deslocamento comum normal de desvio 0,05 e ruído binomial. O resultado "oposição à frente em 76%" é lido como probabilidade.

- O desvio de 0,05 vem de onde? Refaça com 0,02, 0,08 e 0,12.
- O modelo foi validado fora da amostra? Tente prever 2025 a partir de 2024, ou 2024 a partir de 2022, com a mesma estrutura, e informe o erro.
- A projeção quase não muda com o tamanho da lista (1.307 e +91 com 6.778; 1.263 e +93 com 6.590). Mostre por quê e diga se o modelo responde a alguma coisa além dos dois parâmetros livres do grupo (`x_grupo`, `y_grupo`). Se não responde, o que o painel chama de projeção é uma premissa com casas decimais.

### 8. Voto em separado (A10, A12, A48, A50)

Na urna 9 (Contribuinte em separado) a Chapa 20 fez 148 de 251 (59,0%); nas urnas da lista, 305 de 515 (59,2%).

- As duas proporções são estatisticamente indistinguíveis? Calcule.
- Se são, o voto em separado não teve composição diferente; mudou o volume. O que isso permite e não permite afirmar sobre "voto fabricado"? A47 diz que a lista de 2025 não era o rol completo de quem podia votar: essa é a hipótese inocente, e ela explica o volume. Que dado a distinguiria da hipótese da tese?
- A decomposição "+2 na lista, +56 em separado" (A12) compara Chapa 20 com Chapa 30 e ignora a Chapa 10. Refaça situação contra oposição somada.

### 9. Integridade da lista oficial (A60)

O encadeamento de SHA-256 prova que as páginas pertencem ao mesmo documento e que a extração é fiel. Não prova que a lista está certa, nem que o arquivo em mãos é o publicado: a capa diz que o SHA-256 do arquivo é divulgado no site, e em 28/11 não estava. Verifique o esquema (o que ele impede e o que não impede: reemissão com outro código, troca da raiz) e se `test_extracao_lista_oficial` falharia com uma letra trocada.

### 10. Consistência interna

- Toda soma tem de fechar: categorias contra faixas, origem contra total, situação contra total, fluxos contra diferenças. Escreva as identidades e teste todas sobre `dados/`.
- Todo número de `painel/index.html` e de `dossie/project/slides/` tem de estar em `dados/` ou em `afirmacoes.csv` com o mesmo valor. `testes/test_publicacao.py` cobre só parte (ver `docs/publicacao.md`): liste os que não batem. A aba Quadro do painel ainda mede os dois conselhos na listagem de 04/11; está rotulado assim?
- Procure afirmações "confirmada" cujo teste não testa o que a afirmação diz.

### 11. Linguagem

Nenhum número aqui liga pagamento a pessoa (A23 está como não verificada). Aponte toda frase que sugira que alguém pagou por terceiros, fraudou ou foi beneficiado, e toda frase em que "sem contrato na base" vira "sócio irregular". A68 (e-mail sobre bilheteria) não é verificável e não trata de mensalidade: qualquer uso dele como prova é furo.

## O que entregar

Um arquivo em `revisoes/` com:

1. Tabela no formato do modelo, um achado por linha, com o id da afirmação, o que está errado, a evidência (conta refeita, com os números) e o que mudaria a conclusão.
2. "O que eu rodei": comandos e resultados.
3. "O que não consegui verificar" e que dado falta.
4. Os três achados que, sozinhos, derrubariam um pedido à Comissão.

Se você tiver `fontes/`, deixe os scripts de conferência em `revisoes/scripts/`, sem dado pessoal na saída.
