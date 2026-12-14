-- Application tracking is separate from opportunity evaluation and ad status.
CREATE TABLE site (
 url TEXT PRIMARY KEY NOT NULL,
 user TEXT,
 password TEXT,
 description TEXT,
 nome TEXT,
 forma_acesso TEXT,
 estado_cadastro TEXT NOT NULL DEFAULT 'nao_informado',
 cadastrado_em TEXT,
 observacoes TEXT,
 row_version INTEGER NOT NULL DEFAULT 1 CHECK(row_version>0),
 criado_em TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now'))
) STRICT;
ALTER TABLE oportunidade ADD COLUMN site_url TEXT REFERENCES site(url) ON DELETE RESTRICT;
CREATE INDEX oportunidade_site ON oportunidade(site_url);

CREATE TABLE candidatura (
 id INTEGER PRIMARY KEY,
 oportunidade_id INTEGER NOT NULL UNIQUE REFERENCES oportunidade(id) ON DELETE RESTRICT,
 etapa_atual_id INTEGER REFERENCES etapa_candidatura(id) ON DELETE RESTRICT,
 evento_atual_id INTEGER REFERENCES evento_candidatura(id) ON DELETE RESTRICT,
 resultado TEXT NOT NULL DEFAULT 'nao_informado' CHECK(resultado IN ('em_andamento','contratado','reprovado','desistencia','cancelado','nao_informado')),
 motivo TEXT,
 protocolo TEXT,
 escopo_protocolo TEXT,
 observacoes TEXT,
 row_version INTEGER NOT NULL DEFAULT 1 CHECK(row_version>0),
 criado_em TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
 CHECK(protocolo IS NULL OR escopo_protocolo IS NOT NULL)
) STRICT;
CREATE UNIQUE INDEX candidatura_protocolo ON candidatura(escopo_protocolo,protocolo) WHERE protocolo IS NOT NULL;

CREATE TABLE etapa_candidatura (
 id INTEGER PRIMARY KEY,
 candidatura_id INTEGER NOT NULL REFERENCES candidatura(id) ON DELETE RESTRICT,
 chave_etapa TEXT NOT NULL,
 nome TEXT NOT NULL,
 classe TEXT NOT NULL CHECK(classe IN ('oportunidade','aplicado','interna','encerrado')),
 row_version INTEGER NOT NULL DEFAULT 1 CHECK(row_version>0),
 criado_em TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
 UNIQUE(candidatura_id,chave_etapa)
) STRICT;

CREATE TABLE proposta (
 id INTEGER PRIMARY KEY,
 candidatura_id INTEGER NOT NULL REFERENCES candidatura(id) ON DELETE RESTRICT,
 chave_proposta TEXT NOT NULL,
 versao INTEGER NOT NULL CHECK(versao>0),
 hash_conteudo TEXT NOT NULL CHECK(length(hash_conteudo)=64),
 recebida_em TEXT,
 precisao_data TEXT NOT NULL DEFAULT 'desconhecida' CHECK(precisao_data IN ('dia','instante','desconhecida')),
 descricao TEXT,
 consolidado INTEGER NOT NULL DEFAULT 0 CHECK(consolidado IN (0,1)),
 row_version INTEGER NOT NULL DEFAULT 1 CHECK(row_version>0),
 criado_em TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
 UNIQUE(candidatura_id,chave_proposta,versao),
 UNIQUE(candidatura_id,chave_proposta,hash_conteudo)
) STRICT;

