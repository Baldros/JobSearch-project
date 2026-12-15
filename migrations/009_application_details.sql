-- Contextual application facts, separate from ad remuneration and offers.

CREATE TABLE pretensao_candidatura (id INTEGER PRIMARY KEY, candidatura_id INTEGER NOT NULL REFERENCES candidatura(id), moeda TEXT CHECK(moeda IS NULL OR length(moeda)=3), periodicidade TEXT CHECK(periodicidade IS NULL OR periodicidade IN ('hora','dia','semana','mes','ano','projeto')), minimo_minor INTEGER CHECK(minimo_minor IS NULL OR minimo_minor>=0), maximo_minor INTEGER CHECK(maximo_minor IS NULL OR maximo_minor>=0), escala INTEGER NOT NULL DEFAULT 2 CHECK(escala BETWEEN 0 AND 6), natureza TEXT NOT NULL DEFAULT 'desconhecido' CHECK(natureza IN ('bruto','liquido','desconhecido')), vinculo TEXT, negociavel INTEGER CHECK(negociavel IN (0,1)), condicoes_negociacao TEXT, estado TEXT NOT NULL CHECK(estado IN ('autorizado','preenchido','salvo','enviado')), 
 chave_registro TEXT NOT NULL CHECK(length(trim(chave_registro))>0),
 versao INTEGER NOT NULL CHECK(versao>0),
 hash_conteudo TEXT NOT NULL CHECK(length(hash_conteudo)=64),
 registrada_em TEXT,
 precisao_data TEXT NOT NULL DEFAULT 'desconhecida' CHECK(precisao_data IN ('dia','instante','desconhecida')),
 texto_original TEXT NOT NULL,
 consolidado INTEGER NOT NULL DEFAULT 1 CHECK(consolidado IN (0,1)),
 row_version INTEGER NOT NULL DEFAULT 1 CHECK(row_version>0),
 criado_em TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
 UNIQUE(candidatura_id,chave_registro,versao),
 UNIQUE(candidatura_id,chave_registro,hash_conteudo)
, CHECK(minimo_minor IS NULL OR maximo_minor IS NULL OR minimo_minor<=maximo_minor)) STRICT;

CREATE INDEX pretensao_candidatura_candidatura ON pretensao_candidatura(candidatura_id);

CREATE TRIGGER pretensao_candidatura_immutable_update BEFORE UPDATE ON pretensao_candidatura WHEN OLD.consolidado=1 BEGIN SELECT RAISE(ABORT,'immutable_snapshot'); END;

CREATE TRIGGER pretensao_candidatura_immutable_delete BEFORE DELETE ON pretensao_candidatura WHEN OLD.consolidado=1 BEGIN SELECT RAISE(ABORT,'immutable_snapshot'); END;

CREATE TABLE pretensao_candidatura_fonte (registro_id INTEGER NOT NULL REFERENCES pretensao_candidatura(id), observacao_id INTEGER NOT NULL REFERENCES observacao_candidatura(id), row_version INTEGER NOT NULL DEFAULT 1, PRIMARY KEY(registro_id,observacao_id)) STRICT;

CREATE VIEW v_pretensao_candidatura_atual AS SELECT a.* FROM pretensao_candidatura a WHERE a.consolidado=1 AND a.versao=(SELECT max(b.versao) FROM pretensao_candidatura b WHERE b.candidatura_id IS a.candidatura_id AND b.chave_registro=a.chave_registro AND b.consolidado=1);

CREATE TABLE resposta_formulario (id INTEGER PRIMARY KEY, candidatura_id INTEGER NOT NULL REFERENCES candidatura(id), pergunta TEXT, resposta TEXT, tipo TEXT NOT NULL DEFAULT 'texto', estado TEXT NOT NULL CHECK(estado IN ('pendente','vazio','preenchido','salvo','enviado','nao_informar')), 
 chave_registro TEXT NOT NULL CHECK(length(trim(chave_registro))>0),
 versao INTEGER NOT NULL CHECK(versao>0),
 hash_conteudo TEXT NOT NULL CHECK(length(hash_conteudo)=64),
 registrada_em TEXT,
 precisao_data TEXT NOT NULL DEFAULT 'desconhecida' CHECK(precisao_data IN ('dia','instante','desconhecida')),
 texto_original TEXT NOT NULL,
 consolidado INTEGER NOT NULL DEFAULT 1 CHECK(consolidado IN (0,1)),
 row_version INTEGER NOT NULL DEFAULT 1 CHECK(row_version>0),
 criado_em TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
 UNIQUE(candidatura_id,chave_registro,versao),
 UNIQUE(candidatura_id,chave_registro,hash_conteudo)
) STRICT;

CREATE INDEX resposta_formulario_candidatura ON resposta_formulario(candidatura_id);

