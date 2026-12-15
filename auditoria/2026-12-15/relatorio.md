# Auditoria do legado versus banco — 15/12/2026

O conteúdo legado ainda não foi integralmente assimilado. As identidades das fichas foram preservadas, mas há fatos ausentes, informações preservadas somente em prosa, campos ainda inexistentes e alguns valores estruturados incorretamente. Portanto, a existência de uma oportunidade ou de um arquivo no manifesto não permite descartar sua ficha.

Esta auditoria não modifica a base, os importadores, os schedulers nem os documentos originais. O [plano de correção](plano-correcao.md) é uma proposta de implementação posterior.

## Escopo e evidência

Inventário integral de `oportunidades/`: **916 arquivos**, sendo **888 fichas**, **12 relatórios**, **8 notas de evidências**, **7 coletas JSON** e **1 índice**. Foram indexadas **4.556 seções** e **3.037 linhas com sinais relevantes** para conciliação. Os PDFs não foram abertos nem processados.

Banco operacional: `E:\Bancos\JobSearch\jobsearch.sqlite3`. A comparação usa uma cópia consistente obtida pela API de backup SQLite a partir de conexão somente leitura, capturada em **15/12/2026 às 13:38:36 UTC / 10:38:36 de Brasília**. Integridade: `ok`; nenhuma violação de chave estrangeira. São oito migrações aplicadas.

A cópia de trabalho está em `E:\JobSearch\tmp\auditoria-2026-12-15-001.sqlite3`, ignorada pelo Git. SHA-256: `999915c07cb98e8544461252ff2b40311fd7f4bc3c01d055fd848d1ebcc482c0`. O inventário de tabelas, colunas e preenchimento está em [snapshot-banco.json](snapshot-banco.json); as consultas e seus resultados estão em [confronto-banco.json](confronto-banco.json).

O banco já inclui a busca ativa de 15/12, posterior ao legado. Ela possui resultados por requisito e campos mais preenchidos. Seus dados foram separados dos importados para não atribuir ao legado uma cobertura que ele não tem.

| Medida | Banco no momento da captura |
|---|---:|
| Oportunidades | 893 |
| Relatórios de busca/amostra | 10, dos quais 9 legados |
| Revisões de anúncio | 1.009, das quais 1.001 importadas |
| Avaliações | 72, das quais 66 importadas |
| Requisitos | 73, dos quais 50 ligados às revisões importadas |
| Resultados por requisito | 23; **todos da rodada de 15/12** |
| Evidências / vínculos avaliação–evidência | 113 / 504 |
| Sugestões | 50 |
| Sites / candidaturas / eventos | 20 / 31 / 37 |
| Observações de candidatura / vínculos com eventos | 41 / 45 |
| Propostas / condições de proposta | 0 / 0 |

### O que está comprovadamente preservado

- Todas as **888 fichas** possuem identificador legado no banco. Algumas são aliases da mesma oportunidade: quatro identidades locais apontam para a oportunidade 785 / Catho 38954606. Não são quatro vagas diferentes.
- Os nove relatórios de busca/amostra têm no banco exatamente o recorte produzido por `search_text` do importador atual. Isso comprova preservação desse recorte, não do texto excluído pelo próprio importador.
- Os principais envios, a negativa BriteCore, a solicitação de teste PRIO, as seis desistências de estágios e um aviso Jobbol sem associação foram representados. Não há fundamento para transformar as pretensões em propostas.
- Uma candidatura por oportunidade e várias oportunidades por site estão corretamente modeladas. O problema encontrado não exige mudar essa cardinalidade.

### Como interpretar os anexos

[inventario-arquivos.csv](inventario-arquivos.csv) relaciona cada arquivo a identidade, revisões, avaliações, candidatura e manifesto. [secoes-legadas.csv](secoes-legadas.csv) cobre todas as seções. [trechos-para-conciliacao.csv](trechos-para-conciliacao.csv) fornece arquivo, linha, categoria e correspondências literais.

[candidaturas-confronto.csv](candidaturas-confronto.csv) mostra o estado atual das 31 candidaturas e o que precisa ser conciliado em cada uma das 25 fichas com processos individuais; as seis desistências coletivas aparecem separadamente.

