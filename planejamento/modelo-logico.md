# Modelo lógico — fase 1: relatórios de busca

Proposta revisada em 14/12/2026 para o [plano do JobSearch](sistema-jobsearch.md). O objetivo desta fase é armazenar os relatórios e os dados que permitem analisar a busca. O desenho amplo anterior foi substituído pelo recorte abaixo.

Implementação da fase 1 entregue em 14/12/2026. As 27 tabelas estão nas migrações SQL; o [schema físico](../docs/schema.md) detalha as colunas e a [validação](../docs/validacao-fase1.md) registra o resultado da carga.

## Escopo e leitura dos diagramas

O modelo possui **27 tabelas em quatro vistas**. A CLI fará somente CRUD; a coleta, a análise e os fluxos permanecem no Codex. A base SQLite ficará em `E:\Bancos`, separada do código versionado.

PDFs, currículos, histórico escolar, cursos e inventário GitHub estão fora desta fase, tanto para ingestão quanto para descarte. Citações de GitHub já presentes nos relatórios podem ser evidências com data, caminho, SHA e alcance, sem mapear conhecimentos.

[Abra os quatro diagramas ampliáveis](modelo-logico.html). PK = chave primária; FK = chave estrangeira; UK = chave única. `1` é exatamente um; `0..1`, opcional; `0..N`, zero ou muitos; `1..N`, um ou muitos. No caso de declarações divergentes, o mínimo de duas é anotado na regra. Tabelas cinzas nas imagens são referências à mesma tabela de outra vista.

Atributos separados por barra são colunas distintas agrupadas visualmente. Os desenhos apresentam campos lógicos; tipos, índices e demais detalhes físicos serão especificados nas migrações SQL após a revisão.

O [plano de implementação e validação](implementacao-fase1.md) descreve a ordem de construção, o contrato do CRUD e os testes que verificarão este modelo.

## Regras centrais do modelo

- **Uma oportunidade pode participar de muitos relatórios.** Origens distintas, participantes do relatório, avaliações e destaques são unidades diferentes. Entradas repetidas são ignoradas na carga e não formam uma métrica de negócio.
- **O denominador é explícito.** Item de relatório distingue considerado/apenas citado, novidade histórica, nível de informação e tratamento. A ausência de avaliação também é um dado.
- **Contagens históricas e atuais são separadas.** O relatório aponta para um resumo publicado; consultas atuais podem recalcular valores sem alterar o passado. Cobertura parcial dos participantes é declarada.
- **Requisitos e condições são versionados.** Avaliações antigas preservam a revisão considerada, incluindo alternativa de linguagens, fonte, salário e geografia daquela data.
- **Dicas são contextuais.** Sugestão é ação proposta, motivada por uma avaliação/resultado ou pela busca daquela rodada. Não é registro de capacidade pessoal, tarefa executada ou lacuna automaticamente comprovada.
- **Assuntos apoiam a análise.** `tema` normaliza assuntos citados nas vagas e dicas, com critério de classificação preservado; não é cadastro de conhecimentos.
- **Texto tem finalidade definida.** Conclusões, justificativas, trechos de evidência e sugestões continuam narrativos; condições, vínculos e dimensões analíticas possuem colunas e relações próprias.
- **Sem gestão de coleta nesta fase.** Rodada guarda contexto e resultados para análise; não agenda tarefas, percorre páginas, avança checkpoints nem atualiza o mapa GitHub.

## Convenções de integridade propostas

