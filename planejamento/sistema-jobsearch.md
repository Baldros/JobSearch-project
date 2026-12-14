# JobSearch — fase 1: armazenamento de relatórios

Armazenar os relatórios de busca e os dados que os compõem em uma base relacional, permitindo consultar oportunidades, requisitos, avaliações, resultados e sugestões de melhoria e realizar análises estatísticas depois. Esta fase concentra o desenvolvimento no armazenamento dos relatórios.

## Escopo acordado

- **Relatórios estruturados.** Guardar rodada, contexto/critérios de busca, cobertura, limites, contagens históricas, participantes e destaques, além da narrativa de conclusões.
- **Oportunidades e requisitos.** Guardar uma identidade por oportunidade e seus identificadores confirmados, vínculos com fontes, condições versionadas do anúncio, requisitos essenciais/desejáveis e suas alternativas.
- **Avaliações e sugestões.** Guardar conclusões datadas, elegibilidade, prioridade, confiança, resultados por requisito, justificativas e dicas de melhoria quando existirem.
- **Resultados da fase 1.** Incluir somente resultados da busca e das avaliações. Envios de candidatura, respostas, convites e decisões de seleção ficam fora deste recorte.
- **Análise estatística posterior.** Preservar as unidades de análise e seus denominadores: origem, oportunidade única, oportunidade nova/retomada, avaliação completa/preliminar, requisito e sugestão. Mostrar a ausência de dados.
- **Citações pertinentes.** Preservar fonte, data, trecho e alcance da evidência usada no relatório. Referências a código já consultado podem conter caminho, SHA e linhas, sem importar o inventário GitHub.
- **Interface de operação.** O chat do Codex continua como interface principal. Uma CLI compartilhada pelo agente e pelo usuário fará somente CRUD da base. SQL e scripts Python poderão consultar diretamente os dados.
- **Separação física.** Banco SQLite local em `E:\Bancos`; código, migrações SQL, testes e instruções versionadas em `E:\JobSearch`. Caminho proposto: `E:\Bancos\JobSearch\jobsearch.sqlite3`, configurável.
- **Migração do recorte.** Assimilar os relatórios existentes e complementar seus dados pelas seções pertinentes das fichas e JSONs já existentes. Registrar proveniência, informações ausentes e divergências, sem fabricar relações.
- **Diagrama lógico.** Manter neste plano tabelas, chaves, cardinalidades e regras de integridade para avaliação pelo usuário.
- **Preservação dos schedulers.** Consultá-los somente em leitura durante o planejamento. A configuração interna e seus prompts permanecerão preservados; o usuário prevê reescrevê-los depois.

## Fases e limites

| Etapa | Conteúdo |
|---|---|
| **Fase 1 — atual** | Relatórios de busca e seus dados: oportunidades, requisitos, avaliações/resultados, evidências citadas e sugestões de melhoria. |
| **Fase 2 — adiada** | Conhecimentos e referências pessoais: histórico escolar, cursos, mapeamento GitHub e documentos pertinentes. Seu modelo será discutido em outro momento. |

**PDFs fora do escopo atual.** Currículos e demais PDFs não serão ingeridos, movidos nem descartados nesta fase. A escolha anterior sobre armazenar seus binários deixa de ser uma questão do planejamento atual.

**Operação existente preservada.** Gestão de coleta, paginação, checkpoints, inventário de repositórios e atualização de conhecimentos não serão implementados nesta fase. Os controles atuais continuam em uso até uma transição específica; a fase 1 registra contexto e resultados da busca para os relatórios.

**Fontes de conhecimento durante a avaliação.** O agente continua consultando as ferramentas e referências atuais conforme os fluxos existentes. Na base desta fase entram somente a citação/evidência e a interpretação específica documentadas no relatório.

**Histórico Git.** O commit `c14b9ef` preserva o estado anterior ao redesenho. O histórico não será reescrito.

## Modelo lógico atual para avaliação

O modelo da fase 1 contém 27 tabelas em quatro vistas. Os **quatro diagramas completos estão incorporados abaixo neste próprio plano**, com tabelas, PKs, FKs e cardinalidades. O [dicionário de dados](modelo-logico.md) complementa os desenhos; a [página ampliável](modelo-logico.html) é apenas uma alternativa de visualização.

### Relatórios, participantes e oportunidades

