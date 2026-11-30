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

## 2026-11-16 · máscara de contagem pequena

- `carregar.mascarar` troca contagem de pessoas entre 1 e 4 por "menos de 5" ao gravar `dados/cruzamentos.json` e `dados/isentos.json`. A carga inicial tinha 27 células assim.
- `dados/isentos.json` passa a trazer admissões por ano só no total, e os lotes de categoria a partir de 25.
- Teste novo: `test_dados_sem_contagem_abaixo_de_cinco`.

## 2026-11-16 · painel e pedidos

- Painel: Isentos na aba Tese (A26 a A29), dez pedidos revistos, afirmações A26 a A30 na aba Verificação.
- `docs/pedidos.md`: resumo dos dez pedidos e o que mudou.

## 2026-11-16 · dossiê do candidato

- `dossie/`: fonte dos 13 slides do dossiê (fundo claro), com os números de A01 a A30. Substitui o PDF de 13/11, que usava o excesso de 196 votantes (A20) e a projeção antiga.

## 2026-11-16 · foco na gestão atual

- `src/comparacao.py` e `dados/comparacao_listas.json`: aptos sem contrato na base de 29/11/2025 nas listas de 2024, 2025 e 2026 (A31).
- A32: trecho do parecer (item 4) com as 6.028 faturas; A33: datas da Imply e da BaladApp.
- `docs/auditoria.md`: pedidos à Imply e à BaladApp e doze testes.
- Painel e dossiê: sai o contraponto sobre quem conduziu 2025; o voto em separado passa a ser tratado como canal aberto em 2026.

## 2026-11-16 · origem do contrato com a BaladApp

- A34: o contrato é de 26/11/2025, da gestão anterior. Painel, dossiê e roteiro deixam de tratar a troca de sistema como ato da gestão atual; o alvo é a operação de 2026.

## 2026-11-16 · números sob tarja no parecer

- O PDF do parecer de 19/10/2026 foi publicado com os números de faturas e de pagamentos antecipados sob tarja preta. Os valores que usávamos (A16, A17, A32) vieram da camada de texto do arquivo, que a tarja não removeu.
- A16, A17 e A32 passam a `rebaixada`: não são dado divulgado. Saem do dossiê e do documento de pedidos; no painel ficam marcados como uso interno.
- Pedido 8 passa a pedir o parecer sem as tarjas.
- Dossiê: sai a assinatura e entra o preto como segunda cor.

## 2026-11-16 · tarja atestada, Ata de 2025 e revisão dos pedidos

- A16, A17 e A32 voltam a confirmadas. No PDF do parecer cada tarja numérica cobre um único número na camada de texto, e os números à vista fecham com os cobertos. Uso interno; nenhum pedido os cita.
- A35: resultado oficial da Ata de Proclamação. O total passa de 1.685 (soma por urna) para 1.683 cédulas.
- A36 a A38: participação dos Isentos (24,4%, 48,6%, 49,6%) e fluxo 2025 para 2026 em `src/isentos.py`. A30 passa de não verificada a estimativa.
- A39 e `docs/pedidos.md`: pedidos revistos, de dez para nove, com a forma usada pela Comissão em 2025.

## 2026-11-16 · períodos, ticketeira e conselho de 2024

- `src/fluxo.py` e `dados/fluxo_2025_2026.json`: quem ficou, quem saiu e de onde vem cada apto de 2026 (A40 a A42).
- `src/chapa20_2024.py` e `dados/chapa20_2024.json`: integrantes do conselho da Chapa 20 de 2024 que seguem aptos (A43, estimativa: fonte em OCR).
- `docs/pedidos.md`: o pedido 7 vira ordem à ticketeira; sete itens por retrato e janela (T1 a T7). O pagamento por terceiros passa a contagem por dia.
- A35: resultado de 2025 conferido em mais duas fontes. A Ata registra nenhum branco; a nota do clube e o NE45, dois.

## 2026-11-16 · Lealdade de 2022, área de CSV e premissas

- `src/lealdade_2022.py` e `dados/lealdade_2022.json`: conselho da chapa de Luciano Bivar e Augusto Caldas (2022) contra as listas (A45, A46).
- `dados/csv/`: onze tabelas conferidas para análise comparativa, geradas por `src/exportar_csv.py`, com teste de sincronia.
- `docs/metodo.md` e `docs/premissas.md`: como o método foi conferido e as onze premissas da versão atual. A47: a lista publicada de 2025 não é o rol completo.
- Painel: aba Dados; lembretes revistos.

## 2026-11-16 · pedidos em três etapas

- `docs/pedidos.md`: oito pedidos em cronologia. Etapa 1, dados (1 a 5); etapa 2, auditoria externa, só depois de recebidos os dados (6); etapa 3, dia da eleição (7 e 8). Cada pedido com lógica, fundamento e modelo.
- Sai dos pedidos e dos lembretes o registro nominal de quem votou em cada urna nas eleições passadas.
- O texto passa a morar no Google Doc "Sport 2026: pedidos em três etapas".

## 2026-11-16 · premissa nova: isolar o voto fabricado

- `docs/pedidos.md`: nove pedidos em quatro etapas (escrutinar, segregar e restringir, provar, impugnar), em torno de quatro grupos de risco: sem 24 meses, novos isentos, regularizados depois do prazo pela Portaria 002 e novembro pago por terceiro.
- Entram a urna própria para cada grupo (pedido 6) e a restrição ao pagamento de novembro por CPF diferente do titular ou por CNPJ, com quantitativo se a Comissão admitir (pedido 7).
- A auditoria externa continua condicionada à entrega dos dados (pedido 8).