CREATE TABLE condicao_proposta (
 id INTEGER PRIMARY KEY,
 proposta_id INTEGER NOT NULL REFERENCES proposta(id) ON DELETE RESTRICT,
 chave_condicao TEXT NOT NULL,
 tipo TEXT NOT NULL CHECK(tipo IN ('remuneracao','bonus','beneficio','vinculo','jornada','modalidade','fuso','inicio','outro')),
 descricao TEXT NOT NULL,
 moeda TEXT CHECK(moeda IS NULL OR length(moeda)=3),
 periodicidade TEXT CHECK(periodicidade IS NULL OR periodicidade IN ('hora','dia','semana','mes','ano','projeto','unico')),
 minimo_minor INTEGER CHECK(minimo_minor IS NULL OR minimo_minor>=0),
 maximo_minor INTEGER CHECK(maximo_minor IS NULL OR maximo_minor>=0),
 escala INTEGER NOT NULL DEFAULT 2 CHECK(escala BETWEEN 0 AND 6),
 fonte TEXT,
 alcance TEXT,
 row_version INTEGER NOT NULL DEFAULT 1 CHECK(row_version>0),
 criado_em TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
 CHECK(minimo_minor IS NULL OR maximo_minor IS NULL OR minimo_minor<=maximo_minor),
 UNIQUE(proposta_id,chave_condicao)
) STRICT;

CREATE TABLE observacao_candidatura (
 id INTEGER PRIMARY KEY,
 produtor TEXT NOT NULL,
 escopo TEXT NOT NULL,
 chave_origem TEXT NOT NULL,
 comunicada_em TEXT,
 url TEXT,
 arquivo TEXT,
 localizador TEXT,
 trecho TEXT NOT NULL,
 situacao_associacao TEXT NOT NULL DEFAULT 'pendente' CHECK(situacao_associacao IN ('pendente','conflito','resolvido')),
 justificativa_resolucao TEXT,
 row_version INTEGER NOT NULL DEFAULT 1 CHECK(row_version>0),
 criado_em TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
 UNIQUE(produtor,escopo,chave_origem),
 CHECK(situacao_associacao<>'resolvido' OR length(trim(coalesce(justificativa_resolucao,'')))>0)
) STRICT;

CREATE TABLE evento_candidatura (
 id INTEGER PRIMARY KEY,
 candidatura_id INTEGER NOT NULL REFERENCES candidatura(id) ON DELETE RESTRICT,
 chave_evento TEXT NOT NULL,
 tipo TEXT NOT NULL,
 etapa_id INTEGER REFERENCES etapa_candidatura(id) ON DELETE RESTRICT,
 resultado TEXT CHECK(resultado IS NULL OR resultado IN ('em_andamento','contratado','reprovado','desistencia','cancelado','nao_informado')),
 motivo TEXT,
 ocorrido_em TEXT,
 precisao_data TEXT NOT NULL DEFAULT 'desconhecida' CHECK(precisao_data IN ('dia','instante','desconhecida')),
 altera_estado INTEGER NOT NULL DEFAULT 1 CHECK(altera_estado IN (0,1)),
 proposta_id INTEGER REFERENCES proposta(id) ON DELETE RESTRICT,
 retifica_evento_id INTEGER UNIQUE REFERENCES evento_candidatura(id) ON DELETE RESTRICT,
 adocao_explicita INTEGER NOT NULL DEFAULT 0 CHECK(adocao_explicita IN (0,1)),
 justificativa TEXT,
 consolidado INTEGER NOT NULL DEFAULT 0 CHECK(consolidado IN (0,1)),
 row_version INTEGER NOT NULL DEFAULT 1 CHECK(row_version>0),
 criado_em TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
 UNIQUE(candidatura_id,chave_evento),
 CHECK(altera_estado=0 OR (etapa_id IS NOT NULL AND resultado IS NOT NULL)),
 CHECK((adocao_explicita=0 AND retifica_evento_id IS NULL) OR length(trim(coalesce(justificativa,'')))>0),
 CHECK((precisao_data='desconhecida' AND ocorrido_em IS NULL) OR (precisao_data<>'desconhecida' AND ocorrido_em IS NOT NULL))
) STRICT;
CREATE INDEX evento_candidatura_tempo ON evento_candidatura(candidatura_id,ocorrido_em);