Correspondência literal prova que o texto está naquele campo; não prova que seus fatos foram estruturados. A ausência de correspondência literal não prova ausência semântica: uma informação pode ter sido normalizada ou resumida. Os achados abaixo resultam da leitura das fontes, do schema, dos registros correspondentes e das regras dos dois importadores. As listas automáticas são instrumentos de rastreabilidade, não uma medição de completude semântica por palavra.

## 1. Pretensões: falta estrutura e falta carga

**A01 — Não existe entidade ou coluna própria para pretensão salarial.** `remuneracao` descreve o anúncio; `proposta` e `condicao_proposta` descrevem condições oferecidas pelo empregador. `candidatura.observacoes` é texto livre e está vazio nas 31 candidaturas. Usá-lo como destino único impediria estatística confiável de moeda, periodicidade, faixa, vínculo e negociação.

Foram confirmadas **13 fichas com valores concretos de pretensão**. O CSV [pretensoes-nao-modeladas.csv](pretensoes-nao-modeladas.csv) também inclui menções sem valor escolhido: são 18 linhas em 14 fichas, não 18 pretensões distintas.

| Candidatura / oportunidade | Valor documentado | Contexto a preservar |
|---|---|---|
| Enumerate, candidatura 2 | USD 2.500–3.500/mês | Opção do formulário; enviada |
| BriteCore, 3 | USD 4.000/mês | Enviada; não confundir com a negativa posterior |
| Contabilizei, 5 | BRL 9.000/mês, CLT | Preenchida no processo enviado |
| GRAN, 6 | BRL 9.000 brutos/mês, CLT, negociáveis | Enviada; negociação condicionada a benefícios/responsabilidades |
| FullStack, 7 | BRL 9.000 brutos/mês, negociáveis | Informada; não é oferta |
| SearchApi, 10 | USD 3.000–4.000 brutos/mês, negociáveis | Enviada; PJ/emissão de notas confirmados separadamente |
| nstech, 11 | BRL 9.000/mês, CLT | Preenchida; envio confirmado depois |
| BairesDev, 12 | USD 3.000 brutos/mês | Salva no onboarding; envio específico não confirmado |
| THS/Catho, 13 | A partir de BRL 9.000/mês | Pretensão do currículo estruturado Catho; CLT referenciado no texto |
| Deloitte, 14 | BRL 9.000/mês, CLT | Preenchida no processo enviado |
| IOB, 23 | BRL 9.000/mês, negociáveis | Resposta curta do formulário; enviada |
| Improvado, 24 | USD 3.500 brutos/mês, negociáveis | Preenchida; candidatura ainda não enviada |
| Capco, 25 | BRL 8.001–10.000 | Enviada; **periodicidade não explicitada** |

Exemplo que motivou a auditoria: [Deloitte, linha 27](../../oportunidades/itens/linkedin-4500488724.md:27). O banco tem candidatura 14 / oportunidade 824, mas a observação 22 conserva somente a confirmação do envio. Nem esse trecho nem o campo de observações da candidatura contêm o valor. A existência do salário em alguma narrativa geral também não substituiria um registro financeiro vinculado à candidatura.

## 2. Remuneração e modalidade: há erros, além de omissões

| ID | Achado e confronto | Correção necessária |
|---|---|---|
| A02 | `remuneracao.id=3`, revisão 910: “a partir de BRL9.000” foi gravado com mínimo **e máximo** de 900000. [Fonte](../../oportunidades/itens/catho-38616088.md:18). | Preservar somente o piso; teto desconhecido. Manter a faixa do e-mail em declaração separada. |
| A03 | `remuneracao.id=8` e `9`, revisão 985: bolsa BRL1.500 e auxílio internet BRL100 são duas linhas com `natureza=NULL`. O valor de internet fica indistinguível da remuneração principal em uma soma ingênua. | Usar natureza explícita e componentes distintos; não somar benefícios à bolsa como salário base. |
| A04 | Revisão 929, Flash: `modalidade=remoto`, embora o próprio resumo diga “Auxílio home office é benefício, não confirmação de remoto”. | Corrigir a classificação; reconhecer negação e o objeto ao qual ela se aplica. |
| A05 | Revisão 945, Talkpush: `modalidade=presencial`, mas a fonte informa remoto com **evento presencial mensal**. [Ficha](../../oportunidades/itens/linkedin-4501521853.md:18). | Preservar a condição composta; distinguir regime de trabalho, frequência/local de presença e compatibilidade com a busca estrita. |

