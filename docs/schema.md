# Schema físico — fase 1

A expansão acrescenta oito tabelas e uma FK de site na oportunidade. Consulte
[modelo de candidaturas](modelo-candidaturas.md); esta listagem registra o recorte
original de relatórios, que permanece preservado.

27 tabelas de domínio e duas tabelas técnicas. Migrações numeradas em `migrations/` são a definição executável: colunas STRICT, CHECKs, FKs, índices UNIQUE e triggers. O [modelo lógico e seus diagramas](../planejamento/modelo-logico.md) explicam as relações.

## Convenções

- `id` é a chave interna. Identificadores externos são únicos por provedor/escopo/valor e apontam diretamente para uma oportunidade.
- `row_version` começa em 1 e controla atualização/exclusão concorrente pela CLI. `criado_em` é gerado em UTC.
- `hash_conteudo`/`hash_declaracao` são SHA-256 da forma canônica. O importador inclui filhos no hash do agregado; `_conteudo` permite fornecer esse agregado no CRUD. Não forneça hashes arbitrários.
- `consolidado=1` sela snapshots e filhos. Conteúdo alterado recebe nova versão; relatórios antigos continuam apontando para seus registros originais.
- FKs usam RESTRICT. As relações de contexto são verificadas por triggers: revisão da mesma oportunidade; resultado da revisão avaliada; avaliação/participante compatíveis; resumo da mesma rodada; dica no contexto correto.
- `item_importacao_id` e `localizador_origem` preservam proveniência. Campos sem informação ficam NULL; enums completos estão nas migrações.
- Valores monetários são inteiros exatos com escala. Datas legadas mantêm precisão declarada. Texto narrativo conserva justificativas/limites que não têm classificação inequívoca.

## Visões analíticas

| Visão | Unidade e finalidade |
|---|---|
| `v_relatorio_participantes` | Participante por relatório, revisão e avaliação histórica. |
| `v_cobertura_novas` | Denominador de novas, avaliações da própria rodada, retomadas e taxa quando reconciliável. |
| `v_requisitos_relatorio` | Requisito/tema do participante; alternativas e importância preservadas. |
| `v_frequencia_requisitos` | Contagem de oportunidades distintas por tema, operador e importância. |
| `v_resultados_requisitos` | Conclusões explicitamente pareadas a requisitos. |
| `v_sugestoes_relatorio` | Dicas ligadas a cada relatório, com seu contexto de origem. |
| `v_condicoes_relatorio` | Condições e declarações monetárias do participante; pode ter várias remunerações. |

Escolha `relatorio_id` ou a maior versão de cada rodada antes de agregar. Não some versões como novas buscas. Declarações monetárias múltiplas não são novas oportunidades. Geografia é consultável por `restricao_geografica` e `revisao_id`.

## Tabelas e colunas

A listagem abaixo foi conferida contra o schema instalado em 14/12/2026. PK/obrigatório/default são indicados por coluna; chaves naturais e CHECKs adicionais constam do SQL.

### `avaliacao`

| Coluna | Tipo | Restrições/default |
|---|---|---|
| `id` | INTEGER | PK 1 |
| `chave_avaliacao` | TEXT | NOT NULL |
| `versao` | INTEGER | NOT NULL |
| `hash_conteudo` | TEXT | NOT NULL |
| `oportunidade_id` | INTEGER | NOT NULL |
| `revisao_id` | INTEGER |  |
| `rodada_id` | INTEGER | NOT NULL |
| `avaliada_em` | TEXT |  |
| `precisao_data` | TEXT | NOT NULL, default `'desconhecida'` |
| `estado` | TEXT | NOT NULL |
| `elegibilidade` | TEXT | NOT NULL, default `'desconhecida'` |
| `prioridade` | TEXT |  |
| `prioridade_declarada` | TEXT |  |
| `confianca` | TEXT |  |
| `justificativa` | TEXT | NOT NULL |
| `proximo_passo` | TEXT |  |
| `consolidado` | INTEGER | NOT NULL, default `0` |
| `item_importacao_id` | INTEGER |  |
| `localizador_origem` | TEXT |  |
| `row_version` | INTEGER | NOT NULL, default `1` |
| `criado_em` | TEXT | NOT NULL, default `strftime('%Y-%m-%dT%H:%M:%fZ','now')` |

