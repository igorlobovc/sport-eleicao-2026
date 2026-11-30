# Regras para quem trabalha neste repositório (Claude, ChatGPT ou pessoa)

Leia inteiro antes de mexer. Vale para toda sessão.

## 1. Dado pessoal

- Nome, CPF, e-mail, matrícula, data de nascimento e telefone de sócio **não entram** em arquivo, commit, issue, pull request ou comentário. Nem mascarados, nem como exemplo.
- `dados/` só tem contagens e taxas. Um agregado com menos de 5 pessoas vira "menos de 5" (`carregar.mascarar`, coberto por teste). Voto apurado por urna é dado público e não entra na regra.
- Os arquivos brutos ficam fora do Git (`fontes/` está no `.gitignore`). Não tente subir, colar ou resumir linha a linha.
- Não escreva que uma pessoa determinada pagou, fraudou ou foi beneficiada. A base não liga pagamento a ninguém.

## 2. Número

- Todo número novo entra em `afirmacoes/afirmacoes.csv` com: fonte, como verificar, situação e limite.
- `situacao` só pode ser: `confirmada`, `estimativa`, `rebaixada`, `retirada`, `nao verificada`.
- Número de documento cita o documento e o link (`docs/fontes.md`). Número de cruzamento tem teste em `testes/`. Número de modelo diz as premissas.
- Hipótese fica marcada como hipótese. Não promova hipótese a fato por repetição.
- Se o painel e `dados/` discordarem, vale `dados/`, e o painel é corrigido no mesmo pull request.

## 3. Crítica (grill)

- Crítica vai em `revisoes/AAAA-MM-DD_autor_tema.md` com o formato de `revisoes/MODELO.md`.
- Cada ponto da crítica cita o `id` da afirmação e diz: o que está errado, a evidência, e o que mudaria a conclusão.
- Quem responde não apaga a crítica. Marca cada ponto como `aceito`, `recusado` (com motivo e evidência) ou `em aberto`.
- Uma afirmação criticada com evidência fica `rebaixada` até alguém rodar a verificação.
- Claude revisa o que o ChatGPT propõe e o ChatGPT revisa o que o Claude propõe. Ninguém aprova o próprio trabalho.

## 4. Versão

- `main` é o que está valendo. Ninguém escreve direto nela.
- Um assunto por branch: `dados/...`, `modelo/...`, `revisao/...`, `painel/...`, `docs/...`.
- Mensagem de commit no imperativo, em português, dizendo o que mudou e em qual afirmação. Ex.: `Corrige A10: urnas 3 e 9 são voto em separado`.
- Pull request usa o modelo de `.github/PULL_REQUEST_TEMPLATE.md`: o que mudou, quais afirmações, que teste cobre, o que ficou em aberto.
- Só entra em `main` com os testes passando e com a revisão do outro lado (IA ou Igor). Decisão final é do Igor.
- Não reescreva histórico (`push --force`), não apague branch alheia, não mexa em `fontes/MANIFESTO.csv` sem trocar o arquivo de fato.
- Mudou o resultado de uma afirmação? Atualize o CSV, o teste e uma linha em `docs/mudancas.md` no mesmo pull request.

## 5. Antes de abrir pull request

```
python3 src/construir.py && python3 src/modelo.py   # se você tem as fontes
python3 -m pytest -q testes
```

Sem as fontes, rodam só os testes de `testes/test_modelo.py`. Diga isso no pull request.

## 6. O que não fazer

- Não inventar número, fonte ou link. Sem fonte, escreva "sem fonte".
- Não tratar premissa da campanha como dado. Marque a origem.
- Não publicar nada fora do repositório. Publicação é do Igor.

## 7. Para começar (Claude Code, Codex ou pessoa)

```
pip install -r requirements.txt        # pdftotext (poppler) é necessário só para as relações das chapas
python3 -m pytest -q testes            # sem fontes/, rodam os testes do modelo e os de formato
```

- Com os arquivos de `fontes/MANIFESTO.csv` na pasta `fontes/`, a ordem é: `src/extrair_lista_oficial.py`, `src/lista_oficial.py`, `src/construir.py`, `src/fluxo.py`, `src/comparacao.py`, `src/isentos.py` (e `--oficial`), `src/listas_2018.py`, `src/idade_minima.py`, `src/chapa20_2024.py`, `src/lealdade_2022.py`, `src/chapas_2026.py`, `src/chapa20_2022.py`, `src/modelo.py`, `src/exportar_csv.py`. O exportador lê os JSON de `dados/`: rode antes dele todo gerador cuja fonte mudou. `modelo.py` leva alguns minutos.
- Lista de aptos que vale: a oficial de 27/11/2026 (`carregar.lista_oficial_2026`, A58 a A70). A listagem de 04/11 (`carregar.listagem_2026`) fica para comparação.
- Auditoria matemática: o roteiro está em `revisoes/BRIEFING_auditor_eleitoral.md`. Em Claude Code há o subagente `auditor-eleitoral` (`.claude/agents/`). O revisor não altera `afirmacoes.csv`, `dados/` nem `src/`.
- Não leia `fontes/` em voz alta: nada de nome, CPF ou matrícula na saída do terminal, em resposta ou em arquivo versionado. Scripts imprimem contagens.
- Painel e dossiê: as fontes são `painel/index.html` e `dossie/project/`. Como atualizar, conferir, gerar o PDF e publicar está em `docs/publicacao.md`. Mudou um número, mudam os dois no mesmo commit; `testes/test_publicacao.py` acusa se ficarem para trás.
- `docs/claude_code.md` diz o que fica no repositório e o que continua no projeto do claude.ai (planilha, pedidos, Drive). Textos prontos para colar: `docs/prompts_claude_code.md`.