CREATE TRIGGER resposta_formulario_immutable_update BEFORE UPDATE ON resposta_formulario WHEN OLD.consolidado=1 BEGIN SELECT RAISE(ABORT,'immutable_snapshot'); END;

CREATE TRIGGER resposta_formulario_immutable_delete BEFORE DELETE ON resposta_formulario WHEN OLD.consolidado=1 BEGIN SELECT RAISE(ABORT,'immutable_snapshot'); END;

CREATE TABLE resposta_formulario_fonte (registro_id INTEGER NOT NULL REFERENCES resposta_formulario(id), observacao_id INTEGER NOT NULL REFERENCES observacao_candidatura(id), row_version INTEGER NOT NULL DEFAULT 1, PRIMARY KEY(registro_id,observacao_id)) STRICT;

CREATE VIEW v_resposta_formulario_atual AS SELECT a.* FROM resposta_formulario a WHERE a.consolidado=1 AND a.versao=(SELECT max(b.versao) FROM resposta_formulario b WHERE b.candidatura_id IS a.candidatura_id AND b.chave_registro=a.chave_registro AND b.consolidado=1);

CREATE TABLE documento_candidatura (id INTEGER PRIMARY KEY, candidatura_id INTEGER NOT NULL REFERENCES candidatura(id), finalidade TEXT NOT NULL, tipo TEXT NOT NULL, idioma TEXT, caminho TEXT, sha256 TEXT CHECK(sha256 IS NULL OR length(sha256)=64), paginas INTEGER CHECK(paginas IS NULL OR paginas>0), operacao TEXT NOT NULL CHECK(operacao IN ('preparado','anexado','selecionado','enviado','nao_confirmado')), resultado TEXT NOT NULL, 
 chave_registro TEXT NOT NULL CHECK(length(trim(chave_registro))>0),
 versao INTEGER NOT NULL CHECK(versao>0),
 hash_conteudo TEXT NOT NULL CHECK(length(hash_conteudo)=64),
 registrada_em TEXT,
 precisao_data TEXT NOT NULL DEFAULT 'desconhecida' CHECK(precisao_data IN ('dia','instante','desconhecida')),
 texto_original TEXT NOT NULL,
 consolidado INTEGER NOT NULL DEFAULT 1 CHECK(consolidado IN (0,1)),
 row_version INTEGER NOT NULL DEFAULT 1 CHECK(row_version>0),
 criado_em TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
 UNIQUE(candidatura_id,chave_registro,versao),
 UNIQUE(candidatura_id,chave_registro,hash_conteudo)
) STRICT;

CREATE INDEX documento_candidatura_candidatura ON documento_candidatura(candidatura_id);

CREATE TRIGGER documento_candidatura_immutable_update BEFORE UPDATE ON documento_candidatura WHEN OLD.consolidado=1 BEGIN SELECT RAISE(ABORT,'immutable_snapshot'); END;

CREATE TRIGGER documento_candidatura_immutable_delete BEFORE DELETE ON documento_candidatura WHEN OLD.consolidado=1 BEGIN SELECT RAISE(ABORT,'immutable_snapshot'); END;

CREATE TABLE documento_candidatura_fonte (registro_id INTEGER NOT NULL REFERENCES documento_candidatura(id), observacao_id INTEGER NOT NULL REFERENCES observacao_candidatura(id), row_version INTEGER NOT NULL DEFAULT 1, PRIMARY KEY(registro_id,observacao_id)) STRICT;

CREATE VIEW v_documento_candidatura_atual AS SELECT a.* FROM documento_candidatura a WHERE a.consolidado=1 AND a.versao=(SELECT max(b.versao) FROM documento_candidatura b WHERE b.candidatura_id IS a.candidatura_id AND b.chave_registro=a.chave_registro AND b.consolidado=1);

CREATE TABLE consentimento_cadastro (id INTEGER PRIMARY KEY, candidatura_id INTEGER REFERENCES candidatura(id), site_url TEXT NOT NULL REFERENCES site(url), finalidade TEXT NOT NULL, decisao TEXT NOT NULL CHECK(decisao IN ('aceito','recusado','nao_informado')), execucao TEXT NOT NULL CHECK(execucao IN ('autorizado','observado','nao_confirmado')), retencao_meses INTEGER CHECK(retencao_meses IS NULL OR retencao_meses>=0), 
 chave_registro TEXT NOT NULL CHECK(length(trim(chave_registro))>0),
 versao INTEGER NOT NULL CHECK(versao>0),
 hash_conteudo TEXT NOT NULL CHECK(length(hash_conteudo)=64),
 registrada_em TEXT,
 precisao_data TEXT NOT NULL DEFAULT 'desconhecida' CHECK(precisao_data IN ('dia','instante','desconhecida')),
 texto_original TEXT NOT NULL,
 consolidado INTEGER NOT NULL DEFAULT 1 CHECK(consolidado IN (0,1)),
 row_version INTEGER NOT NULL DEFAULT 1 CHECK(row_version>0),
 criado_em TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
 UNIQUE(site_url,chave_registro,versao),
 UNIQUE(site_url,chave_registro,hash_conteudo)
) STRICT;