FKs: `item_importacao_id` → `item_importacao.id`; `rodada_id` → `rodada.id`; `revisao_id` → `revisao_anuncio.id`; `oportunidade_id` → `oportunidade.id`.

### `avaliacao_evidencia`

| Coluna | Tipo | Restrições/default |
|---|---|---|
| `avaliacao_id` | INTEGER | PK 1, NOT NULL |
| `evidencia_id` | INTEGER | PK 2, NOT NULL |
| `papel` | TEXT | NOT NULL, default `'suporte'` |
| `justificativa` | TEXT |  |
| `item_importacao_id` | INTEGER |  |
| `localizador_origem` | TEXT |  |
| `row_version` | INTEGER | NOT NULL, default `1` |
| `criado_em` | TEXT | NOT NULL, default `strftime('%Y-%m-%dT%H:%M:%fZ','now')` |

FKs: `item_importacao_id` → `item_importacao.id`; `evidencia_id` → `evidencia.id`; `avaliacao_id` → `avaliacao.id`.

### `declaracao_divergente`

| Coluna | Tipo | Restrições/default |
|---|---|---|
| `id` | INTEGER | PK 1 |
| `chave_declaracao` | TEXT | NOT NULL |
| `divergencia_id` | INTEGER | NOT NULL |
| `item_importacao_id` | INTEGER | NOT NULL |
| `localizador_origem` | TEXT | NOT NULL |
| `declaracao` | TEXT | NOT NULL |
| `row_version` | INTEGER | NOT NULL, default `1` |
| `criado_em` | TEXT | NOT NULL, default `strftime('%Y-%m-%dT%H:%M:%fZ','now')` |

FKs: `item_importacao_id` → `item_importacao.id`; `divergencia_id` → `divergencia_importacao.id`.

### `divergencia_importacao`

| Coluna | Tipo | Restrições/default |
|---|---|---|
| `id` | INTEGER | PK 1 |
| `chave_divergencia` | TEXT | NOT NULL |
| `lote_id` | INTEGER | NOT NULL |
| `oportunidade_id` | INTEGER |  |
| `rodada_id` | INTEGER |  |
| `tipo` | TEXT | NOT NULL |
| `descricao` | TEXT | NOT NULL |
| `estado` | TEXT | NOT NULL, default `'pendente'` |
| `decisao` | TEXT |  |
| `resolvida_em` | TEXT |  |
| `item_importacao_id` | INTEGER |  |
| `localizador_origem` | TEXT |  |
| `row_version` | INTEGER | NOT NULL, default `1` |
| `criado_em` | TEXT | NOT NULL, default `strftime('%Y-%m-%dT%H:%M:%fZ','now')` |

FKs: `item_importacao_id` → `item_importacao.id`; `rodada_id` → `rodada.id`; `oportunidade_id` → `oportunidade.id`; `lote_id` → `lote_importacao.id`.

### `evidencia`

| Coluna | Tipo | Restrições/default |
|---|---|---|
| `id` | INTEGER | PK 1 |
| `observacao_fonte_id` | INTEGER | NOT NULL |
| `tipo` | TEXT | NOT NULL |
| `descricao_observada` | TEXT | NOT NULL |
| `trecho_relevante` | TEXT |  |
| `limites` | TEXT |  |
| `arquivo_citado` | TEXT |  |
| `sha_tipo` | TEXT |  |
| `sha` | TEXT |  |
| `intervalo_linhas` | TEXT |  |
| `hash_conteudo` | TEXT | NOT NULL |
| `item_importacao_id` | INTEGER |  |
| `localizador_origem` | TEXT |  |
| `row_version` | INTEGER | NOT NULL, default `1` |
| `criado_em` | TEXT | NOT NULL, default `strftime('%Y-%m-%dT%H:%M:%fZ','now')` |

FKs: `item_importacao_id` → `item_importacao.id`; `observacao_fonte_id` → `observacao_fonte.id`.

### `fonte`

| Coluna | Tipo | Restrições/default |
|---|---|---|
| `id` | INTEGER | PK 1 |
| `tipo` | TEXT | NOT NULL |
| `provedor` | TEXT | NOT NULL |
| `chave_normalizada` | TEXT | NOT NULL |
| `url_citavel` | TEXT |  |
| `escopo_identificacao` | TEXT |  |
| `item_importacao_id` | INTEGER |  |
| `localizador_origem` | TEXT |  |
| `row_version` | INTEGER | NOT NULL, default `1` |
| `criado_em` | TEXT | NOT NULL, default `strftime('%Y-%m-%dT%H:%M:%fZ','now')` |