Esses casos decorrem de extração lexical: primeira ocorrência de palavras e números sem escopo suficiente. Trocar apenas o destino dos arquivos por SQL não resolve essa classe de erro.

## 3. Anúncios e identidades

**A06 — Há colunas existentes que o importador não alimenta.** Nas **1.001 revisões importadas**, somente 15 têm modalidade; nenhuma tem `vinculo`, `jornada`, `sobreposicao_fuso`, `publicada_em` ou `prazo`. Todas as 1.001 têm `situacao_anuncio=desconhecida`. Isso não significa que essas informações fossem desconhecidas em todas as fontes.

Exemplos concretos:

- [Kaiban, linha 13](../../oportunidades/itens/kaiban-ai-engineer-junior.md:13): prazo 31/12/2026 e tempo integral; revisão 961 com ambos ausentes.
- [THS, linha 27](../../oportunidades/itens/linkedin-4500229925.md:27): CLT, 8h–17h, piso Catho de BRL10.000/mês, faixa LinkedIn de BRL10.001–15.000/mês e benefícios. As revisões 829/896 não estruturam essas condições.
- [Miner](../../oportunidades/itens/linkedin-4501310161.md:3): remoto, PJ, horário comercial e publicação em 10/12; oportunidade 886 sem revisão de anúncio.
- [InfoJobs, linha 33](../../oportunidades/itens/linkedin-4501335385.md:33): Digital Hunters, CLT, home office e BRL4.500 brutos/mês; o banco ainda guarda o anunciante confidencial e não possui essa remuneração.

**A07 — Condições extraídas dos próprios alertas ficaram de fora da estrutura.** São **47 seções**, em 47 fichas, incluindo **27 com moeda explícita**; nenhuma dessas oportunidades tem linha em `remuneracao`. A lista integral está em [condicoes-extraidas-email.csv](condicoes-extraidas-email.csv). São declarações de e-mail, não salários confirmados por página oficial. É preciso preservar essa diferença de fonte e validade.

**A08 — Abertura, encerramento e prazos não foram atualizados conforme verificações posteriores.** [Nevada, linha 32](../../oportunidades/itens/linkedin-4501365470.md:32) confirma “Não aceita mais candidaturas”. As revisões 942/988 continuam com situação desconhecida; a observação de candidatura 30 conserva somente “Não enviada”. As duas triagens de programas com prazo 30/11 também precisam ser preservadas sem inventar candidatura ou reprovação.

**A09 — Empresa, título e localização perderam separação e contexto.** Em 3.068 ocorrências, `titulo_no_alerta` está preenchido em apenas oito e `local_no_alerta` em três, todos os preenchimentos da rodada nova. O legado possui esses campos nas fichas/coletas. Em várias revisões, empresa está vazia e o título contém “Empresa — Cargo”. Há casos em que a identidade do empregador foi esclarecida durante a candidatura: Miner, Digital Hunters, Moot e Assurance IT. A fonte de cada identificação deve acompanhar o valor, sem substituir silenciosamente a declaração anterior.

**A10 — Aliases ATS confirmados não viraram identificadores consultáveis.** A tabela comporta provedor/escopo/valor, mas faltam, entre outros, Catho **39601255** (THS), InHire **cd5c24e9-51ac-4d98-b8d7-43ebc5cd0f3f** (Deloitte), InHire **2528ced3-5a05-496c-a007-181eb5f0a83e** (Contabilizei), Ashby SearchApi **49bcea08-b6b0-46c4-87c2-57f896cce7dd**, BTG **6271353004**, BCG **790315804297**, Jobbol **230903**, FullStack **7925ae46-c53b-4ba2-9590-47deccf85a1e**, Quickin **6b1afc66967e2f00125d7157**, Greenhouse Capco **8477224**, BairesDev job545/ref312374, Gupy PRIO **13020406**, Gupy GRAN **12879290**, InfoJobs **12298710** e Talkpush **4646**. Essas consultas retornaram zero identificadores correspondentes. A confirmação posterior deve prevalecer sobre frases antigas como “alias não confirmado”, com data e evidência próprias.