![Relatórios, participantes e oportunidades](diagramas/fase1-relatorios.png)

<details>
<summary>Diagrama em Mermaid, incluído neste plano</summary>

```mermaid
erDiagram
    direction LR
    RODADA {
        int id PK
        text chave_origem UK
        text tipo_busca___iniciada_em___fim
        text janela_inicio___fim
        text criterios_aplicados___versao_criterios
        text cobertura_declarada___limites
    }
    RESUMO_RODADA {
        int id PK
        int rodada_id FK
        text versao___hash_conteudo
        text origem_declaracao___universo_referencia
        text mensagens_lidas___oportunidades_distintas
        text novas___retomadas
        text avaliacoes_completas___preliminares
        text pendentes___fontes_inacessiveis
    }
    RELATORIO {
        int id PK
        int rodada_id FK
        int resumo_rodada_id FK
        text versao___produzido_em___titulo
        text hash_conteudo
        text sintese___conclusoes___limitacoes
        text cobertura_participantes
    }
    ITEM_RELATORIO {
        int relatorio_id PK, FK
        int oportunidade_id PK, FK
        int revisao_id FK
        int avaliacao_id FK
        text participacao___nova_na_rodada
        text nivel_informacao___tratamento
        text grupo_destaque___ordem
        text justificativa
    }
    FONTE {
        int id PK
        text tipo___provedor
        text chave_normalizada UK
        text url_citavel
        text escopo_identificacao
    }
    OBSERVACAO_FONTE {
        int id PK
        text chave_observacao
        int fonte_id FK
        int rodada_id FK
        text observada_em___resultado_acesso
        text tipo_inspecao___alcance
        text informacao_relevante
    }
    OPORTUNIDADE {
        int id PK
        text tipo___criada_em
        text arquivada_em
    }
    IDENTIFICADOR_OPORTUNIDADE {
        int id PK
        int oportunidade_id FK
        text provedor___escopo___valor
        text confirmado_em
    }
    OCORRENCIA_OPORTUNIDADE {
        int id PK
        int oportunidade_id FK
        int observacao_fonte_id FK
        text titulo_no_alerta___local_no_alerta
        text papel_na_rodada
    }
    AVALIACAO {
        int id PK
    }
    RODADA ||..o{ RELATORIO : "origina"
    RODADA ||..o{ RESUMO_RODADA : "registra contagens"
    RESUMO_RODADA |o..o{ RELATORIO : "publica"
    RELATORIO ||--o{ ITEM_RELATORIO : "inclui"
    OPORTUNIDADE ||--o{ ITEM_RELATORIO : "participa"
    AVALIACAO |o--o{ ITEM_RELATORIO : "apresentada"
    FONTE ||..o{ OBSERVACAO_FONTE : "observada"
    RODADA ||..o{ OBSERVACAO_FONTE : "contextualiza"
    OPORTUNIDADE ||..o{ IDENTIFICADOR_OPORTUNIDADE : "identificada"
    OPORTUNIDADE ||..o{ OCORRENCIA_OPORTUNIDADE : "aparece"
    OBSERVACAO_FONTE ||..o{ OCORRENCIA_OPORTUNIDADE : "contém"
    OPORTUNIDADE ||..o{ AVALIACAO : "avaliada"
    RODADA ||..o{ AVALIACAO : "registra"
```

</details>

### Condições, requisitos e assuntos para análise

![Condições, requisitos e assuntos para análise](diagramas/fase1-requisitos.png)

<details>
<summary>Diagrama em Mermaid, incluído neste plano</summary>