FKs: `item_importacao_id` → `item_importacao.id`.

### `grupo_requisito`

| Coluna | Tipo | Restrições/default |
|---|---|---|
| `id` | INTEGER | PK 1 |
| `revisao_id` | INTEGER | NOT NULL |
| `ordem` | INTEGER | NOT NULL |
| `operador` | TEXT | NOT NULL |
| `importancia` | TEXT | NOT NULL |
| `hash_conteudo` | TEXT | NOT NULL |
| `item_importacao_id` | INTEGER |  |
| `localizador_origem` | TEXT |  |
| `row_version` | INTEGER | NOT NULL, default `1` |
| `criado_em` | TEXT | NOT NULL, default `strftime('%Y-%m-%dT%H:%M:%fZ','now')` |

FKs: `item_importacao_id` → `item_importacao.id`; `revisao_id` → `revisao_anuncio.id`.

### `identificador_oportunidade`

| Coluna | Tipo | Restrições/default |
|---|---|---|
| `id` | INTEGER | PK 1 |
| `oportunidade_id` | INTEGER | NOT NULL |
| `provedor` | TEXT | NOT NULL |
| `escopo` | TEXT | NOT NULL |
| `valor` | TEXT | NOT NULL |
| `confirmado_em` | TEXT |  |
| `item_importacao_id` | INTEGER |  |
| `localizador_origem` | TEXT |  |
| `row_version` | INTEGER | NOT NULL, default `1` |
| `criado_em` | TEXT | NOT NULL, default `strftime('%Y-%m-%dT%H:%M:%fZ','now')` |

FKs: `item_importacao_id` → `item_importacao.id`; `oportunidade_id` → `oportunidade.id`.

### `item_importacao`

| Coluna | Tipo | Restrições/default |
|---|---|---|
| `id` | INTEGER | PK 1 |
| `chave_origem` | TEXT | NOT NULL |
| `lote_id` | INTEGER | NOT NULL |
| `caminho_original` | TEXT | NOT NULL |
| `sha256` | TEXT | NOT NULL |
| `secoes_incluidas` | TEXT | NOT NULL |
| `formato_detectado` | TEXT | NOT NULL |
| `estado` | TEXT | NOT NULL |
| `resultado_assimilacao` | TEXT |  |
| `validado_em` | TEXT |  |
| `descarte_liberado_em` | TEXT |  |
| `row_version` | INTEGER | NOT NULL, default `1` |
| `criado_em` | TEXT | NOT NULL, default `strftime('%Y-%m-%dT%H:%M:%fZ','now')` |

FKs: `lote_id` → `lote_importacao.id`.

### `item_relatorio`

| Coluna | Tipo | Restrições/default |
|---|---|---|
| `relatorio_id` | INTEGER | PK 1, NOT NULL |
| `oportunidade_id` | INTEGER | PK 2, NOT NULL |
| `revisao_id` | INTEGER |  |
| `avaliacao_id` | INTEGER |  |
| `participacao` | TEXT | NOT NULL, default `'considerada'` |
| `nova_na_rodada` | INTEGER |  |
| `nivel_informacao` | TEXT |  |
| `tratamento` | TEXT | NOT NULL, default `'pendente'` |
| `grupo_destaque` | TEXT |  |
| `ordem` | INTEGER |  |
| `justificativa` | TEXT |  |
| `item_importacao_id` | INTEGER |  |
| `localizador_origem` | TEXT |  |
| `row_version` | INTEGER | NOT NULL, default `1` |
| `criado_em` | TEXT | NOT NULL, default `strftime('%Y-%m-%dT%H:%M:%fZ','now')` |

FKs: `item_importacao_id` → `item_importacao.id`; `avaliacao_id` → `avaliacao.id`; `revisao_id` → `revisao_anuncio.id`; `oportunidade_id` → `oportunidade.id`; `relatorio_id` → `relatorio.id`.

### `lote_importacao`

