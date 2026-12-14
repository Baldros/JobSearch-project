# Modelo de sites, candidaturas e propostas

São 35 tabelas de domínio: 27 anteriores e oito novas. Migração 004 acrescenta
o domínio; 005 cria leituras; 006 protege retificações/datas; 007 liga fontes ao
manifesto; 008 distingue ausência de confirmação e concilia decisões de propostas.
As migrações 001–003 permanecem intactas.

```mermaid
erDiagram
    SITE ||--o{ OPORTUNIDADE : "site_url FK opcional sem UNIQUE"
    OPORTUNIDADE ||--o| CANDIDATURA : "oportunidade_id UNIQUE"
    CANDIDATURA ||--o{ ETAPA_CANDIDATURA : "etapas locais"
    CANDIDATURA ||--o{ EVENTO_CANDIDATURA : "historico"
    ETAPA_CANDIDATURA |o--o{ EVENTO_CANDIDATURA : "etapa opcional"
    EVENTO_CANDIDATURA ||--o{ EVENTO_OBSERVACAO : "confirmacoes"
    OBSERVACAO_CANDIDATURA ||--o{ EVENTO_OBSERVACAO : "fontes"
    CANDIDATURA ||--o{ PROPOSTA : "ofertas e revisoes"
    PROPOSTA ||--o{ CONDICAO_PROPOSTA : "componentes"
    PROPOSTA |o--o{ EVENTO_CANDIDATURA : "recebimento ou decisao"
```

O evento atual deve pertencer à própria candidatura e sustentar etapa/resultado/motivo.
Essa referência não elimina outros acontecimentos do histórico. Site e candidatura
podem ainda não ser conhecidos para uma oportunidade.

| Entidade | Identidade/unicidade |
|---|---|
| site | PK url; user/password/description opcionais. |
| candidatura | PK id; FK UNIQUE oportunidade_id; protocolo único em seu escopo quando conhecido. |
| etapa_candidatura | PK id; UNIQUE candidatura_id/chave_etapa. |
| evento_candidatura | PK id; UNIQUE candidatura_id/chave_evento; retificação única e da mesma candidatura. |
| observacao_candidatura | PK id; UNIQUE produtor/escopo/chave_origem; FK opcional para item_importacao. |
| evento_observacao | PK evento_id/observacao_id; várias fontes por fato e vários fatos por fonte. |
| proposta | PK id; versão e hash únicos dentro de candidatura_id/chave_proposta. |
| condicao_proposta | PK id; UNIQUE proposta_id/chave_condicao; valores exatos opcionais. |

Tabelas usam STRICT, FKs RESTRICT, row_version, datas de criação e CHECKs.
Colunas completas, enums, índices e triggers estão nas migrações SQL.

Novas visões: `v_candidaturas`, `v_historico_candidatura`, `v_eventos_efetivos`,
`v_observacoes_pendentes`, `v_sites_oportunidades`, `v_propostas` e
`v_resultados_candidaturas`. A última inclui oportunidades sem processo conhecido:
não tratá-las como candidaturas enviadas ou recusadas. Sites sem vagas também
aparecem na visão de sites.

## Colunas instaladas

### `candidatura`

| Campo | Tipo | Nulabilidade / chave |
|---|---|---|
| `id` | INTEGER | NULL permitido, PK 1 |
| `oportunidade_id` | INTEGER | NOT NULL |
| `etapa_atual_id` | INTEGER | NULL permitido |
| `evento_atual_id` | INTEGER | NULL permitido |
| `resultado` | TEXT | NOT NULL |
| `motivo` | TEXT | NULL permitido |
| `protocolo` | TEXT | NULL permitido |
| `escopo_protocolo` | TEXT | NULL permitido |
| `observacoes` | TEXT | NULL permitido |
| `row_version` | INTEGER | NOT NULL |
| `criado_em` | TEXT | NOT NULL |

FKs: `evento_atual_id` → `evento_candidatura.id`; `etapa_atual_id` → `etapa_candidatura.id`; `oportunidade_id` → `oportunidade.id`.

### `condicao_proposta`

| Campo | Tipo | Nulabilidade / chave |
|---|---|---|
| `id` | INTEGER | NULL permitido, PK 1 |
| `proposta_id` | INTEGER | NOT NULL |
| `chave_condicao` | TEXT | NOT NULL |
| `tipo` | TEXT | NOT NULL |
| `descricao` | TEXT | NOT NULL |
| `moeda` | TEXT | NULL permitido |
| `periodicidade` | TEXT | NULL permitido |
| `minimo_minor` | INTEGER | NULL permitido |
| `maximo_minor` | INTEGER | NULL permitido |
| `escala` | INTEGER | NOT NULL |
| `fonte` | TEXT | NULL permitido |
| `alcance` | TEXT | NULL permitido |
| `row_version` | INTEGER | NOT NULL |
| `criado_em` | TEXT | NOT NULL |