| Aspecto | Regra |
|---|---|
| Identidade | Uma oportunidade interna por identidade confirmada; todos os IDs externos/legados apontam diretamente para ela. Repetição de entrada reutiliza registros existentes. |
| Datas | Novos instantes em UTC, apresentação em America/Sao_Paulo; precisão legada preservada, sem horário inventado. |
| Ausência | Fatos desconhecidos ficam ausentes; desconhecido não é zero nem incompatibilidade. |
| Monetário | Valores exatos; moeda e periodicidade explícitas quando conhecidas; sem comparar faixas incompatíveis. |
| Referências | FKs concretas, chaves únicas e CHECKs no banco; referências compostas/triggers para preservar a mesma rodada, oportunidade ou revisão. |
| Concorrência | Transações curtas, versão para detectar atualização concorrente e CRUD em lote para grupos de registros dependentes. |
| Histórico | Nova revisão/avaliação/versão de relatório preserva a anterior. Arquivamento de registros; exclusão de pais referenciados restringida. |
| Proveniência | Registros assimilados têm `item_importacao_id` e `localizador_origem` opcionais; múltiplas fontes ficam nas relações de domínio. Campos comuns omitidos dos diagramas. |
| Tipagem física proposta | SQLite STRICT, FKs habilitadas por conexão e testes de integridade na migração; o banco ainda não foi criado. |

## Relatórios, participantes e oportunidades

![Relatórios, participantes e oportunidades](diagramas/fase1-relatorios.png)

[SVG ampliável](diagramas/fase1-relatorios.svg) · [Fonte Mermaid](diagramas/fase1-relatorios.mmd)

### `rodada`

Contexto datado da pesquisa que originou um ou mais relatórios. Tipo de busca e critérios permitem separar populações comparáveis.

**Campos lógicos:** `id PK`, `chave_origem UK`, `tipo_busca / iniciada_em / fim`, `janela_inicio / fim`, `criterios_aplicados / versao_criterios`, `cobertura_declarada / limites`.

**Integridade:** Janela ordenada; cobertura parcial explícita. Não executa coleta nem substitui checkpoints ou schedulers. A chave de origem da rodada é estável e obrigatória; data/janela isoladas não identificam a rodada.

### `resumo_rodada`

Contagens históricas declaradas no relatório ou nas fontes de sua migração.

**Campos lógicos:** `id PK`, `rodada_id FK`, `versao / hash_conteudo`, `origem_declaracao / universo_referencia`, `mensagens_lidas / oportunidades_distintas`, `novas / retomadas`, `avaliacoes_completas / preliminares`, `pendentes / fontes_inacessiveis`.

**Integridade:** UNIQUE(rodada_id, versao); números não negativos quando conhecidos; ausência é NULL; valores declarados preservados, separados do cálculo atual. UNIQUE(rodada_id, hash_conteudo); resumo idêntico é reutilizado. Repetições descartadas não constituem métrica analítica.

### `relatorio`

Relatório armazenado no banco, com narrativa complementar e indicação de quão completa é a relação nominal de oportunidades.

**Campos lógicos:** `id PK`, `rodada_id FK`, `resumo_rodada_id FK opcional`, `versao / produzido_em / titulo`, `hash_conteudo`, `sintese / conclusoes / limitacoes`, `cobertura_participantes`.

**Integridade:** UNIQUE(rodada_id, versao); resumo pertence à mesma rodada; cobertura de participantes = completa/parcial/desconhecida; nova versão preserva a anterior. UNIQUE(rodada_id, hash_conteudo); o mesmo conteúdo reutiliza a versão existente.

### `item_relatorio`

Participação da oportunidade no relatório, incluindo pendentes e apenas citadas, com destaque quando existir.

**Campos lógicos:** `relatorio_id PK FK`, `oportunidade_id PK FK`, `revisao_id FK opcional`, `avaliacao_id FK opcional`, `participacao / nova_na_rodada`, `nivel_informacao / tratamento`, `grupo_destaque / ordem opcional`, `justificativa`.

**Integridade:** Uma linha por oportunidade/relatório; avaliação da mesma oportunidade; novidade histórica pode ser desconhecida; menção não entra automaticamente no denominador; ordem de destaque única por relatório. Revisão da mesma oportunidade; quando item e avaliação têm revisão conhecida, elas coincidem. Ausência de revisão na avaliação legada não é preenchida por inferência.

### `fonte`