| Coluna | Tipo | Restrições/default |
|---|---|---|
| `id` | INTEGER | PK 1 |
| `chave_origem` | TEXT | NOT NULL |
| `iniciado_em` | TEXT | NOT NULL |
| `finalizado_em` | TEXT |  |
| `versao_importador` | TEXT | NOT NULL |
| `estado` | TEXT | NOT NULL |
| `recorte_importado` | TEXT | NOT NULL |
| `conclusao` | TEXT |  |
| `row_version` | INTEGER | NOT NULL, default `1` |
| `criado_em` | TEXT | NOT NULL, default `strftime('%Y-%m-%dT%H:%M:%fZ','now')` |

### `observacao_fonte`

| Coluna | Tipo | Restrições/default |
|---|---|---|
| `id` | INTEGER | PK 1 |
| `chave_observacao` | TEXT | NOT NULL |
| `fonte_id` | INTEGER | NOT NULL |
| `rodada_id` | INTEGER | NOT NULL |
| `observada_em` | TEXT |  |
| `resultado_acesso` | TEXT | NOT NULL, default `'nao_informado'` |
| `tipo_inspecao` | TEXT |  |
| `alcance` | TEXT |  |
| `informacao_relevante` | TEXT |  |
| `item_importacao_id` | INTEGER |  |
| `localizador_origem` | TEXT |  |
| `row_version` | INTEGER | NOT NULL, default `1` |
| `criado_em` | TEXT | NOT NULL, default `strftime('%Y-%m-%dT%H:%M:%fZ','now')` |

FKs: `item_importacao_id` → `item_importacao.id`; `rodada_id` → `rodada.id`; `fonte_id` → `fonte.id`.

### `ocorrencia_oportunidade`

| Coluna | Tipo | Restrições/default |
|---|---|---|
| `id` | INTEGER | PK 1 |
| `oportunidade_id` | INTEGER | NOT NULL |
| `observacao_fonte_id` | INTEGER | NOT NULL |
| `titulo_no_alerta` | TEXT |  |
| `local_no_alerta` | TEXT |  |
| `papel_na_rodada` | TEXT | NOT NULL, default `'desconhecido'` |
| `item_importacao_id` | INTEGER |  |
| `localizador_origem` | TEXT |  |
| `row_version` | INTEGER | NOT NULL, default `1` |
| `criado_em` | TEXT | NOT NULL, default `strftime('%Y-%m-%dT%H:%M:%fZ','now')` |

FKs: `item_importacao_id` → `item_importacao.id`; `observacao_fonte_id` → `observacao_fonte.id`; `oportunidade_id` → `oportunidade.id`.

### `operation_receipt`

| Coluna | Tipo | Restrições/default |
|---|---|---|
| `operation_key` | TEXT | PK 1, NOT NULL |
| `payload_hash` | TEXT | NOT NULL |
| `result_json` | TEXT | NOT NULL |
| `committed_at` | TEXT | NOT NULL |

### `oportunidade`

| Coluna | Tipo | Restrições/default |
|---|---|---|
| `id` | INTEGER | PK 1 |
| `tipo` | TEXT | NOT NULL, default `'vaga'` |
| `criada_em` | TEXT |  |
| `arquivada_em` | TEXT |  |
| `item_importacao_id` | INTEGER |  |
| `localizador_origem` | TEXT |  |
| `row_version` | INTEGER | NOT NULL, default `1` |
| `criado_em` | TEXT | NOT NULL, default `strftime('%Y-%m-%dT%H:%M:%fZ','now')` |

FKs: `item_importacao_id` → `item_importacao.id`.

### `relatorio`

| Coluna | Tipo | Restrições/default |
|---|---|---|
| `id` | INTEGER | PK 1 |
| `rodada_id` | INTEGER | NOT NULL |
| `resumo_rodada_id` | INTEGER |  |
| `versao` | INTEGER | NOT NULL |
| `produzido_em` | TEXT |  |
| `titulo` | TEXT | NOT NULL |
| `hash_conteudo` | TEXT | NOT NULL |
| `sintese` | TEXT | NOT NULL |
| `conclusoes` | TEXT |  |
| `limitacoes` | TEXT |  |
| `cobertura_participantes` | TEXT | NOT NULL |
| `consolidado` | INTEGER | NOT NULL, default `0` |
| `item_importacao_id` | INTEGER |  |
| `localizador_origem` | TEXT |  |
| `row_version` | INTEGER | NOT NULL, default `1` |
| `criado_em` | TEXT | NOT NULL, default `strftime('%Y-%m-%dT%H:%M:%fZ','now')` |