CREATE TABLE evento_observacao (
 evento_id INTEGER NOT NULL REFERENCES evento_candidatura(id) ON DELETE RESTRICT,
 observacao_id INTEGER NOT NULL REFERENCES observacao_candidatura(id) ON DELETE RESTRICT,
 papel TEXT NOT NULL DEFAULT 'confirmacao' CHECK(papel IN ('confirmacao','complemento','contradicao')),
 justificativa TEXT,
 row_version INTEGER NOT NULL DEFAULT 1 CHECK(row_version>0),
 criado_em TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
 PRIMARY KEY(evento_id,observacao_id)
) STRICT;

CREATE TRIGGER application_event_context_insert BEFORE INSERT ON evento_candidatura
WHEN (NEW.etapa_id IS NOT NULL AND NOT EXISTS(SELECT 1 FROM etapa_candidatura s WHERE s.id=NEW.etapa_id AND s.candidatura_id=NEW.candidatura_id)) OR
 (NEW.proposta_id IS NOT NULL AND NOT EXISTS(SELECT 1 FROM proposta p WHERE p.id=NEW.proposta_id AND p.candidatura_id=NEW.candidatura_id AND p.consolidado=1)) OR
 (NEW.retifica_evento_id IS NOT NULL AND (NEW.retifica_evento_id=NEW.id OR NOT EXISTS(SELECT 1 FROM evento_candidatura e WHERE e.id=NEW.retifica_evento_id AND e.candidatura_id=NEW.candidatura_id AND e.consolidado=1)))
BEGIN
 SELECT RAISE(ABORT,'application_event_context_mismatch');
END;

CREATE TRIGGER application_current_insert BEFORE INSERT ON candidatura
WHEN (NEW.evento_atual_id IS NULL AND (NEW.etapa_atual_id IS NOT NULL OR NEW.resultado<>'nao_informado' OR NEW.motivo IS NOT NULL)) OR
 (NEW.evento_atual_id IS NOT NULL AND NOT EXISTS(SELECT 1 FROM evento_candidatura e WHERE e.id=NEW.evento_atual_id AND e.candidatura_id=NEW.id AND e.consolidado=1 AND e.altera_estado=1 AND e.etapa_id IS NEW.etapa_atual_id AND e.resultado IS NEW.resultado AND e.motivo IS NEW.motivo AND NOT EXISTS(SELECT 1 FROM evento_candidatura x WHERE x.retifica_evento_id=e.id AND x.consolidado=1)))
BEGIN
 SELECT RAISE(ABORT,'application_current_state_mismatch');
END;

CREATE TRIGGER application_event_context_update BEFORE UPDATE ON evento_candidatura
WHEN (NEW.etapa_id IS NOT NULL AND NOT EXISTS(SELECT 1 FROM etapa_candidatura s WHERE s.id=NEW.etapa_id AND s.candidatura_id=NEW.candidatura_id)) OR
 (NEW.proposta_id IS NOT NULL AND NOT EXISTS(SELECT 1 FROM proposta p WHERE p.id=NEW.proposta_id AND p.candidatura_id=NEW.candidatura_id AND p.consolidado=1)) OR
 (NEW.retifica_evento_id IS NOT NULL AND (NEW.retifica_evento_id=NEW.id OR NOT EXISTS(SELECT 1 FROM evento_candidatura e WHERE e.id=NEW.retifica_evento_id AND e.candidatura_id=NEW.candidatura_id AND e.consolidado=1)))
BEGIN
 SELECT RAISE(ABORT,'application_event_context_mismatch');
END;

CREATE TRIGGER application_current_update BEFORE UPDATE ON candidatura
WHEN (NEW.evento_atual_id IS NULL AND (NEW.etapa_atual_id IS NOT NULL OR NEW.resultado<>'nao_informado' OR NEW.motivo IS NOT NULL)) OR
 (NEW.evento_atual_id IS NOT NULL AND NOT EXISTS(SELECT 1 FROM evento_candidatura e WHERE e.id=NEW.evento_atual_id AND e.candidatura_id=NEW.id AND e.consolidado=1 AND e.altera_estado=1 AND e.etapa_id IS NEW.etapa_atual_id AND e.resultado IS NEW.resultado AND e.motivo IS NEW.motivo AND NOT EXISTS(SELECT 1 FROM evento_candidatura x WHERE x.retifica_evento_id=e.id AND x.consolidado=1)))