CREATE INDEX consentimento_cadastro_candidatura ON consentimento_cadastro(candidatura_id);

CREATE TRIGGER consentimento_cadastro_immutable_update BEFORE UPDATE ON consentimento_cadastro WHEN OLD.consolidado=1 BEGIN SELECT RAISE(ABORT,'immutable_snapshot'); END;

CREATE TRIGGER consentimento_cadastro_immutable_delete BEFORE DELETE ON consentimento_cadastro WHEN OLD.consolidado=1 BEGIN SELECT RAISE(ABORT,'immutable_snapshot'); END;

CREATE TABLE consentimento_cadastro_fonte (registro_id INTEGER NOT NULL REFERENCES consentimento_cadastro(id), observacao_id INTEGER NOT NULL REFERENCES observacao_candidatura(id), row_version INTEGER NOT NULL DEFAULT 1, PRIMARY KEY(registro_id,observacao_id)) STRICT;

CREATE VIEW v_consentimento_cadastro_atual AS SELECT a.* FROM consentimento_cadastro a WHERE a.consolidado=1 AND a.versao=(SELECT max(b.versao) FROM consentimento_cadastro b WHERE b.site_url IS a.site_url AND b.chave_registro=a.chave_registro AND b.consolidado=1);

CREATE TABLE pendencia_candidatura (id INTEGER PRIMARY KEY, candidatura_id INTEGER NOT NULL REFERENCES candidatura(id), etapa_id INTEGER REFERENCES etapa_candidatura(id), descricao TEXT NOT NULL, motivo TEXT, responsavel TEXT NOT NULL CHECK(responsavel IN ('usuario','agente','empresa','nao_informado')), estado TEXT NOT NULL CHECK(estado IN ('aberto','resolvido','cancelado')), proxima_acao TEXT, prazo TEXT, evento_abertura_id INTEGER REFERENCES evento_candidatura(id), evento_resolucao_id INTEGER REFERENCES evento_candidatura(id), 
 chave_registro TEXT NOT NULL CHECK(length(trim(chave_registro))>0),
 versao INTEGER NOT NULL CHECK(versao>0),
 hash_conteudo TEXT NOT NULL CHECK(length(hash_conteudo)=64),
 registrada_em TEXT,
 precisao_data TEXT NOT NULL DEFAULT 'desconhecida' CHECK(precisao_data IN ('dia','instante','desconhecida')),
 texto_original TEXT NOT NULL,
 consolidado INTEGER NOT NULL DEFAULT 1 CHECK(consolidado IN (0,1)),
 row_version INTEGER NOT NULL DEFAULT 1 CHECK(row_version>0),
 criado_em TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
 UNIQUE(candidatura_id,chave_registro,versao),
 UNIQUE(candidatura_id,chave_registro,hash_conteudo)
) STRICT;

CREATE INDEX pendencia_candidatura_candidatura ON pendencia_candidatura(candidatura_id);

CREATE TRIGGER pendencia_candidatura_immutable_update BEFORE UPDATE ON pendencia_candidatura WHEN OLD.consolidado=1 BEGIN SELECT RAISE(ABORT,'immutable_snapshot'); END;

CREATE TRIGGER pendencia_candidatura_immutable_delete BEFORE DELETE ON pendencia_candidatura WHEN OLD.consolidado=1 BEGIN SELECT RAISE(ABORT,'immutable_snapshot'); END;

CREATE TABLE pendencia_candidatura_fonte (registro_id INTEGER NOT NULL REFERENCES pendencia_candidatura(id), observacao_id INTEGER NOT NULL REFERENCES observacao_candidatura(id), row_version INTEGER NOT NULL DEFAULT 1, PRIMARY KEY(registro_id,observacao_id)) STRICT;

CREATE VIEW v_pendencia_candidatura_atual AS SELECT a.* FROM pendencia_candidatura a WHERE a.consolidado=1 AND a.versao=(SELECT max(b.versao) FROM pendencia_candidatura b WHERE b.candidatura_id IS a.candidatura_id AND b.chave_registro=a.chave_registro AND b.consolidado=1);

