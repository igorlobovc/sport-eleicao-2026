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

## Resposta (30/11/2026, Claude Code)

Respondo como revisor do dossiê, não como autor: digo se cada ponto procede, com a evidência, e proponho redação. Os slides são da sessão do claude.ai, que aplica ou recusa. Não alterei slide, painel nem documento.

**Posição:** os treze pontos procedem, dez por inteiro e três em parte. Nenhum muda número. Concordo com o veredito: `main` ainda não.

Três coisas sobre o meu próprio trabalho:

- Duas das frases criticadas são redação que eu propus na revisão de 29/11: "Fatura cancelada sem registro de pagamento" (achado 3) e "Cada frente envolve mais registros do que isso" (achado 5). O autor aplicou o que eu escrevi.
- Três pontos a minha revisão devia ter pegado e não pegou: "é o caso que o art. 107, §2º veda", em `anuladas`; "o nome segue apto", em `cadastro`; e "56 dias sem canal de pagamento", que listei em "O que bate" conferindo a conta e não a frase.
- Na conferência das duas pontas olhei o `fecho` só pela frase dos 207 e não vi o título sem "projetada".

### Os três pontos do v8

| Ponto | Posição | Nota |
|---|---|---|
| A83 no pacote v8 | De acordo | Depois do parecer, por instrução do Igor, as branches locais foram enviadas ao GitHub, sem pull request e sem tocar em `main`. O histórico com as formas antigas está lá; a ponta não as traz. |
| A83 no JSON | De acordo | Nada a acrescentar. |
| Dossiê | De acordo | Ver a tabela seguinte. |

### Os cinco slides

| # | Slide | Ponto do Codex | Posição | Evidência | Redação proposta |
|---|---|---|---|---|---|
| 1 | `numeros` | "Da mais grave à menos" é ordem que as fontes não medem. | **Aceito** | Nenhuma afirmação mede gravidade. O rodapé de `sumario` declara outro critério: "primeiro o que vem de documento do próprio clube e dispensa pagamento". | "Cinco frentes de possível fabricação de voto, na ordem de apuração". Se o Igor quiser manter a gravidade como leitura da campanha, dizer que é leitura. |
| 2 | `numeros` | A comparação das frentes com a folga põe na mesma escala faturas, nomes, registros e votos de 2025. | **Aceito**; a frase é minha | A73 é estimativa em votos de 2026. As frentes contam faturas (A16), sócios da estimativa do parecer (A17), registros (A59), nomes (A62) e votos de 2025 (A10). "Mais registros do que isso" ainda compara. | "A folga projetada é de 93 votos e cai com 47 que mudem de lado. As frentes são medidas em faturas, sócios, registros, nomes e votos de 2025; nenhuma mede votos de 2026." |
| 3 | `numeros` | "Sem registro de pagamento" atribui às anuladas uma condição que o parecer não documenta. | **Aceito**; a frase é minha, e estava errada | O parecer dá três classes (pagas, em aberto, anuladas) e não diz o que leva uma fatura à terceira. O mesmo parecer registra pagamentos antecipados de fevereiro e março no sistema antigo: fatura anulada pode ser de período já pago. | "Faturas que o parecer classifica como anuladas. Não diz de quem, quando nem por quê." |
| 4 | `numeros` | "Quem vota fora da lista" toma como conhecido um critério que a A49 diz não estar na portaria. | **Aceito** | Limite da A49: "A portaria não traz critério de quem vota em separado". Limite da A10: "Não se sabe quem votou em separado nem por quê". | "Votos nas duas urnas de voto em separado. Eram 26 em 2024; a Portaria 047 mantém duas mesas em 2026 e não diz quem vota nelas." |
| 5 | `anuladas` | "Só 1.750 foram pagas" trata a classificação do parecer como total comprovado. | **Aceito** | Limite de A16 e A32: pagas, abertas e anuladas somam 4.965; o parecer não classifica as outras 1.063. Não se sabe se há pagas entre elas. | Título: "O parecer dá 1.750 das 6.028 faturas de regularização como pagas e 1.737 como anuladas". |
| 6 | `anuladas` | "É o caso que o art. 107, §2º veda" vai além da A13. | **Aceito**; a minha revisão não pegou | A13: o artigo veda anistia ou promoção para quitar débito após 30/06 em ano de eleição. A frase tira a data e trata anulação como anistia. O limite da A13 ainda pede conferir a redação no original. | "Anulação posterior a 30/06 que tenha servido para quitar débito de quem segue apto seria a hipótese do art. 107, §2º; verifica-se caso a caso. Anulação por erro ou duplicidade não é." |
| 7 | `anuladas` | A Portaria 002 distingue a dispensa para aferir aptidão da quitação da dívida. | **Aceito** | Portaria 002, art. 1º, §2º, relido hoje no site do clube: a desconsideração não constitui "liberalidade" nem implica "quitação, remissão de dívida ou renúncia de receita", e os débitos "permanecem sujeitos à cobrança". No slide isso está só na nota, que o PDF não mostra. | À vista: "A Portaria 002 dispensa janeiro a março só para aferir a aptidão; diz que não quita nem perdoa a dívida (art. 1º, §2º)." |
| 8 | `regras` | "Sem regra" e "A proibição não aparece" precisam indicar os atos comparados. | **Aceito em parte** | O rodapé do slide nomeia os atos, e a A14 também (050/2024, 001/2025-CD, 047/2026). O que falta é o ato em cada linha. O painel já diz "A proibição não aparece na Portaria 047" e "por nota do site de 12/10, sem ato normativo". | Usar no slide as duas frases do painel. |
| 9 | `regras` | "Muda até a manhã do voto" transforma a entrega da lista atualizada em afirmação sobre quando o conteúdo muda. | **Aceito** | A49: a lista atualizada chega às mesas em 12/12, antes das 8h. A58: a lista definitiva sai depois de 10/12. O painel diz "atualizada na manhã do voto". | "Oficial só com nome e categoria; a lista atualizada chega às mesas na manhã do voto (Portaria 047)". |
| 10 | `regras`, nota | Os 56 dias sustentam ausência de pagamento registrado, não a indisponibilidade de cada canal em cada dia. | **Aceito em parte** | Portaria 002, considerandos: "no período de 21/01/2026 até 17/03/2026 não há nenhum pagamento de mensalidade registrado em nenhum dos dois sistemas"; o texto fala em "interrupção dos meios de pagamento". "Sem canal" tem fonte, mas é afirmação da Comissão; o fato documentado é a ausência de registro. A conta fecha: 56 dias. | "56 dias sem pagamento registrado em nenhum dos dois sistemas (21/01 a 17/03/2026); a Portaria 002 atribui à interrupção dos meios de pagamento." |
| 11 | `regras` | A linha de quem refez o plano precisa remeter à condição de adimplência anterior. | **Aceito** | A81: a nota de 24/09 condiciona a soma do plano anterior à adimplência; a de 12/10 omite a condição, e a omissão não prova revogação. A linha do tempo do slide traz as duas notas; a tabela só a segunda. | "Paga só do plano novo em diante, por nota de 12/10; a de 24/09 condiciona a soma do tempo à adimplência do plano anterior, e a Comissão não disse qual vale." |
| 12 | `cadastro` | "O nome segue apto" sugere continuidade que a nota do próprio slide admite incerta. | **Aceito em parte** | A74 confirma o texto: na lista oficial "o mesmo nome aparece sem a marca, na mesma categoria". O nome estar na lista de aptos procede; "segue" sugere a mesma linha ou o mesmo titular, e o limite diz que não há identificador para isso. | "Na lista oficial o mesmo nome aparece sem a marca; sem identificador, não se sabe se é a mesma linha, sucessão do título ou retificação." |
| 13 | `fecho` | "A folga é de 93 votos" perde o qualificativo e soa como margem observada. | **Aceito** | A73 é estimativa, e o limite diz que nenhum parâmetro foi observado para 2026. `numeros` diz "folga projetada". | "A folga projetada é de 93 votos. No cenário central, 47 votos que mudem de lado a invertem." |