**A11 — Protocolo da candidatura, ID do anúncio e link de acompanhamento precisam ser separados.** Apenas cinco candidaturas têm protocolo. Existem links de acompanhamento por candidatura, formulários e IDs internos fora desses registros, como Gupy GRAN e Miner 244866. O vínculo com a raiz do site não substitui o endereço exato do processo. Alguns URLs sobrevivem em prosa, mas não há uma relação própria de links da candidatura por finalidade. Nem todo ID ATS é protocolo de envio.

## 4. Avaliações, requisitos, evidências e dicas

**A12/A13 — Existem 19 seções datadas relevantes sem seu texto integral numa avaliação.** A lista fechada está em [avaliacoes-e-triagens.csv](avaliacoes-e-triagens.csv): 66 seções encontradas integralmente, dez pendências sem avaliação e **19 seções a conciliar em 18 fichas**. Não se deve criar 19 avaliações completas automaticamente.

- **A12:** cinco reavaliações de candidatura (Enumerate, BriteCore, SearchApi, nstech e BairesDev) e as avaliações Google FDE / Miner. O importador exclui títulos que também contêm “candidatura”, e Google/Miner não entram adequadamente nas rodadas conhecidas. Ranking interativo e limites atuais ficaram fora das avaliações estruturadas.
- **A13:** sete triagens de fonte inacessível/indexada (fal, Empirical, Global Talent Co., LatamCent, Superhuman, Weekday, Workana), classificação Growix como banco de talentos, verificação de acesso nstech de 09/12, verificação Nevada e duas triagens de prazo. Parte da informação permanece em relatório ou tipo da oportunidade; faltam o registro datado e/ou suas condições estruturadas.

**A14 — Requisitos estão agrupados demais ou não foram extraídos.** O legado tem 50 requisitos em 40 grupos: 38 grupos contêm um parágrafo inteiro com operador indeterminado; há uma alternativa explícita com três requisitos e um grupo com nove. Todos têm importância `nao_informada`. O leitor depende do rótulo “Requisitos”; requisitos narrativos, “específicos”, essenciais e desejáveis de seções interativas podem não entrar. Não é possível contar competências ou comparar exigências com segurança tratando um parágrafo como uma única exigência.

**A15 — Nenhum resultado por requisito foi carregado do legado.** Os 23 resultados atuais vêm exclusivamente de 15/12. Os pareceres antigos possuem correspondências e lacunas, mas permanecem na justificativa geral. O schema já comporta `resultado_requisito` e `resultado_evidencia`; falta vincular cada conclusão explicitamente sustentada ao requisito correto. Quando o texto não permite o vínculo, deve permanecer desconhecido, não virar incompatibilidade ou compatibilidade inferida.

**A16 — Qualificadores foram simplificados ou ignorados.** “Prioridade nesta rodada” aparece em dez avaliações com `prioridade=NULL`; uma delas é uma decisão textual sem nível ordinal e nove apresentam nível aproveitável. Exemplos: GRAN avaliação 12, nstech 14, BairesDev 15. Confiança média-alta/média-baixa virou média em casos como Kaiban e Contabilizei, pois o enum atual só admite alta/média/baixa. O texto está na justificativa, mas a coluna perde o grau declarado. “Alinhamento geral médio” do ranking de candidaturas também não equivale à prioridade de investigação nem à probabilidade de aprovação.

**A17 — Evidências perderam proveniência e vínculos específicos.** Duas notas de 10/12 sequer aparecem no manifesto: [e-mail](../../oportunidades/evidencias/2026-12-10-email.md) e [busca ativa](../../oportunidades/evidencias/2026-12-10-busca-ativa.md). Alguns dos mesmos arquivos/SHAs estão no banco por outras citações; isso não preserva a leitura daquela rodada e seus limites. Seções de evidências fora do bloco datado, evidências do ranking de candidaturas, configuração CI versus implementação e declarações atribuídas ao usuário precisam ser conciliadas. SHA, arquivo e linhas já têm campos. Compartilhar uma evidência geral com todas as avaliações não prova o pareamento por requisito.