## 2026-11-16 · dossiê: 928, voto em separado e canal de 2026

- Corrigido: o 928 conta Contribuintes com plano ativo em 29/11/2025 e aptos em 2025 que saíram da listagem. O dossiê e um indicador do painel diziam "votaram"; não há registro de quem votou.
- A48: votos de 2025 na lista e em separado, por chapa. A49: o que a Portaria 047 diz do voto em separado em 2026.
- Pedido 6: as seções de 2026 estão no art. 13 da Portaria 047; o pedido passa a pedir o complemento desse artigo.
- Dossiê: slide novo "Por que o canal segue aberto em 2026"; a base auditável lista as fontes.

## 2026-11-16 · rascunhos das petições e Contribuintes em separado

- Nove rascunhos de petição em Google Docs, um por pedido, com link aberto; ligados no documento geral, em `docs/pedidos.md` e na aba Pedidos.
- A50: voto de Contribuinte na lista e na urna 9. A Chapa 20 fez 59% dentro e fora da lista; o ganho foi de volume (251 votos, contra 14 em 2024).
- Dossiê: o slide do voto em separado passa a tratar só de Contribuintes.
- Documento geral: "portaria das seções" corrigido para o art. 13 da Portaria 047 e a portaria dos mesários.
- Drive: pasta da eleição em cinco subpastas, com índice; dossiê em PDF; a Decisão 001/2024 passa a ser citada por cópia sem o carimbo da assinatura digital, aberta por link.

## 2026-11-16 · página Eleições 2026 e lembretes

- Achada a página de 2026 do clube, com 17 documentos. Corrigido: o painel dizia que não havia documento de 2026 publicado.
- A portaria dos mesários de 2026 já saiu (Portaria 003/2026-CE, 09/11). O pedido 6 passa a pedir o complemento dela e do art. 13 da Portaria 047; a cobrança deixa de ter a portaria como prazo.
- Em 2026 a oposição é a Chapa 20 e a situação, a Chapa 10. Nos dados de 2025 os números são os daquela eleição.
- Lembretes refeitos: saem agência, PDF da listagem, conferência do CSV e data da Portaria 047; entram consulta de aptidão, Decisão 004, relatórios mensais e antecipação.

## 2026-11-26 · chapas de 2026 e semelhança com chapas anteriores

- A51 a A55: composição das relações finais deferidas em 25/11 e cruzamento com o Conselho eleito em 2024, a Chapa 10 de 2024 e a Lealdade de 2022.
- `src/chapas_2026.py`, `dados/chapas_2026.json`, três tabelas novas em `dados/csv/` e teste `test_chapas_2026`.
- O Conselho atual passa a ser lido da chapa consolidada de 17/12/2024 (133 titulares e 50 suplentes), e não mais só da análise de requisitos lida por OCR.
- Não existe relação de Conselho de Severino Otávio em 2025: a eleição foi só para presidente e vice.

## 2026-11-26 · eleição de 2025 e candidatos de 2025 nas chapas de 2026

- A56: a eleição de 15/12/2025 foi só para presidente e vice; cada chapa inscreveu dois candidatos e a Portaria 001/2025-CD não pedia lista de apoio. Os processos 001 e 003/2025-CE foram relidos inteiros e não trazem relação de sócios.
- A57: onde estão os seis candidatos de 2025 nas relações de 2026. Tabela `dados/csv/candidatos_2025_em_2026.csv` e teste `test_candidatos_2025`.
- Painel: linha "O que a chapa inscreve" na tabela de regras; lembrete da lista de Severino Otávio trocado pelo que falta de fato (relação de fiscais ou de apoiadores).

## 2026-11-28 · lista oficial de 27/11/2026

- A58 a A60: a lista oficial tem 6.590 registros (Isentos 3.324, Patrimoniais 1.192, Contribuintes 2.074). A extração fecha com o SHA-256 das 100 páginas e com a raiz impressa pelo clube.
- A61: da listagem de 04/11 saíram 190 nomes e entraram 44. Outras 42 linhas a menos eram nome repetido entre Isentos. **Correção de leitura:** o total de Isentos de 04/11 (3.365 linhas, A02) contava 43 nomes duas vezes; em nomes eram 3.322, contra 3.323 na lista oficial. A participação de A36 e o crescimento de A38 usavam as linhas.
- A62 a A65: as medidas de A06 a A09 e de A40 a A42 refeitas na lista oficial. Contribuintes sem nenhum contrato na base de 29/11/2025: 473 (eram 496). Sem plano ativo: 1.176 (eram 1.240).
- A69: Isentos refeitos na lista oficial (`python3 src/isentos.py --oficial`, `dados/isentos_oficial.json`): 193 nomes novos e 153 sem título isento na base (eram 191 e 150). As medidas por nome quase não mudam.
- A70: entre 04/11 e 27/11 saíram 73 dos 981 Contribuintes sem contrato vigente (7,4%) e 62 dos outros 1.199 (5,2%).
- A66: 164 de 190 integrantes eletivos da Chapa 10 e 164 de 189 da Chapa 20 localizados por nome na lista oficial.
- A67: projeção com os aptos da lista oficial: 1.263 votantes e saldo de +93 (eram 1.307 e +91). A18 e A19 ficam como medida da listagem de 04/11.
- A68: e-mail interno sobre bilheteria, registrado como não verificado.
- Novos: `src/extrair_lista_oficial.py`, `src/lista_oficial.py`, `dados/lista_oficial_2026.json`, quatro CSV e quatro testes (27 no total).
- `AGENTS.md` ganha a seção 7 (como começar em Claude Code ou Codex) e `revisoes/BRIEFING_auditor_eleitoral.md` traz o roteiro da auditoria matemática.