Identidade de mensagem, anúncio, documentação ou código citado. Somente metadados e informação pertinente do relatório.

**Campos lógicos:** `id PK`, `tipo / provedor`, `chave_normalizada UK`, `url_citavel`, `escopo_identificacao`.

**Integridade:** Chave única por escopo; links normalizados e citáveis; sem corpo integral de e-mail, credenciais ou conteúdo de PDFs.

### `observacao_fonte`

Registro da consulta que fundamentou o relatório, com data, resultado de acesso e extensão do que foi consultado.

**Campos lógicos:** `id PK`, `chave_observacao`, `fonte_id FK`, `rodada_id FK`, `observada_em / resultado_acesso`, `tipo_inspecao / alcance`, `informacao_relevante`.

**Integridade:** Separar descrição específica, índice, alerta, redirecionamento e falha; não afirmar leitura/execução além do observado. UNIQUE(fonte_id, rodada_id, chave_observacao); a chave é obrigatória e estável na reingestão. Uma consulta efetivamente nova tem sua própria chave, sem recriar a vaga/revisão.

### `oportunidade`

Identidade estável de vaga, banco de talentos ou abordagem sem anúncio específico, independente de quantos relatórios a citam.

**Campos lógicos:** `id PK`, `tipo / criada_em`, `arquivada_em`.

**Integridade:** Todos os identificadores externos e legados confirmados apontam diretamente para uma única oportunidade. Não criar fichas de duplicata nem cadeias de aliases. Tipo distingue banco de talentos de vaga.

### `identificador_oportunidade`

Identificadores ATS/LinkedIn e IDs legados confirmados da mesma oportunidade.

**Campos lógicos:** `id PK`, `oportunidade_id FK`, `provedor / escopo / valor`, `confirmado_em`.

**Integridade:** UNIQUE(provedor, escopo, valor); message_id não identifica uma vaga quando a mensagem contém vários anúncios; sem fusão por título semelhante.

### `ocorrencia_oportunidade`

Vínculo único da oportunidade à fonte observada na rodada, preservando sua origem ou validação.

**Campos lógicos:** `id PK`, `oportunidade_id FK`, `observacao_fonte_id FK`, `titulo_no_alerta / local_no_alerta`, `papel_na_rodada`.

**Integridade:** UNIQUE(oportunidade_id, observacao_fonte_id); repetição do vínculo é no-op. Papel = descoberta/validação/ambas/desconhecido. Nova fonte acrescenta vínculo à mesma vaga; estatísticas de origem usam apenas descoberta/ambas.

<details>
<summary>Fonte do diagrama em Mermaid</summary>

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

## Condições, requisitos e assuntos para análise

![Condições, requisitos e assuntos para análise](diagramas/fase1-requisitos.png)

[SVG ampliável](diagramas/fase1-requisitos.svg) · [Fonte Mermaid](diagramas/fase1-requisitos.mmd)

### `revisao_anuncio`

Versão das condições do anúncio consideradas numa avaliação.

**Campos lógicos:** `id PK`, `oportunidade_id FK`, `observacao_principal_id FK`, `observada_em / publicada_em`, `titulo / empresa_declarada`, `modalidade / vinculo / jornada`, `sobreposicao_fuso / prazo`, `situacao_anuncio / resumo`, `hash_conteudo`.

**Integridade:** Revisão utilizada por avaliação concluída é preservada; mudança cria nova revisão; data observada não vira data de publicação; condições ausentes continuam desconhecidas. UNIQUE(oportunidade_id, hash_conteudo); mesmos fatos substantivos reutilizam a revisão. Data de importação e nova fonte não criam revisão.

### `restricao_geografica`

Inclusões e exclusões geográficas declaradas, mantendo a origem da afirmação.

**Campos lógicos:** `id PK`, `revisao_id FK`, `observacao_fonte_id FK`, `regra / abrangencia / pais_iso`, `regiao / texto_fonte`, `hash_declaracao`.