BEGIN
 SELECT RAISE(ABORT,'application_current_state_mismatch');
END;

CREATE TRIGGER application_clear_current BEFORE UPDATE ON candidatura
WHEN OLD.evento_atual_id IS NOT NULL AND NEW.evento_atual_id IS NULL
BEGIN
 SELECT RAISE(ABORT,'application_current_state_cannot_be_cleared');
END;

CREATE TRIGGER application_identity BEFORE UPDATE ON candidatura
WHEN NEW.oportunidade_id<>OLD.oportunidade_id
BEGIN
 SELECT RAISE(ABORT,'application_identity_is_immutable');
END;

CREATE TRIGGER application_chronology BEFORE UPDATE ON candidatura
WHEN OLD.evento_atual_id IS NOT NULL AND NEW.evento_atual_id IS NOT OLD.evento_atual_id AND EXISTS(
 SELECT 1 FROM evento_candidatura n JOIN evento_candidatura o ON o.id=OLD.evento_atual_id
 WHERE n.id=NEW.evento_atual_id AND n.adocao_explicita=0 AND (
 n.ocorrido_em IS NULL OR o.ocorrido_em IS NULL OR
 julianday(n.ocorrido_em) < julianday(o.ocorrido_em)+CASE WHEN o.precisao_data='dia' THEN 1 ELSE 0 END OR
 (o.precisao_data='instante' AND julianday(n.ocorrido_em)=julianday(o.ocorrido_em))))
BEGIN
 SELECT RAISE(ABORT,'application_chronology_uncertain_or_old');
END;

CREATE TRIGGER application_old_explicit BEFORE UPDATE ON candidatura
WHEN OLD.evento_atual_id IS NOT NULL AND NEW.evento_atual_id IS NOT OLD.evento_atual_id AND EXISTS(
 SELECT 1 FROM evento_candidatura n JOIN evento_candidatura o ON o.id=OLD.evento_atual_id
 WHERE n.id=NEW.evento_atual_id AND n.adocao_explicita=1 AND n.retifica_evento_id IS NOT OLD.evento_atual_id
 AND n.ocorrido_em IS NOT NULL AND o.ocorrido_em IS NOT NULL AND julianday(n.ocorrido_em)<julianday(o.ocorrido_em))
BEGIN
 SELECT RAISE(ABORT,'application_old_state_requires_rectification');
END;

CREATE TRIGGER application_event_seal BEFORE UPDATE ON evento_candidatura
WHEN OLD.consolidado=0 AND NEW.consolidado=1 AND NOT EXISTS(SELECT 1 FROM evento_observacao v JOIN observacao_candidatura o ON o.id=v.observacao_id WHERE v.evento_id=NEW.id AND v.papel<>'contradicao' AND o.situacao_associacao<>'conflito')
BEGIN
 SELECT RAISE(ABORT,'application_event_requires_source');
END;

CREATE TRIGGER application_event_insert_sealed BEFORE INSERT ON evento_candidatura
WHEN NEW.consolidado=1
BEGIN
 SELECT RAISE(ABORT,'application_event_must_start_draft');
END;

CREATE TRIGGER application_proposal_insert_sealed BEFORE INSERT ON proposta
WHEN NEW.consolidado=1
BEGIN
 SELECT RAISE(ABORT,'proposal_must_start_draft');
END;

CREATE TRIGGER application_frozen_evento_candidatura_update BEFORE UPDATE ON evento_candidatura
WHEN OLD.consolidado=1
BEGIN
 SELECT RAISE(ABORT,'immutable_snapshot');
END;

CREATE TRIGGER application_frozen_evento_candidatura_delete BEFORE DELETE ON evento_candidatura
WHEN OLD.consolidado=1
BEGIN
 SELECT RAISE(ABORT,'immutable_snapshot');