```mermaid
erDiagram
    direction LR
    REVISAO_ANUNCIO {
        int id PK
        int oportunidade_id FK
        int observacao_principal_id FK
        text observada_em___publicada_em
        text titulo___empresa_declarada
        text modalidade___vinculo___jornada
        text sobreposicao_fuso___prazo
        text situacao_anuncio___resumo
        text hash_conteudo
    }
    RESTRICAO_GEOGRAFICA {
        int id PK
        int revisao_id FK
        int observacao_fonte_id FK
        text regra___abrangencia___pais_iso
        text regiao___texto_fonte
        text hash_declaracao
    }
    REMUNERACAO {
        int id PK
        int revisao_id FK
        int observacao_fonte_id FK
        text moeda___periodicidade
        text minimo___maximo___natureza
        text texto_fonte
        text hash_declaracao
    }
    GRUPO_REQUISITO {
        int id PK
        int revisao_id FK
        text ordem___operador___importancia
        text hash_conteudo
    }
    REQUISITO {
        int id PK
        int grupo_id FK
        int observacao_fonte_id FK
        text ordem___categoria___enunciado
        text hash_conteudo
    }
    TEMA {
        int id PK
        text codigo UK
        text nome___categoria
    }
    REQUISITO_TEMA {
        int requisito_id PK, FK
        int tema_id PK, FK
        text criterio_classificacao
    }
    OPORTUNIDADE {
        int id PK
    }
    OBSERVACAO_FONTE {
        int id PK
    }
    OPORTUNIDADE ||..o{ REVISAO_ANUNCIO : "versionada"
    OBSERVACAO_FONTE ||..o{ REVISAO_ANUNCIO : "declara"
    REVISAO_ANUNCIO ||..o{ RESTRICAO_GEOGRAFICA : "restringe"
    OBSERVACAO_FONTE ||..o{ RESTRICAO_GEOGRAFICA : "origem"
    REVISAO_ANUNCIO ||..o{ REMUNERACAO : "oferece"
    OBSERVACAO_FONTE ||..o{ REMUNERACAO : "origem"
    REVISAO_ANUNCIO ||..o{ GRUPO_REQUISITO : "exige"
    GRUPO_REQUISITO ||..|{ REQUISITO : "agrupa"
    OBSERVACAO_FONTE ||..o{ REQUISITO : "origem"
    REQUISITO ||--o{ REQUISITO_TEMA : "classificado"
    TEMA ||--o{ REQUISITO_TEMA : "normaliza"
```

</details>

### Resultados, evidências e sugestões de melhoria

![Resultados, evidências e sugestões de melhoria](diagramas/fase1-avaliacoes.png)

<details>
<summary>Diagrama em Mermaid, incluído neste plano</summary>

```mermaid
erDiagram
    direction LR
    AVALIACAO {
        int id PK
        text chave_avaliacao___versao
        text hash_conteudo
        int oportunidade_id FK
        int revisao_id FK
        int rodada_id____avaliada_em FK
        text estado___elegibilidade
        text prioridade___confianca
        text justificativa___proximo_passo
    }
    RESULTADO_REQUISITO {
        int id PK
        int avaliacao_id FK
        int requisito_id FK
        text conclusao___fundamentacao
        text lacuna_ou_desconhecido
    }
    EVIDENCIA {
        int id PK
        int observacao_fonte_id FK
        text tipo___descricao_observada
        text trecho_relevante___limites
        text arquivo_citado___sha_tipo___sha
        text intervalo_linhas
        text hash_conteudo
    }
    AVALIACAO_EVIDENCIA {
        int avaliacao_id PK, FK
        int evidencia_id PK, FK
        text papel___justificativa
    }
    RESULTADO_EVIDENCIA {
        int resultado_id PK, FK
        int evidencia_id PK, FK
        text papel___justificativa
    }
    SUGESTAO_MELHORIA {
        int id PK
        text chave_sugestao___versao
        int rodada_id FK
        int avaliacao_id FK
        int resultado_requisito_id FK
        int tema_id FK
        text tipo___acao_sugerida
        text motivo___prioridade
        text hash_conteudo
    }
    RELATORIO_SUGESTAO {
        int relatorio_id PK, FK
        int sugestao_id PK, FK
        text ordem___contexto_apresentacao
    }
    REQUISITO {
        int id PK
    }
    OBSERVACAO_FONTE {
        int id PK
    }
    TEMA {
        int id PK
    }
    RODADA {
        int id PK
    }
    RELATORIO {
        int id PK
    }
    RODADA ||..o{ RELATORIO : "origina"
    RODADA ||..o{ OBSERVACAO_FONTE : "contextualiza"
    OBSERVACAO_FONTE ||..o{ REQUISITO : "origem"
    RODADA ||..o{ AVALIACAO : "registra"
    AVALIACAO ||..o{ RESULTADO_REQUISITO : "detalha"
    REQUISITO ||..o{ RESULTADO_REQUISITO : "avaliado"
    OBSERVACAO_FONTE ||..o{ EVIDENCIA : "fundamenta"
    AVALIACAO ||--o{ AVALIACAO_EVIDENCIA : "sustentada"
    EVIDENCIA ||--o{ AVALIACAO_EVIDENCIA : "apoia"
    RESULTADO_REQUISITO ||--o{ RESULTADO_EVIDENCIA : "sustentado"
    EVIDENCIA ||--o{ RESULTADO_EVIDENCIA : "apoia"
    RODADA ||..o{ SUGESTAO_MELHORIA : "contextualiza"
    AVALIACAO |o..o{ SUGESTAO_MELHORIA : "motiva"
    RESULTADO_REQUISITO |o..o{ SUGESTAO_MELHORIA : "origina"
    TEMA |o..o{ SUGESTAO_MELHORIA : "classifica"
    RELATORIO ||..o{ RELATORIO_SUGESTAO : "apresenta"
    SUGESTAO_MELHORIA ||..o{ RELATORIO_SUGESTAO : "reutilizada"
```

