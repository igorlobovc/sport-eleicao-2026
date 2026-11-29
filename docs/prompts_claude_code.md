# Textos para colar no Claude Code

Abrir o Claude Code na pasta do repositório. Cada bloco é um pedido completo.

Os arquivos brutos não vêm no clone. Eles estão em `fontes_sport_2026.zip` (19 MB, com nomes de sócios), entregue na conversa do projeto Sport ELEICOES do claude.ai. O zip já traz a pasta `fontes/`: descompacta-se na raiz do repositório. Sem ele rodam 13 dos 31 testes.

## 0. Pôr o repositório num lugar fixo e trazer as fontes

```
1. Se este clone está numa pasta temporária da sessão, mova o repositório para <pasta fixa, por exemplo ~/Projects/sport-eleicao-2026> e continue de lá, na branch dados/lista-oficial-2026.
2. Descompacte ~/Downloads/fontes_sport_2026.zip na raiz do repositório (ele cria fontes/). Não liste o conteúdo dos arquivos.
3. Confira o SHA-256 dos arquivos do zip (18 dos 23 do manifesto) contra fontes/MANIFESTO.csv e diga só quantos batem.
4. Rode python3 -m pytest -q testes. O esperado são 34 testes passando (33 e 1 pulado sem as planilhas de 2018, que não estão no zip).
5. Confirme com git status que nada de fontes/ aparece para commit além de MANIFESTO.csv e LEIA-ME.md.
```

## 1. Primeira sessão

```
Leia AGENTS.md e docs/claude_code.md. Depois:
1. Confira se os arquivos de fontes/MANIFESTO.csv estão em fontes/ e se o SHA-256 de cada um bate. Liste só o que faltar ou divergir.
2. Rode pip install -r requirements.txt e python3 -m pytest -q testes. O esperado são 34 testes passando (33 e 1 pulado sem as planilhas de 2018, que não estão no zip).
3. Rode git status e git log --oneline -5.
Não imprima nome, CPF nem matrícula de sócio: só contagens. Diga em poucas linhas o estado do repositório e pare.
```

## 2. Auditoria matemática

```
Use o subagente auditor-eleitoral para auditar a versão de 28/11/2026, seguindo revisoes/BRIEFING_auditor_eleitoral.md.
Ele escreve só em revisoes/. Não altera afirmacoes/, dados/, src/, testes/, painel/ nem dossie/.
Quero o relatório em revisoes/ e, na resposta, os três achados mais graves, cada um com o id da afirmação e a conta que o sustenta.
```

No Codex, o mesmo pedido é: `Leia AGENTS.md e revisoes/BRIEFING_auditor_eleitoral.md e execute o briefing.`

## 3. Responder à auditoria

```
Leia o relatório mais recente em revisoes/. Para cada ponto, rode a verificação pedida e marque no próprio arquivo: aceito, recusado (com motivo e evidência) ou em aberto. Não apague nada da crítica.
Para cada ponto aceito: corrija o número em src/ e dados/, atualize afirmacoes.csv, o teste e docs/mudancas.md, e depois siga docs/publicacao.md para corrigir painel/index.html e dossie/project/.
Trabalhe em uma branch revisao/... e não publique nada. No fim, liste o que mudou no painel e no dossiê.
```

## 4. Atualizar o painel, o dossiê e o PDF

```
Siga docs/publicacao.md. O que mudou: <descreva a mudança ou o número>.
1. Refaça dados/ com os scripts de src/ e atualize afirmacoes.csv, o teste e docs/mudancas.md.
2. Corrija painel/index.html e os slides de dossie/project/slides/ para os números novos, e a data "atualizado em" do painel.
3. Rode python3 -m pytest -q testes, python3 painel/conferir.py e python3 dossie/montar_pdf.py. Abra dossie/saida/contato.png e confira os slides alterados.
4. Faça o commit na branch do assunto e o git push. Não abra pull request para main sem eu pedir.
5. Publicação: autorizo publicar o painel e o dossiê nos artefatos indicados em docs/publicacao.md e subir o PDF à pasta 02 Dossiê do Drive. Se a sessão não tiver essas ferramentas, pare e me diga; eu publico pelo projeto Sport ELEICOES do claude.ai.
```

## 5. Quando sair a lista definitiva (depois de 10/12)

```
Chegou a lista definitiva de sócios aptos: <caminho do PDF>.
1. Copie para fontes/ com a data no nome e registre em fontes/MANIFESTO.csv (nome, SHA-256, bytes, conteúdo, origem).
2. Rode python3 src/extrair_lista_oficial.py <caminho>. O código do documento e os hashes são lidos do próprio PDF; se alguma página não fechar com o SHA-256 impresso, pare e me diga quais.
3. Compare com a lista de 27/11 do mesmo jeito que src/lista_oficial.py compara a de 27/11 com a de 04/11: quem saiu, quem entrou, por faixa e por situação na base de 29/11/2025. Registre as afirmações novas, com teste.
4. Troque OFICIAL_2026 e GRUPO_OFICIAL em src/modelo.py, rode src/modelo.py e siga o pedido 4 para o painel, o dossiê e o PDF.
Só contagens na saída; contagem de 1 a 4 vira "menos de 5".
```

## No projeto do claude.ai, depois de um push

```
Publique o painel e o dossiê da branch <nome> do repositório sport-eleicao-2026, suba o PDF novo à pasta 02 Dossiê do Drive e atualize a planilha fonte da verdade e o documento 00-fonte-da-verdade.
```