END;

CREATE TRIGGER application_frozen_proposta_update BEFORE UPDATE ON proposta
WHEN OLD.consolidado=1
BEGIN
 SELECT RAISE(ABORT,'immutable_snapshot');
END;

CREATE TRIGGER application_frozen_proposta_delete BEFORE DELETE ON proposta
WHEN OLD.consolidado=1
BEGIN
 SELECT RAISE(ABORT,'immutable_snapshot');
END;

CREATE TRIGGER application_frozen_condition_insert BEFORE INSERT ON condicao_proposta
WHEN EXISTS(SELECT 1 FROM proposta p WHERE p.id=NEW.proposta_id AND p.consolidado=1)
BEGIN
 SELECT RAISE(ABORT,'immutable_snapshot');
END;

CREATE TRIGGER application_frozen_condition_update BEFORE UPDATE ON condicao_proposta
WHEN EXISTS(SELECT 1 FROM proposta p WHERE p.id IN (OLD.proposta_id,NEW.proposta_id) AND p.consolidado=1)
BEGIN
 SELECT RAISE(ABORT,'immutable_snapshot');
END;

CREATE TRIGGER application_frozen_condition_delete BEFORE DELETE ON condicao_proposta
WHEN EXISTS(SELECT 1 FROM proposta p WHERE p.id=OLD.proposta_id AND p.consolidado=1)
BEGIN
 SELECT RAISE(ABORT,'immutable_snapshot');
END;

CREATE TRIGGER application_stage_update BEFORE UPDATE ON etapa_candidatura
WHEN EXISTS(SELECT 1 FROM evento_candidatura e WHERE e.etapa_id=OLD.id)
BEGIN
 SELECT RAISE(ABORT,'application_stage_is_referenced');
END;

CREATE TRIGGER application_stage_delete BEFORE DELETE ON etapa_candidatura
WHEN EXISTS(SELECT 1 FROM evento_candidatura e WHERE e.etapa_id=OLD.id)
BEGIN
 SELECT RAISE(ABORT,'application_stage_is_referenced');
END;

CREATE TRIGGER application_source_link_update BEFORE UPDATE ON evento_observacao
WHEN EXISTS(SELECT 1 FROM evento_candidatura e WHERE e.id=OLD.evento_id AND e.consolidado=1)
BEGIN
 SELECT RAISE(ABORT,'immutable_snapshot');
END;

CREATE TRIGGER application_source_link_delete BEFORE DELETE ON evento_observacao
WHEN EXISTS(SELECT 1 FROM evento_candidatura e WHERE e.id=OLD.evento_id AND e.consolidado=1)
BEGIN
 SELECT RAISE(ABORT,'immutable_snapshot');
END;

CREATE TRIGGER application_observation_content BEFORE UPDATE ON observacao_candidatura
WHEN NEW.produtor<>OLD.produtor OR NEW.escopo<>OLD.escopo OR NEW.chave_origem<>OLD.chave_origem OR NEW.trecho<>OLD.trecho OR NEW.arquivo IS NOT OLD.arquivo OR NEW.localizador IS NOT OLD.localizador OR NEW.url IS NOT OLD.url OR NEW.comunicada_em IS NOT OLD.comunicada_em
BEGIN
 SELECT RAISE(ABORT,'application_observation_is_immutable');
END;

CREATE TRIGGER application_event_no_cycle BEFORE UPDATE ON evento_candidatura
WHEN NEW.retifica_evento_id IS NOT NULL AND EXISTS(
 WITH RECURSIVE chain(id) AS (
 SELECT NEW.retifica_evento_id UNION SELECT e.retifica_evento_id FROM evento_candidatura e JOIN chain c ON e.id=c.id WHERE e.retifica_evento_id IS NOT NULL
 ) SELECT 1 FROM chain WHERE id=NEW.id)
BEGIN
 SELECT RAISE(ABORT,'application_rectification_cycle');
END;