</details>

### Migração do recorte de relatórios

![Migração do recorte de relatórios](diagramas/fase1-importacao.png)

<details>
<summary>Diagrama em Mermaid, incluído neste plano</summary>

```mermaid
erDiagram
    direction LR
    LOTE_IMPORTACAO {
        int id PK
        text iniciado_em___finalizado_em
        text versao_importador___estado
        text recorte_importado___conclusao
    }
    ITEM_IMPORTACAO {
        int id PK
        int lote_id FK
        text caminho_original___sha256
        text secoes_incluidas___formato_detectado
        text estado___resultado_assimilacao
        text validado_em___descarte_liberado_em
    }
    DIVERGENCIA_IMPORTACAO {
        int id PK
        text chave_divergencia UK
        int lote_id FK
        int oportunidade_id FK
        int rodada_id FK
        text tipo___descricao___estado
        text decisao___resolvida_em
    }
    DECLARACAO_DIVERGENTE {
        int id PK
        text chave_declaracao UK
        int divergencia_id FK
        int item_importacao_id FK
        text localizador_origem___declaracao
    }
    OPORTUNIDADE {
        int id PK
    }
    RODADA {
        int id PK
    }
    LOTE_IMPORTACAO ||..o{ ITEM_IMPORTACAO : "assimila"
    LOTE_IMPORTACAO ||..o{ DIVERGENCIA_IMPORTACAO : "identifica"
    DIVERGENCIA_IMPORTACAO ||..|{ DECLARACAO_DIVERGENTE : "preserva min_2"
    ITEM_IMPORTACAO ||..o{ DECLARACAO_DIVERGENTE : "declara"
    OPORTUNIDADE |o..o{ DIVERGENCIA_IMPORTACAO : "alvo"
    RODADA |o..o{ DIVERGENCIA_IMPORTACAO : "alvo"
```

</details>

**Participação é diferente de destaque.** Toda oportunidade retida no relatório deve poder ser representada, inclusive pendentes. Uma oportunidade apenas mencionada fica distinguível. Os destaques são uma seleção ordenada dessa relação.

**Assuntos são classificações do relatório.** Termos como Python, RAG ou comunicação servem para agrupar exigências das vagas e dicas. Eles não geram um cadastro de conhecimentos ou níveis de domínio do usuário.

**Resultados de seleção fora do escopo.** A decisão do usuário é armazenar somente os resultados da busca e das avaliações. Os registros existentes de candidaturas e retornos permanecem preservados; não haverá entidades de processo seletivo nem ingestão desses fatos nesta fase.

## Ingestão incremental sem duplicações

**Regra acordada nesta revisão.** Repetir a mesma entrada é uma operação sem alteração: a carga reaproveita os registros existentes. Duplicações não são armazenadas como itens nem utilizadas como uma métrica da busca.

| Entrada recebida | Comportamento exigido |
|---|---|
| Mesma vaga, mesmo relatório e mesmo conteúdo | Reutilizar os mesmos IDs; nenhuma nova linha de negócio. |
| Mesma vaga descoberta em outra fonte | Acrescentar somente fonte/observação/vínculo que ainda não existir. |
| Mesma vaga em outro relatório | Criar somente a participação histórica no novo relatório; a vaga continua única. |
| Mesmo anúncio sem mudança substantiva | Reutilizar a revisão, inclusive se o arquivo mudou de nome ou formatação. |
| Condições/requisitos efetivamente alterados | Manter a vaga e criar uma nova revisão, preservando a anterior. |
| Avaliação/dica apenas reapresentada | Reutilizar a avaliação/dica; para reapresentar uma dica, acrescentar somente o vínculo relatorio_sugestao. |
| Análise realmente nova ou correção explícita | Registrar contexto/versão apropriados; não deduzir identidade só pela igualdade do texto. |
| Identidade insuficiente ou contraditória | Não criar/fundir uma vaga por semelhança; deixar a entrada pendente de identificação. |

