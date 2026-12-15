# Plano para corrigir as lacunas do legado

Proposta baseada nos [30 achados da auditoria](relatorio.md). Este documento não autoriza nem executa migrações ou cargas. A implementação deve começar por dados de candidatura que hoje não têm estrutura, acompanhada da correção dos erros já identificados, e depois completar a assimilação do restante do legado.

## Resultado esperado

Consultar apenas o banco deve permitir recuperar o que foi pedido e preenchido em cada candidatura, distinguir pretensão de salário anunciado e de proposta, conhecer o andamento e as pendências, reconstruir as avaliações com suas fontes e calcular estatísticas com universos corretos.

O contrato continua sendo: uma candidatura por oportunidade; várias oportunidades por site; etapas internas específicas de cada processo; operação manual e por agente através da mesma CLI de CRUD. Os PDFs e a fase de conhecimentos permanecem separados. O scheduler de referências do GitHub não participa desta alteração.

## 1. Fechar o contrato de dados antes de migrar

Entregáveis: especificação dos novos campos, exemplos reais normalizados, alterações de schema e contratos da CLI. Usar os 13 casos de pretensão e os casos de pausa, documento e consentimento da auditoria como exemplos verificáveis.

### Dados novos de candidatura

| Entidade proposta | Campos principais e regras |
|---|---|
| `pretensao_candidatura` | `id`, `candidatura_id`, chave estável, versão, moeda, periodicidade, mínimo/máximo em inteiros com escala, natureza bruto/líquido/desconhecido, vínculo pretendido, negociável, condições da negociação, texto original, data/precisão e estado documentado: autorizado, preenchido, salvo ou enviado. Registrar valor exato, piso, teto ou intervalo sem inventar o limite ausente. |
| `resposta_formulario` | Candidatura, chave da pergunta/campo, texto da pergunta quando conhecido, resposta literal, tipo da resposta, versão, data/precisão e situação de preenchimento/envio. Separar pergunta sem resposta, opção “não informar”, campo vazio e resposta “não”. Não tornar a resposta um atributo permanente do candidato. |
| `documento_candidatura` | Candidatura, finalidade, tipo, idioma, caminho/nome observado, hash da versão **quando já disponível**, páginas quando declaradas, operação e resultado confirmado. Distinguir preparado, anexado, selecionado e enviado. Currículo estruturado é um tipo próprio, sem alegar anexo de PDF. |
| `consentimento_cadastro` | Site, candidatura opcional, finalidade, decisão (aceito/recusado/não informado), estado de execução observado, prazo de retenção quando explícito, data/precisão, versão e fonte. Registrar preferências de comunicação por finalidade. Não confundir autorização no chat com aceite efetivamente realizado no portal. |
| `pendencia_candidatura` | Candidatura, chave estável, etapa/contexto, descrição, motivo, responsável (usuário/agente/empresa/não informado), estado, próxima ação, prazo com precisão e referência ao fato que abriu/resolveu a pendência. Incluir pausa expressa, sem programar retomada automática. |
| `link_candidatura` | Candidatura, URL citável, finalidade (anúncio, formulário, acompanhamento), fonte e validade observada. Excluir URLs de autenticação e códigos transitórios. A raiz do portal continua em `site.url`. |

As entidades versionadas devem ter fonte/localizador, hash canônico de conteúdo e unicidade por identidade lógica + versão/conteúdo. Fontes adicionais de um mesmo fato devem se associar ao registro existente. Uma relação de fontes por registro pode reutilizar `observacao_candidatura`, com tabelas de vínculo explícitas; evitar uma única coluna solta que apague a segunda confirmação.

Respostas e documentos precisam admitir vínculos entre si: por exemplo, a confirmação de envio de um formulário não comprova que uma versão local posterior do currículo foi enviada. A disponibilidade de um arquivo no disco não deve criar automaticamente um registro de envio.

Não criar colunas genéricas de “todos os dados” como substituto dessas relações. Texto livre permanece necessário para contexto e limites, mas não como único armazenamento dos valores analisáveis.

### Complementos ao modelo existente