FKs: `proposta_id` → `proposta.id`.

### `etapa_candidatura`

| Campo | Tipo | Nulabilidade / chave |
|---|---|---|
| `id` | INTEGER | NULL permitido, PK 1 |
| `candidatura_id` | INTEGER | NOT NULL |
| `chave_etapa` | TEXT | NOT NULL |
| `nome` | TEXT | NOT NULL |
| `classe` | TEXT | NOT NULL |
| `row_version` | INTEGER | NOT NULL |
| `criado_em` | TEXT | NOT NULL |

FKs: `candidatura_id` → `candidatura.id`.

### `evento_candidatura`

| Campo | Tipo | Nulabilidade / chave |
|---|---|---|
| `id` | INTEGER | NULL permitido, PK 1 |
| `candidatura_id` | INTEGER | NOT NULL |
| `chave_evento` | TEXT | NOT NULL |
| `tipo` | TEXT | NOT NULL |
| `etapa_id` | INTEGER | NULL permitido |
| `resultado` | TEXT | NULL permitido |
| `motivo` | TEXT | NULL permitido |
| `ocorrido_em` | TEXT | NULL permitido |
| `precisao_data` | TEXT | NOT NULL |
| `altera_estado` | INTEGER | NOT NULL |
| `proposta_id` | INTEGER | NULL permitido |
| `retifica_evento_id` | INTEGER | NULL permitido |
| `adocao_explicita` | INTEGER | NOT NULL |
| `justificativa` | TEXT | NULL permitido |
| `consolidado` | INTEGER | NOT NULL |
| `row_version` | INTEGER | NOT NULL |
| `criado_em` | TEXT | NOT NULL |

FKs: `retifica_evento_id` → `evento_candidatura.id`; `proposta_id` → `proposta.id`; `etapa_id` → `etapa_candidatura.id`; `candidatura_id` → `candidatura.id`.

### `evento_observacao`

| Campo | Tipo | Nulabilidade / chave |
|---|---|---|
| `evento_id` | INTEGER | NOT NULL, PK 1 |
| `observacao_id` | INTEGER | NOT NULL, PK 2 |
| `papel` | TEXT | NOT NULL |
| `justificativa` | TEXT | NULL permitido |
| `row_version` | INTEGER | NOT NULL |
| `criado_em` | TEXT | NOT NULL |

FKs: `observacao_id` → `observacao_candidatura.id`; `evento_id` → `evento_candidatura.id`.

### `observacao_candidatura`

| Campo | Tipo | Nulabilidade / chave |
|---|---|---|
| `id` | INTEGER | NULL permitido, PK 1 |
| `produtor` | TEXT | NOT NULL |
| `escopo` | TEXT | NOT NULL |
| `chave_origem` | TEXT | NOT NULL |
| `comunicada_em` | TEXT | NULL permitido |
| `url` | TEXT | NULL permitido |
| `arquivo` | TEXT | NULL permitido |
| `localizador` | TEXT | NULL permitido |
| `trecho` | TEXT | NOT NULL |
| `situacao_associacao` | TEXT | NOT NULL |
| `justificativa_resolucao` | TEXT | NULL permitido |
| `row_version` | INTEGER | NOT NULL |
| `criado_em` | TEXT | NOT NULL |
| `item_importacao_id` | INTEGER | NULL permitido |

FKs: `item_importacao_id` → `item_importacao.id`.

### `proposta`

| Campo | Tipo | Nulabilidade / chave |
|---|---|---|
| `id` | INTEGER | NULL permitido, PK 1 |
| `candidatura_id` | INTEGER | NOT NULL |
| `chave_proposta` | TEXT | NOT NULL |
| `versao` | INTEGER | NOT NULL |
| `hash_conteudo` | TEXT | NOT NULL |
| `recebida_em` | TEXT | NULL permitido |
| `precisao_data` | TEXT | NOT NULL |
| `descricao` | TEXT | NULL permitido |
| `consolidado` | INTEGER | NOT NULL |
| `row_version` | INTEGER | NOT NULL |
| `criado_em` | TEXT | NOT NULL |

FKs: `candidatura_id` → `candidatura.id`.

### `site`

| Campo | Tipo | Nulabilidade / chave |
|---|---|---|
| `url` | TEXT | NOT NULL, PK 1 |
| `user` | TEXT | NULL permitido |
| `password` | TEXT | NULL permitido |
| `description` | TEXT | NULL permitido |
| `nome` | TEXT | NULL permitido |
| `forma_acesso` | TEXT | NULL permitido |
| `estado_cadastro` | TEXT | NOT NULL |
| `cadastrado_em` | TEXT | NULL permitido |
| `observacoes` | TEXT | NULL permitido |
| `row_version` | INTEGER | NOT NULL |
| `criado_em` | TEXT | NOT NULL |