Os identificadores confirmados de LinkedIn, ATS e do legado apontam diretamente para uma única oportunidade. Foram retirados o apontador de ficha duplicada e os contadores analíticos de duplicações/aparições redundantes.

A proteção será feita em duas camadas: resolução das identidades e comparação do conteúdo normalizado na carga; PKs/UNIQUEs, transações e recibo de operação no banco. Hash de arquivo não é identidade da vaga. Parser novo, caminho diferente e data técnica de ingestão não criam versões de domínio automaticamente.

O contrato inclui testes de reimportação, arquivos copiados/renomeados, formatação, campos opcionais nulos, concorrência e retentativa após resposta perdida. A ingestão ainda não foi implementada; sua robustez só poderá ser afirmada após esses testes.

## Análises que o armazenamento deve permitir

| Pergunta | Unidade e recorte propostos |
|---|---|
| Quantas oportunidades novas foram avaliadas? | Novas com avaliação completa ÷ novas registradas na rodada. Retomadas e pareceres preliminares em colunas separadas. |
| Quais fontes e tipos de busca geram oportunidades avaliáveis? | Oportunidades únicas e avaliações por origem, mantendo separados e-mail amplo e busca ativa internacional/remota. |
| Quais requisitos aparecem com maior frequência? | Oportunidades distintas com descrição disponível; separar essenciais, desejáveis e grupos de alternativas. |
| Quais requisitos ficam desconhecidos ou parcialmente demonstrados? | Pareamentos efetivamente realizados, com data/contexto e distinção entre ausência de evidência e incompatibilidade comprovada. |
| Quais dicas de melhoria se repetem? | Sugestões por tipo e assunto, distinguindo desenvolver/praticar, apresentar evidência, verificar informação e ajustar a busca. |
| Como variam condições, elegibilidade, prioridade e confiança? | Condições/avaliações disponíveis por recorte comparável, com quantidades desconhecidas explícitas e remunerações separadas por moeda/periodicidade. |

Um exemplo real de 13/12: 17 oportunidades novas e oito avaliações completas, sendo seis das novas e duas retomadas. A cobertura das novas é **6/17**, não 8/17. A base deve permitir reproduzir essa distinção.

A cobertura nominal do relatório pode ser parcial, mesmo quando seu texto publica uma contagem total. Nesse caso, armazenar a contagem declarada e marcar a incompletude dos participantes; não criar linhas fictícias para fechar o total. Os percentuais descrevem o acervo pesquisado, não todo o mercado de trabalho.

Como proposta técnica, visões SQL podem expor esses recortes para a CLI e para scripts próprios. Não há dashboard ou interface gráfica nesta fase.

## Implementação e validação propostas

O [plano detalhado de implementação](implementacao-fase1.md) define entregas, dependências, contrato do CRUD e verificações de cada etapa.

| Etapa | Entrega | Como verificar |
|---|---|---|
| 1 | Contrato físico e casos de aceitação | Campos, estados, histórico e casos reais representados sem dados inventados. |
| 2 | Banco versionado e conexões | Integridade, rollback de falhas, migrações repetíveis e restauração de backup. |
| 3 | CLI de CRUD e percurso completo | Gravar e consultar rodada, participantes, requisitos, avaliações, evidências e dicas numa operação consistente. |
| 4 | Visões analíticas | Reproduzir 6/17 e os demais recortes, distinguindo fontes, retomadas, desconhecidos e cobertura parcial. |
| 5 | Importação do legado em homologação | Assimilação rastreável, reimportação sem duplicatas e divergências preservadas. |
| 6 | Base operacional e documentação | Banco em E:\Bancos validado, backup restaurável e exemplos prontos para usuário e agente. |
| 7 | Transição e descarte elegível | Após a reescrita dos schedulers pelo usuário, confirmar uma gravação real e reconciliar alterações no legado. |