**Integridade:** Fonte específica preservada; LATAM, mundial e Brasil não são equivalentes; não inferir elegibilidade pessoal. UNIQUE(revisao_id, observacao_fonte_id, hash_declaracao); reprocessar declaração idêntica da mesma origem não cria linha.

### `remuneracao`

Declarações salariais versionadas e atribuídas, inclusive divergência entre anúncio e alerta.

**Campos lógicos:** `id PK`, `revisao_id FK`, `observacao_fonte_id FK`, `moeda / periodicidade`, `minimo / maximo / natureza`, `texto_fonte`, `hash_declaracao`.

**Integridade:** Valores exatos, mínimo <= máximo; comparação somente entre moeda e periodicidade comparáveis; desconhecido não é zero. UNIQUE(revisao_id, observacao_fonte_id, hash_declaracao); reprocessar declaração idêntica da mesma origem não cria linha.

### `grupo_requisito`

Requisitos cumulativos ou alternativos daquela revisão.

**Campos lógicos:** `id PK`, `revisao_id FK`, `ordem / operador / importancia`, `hash_conteudo`.

**Integridade:** Operador todos/qualquer/indeterminado; essencial/desejável/não informado; Python OU Java forma um grupo de alternativas. UNIQUE(revisao_id, hash_conteudo), incluindo operador/importância; repetição idêntica do grupo é ignorada.

### `requisito`

Exigência individual do anúncio, com redação original e categoria para análise.

**Campos lógicos:** `id PK`, `grupo_id FK`, `observacao_fonte_id FK`, `ordem / categoria / enunciado`, `hash_conteudo`.

**Integridade:** Ordem única no grupo; origem explícita; não vira atributo de conhecimento do usuário. UNIQUE(grupo_id, hash_conteudo); conteúdo repetido no mesmo grupo reutiliza o requisito.

### `tema`

Vocabulário leve dos assuntos presentes nos requisitos e sugestões, como Python, testes ou comunicação.

**Campos lógicos:** `id PK`, `codigo UK`, `nome / categoria`.

**Integridade:** Identifica assunto do relatório; não atribui domínio pessoal. Sem hierarquia de competências ou avaliação de senioridade.

### `requisito_tema`

Assuntos normalizados de um requisito para agrupar redações semelhantes em análises.

**Campos lógicos:** `requisito_id PK FK`, `tema_id PK FK`, `criterio_classificacao`.

**Integridade:** Par único; preservar texto original e critério da classificação; não classificar por inferência irreversível.

<details>
<summary>Fonte do diagrama em Mermaid</summary>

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

## Resultados, evidências e sugestões de melhoria

![Resultados, evidências e sugestões de melhoria](diagramas/fase1-avaliacoes.png)

[SVG ampliável](diagramas/fase1-avaliacoes.svg) · [Fonte Mermaid](diagramas/fase1-avaliacoes.mmd)

### `avaliacao`

Resultado datado da análise de uma oportunidade no contexto da rodada.

**Campos lógicos:** `id PK`, `chave_avaliacao / versao`, `hash_conteudo`, `oportunidade_id FK`, `revisao_id FK opcional`, `rodada_id FK / avaliada_em`, `estado / elegibilidade`, `prioridade / confianca`, `justificativa / proximo_passo`.

**Integridade:** Revisão da mesma oportunidade; distinguir completa, preliminar e inconclusiva; nova avaliação preserva a anterior; sem perfil pessoal permanente. Chave estável da análise e versão distinguem reapresentação de análise nova. Conteúdo igual da mesma análise reutiliza a versão; mudança substantiva exige nova versão explícita. Texto igual em análises efetivamente distintas não prova repetição. UNIQUE(chave_avaliacao, versao) e UNIQUE(chave_avaliacao, hash_conteudo).

### `resultado_requisito`

Resultado do pareamento de um requisito da revisão avaliada.