FKs: `item_importacao_id` → `item_importacao.id`; `resumo_rodada_id` → `resumo_rodada.id`; `rodada_id` → `rodada.id`.

### `relatorio_sugestao`

| Coluna | Tipo | Restrições/default |
|---|---|---|
| `relatorio_id` | INTEGER | PK 1, NOT NULL |
| `sugestao_id` | INTEGER | PK 2, NOT NULL |
| `ordem` | INTEGER |  |
| `contexto_apresentacao` | TEXT |  |
| `item_importacao_id` | INTEGER |  |
| `localizador_origem` | TEXT |  |
| `row_version` | INTEGER | NOT NULL, default `1` |
| `criado_em` | TEXT | NOT NULL, default `strftime('%Y-%m-%dT%H:%M:%fZ','now')` |

FKs: `item_importacao_id` → `item_importacao.id`; `sugestao_id` → `sugestao_melhoria.id`; `relatorio_id` → `relatorio.id`.

### `remuneracao`

| Coluna | Tipo | Restrições/default |
|---|---|---|
| `id` | INTEGER | PK 1 |
| `revisao_id` | INTEGER | NOT NULL |
| `observacao_fonte_id` | INTEGER | NOT NULL |
| `moeda` | TEXT |  |
| `periodicidade` | TEXT |  |
| `minimo_minor` | INTEGER |  |
| `maximo_minor` | INTEGER |  |
| `escala` | INTEGER | NOT NULL, default `2` |
| `natureza` | TEXT |  |
| `texto_fonte` | TEXT | NOT NULL |
| `hash_declaracao` | TEXT | NOT NULL |
| `item_importacao_id` | INTEGER |  |
| `localizador_origem` | TEXT |  |
| `row_version` | INTEGER | NOT NULL, default `1` |
| `criado_em` | TEXT | NOT NULL, default `strftime('%Y-%m-%dT%H:%M:%fZ','now')` |

FKs: `item_importacao_id` → `item_importacao.id`; `observacao_fonte_id` → `observacao_fonte.id`; `revisao_id` → `revisao_anuncio.id`.

### `requisito`

| Coluna | Tipo | Restrições/default |
|---|---|---|
| `id` | INTEGER | PK 1 |
| `grupo_id` | INTEGER | NOT NULL |
| `observacao_fonte_id` | INTEGER | NOT NULL |
| `ordem` | INTEGER | NOT NULL |
| `categoria` | TEXT | NOT NULL, default `'outro'` |
| `enunciado` | TEXT | NOT NULL |
| `hash_conteudo` | TEXT | NOT NULL |
| `item_importacao_id` | INTEGER |  |
| `localizador_origem` | TEXT |  |
| `row_version` | INTEGER | NOT NULL, default `1` |
| `criado_em` | TEXT | NOT NULL, default `strftime('%Y-%m-%dT%H:%M:%fZ','now')` |

FKs: `item_importacao_id` → `item_importacao.id`; `observacao_fonte_id` → `observacao_fonte.id`; `grupo_id` → `grupo_requisito.id`.

### `requisito_tema`

| Coluna | Tipo | Restrições/default |
|---|---|---|
| `requisito_id` | INTEGER | PK 1, NOT NULL |
| `tema_id` | INTEGER | PK 2, NOT NULL |
| `criterio_classificacao` | TEXT | NOT NULL |
| `item_importacao_id` | INTEGER |  |
| `localizador_origem` | TEXT |  |
| `row_version` | INTEGER | NOT NULL, default `1` |
| `criado_em` | TEXT | NOT NULL, default `strftime('%Y-%m-%dT%H:%M:%fZ','now')` |

FKs: `item_importacao_id` → `item_importacao.id`; `tema_id` → `tema.id`; `requisito_id` → `requisito.id`.

### `restricao_geografica`

| Coluna | Tipo | Restrições/default |
|---|---|---|
| `id` | INTEGER | PK 1 |
| `revisao_id` | INTEGER | NOT NULL |
| `observacao_fonte_id` | INTEGER | NOT NULL |
| `regra` | TEXT | NOT NULL |
| `abrangencia` | TEXT |  |
| `pais_iso` | TEXT |  |
| `regiao` | TEXT |  |
| `texto_fonte` | TEXT | NOT NULL |
| `hash_declaracao` | TEXT | NOT NULL |
| `item_importacao_id` | INTEGER |  |
| `localizador_origem` | TEXT |  |
| `row_version` | INTEGER | NOT NULL, default `1` |
| `criado_em` | TEXT | NOT NULL, default `strftime('%Y-%m-%dT%H:%M:%fZ','now')` |