## 2026-11-28 · dossiê na lista oficial; painel e dossiê conferidos por teste

- Dossiê: 17 slides, com um novo sobre a passagem de 04/11 a 27/11 (A61, A70). Projeção, virada, Isentos e método nos números da lista oficial (A59, A62, A67, A69). Fonte em `dossie/project/`; `dossie/montar_pdf.py` gera o PDF.
- Corrige texto do dossiê: "pagavam e votaram em 2025" passa a "pagavam e estavam aptos em 2025". Não há registro de quem votou.
- `testes/test_publicacao.py`: quatro testes comparam painel e dossiê com `dados/` e com o registro de afirmações (31 testes no total). `painel/conferir.py` abre todas as abas e acusa erro de script.
- `src/extrair_lista_oficial.py` lê o código do documento e os hashes do próprio PDF, para servir à lista definitiva.
- `docs/publicacao.md` e `docs/prompts_claude_code.md`.


## 2026-11-28 · resposta à auditoria matemática

Auditoria em `revisoes/2026-11-28_claude-code_auditoria-matematica.md` (48 achados), respondida ponto a ponto no próprio arquivo. O que mudou de resultado:

- **A62 e A64 rebaixadas.** As contagens (473 e 464 sem contrato) se refazem, mas a base só foi conferida contra admitidos até 16/12/2023 e os dados indicam que não guarda quem entrou depois: para um apto admitido entre 17/12/2023 e 12/12/2024, não ter contrato na base é o esperado. Nova **A71** com os números: 18 de 24 Contribuintes admitidos de 1 a 16/12/2023 estão fora da base (contra 88 de 4.270 de janeiro a novembro); só 130 dos 2.316 Contribuintes ativos estão fora do caderno; os sem contrato são 464 de 848 fora das duas listas e 9 de 1.226 dos demais.
- **"0 → 473" sai.** O zero de 2025 é de construção (A31, limite novo). A comparação que mede é 2024 contra 2026: 2,2% contra 22,8%.
- **A07 corrigida:** 496 (435 sem nome parecido na base), pela mesma conta de A62 (411). O "piso 420" usava outra fórmula e não tinha teste. Nenhum dos dois é piso.
- **A61, A69 e nova A72:** as 42 linhas de nome repetido retiradas entre 04/11 e 27/11 podem ser pessoas diferentes: 41 dos 42 nomes têm dois títulos isentos ativos com CPF mascarado diferente na base. O fluxo de Isentos passa a ser dado nas duas unidades e fecha nas duas: em nomes, 2.955 + 422 − 54 = 3.323; em linhas, 2.996 + 422 − 94 = 3.324.
- **A65:** saídas de 2025 para a oficial também por linha (1.809: 1.212, 503 e 94), como máximo.
- **A10:** 556 de 1.685 (soma das urnas), não de 1.683 (Ata), no painel e no dossiê.
- **A12 e A50:** situação contra oposição somada (−79 na lista, −1 em separado) e placar sem a urna 9, sem a urna 3 e sem as duas (521 a 519). O voto em separado teve a composição da lista (p de 0,95).
- **A67, A19 e nova A73:** os 76% não são probabilidade; vão de 93% a 62% conforme o desvio escolhido. O saldo de +93 zera com 13,8% de abstenção ou 6,9% de migração do voto das Chapas 10 e 30, ou com 3,7 p.p. de deslocamento. "Bastam 236" sai: no ponto central já comparecem 245 do grupo; o saldo zera se votarem 79% na situação (46 votos mudam de lado).
- **A47** passa a estimativa. **A30** deixa de dizer que a gestão "criou" Isentos. **A70** deixa de ler "tocou pouco". **A60, A66, A36, A42** ganham limite.
- Premissas: 9b nova (o voto na Chapa 20 de 2025 vai inteiro para a situação de 2026); 1, 2, 4, 10, 13 e 14 revistas.
- `docs/pedidos.md` e a aba Pedidos do painel: números da lista oficial (473, 464 de 848, 153) no lugar dos de 04/11 (895, 489, 150); o grupo A deixa de ser medido pela origem.
- Código: `src/lista_oficial.py` (cobertura depois do caderno, sem contrato por categoria, nomes repetidos, saídas por linha), `src/isentos.py` (fluxo na mesma unidade), `src/modelo.py` (`sensibilidade`, `transferencia`, `separado_p`, desvio como parâmetro, placar sem as urnas de separado). `dados/csv/`: as tabelas da listagem de 04/11 passam a dizer isso no rótulo. Pasta antiga `dossie/slides/` removida (o PDF e os testes usam `dossie/project/`).
- Testes: 32 (um novo, `test_sensibilidade`; os demais ganharam asserções; a máscara "menos de 5" passa a ser conferida em 8 JSON).
- Em aberto, à espera de dado: contratos iniciados depois de 01/12/2023 na exportação do sistema; CPF mascarado ou matrícula na lista oficial; caderno do voto em separado de 2025; motivo de cada saída e entrada entre 04/11 e 27/11.


## 2026-11-29 · listas de sócios de 2018 e marca de falecido no nome

Duas dúvidas da campanha que o registro não cobria: o eleitor que aparecia como falecido e deixou de aparecer, e desde quando são sócios os Isentos da lista.

