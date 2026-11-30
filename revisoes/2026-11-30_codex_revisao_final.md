# Revisão final da publicação de 30/11

- Autor: ChatGPT
- Data: 2026-11-30
- Versão revisada: `82e9f47`, ponta de `painel/publicacao-30-11`. Os cinco slides revisados são os de `f121703`.

## Testes

**40 testes passaram, sem pulos**, em 127,02 s. Rodei `python3 -m pytest -q testes` numa cópia isolada de `82e9f47`, com as fontes locais. A suíte incluiu a regeneração em modo de conferência da A83 e a verificação de supressão complementar.

## Os três pontos do v8

| Ponto | Situação na ponta | Evidência |
|---|---|---|
| A83 no pacote v8 | **Resolvido na árvore atual.** | A anotação com os subtotais antigos saiu de `revisoes/2026-11-29_codex_auditoria.md` e o manifesto deixou de expor o total em linhas. Os pacotes v8 já gravados e a versão antiga no histórico continuam recuperáveis. A decisão sobre o histórico está com Igor. |
| A83 no JSON | **Resolvido nas vias apontadas.** | A relação completa e o Conselho deixaram de compartilhar alvos que permitiam a subtração. As duas células da faixa Isentos foram suprimidas. JSON, CSV, registro e painel contam nomes de 2022. O total em linhas, cujo complemento seria menos de 5, ficou fora das saídas conferidas. A suíte verifica a supressão complementar e a coerência das saídas. |
| Dossiê | **Resolvido em parte.** | A17 aparece no condicional nos três slides pertinentes, com atribuição ao parecer e aviso de tarja. A78 saiu de `cadastro`, e A76 passou a explicitar a incerteza sobre a data e a presença no caderno de 2024. A frase da folga ganhou uma ressalva, mas ainda compara unidades diferentes. Há outras imprecisões nos cinco slides, abaixo. |

## Leitura dos cinco slides

| Slide | Afirmação | O que ainda passa da fonte | Ajuste |
|---|---|---|---|
| `numeros` | A16, A32, A62, A73, A10, A49 | “Da mais grave à menos” apresenta uma ordem de gravidade que as fontes não medem. A comparação de cada frente com a folga de 93 votos ainda põe na mesma escala faturas, nomes, registros e votos de 2025. “Sem registro de pagamento” atribui uma condição às faturas anuladas que a classificação do parecer não documenta. “Quem vota fora da lista” toma como conhecido um critério que a A49 diz não estar na portaria. | Apresentar as frentes como ordem de apuração, manter o cenário eleitoral separado, dizer “faturas classificadas como anuladas, sem detalhamento” e descrever as duas urnas de voto em separado sem atribuir critério aos votantes. |
| `anuladas` | A13, A15, A16, A32 | “Só 1.750 [...] foram pagas” trata a classificação registrada no parecer como total comprovado, embora 1.063 faturas fiquem sem classificação. A frase que identifica fatura anulada de titular apto sem pagamento como caso vedado vai além do art. 107, §2º, tal como registrado em A13. Faltam data, natureza e motivo da anulação. A Portaria 002 distingue a dispensa para aferir aptidão da quitação da dívida. | Dizer que o parecer **classifica** 1.750 faturas como pagas. Tratar eventual anistia ou promoção após 30/06 como hipótese a verificar caso a caso. [Portaria 002/2026-CE, art. 1º](https://sportrecife.com.br/wp-content/uploads/2026/10/Portaria-no-002.2026-CE-Competencias-de-Janeiro-Fevereiro-Marco-26-transicao-de-gestao-de-socios.pdf) |
| `regras` | A14, A33, A49, A81 | “Sem regra” e “A proibição não aparece” precisam indicar os atos comparados. “Muda até a manhã do voto” transforma a entrega de lista atualizada às mesas em afirmação sobre quando o conteúdo muda. A nota dos 56 dias sustenta a interrupção na transição e a ausência de pagamentos registrados nos dois sistemas, sem comprovar a disponibilidade de cada canal em cada dia. A linha de quem refez o plano também precisa remeter à condição de adimplência anterior cuja aplicação segue em aberto. | Nomear os atos, descrever a entrega da lista atualizada, atribuir o intervalo de ausência de registros à Portaria 002 e manter juntas as duas notas de A81. [Nota de 24/09](https://sportrecife.com.br/o-clube/saiba-ate-quando-se-regularizar-para-participar-das-eleicoes-em-2026/) · [Nota de 12/10](https://sportrecife.com.br/o-clube/eleicoes-2026-proxima-terca-13-e-ultimo-dia-para-regularizacao-de-adimplencia/) |
| `cadastro` | A69, A74, A76 | A76 ficou qualificada e o cartão de A78 saiu. Na A74, “o nome segue apto” sugere continuidade que a nota interna do próprio slide admite ser incerta. O PDF omite essa nota. | Dizer no cartão que o nome aparece sem a marca na lista oficial e que falta identificador para verificar continuidade da linha ou do titular. |
| `fecho` | A17, A58, A73 | Os 207 estão no condicional e a nota de tarja está visível. “A folga é de 93 votos” perde o qualificativo que aparece em `numeros` e soa como margem observada. A data informada no rodapé é compatível com o calendário que consta na capa da lista oficial. | Dizer “folga projetada” e apresentar as 47 trocas como sensibilidade do cenário. |

## Veredito sobre `main`

**Ainda não.** O que impede é o texto do dossiê. A revisão precisa separar a hipótese de anistia da classificação das faturas, qualificar como projeção a folga no fecho, retirar a comparação entre unidades e ajustar as formulações sobre aptidão, voto em separado e o alcance das fontes listadas acima.

## Limites da conferência

Conferi a árvore local e as fontes e registros indicados, com teste independente das duas subtrações do v8. A versão servida no site, no artefato e no Drive não foi comparada. O parecer anexo e a Portaria 047 foram confrontados com o registro e a leitura documental já preservada no repositório. O PDF oficial do Estatuto está disponível como imagem e o trecho de A13 foi usado pelo sentido registrado no projeto. [Estatuto vigente](https://sportrecife.com.br/wp-content/uploads/2026/11/ESTATUTO-VIGENTE-AGE-04.10.2024-SPORT-CLUB-DO-RECIFE-2-em-vigor-registrado-1_compressed.pdf)