**A18 — Próximo passo não equivale a uma lista completa de melhorias.** Há 62 avaliações legadas com próximo passo, mas nem toda ação vira sugestão; o classificador aceita poucas formas. Ações múltiplas, prioridades condicionais, melhorias para portfólio e dicas de rodada devem ser preservadas separadamente quando explícitas. Reutilizar uma sugestão idêntica no mesmo contexto não deve gerar novas dicas.

## 5. Candidaturas e sites: detalhes que o modelo ainda não cobre

| ID | Família de informação legada | Situação no banco e destino recomendado |
|---|---|---|
| A19 | Relatórios interativos de 11, 12 e 13/12, incluindo ranking e sequência das decisões | Não existem como `relatorio`. Apenas recortes de estado e os seis descartes foram importados. Preservar a narrativa pertinente e seus itens numa rodada manual; reaproveitar eventos já existentes. |
| A20 | Perguntas, respostas e declarações específicas de cada formulário | Não há tabela própria. Exemplos: Deloitte “Não” a híbrido SP; FullStack um ano FDE/viagens; IOB respostas de até 60 caracteres; Talkpush respostas 1–5 e pergunta 6 pendente; BCG opção de consultoria. Registrar contexto e estágio de preenchimento/envio, sem transformar respostas em perfil pessoal permanente. |
| A21 | Qual documento/versão foi preparado, anexado, selecionado ou efetivamente enviado | Não há entidade para metadados de documento na candidatura. GRAN/THS usaram currículo estruturado; BTG teve PDF local atualizado sem substituição confirmada no portal; BCG teve anexo manual. Um caminho de PDF não prova envio. Modelar metadados; não ingerir o conteúdo dos PDFs. |
| A22 | Consentimentos, recusas, retenção e preferências de comunicação | Não há registro estruturado por ato/finalidade. Enumerate recusou banco de talentos de 24 meses; BCG recusou retenção opcional de cinco anos; Jobbol desmarcou alertas; Talkpush manteve e-mail. Diferenciar decisão, autorização e execução observada. Não reconstruir senhas, tokens ou identificadores que nunca foram guardados. |
| A23 | Progresso interno, bloqueio, pausa, próxima ação e responsável | Etapas/eventos já são flexíveis por vaga, mas o importador resumiu a maioria em preparação/envio. CI&T 7/13 em pausa, BairesDev gravação, Talkpush 5/10 e espanhol pendente, Improvado CAPTCHA/CST e InfoJobs acesso não estão disponíveis como pendências consultáveis. Complementar eventos e criar acompanhamento de pendências sem converter onboarding em etapa seletiva confirmada. |
| A24 | Estado do cadastro, ativação e contexto do site | As 20 descrições são genéricas; `nome`, `cadastrado_em` e `observacoes` estão vazios; só Alignerr tem forma de acesso. A confirmação BairesDev de cadastro ativo em 12/12 não aparece no estado do site (`criado`). Usar os campos existentes e uma fonte datada para alterações; cadastro ativo não confirma candidatura específica. |
| A25 | E-mails que corroboram fatos e identidade da mensagem | As 41 observações usam `produtor=legado`; os IDs Gmail das coletas não estão sistematicamente indexados como origem de observação de candidatura. Ex.: BairesDev ativo, confirmação BTG, aviso contextual Deloitte, BCG/IOB e aviso Jobbol. Alguns marcos já existem, mas falta conciliar fonte com fato, reaproveitando o evento. A tabela atual já admite produtor/escopo/chave. |
| A26 | Datas de ocorrência versus comunicação e cronologia das continuações | Há envios com data ausente, como Cloud, cuja continuação fica sob um título sem data; é preciso recuperar o contexto sustentado pelo relatório. Em THS existe conflito explícito 11/12 versus 12/12, que deve continuar registrado como conflito. Não usar ordem física dos parágrafos como cronologia: algumas fichas inserem atualizações no início. |

Os campos `site.user` e `site.password` existem e estão vazios. A ausência, por si, **não demonstra perda de credenciais**: o acervo frequentemente registra login manual/por link e diz que nenhuma senha foi criada pelo agente. Não há justificativa para inventar uma senha ou deduzir o usuário de cada portal apenas por conhecer o e-mail geral.

## 6. Relatórios, métricas e proveniência