- **A74, nova, confirmada.** Há linha de votante (menos de 5) com a marca de falecido escrita no nome no caderno de 2024, na lista de 2025 e na listagem de 04/11/2026. Na lista oficial de 27/11 a marca sumiu e o mesmo nome segue apto, na mesma categoria de Isentos. Em 04/11 o nome sem a marca não estava em outra linha: a linha não saiu, a marca é que foi retirada entre 04/11 e 27/11. A marca já estava no nome na base de 29/11/2025 e nas listas de 2018. Não se sabe se a pessoa morreu, se o título passou a herdeiro ou se a anotação estava errada.
- **Efeito em A61 e A69:** o cruzamento é por nome, e esse caso conta como uma saída e uma entrada entre 04/11 e 27/11 e no fluxo de Isentos. Os números não mudam.
- **Fontes novas:** cinco planilhas de sócios de 2018 (`fontes/socios_2018_*.xlsx`, no manifesto, fora do Git e fora de `fontes_sport_2026.zip`; nomes e início do SHA-256 em `fontes/LEIA-ME.md`). Sem código de documento nem data de emissão. **Origem não validada pelo jurídico.**
- **A75, nova, confirmada:** 57.156 linhas de sócio e 54.901 nomes, com admissões até 16/12/2017. Elas pegam 94% dos Isentos, 75% dos Patrimoniais e 71% dos Contribuintes que o caderno de 2024 diz admitidos até essa data. A primeira conta dava 57.161 e 54.903 porque incluía linhas de cabeçalho repetidas dentro das planilhas.
- **A76, nova, estimativa:** 2.903 das 3.324 linhas de Isentos da lista oficial têm o nome nas listas de 2018; 421 não têm (Remido 259, Subscritor 119, Proprietário 33, Benemérito 10). Das 421, 162 têm no caderno de 2024 admissão até 16/12/2017, 141 admissão posterior e 118 não estão no caderno. Dos Remidos, 93 têm admissão posterior ao corte: 25 de 2018 a 2020, 11 em 2021, 22 em 2022 e 35 em 2023. Estar fora de 2018 não é irregularidade.
- **A77, nova, estimativa:** onde estavam em 2018 os grupos de A64 e A69. Dos 153 Isentos sem título isento na base, 103 estão fora das listas de 2018. Dos 473 Contribuintes sem contrato na base, 53 têm o nome em 2018.
- A76 e A77 são estimativa porque o cruzamento é por nome e a origem das planilhas não foi validada. As quatro seguem fora do texto do painel e do dossiê.
- Código: `src/listas_2018.py`, `carregar.socios_2018`, `dados/listas_2018.json`. Teste novo `test_listas_2018` (33 no total); a máscara "menos de 5" passa a ser conferida em 9 JSON. Em `dados/listas_2018.json`, a coluna com contagem pequena sai sem a categoria afetada e sem total, para o valor não sair por subtração.
- Painel e dossiê: só o registro de afirmações (77; 54 confirmadas) e os contadores.
- `docs/pedidos.md`: duas propostas em revisão, fora da contagem de pedidos: histórico de cadastro dos títulos com marca de falecimento e correspondência entre gestão e Comissão.
- Revisão: a sessão do projeto no claude.ai refez A74, A75 e A76 fora desta pasta em 29/11 e os números batem; A77 não foi refeita. Falta a revisão do outro lado (Codex ou ChatGPT) antes de `main`.


## 2026-11-29 · idade, 18 anos e soma do tempo do plano anterior

Registro autorizado pelo Igor em 29/11, depois da conferência da sessão do projeto no claude.ai.

- **A78, nova, estimativa:** idade dos Isentos da lista oficial em 12/12/2026, pelo nascimento das linhas de Isentos das listas de 2018. Das 3.324 linhas, 1.932 têm data: 127 de 90 a 99 anos, 41 de 100 a 109 e 10 de 110 ou mais. Idade não prova óbito; os 51 com 100 anos ou mais já estavam todos no caderno de 2024. Origem das planilhas não validada.
- **A79, nova, documento:** a nota do clube de 12/10/2026 exige 18 anos no dia da eleição e dois anos de sócio contados no tempo total. É notícia, não portaria.
- **A80, nova, não verificada:** nenhuma fonte mede a idade mínima. A base traz nascimento em 1.599 dos 65.065 contratos, todos de 2000 em diante; para 75 dos 82 Isentos em que a data daria menos de 18 anos, a admissão no caderno de 2024 é anterior a ela.
- **A81, nova, documento:** a mesma nota diz que o tempo de sócio do plano anterior é somado ao do plano refeito na transição de sistema. Liga o pedido 1 ao item T3 do Anexo A.
- Código: `src/idade_minima.py` e `dados/idade_minima.json`; a idade entra em `src/listas_2018.py`. Teste novo `test_idade_minima` (34 no total); a máscara "menos de 5" passa a ser conferida em 10 JSON.
- Painel e dossiê: só o registro de afirmações (81; 56 confirmadas) e os contadores.
- Sem revisão do outro lado ainda.


## 2026-11-29 · painel e dossiê com as mudanças de 29/11

- Painel, aba Tese: bloco "O que mudou em 29/11", com uma linha para A62, A64 e A71 a A81 (número, uma frase e situação). A75 a A78 levam o aviso "origem não validada". O teste confere a situação de cada linha contra o registro.
- Dossiê, slides 5 e 11: sai "não ter contrato na base é o esperado", que se apoiava em 24 pessoas; fica "a base pode não ter o contrato" (A71).
- Dossiê, slide 6: sai "para os Remidos, a explicação mais provável é grafia ou cobertura da base", inferência sem fonte; entra o número de A77 (dos 153, 103 fora das listas de 2018, origem não validada).
- Nenhum slide novo e nenhum número novo.


## 2026-11-29 · acertos de redação