**Campos lógicos:** `id PK`, `avaliacao_id FK`, `requisito_id FK`, `conclusao / fundamentacao`, `lacuna_ou_desconhecido`.

**Integridade:** UNIQUE(avaliacao_id, requisito_id); mesma revisão; suporte, parcial, desconhecido e incompatibilidade comprovada separados; falta de evidência não prova incapacidade.

### `evidencia`

Citação e conteúdo pertinente que sustentam a avaliação. Referências GitHub já usadas nos relatórios ficam como evidência.

**Campos lógicos:** `id PK`, `observacao_fonte_id FK`, `tipo / descricao_observada`, `trecho_relevante / limites`, `arquivo_citado / sha_tipo / sha`, `intervalo_linhas opcional`, `hash_conteudo`.

**Integridade:** Dado observado separado da interpretação; caminho/SHA não cria inventário de repositórios; teste inspecionado não é teste executado. UNIQUE(observacao_fonte_id, hash_conteudo); evidência idêntica da mesma observação é reutilizada.

### `avaliacao_evidencia`

Evidência geral de uma avaliação, inclusive quando o material antigo não identifica pareamento por requisito.

**Campos lógicos:** `avaliacao_id PK FK`, `evidencia_id PK FK`, `papel / justificativa`.

**Integridade:** Par único; não distribuir evidência automaticamente por todos os requisitos.

### `resultado_evidencia`

Várias evidências por resultado de requisito e reúso da mesma evidência em várias avaliações.

**Campos lógicos:** `resultado_id PK FK`, `evidencia_id PK FK`, `papel / justificativa`.

**Integridade:** Par único; papel suporte/contraponto/limitação; não exige duplicação do vínculo geral.

### `sugestao_melhoria`

Dica contextual para desenvolver/praticar, apresentar evidência, verificar informação ou ajustar a busca.

**Campos lógicos:** `id PK`, `chave_sugestao / versao`, `rodada_id FK`, `avaliacao_id FK opcional`, `resultado_requisito_id FK opcional`, `tema_id FK opcional`, `tipo / acao_sugerida`, `motivo / prioridade`, `hash_conteudo`.

**Integridade:** Avaliação e resultado pertencem à mesma rodada/avaliação quando presentes; sugestão não é conhecimento atribuído, tarefa executada nem recomendação obrigatória em toda avaliação. Unicidade pelo contexto e conteúdo normalizado, inclusive com avaliação/tema opcionais ausentes. Repetir dica no mesmo contexto não cria linha. A chave da sugestão em seu contexto é estável e obrigatória, independentemente do texto; UNIQUE(chave_sugestao, versao) e UNIQUE(chave_sugestao, hash_conteudo). O hash descreve somente o conteúdo de uma versão: alteração substantiva da mesma sugestão cria nova versão sob a mesma chave. Reapresentação em outro relatório usa relatorio_sugestao, sem recriar a dica.

### `relatorio_sugestao`

Associa uma sugestão existente aos relatórios em que foi apresentada, inclusive reapresentações.

**Campos lógicos:** `relatorio_id PK FK`, `sugestao_id PK FK`, `ordem / contexto_apresentacao`.

**Integridade:** Par único; repetir associação é no-op. A origem da dica permanece no seu contexto original; uma nova apresentação não implica nova sugestão.

<details>
<summary>Fonte do diagrama em Mermaid</summary>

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

## Migração do recorte de relatórios

![Migração do recorte de relatórios](diagramas/fase1-importacao.png)

[SVG ampliável](diagramas/fase1-importacao.svg) · [Fonte Mermaid](diagramas/fase1-importacao.mmd)

### `lote_importacao`

Lote de migração somente do conteúdo de relatórios e dados relacionados da fase 1.

**Campos lógicos:** `id PK`, `iniciado_em / finalizado_em`, `versao_importador / estado`, `recorte_importado / conclusao`.

**Integridade:** Lista explícita do recorte; PDFs, cursos, histórico escolar e inventário GitHub fora do lote.