**A27 — As métricas precisam de universo e escopo por medida.** O resumo de 11/12 tem 95 participantes, mas `pendentes=787`; é estoque do backlog, não pendência daquela rodada. Os resumos de 12–14/12 apresentam o mesmo tipo de mistura. O campo genérico de universo não discrimina cada contador. Contagens de avaliações completas, inconclusivas, preliminares, tentativas de acesso e itens com página oficial também não têm correspondência uniforme entre formatos.

O teste de 09/12 declara 18 IDs de e-mail e 24 aparições; o relatório importado lista somente três participantes de amostra e a cobertura é parcial. Não completar o conjunto por título ou inferir quais eram os 18 sem fonte suficiente. Contadores de repetições não precisam virar uma métrica de negócio; basta preservar a declaração original e a explicação das identidades consolidadas.

**A28 — As coletas possuem contexto e atributos de fonte não assimilados.** Consultas usadas, classificações de mensagens, datas, falhas, listas de fonte pendente e evidência de acesso estão parcialmente em narrativa ou somente nos sete JSONs. Das 1.561 observações de fonte, 1.204 têm `resultado_acesso=nao_informado`; informação de inspeção é rara no legado. “URL citada” não deve virar acesso bem-sucedido, mas “descrição individual lida” também não deveria continuar sem classificação por limitação do parser. Janelas e término precisam ser aproveitados quando explicitados, conservando fuso e precisão. Checkpoints/tokens/corpos MIME não integram automaticamente o relatório.

**A29 — O manifesto não certifica assimilação semântica.** Há 1.159 itens: quatro assimilados, 1.154 parciais e um pendente; nenhum tem `validado_em` ou liberação de descarte. **Cinco arquivos não têm manifesto com seu hash atual:** as duas notas de evidências de 10/12, o índice e duas fichas aliases (`mail-1a1d451dd715e868` e `mail-1a2165db20e2ad2c`). As identidades desses aliases existem, mas seu conteúdo/recorte precisa ser conciliado. O índice mistura estados históricos e de candidatura; é fonte complementar sujeita a conflito, não estado atual automaticamente superior às fichas.

**A30 — Os leitores atuais têm cobertura deliberadamente limitada.** O leitor de candidaturas usa um mapa fixo de 25 fichas e cinco protocolos; reconhece poucos tipos de evento, corta trechos e importa somente algumas decisões. O leitor de relatórios seleciona cabeçalhos/rótulos específicos e exclui seções mistas de candidatura. Não houve corrupção relacional: o problema é a distância entre o recorte implementado e o conteúdo que se deseja consultar. As instruções de uso devem declarar esse limite até a correção e os formatos desconhecidos precisam entrar numa fila revisável, não desaparecer.

## Delimitações que devem continuar preservadas

- O resultado BriteCore é reprovado, sem motivo empresarial informado. As seis desistências de estágio são decisões do usuário; Nevada é fechamento do anúncio. Esses fatos não são intercambiáveis.
- PRIO solicitou teste; conclusão e prazo não informados. BairesDev comunicou cadastro ativo, sem comprovar gravação/testes ou envio para cada vaga.
- Ausência de proposta não prova reprovação. O acervo auditado não sustenta criar propostas apenas a partir das pretensões ou faixas anunciadas.
- PDFs, currículos, histórico escolar e inventário geral de conhecimentos continuam fora da ingestão desta correção. Referências a documento/resposta no processo são metadados contextuais, não autorização para construir a fase de conhecimentos.
- Não foi feita nova coleta no Gmail, em portais ou no GitHub. O resultado é uma auditoria do acervo local contra o banco na captura indicada.

## Entregáveis e conclusão

Os **30 achados** acima cobrem as famílias de lacunas observadas, com listas integrais de arquivos, seções, condições de e-mail, pretensões e avaliações/triagens para conciliação. O problema exige duas frentes: **completar a modelagem de dados de candidatura** e **corrigir/enriquecer a assimilação dos campos que já existem**. Acrescentar apenas uma coluna de salário não recuperaria respostas, documentos utilizados, cronologia, condições das vagas nem a rastreabilidade das avaliações.

A execução sugerida, suas dependências, o modelo lógico adicional e os critérios de validação estão no [plano de correção](plano-correcao.md). Nenhum dado operacional foi corrigido nesta auditoria.