- "Não ter contrato na base é o esperado" sai de onde ainda estava: aba Tese do painel (duas vezes), limite de A62 e notas de apresentação dos slides 2, 10 e 14. Fica "a base pode não ter o contrato" (A71).
- A inferência "para os Remidos, a explicação mais provável é grafia ou cobertura" sai do limite de A69 e da aba Tese do painel. As contagens (103 dos 153 e 53 dos 87 são Remidos) ficam.
- Slide 6: a frase das listas de 2018 fica sem o trecho "é outra conta, não são os 103 Remidos".
- Capa do dossiê: dados conferidos em 29/11/2026.
- O teste passa a recusar as duas frases em qualquer slide, no painel e no registro. Nenhum número mudou.


## 2026-11-29 · publicação de 29/11

- Publicados em 29/11, às 11h25, pela sessão do projeto Sport ELEICOES no claude.ai, a partir do commit `54b29e5`: o painel, o dossiê (15 slides alterados) e o PDF do dossiê na pasta `02 Dossiê` do Drive. O PDF de 28/11 foi para a pasta de versões anteriores.
- Painel: a linha "Dossiê em PDF" passa a apontar para o PDF de 29/11. A troca foi feita na publicação; este commit iguala `painel/index.html` ao publicado. Conferido: o arquivo do repositório e o artefato do painel não diferem em nenhuma linha.
- Não foram atualizados: o GitHub (os commits de 29/11 seguem só na pasta local, sem push), a planilha da fonte da verdade, o documento do projeto e o índice do Drive.
- A publicação saiu antes da revisão do outro lado. A auditoria do Codex sobre esta pasta vem depois deste commit.
- Nenhum número mudou.


## 2026-11-29 · resposta à auditoria do Codex

Crítica e resposta em `revisoes/2026-11-29_codex_auditoria.md`. O veredito do Codex foi "não entra em `main`"; as correções abaixo ainda não foram conferidas por ele nem pelo Igor. O painel e o dossiê publicados às 11h25 não as têm.

- **A73:** são 47 os votos que, mudando de lado, tiram a folga de +93, não 46. O saldo central é 92,97 e cada voto que muda de lado tira 2: com 46 a oposição ainda fica 1 à frente. `src/modelo.py` usa teto e o teste confere a desigualdade. Painel, slides `virada`, `fecho` e `projecao`.
- **A50 e A12:** sai "o volume veio do Contribuinte". O voto em separado cresceu 293 na urna 3 (Patrimonial) e 237 na urna 9. Sai "mesma composição": a diferença de proporção é de −0,3 p.p., com intervalo de 95% de −7,7 a +7,2; não foi detectada diferença.
- **Tempo de sócio somado (A81):** o pedido 6 e o primeiro teste do Anexo B selecionavam pelo início do plano atual. Passam a "menos de 24 meses de sócio somados até 12/12/2026". O pedido 1 pede início e fim de cada plano. Limites de A64 e A81.
- **A74:** sai "a linha não saiu nem foi trocada por outra". Sem identificador, a edição da mesma linha é hipótese.
- **A75:** o enunciado passa a "planilhas recebidas como listas de sócios de 2018". Confirmada é a contagem dos arquivos.
- **A77, A78 e A80:** limites reescritos. Saem "cadastro que não foi depurado" e "não é do titular".
- **Isentos:** as chaves do fluxo antigo em `dados/isentos.json` e `dados/isentos_oficial.json` levam a unidade no nome. No slide, Benemérito fica fora de "não admitem sócio novo" e a barra dos 153 fica separada das barras de admissão.
- **Testes:** deixam de gravar em `dados/`. Os geradores gravam por `carregar.gravar`, que nos testes só confere se o arquivo é o que o script gera. A chave `piso` vira `sem_nome_parecido`. Contagem pequena não fica mais escrita por extenso no teste.
- **Dado pessoal:** saiu o endereço de e-mail que estava em `docs/fontes.md`. Segue no histórico do Git.
- **Pedidos:** propostas A e B revistas e proposta C nova (idade mínima), todas sem aprovação e fora da contagem.
- Em aberto, para o Igor: nomes de candidatos em arquivos versionados, supressão complementar da máscara "menos de 5", a linguagem "voto fabricado" e a limpeza do histórico do Git.
- Nenhuma situação de afirmação mudou: 81 afirmações, 56 confirmadas. Único número que mudou: 46 para 47.
- Depois das correções: 34 testes passam sem gravar em `dados/`; `painel/conferir.py` abre as 10 abas nas duas larguras sem problema; `dossie/montar_pdf.py` gera os 17 slides sem conteúdo sobre o rodapé.



## 2026-11-29 · implementação da Réplica do Codex

- A Réplica foi preservada e respondida ponto a ponto. A50 mantém o intervalo com sinal e unidade em painel e slide; A73 mantém o limiar inteiro 47 e distingue superação da folga de igualdade contínua; A80 aponta proposta ainda pendente.
- A69: campo legado explicita linhas de nome ausente; CSV tem unidade por linha. Não há mudança dos estoques ou dos fluxos completos em linhas/nomes. Teste verifica 420 versus 424 na preliminar.
- Anulação de fatura não é apresentada como prova de anistia no slide; títulos dos pedidos/testes descrevem investigação de aptidão/pagamentos. A documentação dos verificadores históricos indica a versão compatível.
- Seis testes direcionados passaram nesta etapa. Sem publicação, push ou alteração da política do AGENTS.


## 2026-11-29 · notas de tempo de sócio e atos auxiliares