### `item_importacao`

Manifesto dos arquivos/seções usados, com correspondência aos registros assimilados.

**Campos lógicos:** `id PK`, `lote_id FK`, `caminho_original / sha256`, `secoes_incluidas / formato_detectado`, `estado / resultado_assimilacao`, `validado_em / descarte_liberado_em`.

**Integridade:** Conteúdo misto fora do escopo impede descartar o arquivo inteiro. Caminho e hash não substituem a assimilação da informação.

### `divergencia_importacao`

Conflito entre informações do legado que afete a análise histórica.

**Campos lógicos:** `id PK`, `chave_divergencia UK`, `lote_id FK`, `oportunidade_id FK opcional`, `rodada_id FK opcional`, `tipo / descricao / estado`, `decisao / resolvida_em`.

**Integridade:** Alvo em oportunidade ou rodada quando conhecido; decisão explícita, sem regra de último texto vence. Chave lógica obrigatória da divergência, independente do lote, impede recriar o mesmo conflito em reimportações.

### `declaracao_divergente`

Cada declaração incompatível, com o trecho e a localização necessários para analisar o conflito após a migração.

**Campos lógicos:** `id PK`, `chave_declaracao UK`, `divergencia_id FK`, `item_importacao_id FK`, `localizador_origem / declaracao`.

**Integridade:** Origem de cada valor preservada; não inventar conclusão nem apagar divergência para fechar contagem. Chave lógica obrigatória da declaração ignora cópia/caminho incidental do arquivo.

<details>
<summary>Fonte do diagrama em Mermaid</summary>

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

## Relações que atravessam as vistas

Além das relações mostradas em cada vista, as FKs abaixo conectam os domínios. A repetição de uma tabela num desenho não cria outra tabela.

| Tabela referenciada | Tabela dependente | Papel |
|---|---|---|
| `avaliacao` (0..1) | `item_relatorio` (0..N) | apresentada |
| `revisao_anuncio` (0..1) | `item_relatorio` (0..N) | versão apresentada |
| `oportunidade` (1) | `revisao_anuncio` (0..N) | versionada |
| `observacao_fonte` (1) | `revisao_anuncio` (0..N) | declara |
| `observacao_fonte` (1) | `restricao_geografica` (0..N) | origem |
| `observacao_fonte` (1) | `remuneracao` (0..N) | origem |
| `observacao_fonte` (1) | `requisito` (0..N) | origem |
| `oportunidade` (1) | `avaliacao` (0..N) | avaliada |
| `revisao_anuncio` (0..1) | `avaliacao` (0..N) | contextualiza |
| `rodada` (1) | `avaliacao` (0..N) | registra |
| `requisito` (1) | `resultado_requisito` (0..N) | avaliado |
| `observacao_fonte` (1) | `evidencia` (0..N) | fundamenta |
| `rodada` (1) | `sugestao_melhoria` (0..N) | contextualiza |
| `tema` (0..1) | `sugestao_melhoria` (0..N) | classifica |
| `relatorio` (1) | `relatorio_sugestao` (0..N) | apresenta |
| `oportunidade` (0..1) | `divergencia_importacao` (0..N) | alvo |
| `rodada` (0..1) | `divergencia_importacao` (0..N) | alvo |

## Ingestão incremental sem duplicações

Repetição idêntica é **no-op**: retorna os registros já existentes, sem criar outra vaga, requisito, avaliação, dica ou participação. A carga acrescenta somente informação ou vínculos novos. Duplicatas descartadas não são uma dimensão das análises.