- Reutilizar `identificador_oportunidade`, `protocolo/escopo_protocolo`, `fonte`, `ocorrencia_oportunidade` e os campos já existentes de anúncio antes de criar equivalentes. Protocolos múltiplos confirmados podem exigir uma relação filha própria; o campo atual deve continuar compatível. Não converter automaticamente IDs de anúncio em protocolos de candidatura.
- Acrescentar condição de presença ao anúncio: obrigação, frequência, local e texto/fonte. Assim, remoto com encontro mensal pode permanecer remoto com restrição presencial explícita; a seleção estrita de 100% remoto passa a consultar essa condição. Não depender apenas de uma palavra em `modalidade`.
- Estruturar componentes da remuneração usando `natureza` e fontes distintas. Acrescentar tipo de limite/exatidão se necessário para impedir que um piso sem teto vire faixa fechada. Benefício, bolsa, base e variável precisam ser distinguíveis. Pretensão e proposta continuam em entidades separadas.
- Preservar `confianca_declarada` e admitir graus média-alta/média-baixa na classificação quando explicitados. Manter o texto da prioridade e seu condicionamento. Alinhamento declarado numa avaliação pode ter campo próprio textual/ordinal opcional; não convertê-lo em nota pessoal ou chance de contratação.
- Criar `metrica_relatorio`: relatório/versão, código, valor, unidade, escopo (rodada ou estoque acumulado), população, instante de referência e fonte. Os campos de resumo atuais podem continuar como compatibilidade, com definições documentadas. Não acrescentar métricas de duplicações: elas não são um objetivo do sistema.
- Complementar o manifesto com conciliação por recorte/fato: arquivo + hash + localizador, categoria, decisão, destino/chave/versão e justificativa. Isso é controle técnico da assimilação; não deve virar uma tabela genérica para todos os dados de negócio.

### Modelo lógico adicional

O diagrama mostra as relações principais propostas; campos de versionamento e tabelas de vínculo de fontes foram abreviados. As entidades atuais de requisitos, avaliações e propostas permanecem.

```mermaid
erDiagram
    SITE ||--o{ OPORTUNIDADE : possui
    OPORTUNIDADE ||--o| CANDIDATURA : acompanha
    CANDIDATURA ||--o{ ETAPA_CANDIDATURA : define
    CANDIDATURA ||--o{ EVENTO_CANDIDATURA : registra
    CANDIDATURA ||--o{ PRETENSAO_CANDIDATURA : informa
    CANDIDATURA ||--o{ RESPOSTA_FORMULARIO : preenche
    CANDIDATURA ||--o{ DOCUMENTO_CANDIDATURA : utiliza
    CANDIDATURA ||--o{ PENDENCIA_CANDIDATURA : acompanha
    CANDIDATURA ||--o{ LINK_CANDIDATURA : localiza
    SITE ||--o{ CONSENTIMENTO_CADASTRO : contextualiza
    CANDIDATURA o|--o{ CONSENTIMENTO_CADASTRO : contextualiza
    EVENTO_CANDIDATURA }o--o{ OBSERVACAO_CANDIDATURA : fundamenta
    PRETENSAO_CANDIDATURA }o--o{ OBSERVACAO_CANDIDATURA : fundamenta
    RESPOSTA_FORMULARIO }o--o{ OBSERVACAO_CANDIDATURA : fundamenta
    DOCUMENTO_CANDIDATURA }o--o{ OBSERVACAO_CANDIDATURA : fundamenta
    CONSENTIMENTO_CADASTRO }o--o{ OBSERVACAO_CANDIDATURA : fundamenta
    PENDENCIA_CANDIDATURA }o--o{ OBSERVACAO_CANDIDATURA : fundamenta
    OPORTUNIDADE ||--o{ REVISAO_ANUNCIO : descreve
    REVISAO_ANUNCIO ||--o{ CONDICAO_PRESENCA : condiciona
    REVISAO_ANUNCIO ||--o{ REMUNERACAO : declara
    RELATORIO ||--o{ METRICA_RELATORIO : mede
    ITEM_IMPORTACAO ||--o{ CONCILIACAO_TRECHO : verifica
```

A unicidade `candidatura.oportunidade_id` deve continuar. Nenhuma sequência global de teste/entrevista será imposta: oportunidade → aplicado → etapas internas opcionais → encerrado continua sendo a regra.