- A81 passa à comparação documental de 24/09 e 12/10. A primeira condiciona o plano anterior à adimplência; a segunda omite. A omissão não foi tratada como revogação. Pedido 1 exige esclarecer regra e dados, com reflexo no painel e no dossiê.
- A82 registra o teor automaticamente extraído de atos sobre Comissão/Conselho e validação das chapas. Ofício recebido do Igor; Portaria 050 lida em cópia pública arquivada. A Portaria 001 de assessores permanece pendente, sem falsa marca de leitura.
- Fontes lidas são marcadas “extração automática, sem conferência página a página”. Proposta D sugere planilha VALIDAÇÃO e trilha equivalente de consulta, reservadas ao auditor; não foi protocolada nem publicada.


## 2026-11-29 · referência de 2022 (A83)

- Fonte de cinco páginas baixada do arquivo público e registrada no manifesto, junto do CSV nominal OCR reservado. Não havia texto extraível; leitura local automática reconciliada entre motores, sem conferência nominal página a página.
- A83 e `dados/chapa20_2022.json`: 202 nomes [total de linhas retirado em 30/11/2026 por Claude Code, por decisão do Igor: a diferença para os nomes é menor que 5]; comparação com 2018, caderno, oficial e relações de 2026, com unidades e modos de casamento. O cabeçalho repetido do bloco final foi mantido como limite, sem normalização silenciosa para suplentes.
- CSV agregado, quadro do painel e slide novo mostram os recortes completo e sem direção/natos. Planilhas de correção manual ficam em fontes/, com células de correção vazias; não foram incluídas no Git.

- Validação integrada: 36 testes passaram, zero pulados; PDF com 18 slides, sem conteúdo sobre rodapé ou fora da largura. A verificação do painel ficou retida em fonte externa e será repetida em modo offline explícito na etapa de entrega local.


## 2026-11-29 · entrega local v5 e transporte v6

- Validação: 36 testes passam, zero pulados; `painel/conferir.py --offline` confere dez abas em duas larguras, sem problema de script ou largura, usando fontes do sistema. O modo normal ficou retido no carregamento de fonte Google; isso não foi ocultado como validação das fontes remotas.
- `dossie/montar_pdf.py` gera 18 slides, sem conteúdo sobre rodapé ou fora da largura. PDF e PNG têm estrutura válida. Sem abrir os arquivos ou qualquer janela gráfica para o usuário.
- Entregues em Downloads: `Painel_Sport_2026_v5.html`, `Dossie_Sport_2026_v5.pdf`, `Contato_Dossie_Sport_2026_v5.png`. A cópia HTML liga para o PDF local; a origem versionada conserva a referência à publicação anterior, sem simular atualização no Drive.
- Bundle e patch `_v6` transportam os commits locais, uma branch por assunto. Patch: `origin/dados/lista-oficial-2026..HEAD`. O bundle conserva o histórico Git anterior, sem reescrita; arquivos nominais e planilhas reservadas não são objetos Git.
- Pendência factual: a Portaria 001/2026-CE de assessores não foi recebida nem extraída. Os links adicionais enviados são decisões e não a substituem; ela continua explicitamente pendente, não falsamente promovida a leitura concluída. Propostas e política de nomes/supressão complementar seguem dependentes da decisão do Igor.
- Nada foi publicado, enviado a terceiros ou submetido por push.

## 2026-11-29 · dossiê reordenado por gravidade (20 slides)

- Nenhum número novo: os slides novos usam afirmações já registradas (A16, A17, A32, A59, A69, A74, A76, A78).
- Ordem: sumário; tese com cinco frentes de possível fabricação de voto, da mais grave à menos; faturas de regularização anuladas; regra mudada depois do prazo; cadastro de Isentos; Contribuintes sem contrato; voto em separado; projeção; o que pesa contra; pedidos; método.
- Slides novos: `sumario`, `anuladas` e `cadastro`. O slide `numeros` virou a tese em barras. `regras` ganhou a linha do tempo de 24/09 a 10/12 e perdeu a linha das anulações, que passou a slide próprio.
- Saiu do dossiê o slide `conselho2022`; a A83 segue no registro e no painel.
- Títulos de `pedidos` e `testes`: "apurar a possível fabricação de voto", por decisão do Igor em 29/11. O painel e a abertura de `docs/pedidos.md` ainda usam as redações anteriores.
- `testes`, `prova` e `fecho` começam pelas anulações.
- `test_dossie_numeros` passa a conferir a soma das faturas, a ordem das frentes e as páginas do sumário.
- Feito na sessão do claude.ai sobre o commit `3595361`; falta a revisão do outro lado.

## 2026-11-29 · resposta ao parecer do Codex sobre os quatro commits

Crítica e resposta em `revisoes/2026-11-29_codex_revisao_quatro_commits.md`. Quatro achados, quatro aceitos. Nenhum número já publicado mudou de valor; saíram números da A83.

- **A83, máscara:** a direção tinha menos de 5 linhas e saía por subtração do total, dos natos e dos dois blocos. Direção e natos passam a uma linha só. Pelo mesmo motivo, só eletivos fica apenas no recorte do Conselho (19/27; saem 19 e 30 da relação completa) e o modo da correspondência vira exato ou aproximado. `dados/chapa20_2022.json`, `dados/csv/chapa20_2022_comparacao.csv`, registro, painel e `docs/fontes.md`.
- **A83, unidade:** "nomes de 2022 com pelo menos uma correspondência". Um mesmo nome do outro lado pode servir a mais de um; acontece em quatro dos cinco alvos.
- **A81:** linha de "O que mudou", pedido 1 da aba Pedidos e pergunta da Tese alinhados ao tempo somado, ao início e fim de cada vínculo e à condição de adimplência de 24/09 omitida em 12/10. Pedido 1 de `docs/pedidos.md` com o mesmo título.
- **AGENTS.md, seção 7:** entram `src/chapa20_2024.py`, `src/lealdade_2022.py` e `src/chapa20_2022.py` antes de `src/exportar_csv.py`.
- Testes: `test_a83_sem_complemento` e `test_roteiro_cita_todos_os_geradores`. São 38; o contador mudou no painel, no slide `metodo` e em `docs/metodo.md`.
- Não corrigido aqui: o histórico Git, os bundles v6 e v7 e o painel publicado às 16h25 e às 19h15 ainda trazem a A83 na forma antiga.