FKs: `item_importacao_id` → `item_importacao.id`; `observacao_fonte_id` → `observacao_fonte.id`; `revisao_id` → `revisao_anuncio.id`.

### `resultado_evidencia`

| Coluna | Tipo | Restrições/default |
|---|---|---|
| `resultado_id` | INTEGER | PK 1, NOT NULL |
| `evidencia_id` | INTEGER | PK 2, NOT NULL |
| `papel` | TEXT | NOT NULL, default `'suporte'` |
| `justificativa` | TEXT |  |
| `item_importacao_id` | INTEGER |  |
| `localizador_origem` | TEXT |  |
| `row_version` | INTEGER | NOT NULL, default `1` |
| `criado_em` | TEXT | NOT NULL, default `strftime('%Y-%m-%dT%H:%M:%fZ','now')` |

FKs: `item_importacao_id` → `item_importacao.id`; `evidencia_id` → `evidencia.id`; `resultado_id` → `resultado_requisito.id`.

### `resultado_requisito`

| Coluna | Tipo | Restrições/default |
|---|---|---|
| `id` | INTEGER | PK 1 |
| `avaliacao_id` | INTEGER | NOT NULL |
| `requisito_id` | INTEGER | NOT NULL |
| `conclusao` | TEXT | NOT NULL |
| `fundamentacao` | TEXT | NOT NULL |
| `lacuna_ou_desconhecido` | TEXT |  |
| `item_importacao_id` | INTEGER |  |
| `localizador_origem` | TEXT |  |
| `row_version` | INTEGER | NOT NULL, default `1` |
| `criado_em` | TEXT | NOT NULL, default `strftime('%Y-%m-%dT%H:%M:%fZ','now')` |

FKs: `item_importacao_id` → `item_importacao.id`; `requisito_id` → `requisito.id`; `avaliacao_id` → `avaliacao.id`.

### `resumo_rodada`

| Coluna | Tipo | Restrições/default |
|---|---|---|
| `id` | INTEGER | PK 1 |
| `rodada_id` | INTEGER | NOT NULL |
| `versao` | INTEGER | NOT NULL |
| `hash_conteudo` | TEXT | NOT NULL |
| `origem_declaracao` | TEXT |  |
| `universo_referencia` | TEXT |  |
| `mensagens_lidas` | INTEGER |  |
| `oportunidades_distintas` | INTEGER |  |
| `novas` | INTEGER |  |
| `retomadas` | INTEGER |  |
| `avaliacoes_completas` | INTEGER |  |
| `preliminares` | INTEGER |  |
| `pendentes` | INTEGER |  |
| `fontes_inacessiveis` | INTEGER |  |
| `consolidado` | INTEGER | NOT NULL, default `0` |
| `item_importacao_id` | INTEGER |  |
| `localizador_origem` | TEXT |  |
| `row_version` | INTEGER | NOT NULL, default `1` |
| `criado_em` | TEXT | NOT NULL, default `strftime('%Y-%m-%dT%H:%M:%fZ','now')` |

FKs: `item_importacao_id` → `item_importacao.id`; `rodada_id` → `rodada.id`.

### `revisao_anuncio`

| Coluna | Tipo | Restrições/default |
|---|---|---|
| `id` | INTEGER | PK 1 |
| `oportunidade_id` | INTEGER | NOT NULL |
| `observacao_principal_id` | INTEGER | NOT NULL |
| `observada_em` | TEXT |  |
| `publicada_em` | TEXT |  |
| `titulo` | TEXT | NOT NULL |
| `empresa_declarada` | TEXT |  |
| `modalidade` | TEXT |  |
| `vinculo` | TEXT |  |
| `jornada` | TEXT |  |
| `sobreposicao_fuso` | TEXT |  |
| `prazo` | TEXT |  |
| `situacao_anuncio` | TEXT | NOT NULL, default `'desconhecida'` |
| `resumo` | TEXT |  |
| `hash_conteudo` | TEXT | NOT NULL |
| `consolidado` | INTEGER | NOT NULL, default `0` |
| `item_importacao_id` | INTEGER |  |
| `localizador_origem` | TEXT |  |
| `row_version` | INTEGER | NOT NULL, default `1` |
| `criado_em` | TEXT | NOT NULL, default `strftime('%Y-%m-%dT%H:%M:%fZ','now')` |