Uma observação minha, fora do registro, para o autor pesar no ponto 7: como os débitos de janeiro a março "permanecem sujeitos à cobrança", a Portaria 002 não explica a anulação de fatura desse período. Isso reforça o pedido 2 e não autoriza conclusão: a posição das faturas é de 14/10, cinco dias antes da Portaria.

### Onde as mesmas frases aparecem fora dos cinco slides

Procurei no painel e em `docs/` as formas criticadas:

- "56 dias sem canal de pagamento": duas vezes no painel (aba Tese e janelas dos testes T4 a T6), em `docs/pedidos.md` e em `docs/auditoria.md`.
- "A folga é de": uma vez no painel, no texto da projeção, ao lado dos percentuais das simulações.
- As demais não aparecem no painel, ou aparecem já na forma ajustada (pontos 8 e 9).

Não alterei nenhuma: o painel publicado às 9h05 é o da ponta, e a troca é decisão do Igor.

### O que eu rodei

- Leitura dos cinco slides em `82e9f47`, só o texto à vista, e das afirmações A10, A13 a A17, A32, A33, A49, A58, A62, A73, A74 e A81.
- Leitura da Portaria 002/2026-CE no site do clube, em 30/11: considerandos e art. 1º.
- Busca das formas criticadas no painel e em `docs/`.

### O que não conferi

- O parecer técnico: não o reli hoje; o ponto 3 usa a leitura de 29/11, registrada em `revisoes/2026-11-29_claude-code_revisao-do-dossie.md`.
- O texto do Estatuto, art. 107: segue pela A13, lida por OCR.
- A suíte de testes: não rodei de novo, porque esta resposta só acrescenta texto em `revisoes/`. Em `7011ea2`, pai deste commit, passavam os 40.
- O artefato, o site com senha e o PDF do Drive.
