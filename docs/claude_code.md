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
| Planilha, painel, dossiê, pedidos, Drive | Publicados e editados aqui | Continuam aqui |

## O que não muda

- A planilha fonte da verdade, o painel, o dossiê em slides e os documentos de pedidos são artefatos do claude.ai e do Google Drive. Continuam sendo atualizados pelo projeto, a partir de `dados/`.
- Nenhum dado pessoal no Git. Em Claude Code o cuidado passa a ser também com a saída do terminal.

## Passo a passo

1. Clonar: `git clone https://github.com/igorlobovc/sport-eleicao-2026 && cd sport-eleicao-2026`.
2. Pôr os arquivos de `fontes/MANIFESTO.csv` em `fontes/` e conferir o SHA-256 de cada um.
3. `pip install -r requirements.txt` e `python3 -m pytest -q testes`: 27 testes.
4. Abrir Claude Code na pasta (`claude`, ou a aba Code do aplicativo). Primeiro pedido: "Leia AGENTS.md e rode os testes."
5. Auditoria: "Use o subagente auditor-eleitoral na versão de 28/11." No Codex: "Leia AGENTS.md e revisoes/BRIEFING_auditor_eleitoral.md e execute o briefing."

## Divisão de trabalho

- Repositório (Claude Code, Codex): números, testes, afirmações, críticas.
- Projeto do claude.ai: leitura de documentos novos do clube, planilha, painel, dossiê, pedidos e textos do Igor.
- Ponte entre os dois: `dados/` e `afirmacoes/afirmacoes.csv`. O painel é corrigido no mesmo pull request que muda um número.