Validação desta etapa: cada família A01–A30 deve ter um destino existente, uma extensão especificada ou uma exclusão explícita justificada. Não iniciar carga operacional enquanto respostas, pretensões e propostas tiverem significado ambíguo.

## 2. Implementar schema e CRUD em homologação

1. Preparar backup consistente da base operacional e criar cópia de homologação em `E:\Bancos\JobSearch\homologacao\`, com destino novo. Preservar o backup anterior e registrar o baseline da execução; os números desta auditoria são uma referência temporal, não um limite fixo para um banco que continua recebendo dados.
2. Implementar migrações aditivas, chaves estrangeiras, índices, controle de versão e constraints. Não reescrever migrações já aplicadas. As migrações devem ser reaplicáveis através do mecanismo existente, sem nova alteração quando já executadas.
3. Expor todas as novas entidades em `list/get/create/update/delete` e `batch` da mesma CLI. Respeitar registros selados, optimistic locking e recibo de operação. Não embutir coleta, interpretação de e-mail ou execução de candidatura no CRUD.
4. Criar visões de consulta para pretensões atuais/históricas, detalhes de candidatura, pendências abertas, links e métricas com escopo. Selecionar versões vigentes de modo explícito; não somar versões como fatos independentes.
5. Documentar exemplos manuais: recuperar pretensão da Deloitte; listar cadastros e oportunidades do site; registrar resposta; fechar pendência; acrescentar fonte a evento existente. Incluir paginação e erro de versão obsoleta.

Critérios de aceite: migração sobre cópia real sem perda de linhas existentes; integridade e FKs válidas; testes de unicidade e transação; ausência de senha nova inferida; leitura/escrita das entidades pela CLI. A migração isolada não deve mudar nenhum estado atual de candidatura.

## 3. Corrigir a interpretação e criar uma carga complementar revisável

O gap dos leitores está identificado em `jobsearch/legacy/prepare.py` e `jobsearch/applications/prepare.py`. A correção pertence a esses componentes de manutenção e seus contratos normalizados; não exige um script descartável nem uma segunda CLI de negócio.

### Regras de extração

- Ler cabeçalhos, listas, tabelas e seções mistas; separar avaliação, condição de anúncio, resposta, documento e evento dentro da mesma seção. Deixar de excluir toda a avaliação só porque seu título também diz “candidatura”.
- Usar datas e fonte do fato, não a posição do texto. Uma seção sem data pode herdar contexto apenas quando demonstrável; um conflito como THS gera declarações divergentes, não escolha silenciosa.
- Interpretar negação, incerteza, sujeito e escopo: auxílio home office não confirma remoto; cadastro ativo não confirma envio; encontro mensal é condição de presença; valor pedido não é valor oferecido.
- Extrair valores com código de moeda, unidade, piso/teto/faixa, componente e origem. Não inferir moeda de `$`, mensalidade de uma faixa, nem bruto/líquido quando não declarado.
- Separar requisitos atômicos quando sustentados pelo texto, preservando operadores e essencial/desejável. Associar conclusão e evidência somente quando a fonte permite; prosa ambígua permanece numa fila de revisão.
- Reconhecer prioridades variantes e conservar qualificadores. Não fabricar resultados a partir do título da vaga, do mapa de repositórios ou de uma simples citação de projeto.
- Produzir um manifesto por recorte com destinos e pendências. Um formato não reconhecido deve gerar entrada revisável, não descarte silencioso.

### Ordem da carga complementar

| Lote | Conteúdo e achados cobertos | Conferência antes da carga |
|---|---|---|
| 1 | Correções financeiras/modalidade: A02–A05; as 13 pretensões de A01 | Conferir os 13 valores e seus contextos. Piso Catho sem teto; bolsa e auxílio separados; Flash sem remoto confirmado; Talkpush com presença mensal. |
| 2 | Identidades, condições e situação de anúncios: A06–A11 | Conferir aliases confirmados contra eventuais conflitos atuais; 47 seções de alerta; prazos Kaiban/programas; condições THS, Miner e InfoJobs; fechamento Nevada. |
| 3 | Avaliações, requisitos, evidências, dicas e relatórios manuais: A12–A19 | Adjudicar as 19 seções candidatas, preservar dez pendências sem criar avaliação fictícia; representar os três relatórios de candidatura com vínculos aos fatos já existentes. |
| 4 | Respostas, documentos, consentimentos, pendências, sites e e-mails: A20–A26 | Conferir a cronologia por candidatura, a diferença preparado/anexado/enviado e a identidade de cada mensagem. Manter avisos genéricos/contextuais sem associação indevida. |
| 5 | Métricas, fontes, manifesto e formatos: A27–A30 | Distinguir estoque e rodada; preservar cobertura parcial; conciliar os cinco arquivos sem manifesto e todos os recortes ainda não classificados. |

Cada lote deve produzir entrada normalizada inspecionável em diretório novo sob `E:\Bancos\JobSearch\importacoes\`. A preparação não consulta Gmail/GitHub/portais nem modifica os originais. Casos que exigiriam nova coleta ficam marcados como não recuperáveis apenas pelo acervo, com motivo.

## 4. Aplicar enriquecimento incremental sem duplicações

1. Resolver primeiro as identidades confirmadas e consultar oportunidade, candidatura e evento já existentes. Não fundir por semelhança de título. Alias em conflito interrompe aquele lote para resolução; não escolher uma raiz automaticamente.
2. Usar uma identidade de fato estável, separada de caminho do arquivo, versão do parser e texto superficial. Mesmo fato repetido em ficha e relatório recebe fontes adicionais. Mesma mensagem Gmail usa conta + message_id, conservando thread como contexto.
3. Para confirmações de envio, vincular novas observações ao evento já gravado; não criar outro envio. Para cadastro ativo BairesDev, registrar atualização do cadastro sem declarar candidatura enviada. Para BriteCore/PRIO, reutilizar a negativa/solicitação já presentes.
4. Para estruturas seladas, criar correção/versionamento explícito conforme as regras do sistema. A correção de extração não é nova observação do anúncio em 15/12 nem nova avaliação técnica. Manter a data histórica, a fonte e o motivo da revisão; as visões devem escolher a versão aplicável sem dupla contagem.
5. Executar cada unidade coerente em transação com recibo; dado, fonte, evento e estado atual não podem ficar pela metade. Um evento antigo enriquecido não pode regredir o estado mais novo da candidatura.
6. Executar a mesma entrada duas vezes e depois repetir com outra chave de operação: não pode haver novas oportunidades, candidaturas, fatos, fontes com mesma identidade ou versões de conteúdo idêntico. A alteração real de conteúdo pode gerar uma nova versão histórica, não uma segunda raiz para o mesmo fato.

Recibos antigos e fontes legadas devem ser preservados. Os 37 eventos atuais são baseline para conciliação, não um alvo imutável: novos marcos históricos podem ser recuperados, desde que não representem outra cópia do mesmo fato.

## 5. Validar comportamento e cobertura do acervo

### Regressões obrigatórias

| Caso | Resultado verificável |
|---|---|
| Deloitte | Consulta pelo banco retorna BRL9.000/mês CLT como pretensão, com fonte da linha 27; nenhuma proposta criada. |
| Improvado | USD3.500 brutos/mês negociáveis aparecem como preenchidos; envio continua não confirmado. |
| Capco | BRL8.001–10.000 com periodicidade desconhecida. Não completar “mês” por semelhança às outras vagas. |
| Catho/Innolevels | Piso BRL9.000 sem teto; faixa do e-mail separada, com fontes próprias. |
| Fingu | Bolsa e internet em componentes distintos, sem salário base inflado. |
| Flash / Talkpush | Auxílio não confirma remoto; remoto com encontro mensal preserva as duas condições e fica fora do filtro estrito conforme regra aplicada. |
| THS | Pretensão BRL9.000 não substitui piso anunciado BRL10.000 nem faixa LinkedIn; conflito de datas permanece explícito; não há anexo fictício do PDF. |
| BTG | Confirmação posterior não mantém bloqueio antigo como estado vigente; documento local atualizado não implica substituição do anexo. |
| BairesDev | Cadastro ativo segundo e-mail; gravação/testes não verificados; sem envio específico inferido. |
| Nevada / seis estágios / BriteCore | Encerramento do anúncio, desistência do usuário e reprovação continuam distintos; motivo de reprovação não inventado. |
| PRIO | Solicitação de teste preservada sem conclusão ou prazo inventado. |
| IOB/BCG/Jobbol | Mensagens adicionais corroboram o fato correto; boas-vindas não vira entrevista; aviso sem vaga permanece pendente. |
| Requisitos e evidências | Requisito essencial/desejável e vínculo com evidência preservados quando explícitos; desconhecido não vira incompatível. |
| Métricas | Backlog 787 não aparece como 787 pendências entre 95 participantes da rodada; cobertura parcial da amostra continua visível. |

### Completude verificável

- Conciliar os **916 arquivos** e as **4.556 seções** deste snapshot por recortes significativos. Cada fato relevante recebe destino, referência de versão, exclusão de escopo justificada ou pendência. Marcar um arquivo como parcial continua permitido enquanto houver recortes não resolvidos.
- Fechar a lista das **13 pretensões concretas**, **47 seções de condições de e-mail**, **19 seções de avaliação/triagem a conciliar**, **três relatórios de candidatura** e **cinco arquivos sem manifesto**. Esses totais não substituem a conferência do restante do acervo nem o baseline atualizado da execução.
- Validar amostra cruzada em ambas as direções: fonte → banco para omissão; banco → fonte para afirmações sem suporte. Todas as divergências confirmadas entram no manifesto com decisão.
- Comparar contagens antes/depois por entidade e explicar cada aumento. SQL de integridade e FKs válidos não bastam: exigir também os testes semânticos acima.
- Testar repetição, concorrência, erro no meio do lote e retomada. Comprovar rollback sem recibo parcial e rejeição de alteração com versão obsoleta.

## 6. Atualizar os produtores e só então publicar a correção

1. Ajustar os exemplos e contratos normalizados dos importadores às novas entidades; atualizar `docs/ingestao.md`, `docs/candidaturas.md`, `docs/schema.md` e as consultas de uso.
2. Ajustar o registro interativo de candidatura para produzir respostas, pretensão, documento, consentimento e pendências durante ações expressamente autorizadas. O registro não amplia a autorização para se candidatar.
3. Concluir a adaptação do scheduler de e-mail ao acompanhamento incremental. Há instruções locais preparadas em `fluxos/acompanhamento-email.md`, mas o prompt efetivo do agendamento ainda precisa ser alinhado à capacidade de acompanhamento; essa é uma pendência da tarefa anterior, não algo concluído por esta auditoria. Consultar fatos legados antes de gerar eventos e avançar checkpoint apenas após confirmação da transação.
4. Adequar a busca ativa somente aos campos de relatório/anúncio/avaliação que produz. Não fazê-la criar cadastro, candidatura ou resposta de formulário.
5. Registrar baseline e verificar que o scheduler e os arquivos de referências GitHub permanecem inalterados. Nenhum fluxo desta correção autoriza envio de mensagens, login ou teste seletivo automático.
6. Após aprovação da implementação validada, aplicar migrações e lotes em `E:\Bancos\JobSearch\`, com backup prévio e os mesmos controles de homologação. Atualizar documentação de cobertura com o que efetivamente foi conciliado.

Recuperação: se a validação falhar antes da publicação, corrigir a entrada em novo destino e repetir em homologação. Após publicação, preservar evidências e corrigir por transações/versionamento; eventual restauração de backup deve considerar gravações concorrentes posteriores e requer verificação específica, para não apagar relatórios novos.

## Critério para encerrar a correção

A consulta de informações históricas de candidatura e de relatório deve ser atendida pelo banco com fonte verificável. Não deve depender de abrir uma ficha para encontrar um campo conhecido que deveria ter sido assimilado. Pendências realmente não recuperáveis precisam permanecer explícitas.

O descarte dos documentos legados é uma decisão posterior à conciliação e validação completa de seus recortes. Nenhum arquivo será apagado por esta correção; os PDFs continuam preservados e fora da ingestão. Commits, alterações no agendamento e carga operacional só entram numa tarefa de execução expressamente solicitada.