| Objeto | Identidade e tratamento |
|---|---|
| Oportunidade | Resolver primeiro IDs confirmados por provedor/escopo/valor. Todos apontam para uma vaga interna. Título/empresa semelhantes não autorizam fusão. |
| Rodada | Chave de origem estável obrigatória. Data, janela e nome do arquivo não bastam isoladamente. |
| Relatório/resumo | Mesma rodada e mesmo conteúdo normalizado reutilizam a versão. Conteúdo relevante alterado gera versão nova. |
| Revisão do anúncio | Mesma vaga e mesmos fatos/requisitos reutilizam a revisão. Fonte adicional e instante de importação não são mudança do anúncio. |
| Requisito e grupo | Unicidade no contexto da revisão/grupo e conteúdo declarado; repetir item do mesmo grupo não cria requisito. |
| Avaliação | Chave da análise e contexto preservados. Reapresentação reutiliza o ID; análise efetivamente nova é identificada como nova, sem usar apenas igualdade do texto. Dicas reapresentadas usam a associação relatorio_sugestao. |
| Sugestão | Mesmo contexto, tipo e conteúdo normalizado reutilizam a dica; índices precisam cobrir campos opcionais ausentes. |
| Associações | Identificador, participante, requisito–tema e vínculos de evidência têm chaves únicas. Repetir par é no-op. |

O hash do arquivo serve ao inventário de importação. O hash de domínio considera somente conteúdo normalizado pertinente e referências estáveis: mudança de caminho, CRLF/LF, ordem de chaves JSON e timestamps técnicos de ingestão não criam novas versões. Datas de fatos e diferenças substantivas são preservadas.

A versão do parser é proveniência. Atualizá-la reprocessa e reconcilia os mesmos IDs; não cria versões de domínio automaticamente. Uma correção de extração é identificada como correção e não como mudança real da vaga.

Unicidade precisa estar no banco, inclusive em concorrência. Para chaves com campos opcionais, usar índices parciais/de expressão ou chave de contexto obrigatória; um UNIQUE comum com NULL não basta. A operação e seu recibo técnico confirmam na mesma transação. Mesma chave de operação com outro conteúdo é conflito, e não uma repetição a ignorar.