**Primeira entrega útil.** Um relatório completo poderá ser gravado e lido pelo CRUD e pelas consultas SQL antes da importação ampla. As etapas 1 a 6 entregam o armazenamento; a etapa 7 depende da integração que o usuário fará nos schedulers.

**Tecnologia proposta.** Python 3.13 e biblioteca padrão, com SQLite, CLI de dados, ferramentas separadas de manutenção e testes de integração em bases isoladas. O ambiente já foi verificado em leitura; nenhum framework ou servidor é necessário para essa proposta.

## Migração e descarte limitados à fase 1

1. Inventariar relatórios e localizar as informações correspondentes nas fichas e coletas existentes.
2. Importar os dados estruturáveis, as narrativas de conclusão e as citações relevantes, preservando a data/contexto e os IDs de origem.
3. Registrar termos/classificações e sugestões somente quando documentados ou explicitamente revisados; não gerar dicas retroativas como se fossem originais.
4. Preservar divergências e pendências da importação; não escolher silenciosamente o último texto.
5. Validar identidades, vínculos, contagens, denominadores, resultados históricos e repetição da importação.
6. Liberar descarte apenas de arquivos de relatório/dados cujo conteúdo pertinente esteja assimilado e cujas dependências operacionais tenham sido tratadas. Arquivos mistos com registros de candidatura ou outro conteúdo fora do recorte permanecem até seu tratamento específico. PDFs e dados da fase 2 permanecem intactos.

O banco será a fonte dos novos relatórios quando a transição estiver definida. Durante o planejamento, somente os documentos e diagramas do plano são editados.

## Schedulers e integração

A inspeção de 13/12 confirmou três agendamentos locais: e-mail (`c5a5c8d9-8272-45fc-9ec8-73a0de427d44`), busca ativa (`5fb09260-eb82-4fa6-aeb6-3875e64dc0bf`) e mapa GitHub (`cd40ea90-be9c-47da-af53-ff5813eca3a9`). Seus arquivos ficam em `C:\Users\amori\.codex\automations\<id>\automation.toml`.

Os prompts atuais referenciam `AGENTS.md`, `OPERACAO.md`, fluxos e caminhos de dados legados. A troca dos registros de relatório pelo CRUD precisa considerar essas dependências antes de retirar arquivos. O scheduler de referências pertence ao funcionamento atual e à discussão futura da fase 2; esta fase não o reestrutura.

O sistema de armazenamento pode ser preparado e validado antes dessa troca. Exemplos de chamadas do CRUD e instruções de uso ficarão no projeto; o usuário fará a reescrita dos schedulers. A retirada dos caminhos legados dependerá dessa integração, em vez de exigir uma data de corte durante o planejamento.

## Evidências e estado do plano

A [pesquisa do acervo](pesquisa-acervo.md) documenta as relações e divergências encontradas. As contagens antigas são referência da inspeção e deverão ser atualizadas no inventário final.

As etapas 1 a 6 foram implementadas em 14/12/2026: schema SQL, CLI CRUD, ingestão incremental e base operacional em `E:\Bancos\JobSearch\jobsearch.sqlite3`. A [validação da entrega](../docs/validacao-fase1.md) registra o acervo, os testes e as limitações de estruturação do legado. A etapa 7 continua pendente da integração dos schedulers.

## Revisão final

O plano e o modelo lógico permanecem como referência da implementação autorizada. O [guia de uso](../docs/uso.md) e o [contrato de ingestão](../docs/ingestao.md) descrevem as interfaces entregues.

O contrato proposto do CRUD restringe exclusão a registros sem dependentes, permite arquivamento e usa novas versões para preservar revisões/avaliações históricas. A CLI de dados continua fazendo somente CRUD; migrações de schema, backup e importação são manutenção separada.

Dados legados ambíguos serão registrados como divergências, com os valores e suas origens. A importação não depende de decidir antecipadamente qual declaração vence; consultas precisam mostrar a pendência quando ela afetar o resultado. Essa é uma regra da proposta de migração, não autorização para resolver conflitos por suposição.

O usuário aprovou explicitamente a implementação da fase 1 em 14/12/2026, com ingestão incremental sem duplicações, banco em E:\Bancos e preservação dos PDFs e schedulers. A execução segue as etapas 1 a 6; transição e descarte continuam condicionados à integração posterior.