## 2026-11-29 · revisão do dossiê por gravidade e aba Tese nas cinco frentes

- Revisão do commit `7e7d0b8` em `revisoes/2026-11-29_claude-code_revisao-do-dossie.md`: todos os números de `sumario`, `numeros`, `anuladas`, `regras` e `cadastro` batem com o registro; nove achados de redação e montagem, em aberto para o autor. Nenhum slide foi alterado pela revisão.
- Aba Tese do painel na ordem do slide `numeros`: 1 faturas de regularização anuladas, 2 regra mudada depois do prazo, 3 cadastro de Isentos, 4 Contribuintes sem contrato na base, 5 voto em separado; depois, quanto vale em votos, o que pesa contra e o que prova ou derruba. Os blocos mudaram de lugar; nenhum número novo. O cartão 1 reúne o que estava na tabela de regras e na lista do cartão de dados. A frase "A exceção da Portaria 002 torna aptos 207 sócios" passa a "207 dos 366 passariam a aptos, pela estimativa do parecer", como na A17.
- Pedidos: título "Nove pedidos para apurar a possível fabricação de voto" na aba Pedidos e "Pedidos para apurar a possível fabricação de voto" em `docs/pedidos.md`; a abertura deixa de dizer "voto de sócio fabricado"; o Anexo B vira "seis testes para apurar a possível fabricação de voto". O Google Doc e os rascunhos das petições não foram alterados.
- Números sob tarja fora dos pedidos: o grupo C dizia "O parecer traz 207, sob tarja" na aba Pedidos e em `docs/pedidos.md`; saiu. `test_painel_tese_e_pedidos` acusa qualquer número do parecer nos pedidos e confere a ordem das frentes. São 39 testes.
- Cabeçalho do painel: 29/11, 21h20. Nada foi publicado.

## 2026-11-30 · dossiê: resposta à revisão do Claude Code

- Nenhum número novo. Os nove achados de `revisoes/2026-11-29_claude-code_revisao-do-dossie.md` foram aceitos e aplicados em `numeros`, `sumario`, `anuladas`, `regras` e `cadastro`.
- Saiu do dossiê o cartão dos 51 Isentos com 100 anos ou mais (limite da A78).
- Os 207 passam a "passariam a aptos, pela estimativa do parecer". A frente 1 diz à vista que pode estar contida na frente 2, se as faturas anuladas forem só de janeiro a março.
- A comparação da folga com as frentes virou: "cada frente envolve mais registros do que isso; nenhuma é contagem de votos".
- "Vota sem pagar" virou "pode votar sem pagar"; o cartão dos 93 Remidos perdeu "a categoria não admite sócio novo".
- O dossiê publicado em 29/11, 19h15, ainda traz as frases antigas até a próxima publicação.

## 2026-11-30 · A83: supressão conjunta dos recortes e conferência de toda subtração

Crítica e resposta em `revisoes/2026-11-30_codex_revisao_v8.md`. Nenhum número novo.

- **O que ainda saía:** a relação completa e o Conselho sem direção e natos eram comparados com as mesmas fontes. A diferença entre os dois recortes dava os nomes de direção e natos com correspondência e, por subtração, os sem correspondência: contagens de 1 a 4 nas cinco fontes. A faixa Isentos, contra as listas de 2018 e a lista oficial, deixava complemento de 1 a 4. A conferência nova achou mais duas famílias, fora do parecer: os nomes sem faixa no caderno contra as chapas de 2026 (relação completa menos as três faixas) e, no Conselho, a relação completa de cada chapa menos só eletivos.
- **O que sai agora:** relação completa (202 nomes) contra as cinco fontes inteiras: 157, 158, 102, 37 e 46, com as exatas. Conselho sem direção e natos (183) e os seus dois blocos, só contra os cargos eletivos das chapas de 2026: 19 e 27. Faixa no caderno, só contra as listas de 2018 e a lista oficial; a faixa Isentos sai sem essas duas células, listadas em `suprimido`.
- **O que saiu do registro, do painel, de `docs/fontes.md`, do CSV e do JSON:** o Conselho contra 2018, caderno, oficial e relações completas das chapas; os dois blocos contra as mesmas fontes; a faixa contra o caderno e as chapas.
- **Conferência:** `carregar.recuperaveis` toma todas as células publicadas e fecha a família por diferença de recortes aninhados, nos dois eixos (recorte e alvo), até não surgir recorte novo. `src/chapa20_2022.py` confere a estrutura declarada contra a fonte e não grava se houver contagem de 1 a 4 recuperável. `test_a83_sem_complemento` roda a mesma conferência sobre o arquivo versionado, sem fontes, e exige que todo número do registro, do cartão do painel e da linha de `docs/fontes.md` seja célula conferida. `test_recuperaveis_acusa_subtracao` prova o detector com números inventados. `test_chapa20_2022` devolve as comparações antigas e exige que o gerador se recuse a gravar. São 40 testes.
- **Exceção declarada, depois retirada:** o arquivo trazia o total de linhas ao lado do total de nomes, com diferença menor que 5. O Igor decidiu suprimir em 30/11; ver "A83: só nomes".
- **Limite da conferência:** cobre o que se monta por diferença de recortes aninhados dentro de `dados/chapa20_2022.json` e dos textos da A83. Não cruza a A83 com outras afirmações nem certifica anonimização.
- Cabeçalho do painel: 30/11, 8h30. Nada foi publicado: o painel no ar segue com a A83 na forma de 29/11.