A carga usa tratamento de conflito direcionado às chaves de identidade. Erros de campos/referências não podem desaparecer em um IGNORE genérico. Evitar REPLACE que remova e recrie linhas referenciadas. [UPSERT](https://www.sqlite.org/lang_upsert.html), [restrições UNIQUE](https://www.sqlite.org/lang_createtable.html#unique_constraints).

Quando a identidade for insuficiente ou vários IDs confirmados apontarem para vagas diferentes, a entrada fica pendente de identificação/reconciliação, sem criar ou fundir uma vaga automaticamente. A proposta não promete reconhecer semanticamente vagas sem identificador confiável.

Uma vaga conhecida aparecer num relatório novo cria somente a participação naquele relatório. Uma consulta realmente nova pode registrar uma observação de validação e reutilizar vaga/revisão. Isso preserva fatos históricos distintos sem repetir a entidade principal.

## Contrato analítico

| Análise | Numerador/unidade | Denominador e condições |
|---|---|---|
| Cobertura das novas | Oportunidades novas com avaliação completa naquela rodada | Novas consideradas, com participantes conhecidos. Distinguir preliminares e cobertura nominal parcial. |
| Origem das oportunidades | Oportunidades únicas com vínculo de descoberta atribuído à origem | Contar papéis descoberta/ambas e apresentar origens desconhecidas. Fontes consultadas só para validação ficam fora dessa atribuição. Uma vaga pode ter várias origens; percentuais podem se sobrepor. |
| Elegibilidade/prioridade/confiança | Avaliação apresentada por oportunidade no relatório | Mostrar também oportunidades sem avaliação; para evolução, fixar contexto e data de corte. |
| Requisitos recorrentes | Oportunidades distintas por tema/requisito | Descrições disponíveis; separar essenciais, desejáveis e alternativas. Não contar Python OU Java como exigência cumulativa. |
| Desconhecidos e lacunas | Pareamentos realmente feitos por conclusão e tema | Não usar requisitos não avaliados como se fossem incompatíveis. Uma oportunidade conta uma vez por assunto quando esse for o recorte. |
| Sugestões recorrentes | Dicas por tipo e assunto, ou oportunidades afetadas | Distinguir quantidade de dicas de quantidade de oportunidades; preservar motivação e data. |
| Condições e remuneração | Oportunidades por condição/faixa observada | Separar moeda, periodicidade e contexto; exibir ausência de informação e fontes divergentes. |

**Exemplo de aceitação:** no relatório de e-mail de 13/12, 17 oportunidades novas, oito avaliações completas, seis dessas avaliações das novas e duas retomadas. Cobertura das novas = 6/17. Os destaques do relatório não são o universo completo. O item aponta para a revisão apresentada mesmo quando ainda não existe avaliação, permitindo consultar requisitos e condições dos participantes pendentes.

Oportunidade repetida em cinco relatórios conta como uma oportunidade no acervo, cinco participações históricas e tantas avaliações quantas realmente existirem. Uma visão de avaliações atuais deve selecionar uma avaliação por oportunidade/contexto/data de corte, sem apagar o histórico.

Na cobertura de avaliação da rodada, a avaliação precisa ter sido realizada na própria rodada. Reapresentar uma avaliação antiga não conta como avaliação nova. Quando a população nominal for parcial, o cálculo só é publicado como taxa da rodada se numerador e denominador estiverem explicitamente conhecidos e tiverem o mesmo universo; caso contrário, apresentar as contagens disponíveis e a limitação.

Um banco de talentos e uma vaga são tipos diferentes. E-mail amplo e busca ativa internacional/remota usam populações diferentes. A classificação de temas preserva texto e critério; categorias ainda não revisadas permanecem desconhecidas.

## Migração e preservação do recorte

- Incluir relatórios de busca e seus dados relacionados; fichas/JSONs podem complementar participantes e fontes, sem importar gestão de coleta.
- Guardar a narrativa relevante nas entidades adequadas; não armazenar todos os arquivos brutos como substituto do modelo.
- Se o relatório não nomeia todos os participantes, complementar com fontes existentes ou manter cobertura parcial e contagem declarada. Não fabricar participantes para fechar um número.
- Registrar conflitos e suas declarações, como avaliação divergente entre ficha e índice. Não alterar checkpoints legados nesta fase.
- Repetir importação sem criar novas oportunidades ou participações duplicadas; preservar IDs legados e o histórico de reavaliações.
- Validar consultas e denominadores antes de liberar descarte dos arquivos assimilados. Arquivos mistos com conteúdo fora desta fase continuam preservados.
- PDFs, currículo, cursos, histórico escolar e dados do inventário GitHub não são entradas nem alvos de descarte.

## Retornos de seleção fora do escopo

O usuário definiu que os resultados desta fase são os resultados da busca e das avaliações. O modelo de 27 tabelas não inclui eventos de candidatura, respostas, convites ou decisões de seleção.

Os registros existentes desses fatos permanecem preservados. Arquivos que misturem conteúdo da busca com acompanhamento de candidaturas não podem ser descartados integralmente só porque a parte da busca foi assimilada. Não calcular taxas de resposta, entrevista ou contratação a partir desta base da fase 1.

## Critérios de aceitação propostos

1. Consultar um relatório com todos os participantes conhecidos, condições, requisitos, avaliações e sugestões sem abrir o Markdown de origem.
2. Distinguir oportunidade, origem, participação, avaliação e destaque, reproduzindo o exemplo 6/17.
3. Consultar requisitos e sugestões por assunto, mantendo o texto e o contexto originais.
4. Recuperar avaliações antigas e condições do anúncio consideradas naquela data.
5. Exibir cobertura parcial e dados ausentes de forma explícita.
6. Impedir vínculos entre avaliação e requisito de revisões incompatíveis, duplicidade de identificadores e referências órfãs.
7. Reimportar o mesmo recorte sem duplicação, com relatório de informações assimiladas e pendências.
8. Preservar PDFs, dados da fase 2, controles e configurações dos schedulers.