FKs: `item_importacao_id` → `item_importacao.id`; `observacao_principal_id` → `observacao_fonte.id`; `oportunidade_id` → `oportunidade.id`.

### `rodada`

| Coluna | Tipo | Restrições/default |
|---|---|---|
| `id` | INTEGER | PK 1 |
| `chave_origem` | TEXT | NOT NULL |
| `tipo_busca` | TEXT | NOT NULL |
| `iniciada_em` | TEXT |  |
| `fim` | TEXT |  |
| `janela_inicio` | TEXT |  |
| `janela_fim` | TEXT |  |
| `criterios_aplicados` | TEXT |  |
| `versao_criterios` | TEXT |  |
| `cobertura_declarada` | TEXT | NOT NULL, default `'desconhecida'` |
| `limites` | TEXT |  |
| `item_importacao_id` | INTEGER |  |
| `localizador_origem` | TEXT |  |
| `row_version` | INTEGER | NOT NULL, default `1` |
| `criado_em` | TEXT | NOT NULL, default `strftime('%Y-%m-%dT%H:%M:%fZ','now')` |

FKs: `item_importacao_id` → `item_importacao.id`.

### `schema_migrations`

| Coluna | Tipo | Restrições/default |
|---|---|---|
| `version` | INTEGER | PK 1 |
| `name` | TEXT | NOT NULL |
| `checksum` | TEXT | NOT NULL |
| `applied_at` | TEXT | NOT NULL |

### `sugestao_melhoria`

| Coluna | Tipo | Restrições/default |
|---|---|---|
| `id` | INTEGER | PK 1 |
| `chave_sugestao` | TEXT | NOT NULL |
| `versao` | INTEGER | NOT NULL |
| `rodada_id` | INTEGER | NOT NULL |
| `avaliacao_id` | INTEGER |  |
| `resultado_requisito_id` | INTEGER |  |
| `tema_id` | INTEGER |  |
| `tipo` | TEXT | NOT NULL |
| `acao_sugerida` | TEXT | NOT NULL |
| `motivo` | TEXT |  |
| `prioridade` | TEXT |  |
| `hash_conteudo` | TEXT | NOT NULL |
| `consolidado` | INTEGER | NOT NULL, default `0` |
| `item_importacao_id` | INTEGER |  |
| `localizador_origem` | TEXT |  |
| `row_version` | INTEGER | NOT NULL, default `1` |
| `criado_em` | TEXT | NOT NULL, default `strftime('%Y-%m-%dT%H:%M:%fZ','now')` |

FKs: `item_importacao_id` → `item_importacao.id`; `tema_id` → `tema.id`; `resultado_requisito_id` → `resultado_requisito.id`; `avaliacao_id` → `avaliacao.id`; `rodada_id` → `rodada.id`.

### `tema`

| Coluna | Tipo | Restrições/default |
|---|---|---|
| `id` | INTEGER | PK 1 |
| `codigo` | TEXT | NOT NULL |
| `nome` | TEXT | NOT NULL |
| `categoria` | TEXT | NOT NULL, default `'outro'` |
| `item_importacao_id` | INTEGER |  |
| `localizador_origem` | TEXT |  |
| `row_version` | INTEGER | NOT NULL, default `1` |
| `criado_em` | TEXT | NOT NULL, default `strftime('%Y-%m-%dT%H:%M:%fZ','now')` |

FKs: `item_importacao_id` → `item_importacao.id`.

## Evolução

`001_initial.sql` cria domínio, constraints e proteção dos snapshots; `002_analytics.sql` cria visões; `003_suggestion_context.sql` permite versionar uma dica junto a versões da mesma avaliação lógica.

`schema_migrations` conserva nome/checksum e data de aplicação. `operation_receipt` conserva chave/payload/resultado do lote atômico. Nenhuma delas é contagem de duplicações de negócio.


Detalhes contextuais, pretensões e manutenção complementar: [guia](detalhes-candidaturas.md).