CREATE TABLE link_candidatura (id INTEGER PRIMARY KEY, candidatura_id INTEGER NOT NULL REFERENCES candidatura(id), url TEXT NOT NULL, finalidade TEXT NOT NULL CHECK(finalidade IN ('anuncio','formulario','acompanhamento')), 
 chave_registro TEXT NOT NULL CHECK(length(trim(chave_registro))>0),
 versao INTEGER NOT NULL CHECK(versao>0),
 hash_conteudo TEXT NOT NULL CHECK(length(hash_conteudo)=64),
 registrada_em TEXT,
 precisao_data TEXT NOT NULL DEFAULT 'desconhecida' CHECK(precisao_data IN ('dia','instante','desconhecida')),
 texto_original TEXT NOT NULL,
 consolidado INTEGER NOT NULL DEFAULT 1 CHECK(consolidado IN (0,1)),
 row_version INTEGER NOT NULL DEFAULT 1 CHECK(row_version>0),
 criado_em TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
 UNIQUE(candidatura_id,chave_registro,versao),
 UNIQUE(candidatura_id,chave_registro,hash_conteudo)
) STRICT;

CREATE INDEX link_candidatura_candidatura ON link_candidatura(candidatura_id);

CREATE TRIGGER link_candidatura_immutable_update BEFORE UPDATE ON link_candidatura WHEN OLD.consolidado=1 BEGIN SELECT RAISE(ABORT,'immutable_snapshot'); END;

CREATE TRIGGER link_candidatura_immutable_delete BEFORE DELETE ON link_candidatura WHEN OLD.consolidado=1 BEGIN SELECT RAISE(ABORT,'immutable_snapshot'); END;

CREATE TABLE link_candidatura_fonte (registro_id INTEGER NOT NULL REFERENCES link_candidatura(id), observacao_id INTEGER NOT NULL REFERENCES observacao_candidatura(id), row_version INTEGER NOT NULL DEFAULT 1, PRIMARY KEY(registro_id,observacao_id)) STRICT;

CREATE VIEW v_link_candidatura_atual AS SELECT a.* FROM link_candidatura a WHERE a.consolidado=1 AND a.versao=(SELECT max(b.versao) FROM link_candidatura b WHERE b.candidatura_id IS a.candidatura_id AND b.chave_registro=a.chave_registro AND b.consolidado=1);

CREATE TABLE resposta_documento (resposta_id INTEGER NOT NULL REFERENCES resposta_formulario(id), documento_id INTEGER NOT NULL REFERENCES documento_candidatura(id), row_version INTEGER NOT NULL DEFAULT 1, PRIMARY KEY(resposta_id,documento_id)) STRICT;
CREATE TRIGGER resposta_documento_coerente BEFORE INSERT ON resposta_documento WHEN (SELECT candidatura_id FROM resposta_formulario WHERE id=NEW.resposta_id)<>(SELECT candidatura_id FROM documento_candidatura WHERE id=NEW.documento_id) BEGIN SELECT RAISE(ABORT,'candidaturas_diferentes'); END;
CREATE TABLE condicao_presenca (id INTEGER PRIMARY KEY,revisao_id INTEGER NOT NULL REFERENCES revisao_anuncio(id),obrigatoria INTEGER CHECK(obrigatoria IN (0,1)),frequencia TEXT,local TEXT,texto_fonte TEXT NOT NULL,hash_conteudo TEXT NOT NULL, row_version INTEGER NOT NULL DEFAULT 1,UNIQUE(revisao_id,hash_conteudo)) STRICT;
ALTER TABLE avaliacao ADD COLUMN confianca_declarada TEXT;
ALTER TABLE avaliacao ADD COLUMN alinhamento_declarado TEXT;
CREATE TABLE metrica_relatorio (id INTEGER PRIMARY KEY,relatorio_id INTEGER NOT NULL REFERENCES relatorio(id),codigo TEXT NOT NULL,valor INTEGER NOT NULL CHECK(valor>=0),unidade TEXT NOT NULL,escopo TEXT NOT NULL CHECK(escopo IN ('rodada','estoque_acumulado')),populacao TEXT NOT NULL,referencia_em TEXT,fonte TEXT NOT NULL,row_version INTEGER NOT NULL DEFAULT 1,UNIQUE(relatorio_id,codigo,escopo)) STRICT;
CREATE TABLE conciliacao_trecho (id INTEGER PRIMARY KEY,arquivo TEXT NOT NULL,sha256 TEXT NOT NULL CHECK(length(sha256)=64),localizador TEXT NOT NULL,categoria TEXT NOT NULL,decisao TEXT NOT NULL CHECK(decisao IN ('pendente','assimilado','fora_escopo','divergente')),destino TEXT,justificativa TEXT NOT NULL,row_version INTEGER NOT NULL DEFAULT 1,UNIQUE(arquivo,sha256,localizador,categoria),CHECK(decisao<>'assimilado' OR destino IS NOT NULL)) STRICT;

