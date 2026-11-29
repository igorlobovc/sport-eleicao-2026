# Trabalhar neste repositório com Claude Code

Versão de 28/11/2026.

## O que muda

| Tarefa | No projeto do claude.ai | Em Claude Code, no Mac |
|---|---|---|
| Arquivos brutos (`fontes/`) | Sobem por anexo a cada conversa; a cópia de trabalho some com a sessão | Ficam em disco, na pasta `fontes/`; nada é reenviado |
| Refazer os números | Um ambiente novo por conversa | `python3 -m pytest -q testes` no terminal, com todas as fontes, a qualquer hora |
| Regras do projeto | Repetidas no resumo de cada conversa | `AGENTS.md` é lido no início de toda sessão |
| Pull request | `git push` funciona; o PR é aberto à mão | `gh pr create` na própria sessão |
| Revisão independente | A mesma conversa que escreveu revisa | Subagente `auditor-eleitoral`, com contexto próprio; Codex lê o mesmo `AGENTS.md` |
| Contas longas (`modelo.py`) | Sujeitas ao tempo da sessão | Rodam no terminal |
| Painel e dossiê | Editados e publicados aqui | Editados, conferidos e transformados em PDF no repositório (`docs/publicacao.md`); a publicação segue no projeto se a sessão não tiver as ferramentas |
| Planilha, pedidos, Drive | Publicados e editados aqui | Continuam aqui |

## O que não muda

- A planilha fonte da verdade e os documentos de pedidos são artefatos do claude.ai e do Google Drive. Continuam sendo atualizados pelo projeto, a partir de `dados/`.
- O painel e o dossiê têm a fonte no repositório e o endereço publicado no claude.ai.
- Nenhum dado pessoal no Git. Em Claude Code o cuidado passa a ser também com a saída do terminal.

## Passo a passo

1. Clonar: `git clone https://github.com/igorlobovc/sport-eleicao-2026 && cd sport-eleicao-2026`.
2. Descompactar `fontes_sport_2026.zip` na raiz do repositório (ele cria `fontes/` com 18 dos 23 arquivos do manifesto; as cinco planilhas de 2018 vêm à parte) e conferir o SHA-256 de cada um. O zip é entregue na conversa do projeto do claude.ai; tem nomes de sócios e não vai para o Git nem para pasta compartilhada.
3. `pip install -r requirements.txt` e `python3 -m pytest -q testes`: 33 testes. Sem as cinco planilhas de 2018 (`fontes/socios_2018_*.xlsx`, que não estão no zip), são 32 passando e 1 pulado.
4. Abrir Claude Code na pasta (`claude`, ou a aba Code do aplicativo). Primeiro pedido: "Leia AGENTS.md e rode os testes."
5. Os pedidos prontos para colar (primeira sessão, auditoria, resposta à auditoria, atualização do painel e do dossiê, lista definitiva) estão em `docs/prompts_claude_code.md`.

## Divisão de trabalho

- Repositório (Claude Code, Codex): números, testes, afirmações, críticas.
- Projeto do claude.ai: leitura de documentos novos do clube, planilha, pedidos, textos do Igor e publicação do painel e do dossiê.
- Ponte entre os dois: `dados/` e `afirmacoes/afirmacoes.csv`. O painel é corrigido no mesmo pull request que muda um número.