## 2026-11-30 · A83: subtotais antigos fora do relatório; o histórico fica como está

Parecer do Codex de 30/11, achado 2.

- A anotação de `revisoes/2026-11-29_codex_auditoria.md` sobre a entrega local trazia os subtotais de direção e de natos, que com o total e os dois blocos entregavam a contagem menor que 5. Saíram, com nota entre colchetes no lugar. Nenhum arquivo versionado na ponta traz mais os subtotais nem o Conselho de 2022 contra as fontes inteiras.
- **O histórico do Git não foi reescrito.** A forma antiga segue nos commits anteriores:
  - subtotais de direção e de natos em `dados/`, no registro, no painel e no slide: de `aba03bd` até antes de `b34008b`;
  - os mesmos subtotais na anotação do relatório: de `3595361` até antes deste commit;
  - Conselho e relação completa contra as mesmas fontes, e a faixa Isentos: de `aba03bd` até `f8ef359`.
- Os bundles v6 a v10 carregam esses commits, porque partem de `46d2878`. O patch e o painel v10 não trazem a forma antiga. Os patches v6 a v8 e os painéis gravados em Downloads até a v8 trazem.
- O painel publicado (artefato e site com senha) traz a forma de 29/11.
- **Decisão do Igor:** reescrever o histórico antes de qualquer push, entregar a revisores um snapshot sem histórico em vez do bundle, e trocar o que está publicado. Nada disso foi feito.

## 2026-11-30 · A83: só nomes; o total de linhas não sai

Decisão do Igor em 30/11, sobre a exceção que a resposta ao Codex tinha deixado declarada.

- A A83 trazia o total de linhas do documento de 2022 ao lado do total de nomes. Há nome repetido, e a diferença é menor que 5: a contagem saía por subtração.
- Agora tudo sai em nomes: 202, dos quais direção e natos 19 (juntos), primeiro bloco de titulares 133 e bloco final 50. O total de linhas e as linhas por seção saíram de `dados/chapa20_2022.json`, do registro, do cartão e do quadro de mudanças do painel e de `docs/fontes.md`.
- Nenhum número novo: o 19 é a diferença entre 202 e 183, que já saíam.
- `test_chapa20_2022` lê o total de linhas da fonte na hora do teste e exige que ele não apareça em nenhuma saída da A83; o número não está escrito em teste algum. `test_a83_sem_complemento` recusa, nos textos da A83, qualquer número que não seja célula conferida. Continuam 40 testes.
- O total também foi retirado, com nota entre colchetes, das entradas antigas deste arquivo e de três arquivos de `revisoes/`, um deles com texto do Codex, e da descrição da leitura de 2022 em `fontes/MANIFESTO.csv`.
- Histórico: o total segue nos commits de `aba03bd` a `ad04160`, nos bundles v6 a v10, nos patches e painéis gravados em Downloads até a v10 e no painel publicado. Reescrever o histórico e trocar o que está publicado continuam decisão do Igor.

## 2026-11-30 · dossiê: as duas pontas da conferência fechadas (`f121703`)

Entrada acrescentada depois, pelo Claude Code: o commit `f121703`, da sessão do claude.ai, saiu sem registro aqui. Nenhum número novo.

- `fecho`: "os 207 aptos por exceção" virou "os 207 que passariam a aptos pela Portaria 002 (estimativa do parecer)", com o aviso de que 1.737 e 207 estão sob tarja no parecer.
- `numeros`: "nenhuma é contagem de votos" virou "nenhuma é contagem de votos de 2026"; a frente 5 conta votos em separado de 2025.
- `anuladas`: a conclusão passou a estar à vista: "se as anuladas forem só desse período, o efeito já está na frente 2".
- `isentos`: a frase do art. 10 ao lado dos 153 fica como está; a redação é decisão do Igor.
- Crítica, resposta e conferência em `revisoes/2026-11-29_claude-code_revisao-do-dossie.md`. Conferido em `f121703`: 40 testes, painel sem problemas, PDF de 20 slides sem estouro.

## 2026-11-30 · publicação de 30/11, 9h05

Feita pela sessão do claude.ai, a partir da branch `painel/publicacao-30-11` (`82e9f47`, sobre `f121703`). Registro em `docs/publicacao.md`.

- Publicados: dossiê, PDF no Drive e painel, no artefato e no site com senha.
- O painel publicado é o de `82e9f47`: aba Tese pelas cinco frentes, A83 só em nomes e sem os recortes do Conselho contra as fontes inteiras, linha "Dossiê em PDF (30/11)" apontando para o PDF novo, cabeçalho 30/11, 9h05.
- Com isso deixa de valer, para o painel e o dossiê no ar, o que as entradas acima diziam: "o painel publicado traz a forma de 29/11" e "o dossiê publicado ainda traz as frases antigas". Este registro vem de `docs/publicacao.md`; o Claude Code não conferiu o artefato nem o site.
- Seguem com as formas antigas da A83 o histórico do Git, os bundles v6 a v13, os patches e os painéis gravados em Downloads até a v10.
- Ficaram sem atualizar na publicação: planilha da fonte da verdade, documento do projeto e índice do Drive.
