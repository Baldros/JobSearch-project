-- Phase 1: relational report storage. No email bodies, PDFs or repository inventory.

CREATE TABLE rodada (
  id INTEGER PRIMARY KEY,
  chave_origem TEXT NOT NULL UNIQUE,
  tipo_busca TEXT NOT NULL CHECK(tipo_busca IN ('email','busca_ativa','manual')),
  iniciada_em TEXT,
  fim TEXT,
  janela_inicio TEXT,
  janela_fim TEXT,
  criterios_aplicados TEXT,
  versao_criterios TEXT,
  cobertura_declarada TEXT NOT NULL DEFAULT 'desconhecida' CHECK(cobertura_declarada IN ('completa','parcial','desconhecida')),
  limites TEXT,
  item_importacao_id INTEGER REFERENCES item_importacao(id) ON DELETE RESTRICT,
  localizador_origem TEXT,
  row_version INTEGER NOT NULL DEFAULT 1 CHECK(row_version>0),
  criado_em TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
  CHECK(fim IS NULL OR iniciada_em IS NULL OR fim >= iniciada_em),
  CHECK(janela_fim IS NULL OR janela_inicio IS NULL OR janela_fim >= janela_inicio)
) STRICT;

CREATE TABLE fonte (
  id INTEGER PRIMARY KEY,
  tipo TEXT NOT NULL CHECK(tipo IN ('mensagem','anuncio','codigo','documentacao','relatorio_legado','outro')),
  provedor TEXT NOT NULL,
  chave_normalizada TEXT NOT NULL UNIQUE,
  url_citavel TEXT,
  escopo_identificacao TEXT,
  item_importacao_id INTEGER REFERENCES item_importacao(id) ON DELETE RESTRICT,
  localizador_origem TEXT,
  row_version INTEGER NOT NULL DEFAULT 1 CHECK(row_version>0),
  criado_em TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now'))
) STRICT;

CREATE TABLE oportunidade (
  id INTEGER PRIMARY KEY,
  tipo TEXT NOT NULL DEFAULT 'vaga' CHECK(tipo IN ('vaga','banco_talentos','abordagem')),
  criada_em TEXT,
  arquivada_em TEXT,
  item_importacao_id INTEGER REFERENCES item_importacao(id) ON DELETE RESTRICT,
  localizador_origem TEXT,
  row_version INTEGER NOT NULL DEFAULT 1 CHECK(row_version>0),
  criado_em TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now'))
) STRICT;

CREATE TABLE identificador_oportunidade (
  id INTEGER PRIMARY KEY,
  oportunidade_id INTEGER NOT NULL REFERENCES oportunidade(id) ON DELETE RESTRICT,
  provedor TEXT NOT NULL,
  escopo TEXT NOT NULL,
  valor TEXT NOT NULL,
  confirmado_em TEXT,
  item_importacao_id INTEGER REFERENCES item_importacao(id) ON DELETE RESTRICT,
  localizador_origem TEXT,
  row_version INTEGER NOT NULL DEFAULT 1 CHECK(row_version>0),
  criado_em TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
  UNIQUE(provedor,escopo,valor)
) STRICT;

CREATE TABLE observacao_fonte (
  id INTEGER PRIMARY KEY,
  chave_observacao TEXT NOT NULL,
  fonte_id INTEGER NOT NULL REFERENCES fonte(id) ON DELETE RESTRICT,
  rodada_id INTEGER NOT NULL REFERENCES rodada(id) ON DELETE RESTRICT,
  observada_em TEXT,
  resultado_acesso TEXT NOT NULL DEFAULT 'nao_informado' CHECK(resultado_acesso IN ('especifica','indice','alerta','redirecionamento','inacessivel','nao_informado')),
  tipo_inspecao TEXT,
  alcance TEXT,
  informacao_relevante TEXT,
  item_importacao_id INTEGER REFERENCES item_importacao(id) ON DELETE RESTRICT,
  localizador_origem TEXT,
  row_version INTEGER NOT NULL DEFAULT 1 CHECK(row_version>0),
  criado_em TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
  UNIQUE(fonte_id,rodada_id,chave_observacao)
) STRICT;

CREATE TABLE ocorrencia_oportunidade (
  id INTEGER PRIMARY KEY,
  oportunidade_id INTEGER NOT NULL REFERENCES oportunidade(id) ON DELETE RESTRICT,
  observacao_fonte_id INTEGER NOT NULL REFERENCES observacao_fonte(id) ON DELETE RESTRICT,
  titulo_no_alerta TEXT,
  local_no_alerta TEXT,
  papel_na_rodada TEXT NOT NULL DEFAULT 'desconhecido' CHECK(papel_na_rodada IN ('descoberta','validacao','ambas','desconhecido')),
  item_importacao_id INTEGER REFERENCES item_importacao(id) ON DELETE RESTRICT,
  localizador_origem TEXT,
  row_version INTEGER NOT NULL DEFAULT 1 CHECK(row_version>0),
  criado_em TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
  UNIQUE(oportunidade_id,observacao_fonte_id)
) STRICT;

CREATE TABLE revisao_anuncio (
  id INTEGER PRIMARY KEY,
  oportunidade_id INTEGER NOT NULL REFERENCES oportunidade(id) ON DELETE RESTRICT,
  observacao_principal_id INTEGER NOT NULL REFERENCES observacao_fonte(id) ON DELETE RESTRICT,
  observada_em TEXT,
  publicada_em TEXT,
  titulo TEXT NOT NULL,
  empresa_declarada TEXT,
  modalidade TEXT CHECK(modalidade IS NULL OR modalidade IN ('remoto','hibrido','presencial','nao_informado')),
  vinculo TEXT,
  jornada TEXT,
  sobreposicao_fuso TEXT,
  prazo TEXT,
  situacao_anuncio TEXT NOT NULL DEFAULT 'desconhecida' CHECK(situacao_anuncio IN ('aberta','encerrada','desconhecida')),
  resumo TEXT,
  hash_conteudo TEXT NOT NULL CHECK(length(hash_conteudo)=64),
  consolidado INTEGER NOT NULL DEFAULT 0 CHECK(consolidado IN (0,1)),
  item_importacao_id INTEGER REFERENCES item_importacao(id) ON DELETE RESTRICT,
  localizador_origem TEXT,
  row_version INTEGER NOT NULL DEFAULT 1 CHECK(row_version>0),
  criado_em TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
  UNIQUE(oportunidade_id,hash_conteudo)
) STRICT;

CREATE TABLE restricao_geografica (
  id INTEGER PRIMARY KEY,
  revisao_id INTEGER NOT NULL REFERENCES revisao_anuncio(id) ON DELETE RESTRICT,
  observacao_fonte_id INTEGER NOT NULL REFERENCES observacao_fonte(id) ON DELETE RESTRICT,
  regra TEXT NOT NULL CHECK(regra IN ('inclusao','exclusao','indeterminada')),
  abrangencia TEXT,
  pais_iso TEXT CHECK(pais_iso IS NULL OR length(pais_iso)=2),
  regiao TEXT,
  texto_fonte TEXT NOT NULL,
  hash_declaracao TEXT NOT NULL CHECK(length(hash_declaracao)=64),
  item_importacao_id INTEGER REFERENCES item_importacao(id) ON DELETE RESTRICT,
  localizador_origem TEXT,
  row_version INTEGER NOT NULL DEFAULT 1 CHECK(row_version>0),
  criado_em TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
  UNIQUE(revisao_id,observacao_fonte_id,hash_declaracao)
) STRICT;

CREATE TABLE remuneracao (
  id INTEGER PRIMARY KEY,
  revisao_id INTEGER NOT NULL REFERENCES revisao_anuncio(id) ON DELETE RESTRICT,
  observacao_fonte_id INTEGER NOT NULL REFERENCES observacao_fonte(id) ON DELETE RESTRICT,
  moeda TEXT CHECK(moeda IS NULL OR length(moeda)=3),
  periodicidade TEXT CHECK(periodicidade IS NULL OR periodicidade IN ('hora','dia','semana','mes','ano','projeto')),
  minimo_minor INTEGER CHECK(minimo_minor IS NULL OR minimo_minor>=0),
  maximo_minor INTEGER CHECK(maximo_minor IS NULL OR maximo_minor>=0),
  escala INTEGER NOT NULL DEFAULT 2 CHECK(escala BETWEEN 0 AND 6),
  natureza TEXT,
  texto_fonte TEXT NOT NULL,
  hash_declaracao TEXT NOT NULL CHECK(length(hash_declaracao)=64),
  item_importacao_id INTEGER REFERENCES item_importacao(id) ON DELETE RESTRICT,
  localizador_origem TEXT,
  row_version INTEGER NOT NULL DEFAULT 1 CHECK(row_version>0),
  criado_em TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
  CHECK(minimo_minor IS NULL OR maximo_minor IS NULL OR minimo_minor<=maximo_minor),
  UNIQUE(revisao_id,observacao_fonte_id,hash_declaracao)
) STRICT;

CREATE TABLE grupo_requisito (
  id INTEGER PRIMARY KEY,
  revisao_id INTEGER NOT NULL REFERENCES revisao_anuncio(id) ON DELETE RESTRICT,
  ordem INTEGER NOT NULL CHECK(ordem>=0),
  operador TEXT NOT NULL CHECK(operador IN ('todos','qualquer','indeterminado')),
  importancia TEXT NOT NULL CHECK(importancia IN ('essencial','desejavel','nao_informada')),
  hash_conteudo TEXT NOT NULL CHECK(length(hash_conteudo)=64),
  item_importacao_id INTEGER REFERENCES item_importacao(id) ON DELETE RESTRICT,
  localizador_origem TEXT,
  row_version INTEGER NOT NULL DEFAULT 1 CHECK(row_version>0),
  criado_em TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
  UNIQUE(revisao_id,hash_conteudo),
  UNIQUE(revisao_id,ordem)
) STRICT;

CREATE TABLE requisito (
  id INTEGER PRIMARY KEY,
  grupo_id INTEGER NOT NULL REFERENCES grupo_requisito(id) ON DELETE RESTRICT,
  observacao_fonte_id INTEGER NOT NULL REFERENCES observacao_fonte(id) ON DELETE RESTRICT,
  ordem INTEGER NOT NULL CHECK(ordem>=0),
  categoria TEXT NOT NULL DEFAULT 'outro',
  enunciado TEXT NOT NULL,
  hash_conteudo TEXT NOT NULL CHECK(length(hash_conteudo)=64),
  item_importacao_id INTEGER REFERENCES item_importacao(id) ON DELETE RESTRICT,
  localizador_origem TEXT,
  row_version INTEGER NOT NULL DEFAULT 1 CHECK(row_version>0),
  criado_em TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
  UNIQUE(grupo_id,hash_conteudo),
  UNIQUE(grupo_id,ordem)
) STRICT;

CREATE TABLE tema (
  id INTEGER PRIMARY KEY,
  codigo TEXT NOT NULL UNIQUE,
  nome TEXT NOT NULL,
  categoria TEXT NOT NULL DEFAULT 'outro',
  item_importacao_id INTEGER REFERENCES item_importacao(id) ON DELETE RESTRICT,
  localizador_origem TEXT,
  row_version INTEGER NOT NULL DEFAULT 1 CHECK(row_version>0),
  criado_em TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now'))
) STRICT;

CREATE TABLE requisito_tema (
  requisito_id INTEGER NOT NULL REFERENCES requisito(id) ON DELETE RESTRICT,
  tema_id INTEGER NOT NULL REFERENCES tema(id) ON DELETE RESTRICT,
  criterio_classificacao TEXT NOT NULL,
  item_importacao_id INTEGER REFERENCES item_importacao(id) ON DELETE RESTRICT,
  localizador_origem TEXT,
  row_version INTEGER NOT NULL DEFAULT 1 CHECK(row_version>0),
  criado_em TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
  PRIMARY KEY(requisito_id,tema_id)
) STRICT;

CREATE TABLE avaliacao (
  id INTEGER PRIMARY KEY,
  chave_avaliacao TEXT NOT NULL,
  versao INTEGER NOT NULL CHECK(versao>0),
  hash_conteudo TEXT NOT NULL CHECK(length(hash_conteudo)=64),
  oportunidade_id INTEGER NOT NULL REFERENCES oportunidade(id) ON DELETE RESTRICT,
  revisao_id INTEGER REFERENCES revisao_anuncio(id) ON DELETE RESTRICT,
  rodada_id INTEGER NOT NULL REFERENCES rodada(id) ON DELETE RESTRICT,
  avaliada_em TEXT,
  precisao_data TEXT NOT NULL DEFAULT 'desconhecida' CHECK(precisao_data IN ('instante','dia','desconhecida')),
  estado TEXT NOT NULL CHECK(estado IN ('completa','preliminar','inconclusiva')),
  elegibilidade TEXT NOT NULL DEFAULT 'desconhecida' CHECK(elegibilidade IN ('elegivel','condicional','incompativel','desconhecida')),
  prioridade TEXT CHECK(prioridade IS NULL OR prioridade IN ('alta','media_alta','media','media_baixa','baixa')),
  prioridade_declarada TEXT,
  confianca TEXT CHECK(confianca IS NULL OR confianca IN ('alta','media','baixa')),
  justificativa TEXT NOT NULL,
  proximo_passo TEXT,
  consolidado INTEGER NOT NULL DEFAULT 0 CHECK(consolidado IN (0,1)),
  item_importacao_id INTEGER REFERENCES item_importacao(id) ON DELETE RESTRICT,
  localizador_origem TEXT,
  row_version INTEGER NOT NULL DEFAULT 1 CHECK(row_version>0),
  criado_em TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
  UNIQUE(chave_avaliacao,versao),
  UNIQUE(chave_avaliacao,hash_conteudo)
) STRICT;

CREATE TABLE resultado_requisito (
  id INTEGER PRIMARY KEY,
  avaliacao_id INTEGER NOT NULL REFERENCES avaliacao(id) ON DELETE RESTRICT,
  requisito_id INTEGER NOT NULL REFERENCES requisito(id) ON DELETE RESTRICT,
  conclusao TEXT NOT NULL CHECK(conclusao IN ('suporte','parcial','desconhecido','incompatibilidade_comprovada')),
  fundamentacao TEXT NOT NULL,
  lacuna_ou_desconhecido TEXT,
  item_importacao_id INTEGER REFERENCES item_importacao(id) ON DELETE RESTRICT,
  localizador_origem TEXT,
  row_version INTEGER NOT NULL DEFAULT 1 CHECK(row_version>0),
  criado_em TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
  UNIQUE(avaliacao_id,requisito_id)
) STRICT;

CREATE TABLE evidencia (
  id INTEGER PRIMARY KEY,
  observacao_fonte_id INTEGER NOT NULL REFERENCES observacao_fonte(id) ON DELETE RESTRICT,
  tipo TEXT NOT NULL,
  descricao_observada TEXT NOT NULL,
  trecho_relevante TEXT,
  limites TEXT,
  arquivo_citado TEXT,
  sha_tipo TEXT CHECK(sha_tipo IS NULL OR sha_tipo IN ('blob','tree','commit','outro')),
  sha TEXT,
  intervalo_linhas TEXT,
  hash_conteudo TEXT NOT NULL CHECK(length(hash_conteudo)=64),
  item_importacao_id INTEGER REFERENCES item_importacao(id) ON DELETE RESTRICT,
  localizador_origem TEXT,
  row_version INTEGER NOT NULL DEFAULT 1 CHECK(row_version>0),
  criado_em TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
  UNIQUE(observacao_fonte_id,hash_conteudo)
) STRICT;

CREATE TABLE avaliacao_evidencia (
  avaliacao_id INTEGER NOT NULL REFERENCES avaliacao(id) ON DELETE RESTRICT,
  evidencia_id INTEGER NOT NULL REFERENCES evidencia(id) ON DELETE RESTRICT,
  papel TEXT NOT NULL DEFAULT 'suporte' CHECK(papel IN ('suporte','contraponto','limitacao')),
  justificativa TEXT,
  item_importacao_id INTEGER REFERENCES item_importacao(id) ON DELETE RESTRICT,
  localizador_origem TEXT,
  row_version INTEGER NOT NULL DEFAULT 1 CHECK(row_version>0),
  criado_em TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
  PRIMARY KEY(avaliacao_id,evidencia_id)
) STRICT;

CREATE TABLE resultado_evidencia (
  resultado_id INTEGER NOT NULL REFERENCES resultado_requisito(id) ON DELETE RESTRICT,
  evidencia_id INTEGER NOT NULL REFERENCES evidencia(id) ON DELETE RESTRICT,
  papel TEXT NOT NULL DEFAULT 'suporte' CHECK(papel IN ('suporte','contraponto','limitacao')),
  justificativa TEXT,
  item_importacao_id INTEGER REFERENCES item_importacao(id) ON DELETE RESTRICT,
  localizador_origem TEXT,
  row_version INTEGER NOT NULL DEFAULT 1 CHECK(row_version>0),
  criado_em TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
  PRIMARY KEY(resultado_id,evidencia_id)
) STRICT;

CREATE TABLE sugestao_melhoria (
  id INTEGER PRIMARY KEY,
  chave_sugestao TEXT NOT NULL,
  versao INTEGER NOT NULL CHECK(versao>0),
  rodada_id INTEGER NOT NULL REFERENCES rodada(id) ON DELETE RESTRICT,
  avaliacao_id INTEGER REFERENCES avaliacao(id) ON DELETE RESTRICT,
  resultado_requisito_id INTEGER REFERENCES resultado_requisito(id) ON DELETE RESTRICT,
  tema_id INTEGER REFERENCES tema(id) ON DELETE RESTRICT,
  tipo TEXT NOT NULL CHECK(tipo IN ('desenvolver_praticar','apresentar_evidencia','verificar_informacao','ajustar_busca')),
  acao_sugerida TEXT NOT NULL,
  motivo TEXT,
  prioridade TEXT,
  hash_conteudo TEXT NOT NULL CHECK(length(hash_conteudo)=64),
  consolidado INTEGER NOT NULL DEFAULT 0 CHECK(consolidado IN (0,1)),
  item_importacao_id INTEGER REFERENCES item_importacao(id) ON DELETE RESTRICT,
  localizador_origem TEXT,
  row_version INTEGER NOT NULL DEFAULT 1 CHECK(row_version>0),
  criado_em TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
  UNIQUE(chave_sugestao,versao),
  UNIQUE(chave_sugestao,hash_conteudo),
  CHECK(resultado_requisito_id IS NULL OR avaliacao_id IS NOT NULL)
) STRICT;

CREATE TABLE resumo_rodada (
  id INTEGER PRIMARY KEY,
  rodada_id INTEGER NOT NULL REFERENCES rodada(id) ON DELETE RESTRICT,
  versao INTEGER NOT NULL CHECK(versao>0),
  hash_conteudo TEXT NOT NULL CHECK(length(hash_conteudo)=64),
  origem_declaracao TEXT,
  universo_referencia TEXT,
  mensagens_lidas INTEGER CHECK(mensagens_lidas IS NULL OR mensagens_lidas>=0),
  oportunidades_distintas INTEGER CHECK(oportunidades_distintas IS NULL OR oportunidades_distintas>=0),
  novas INTEGER CHECK(novas IS NULL OR novas>=0),
  retomadas INTEGER CHECK(retomadas IS NULL OR retomadas>=0),
  avaliacoes_completas INTEGER CHECK(avaliacoes_completas IS NULL OR avaliacoes_completas>=0),
  preliminares INTEGER CHECK(preliminares IS NULL OR preliminares>=0),
  pendentes INTEGER CHECK(pendentes IS NULL OR pendentes>=0),
  fontes_inacessiveis INTEGER CHECK(fontes_inacessiveis IS NULL OR fontes_inacessiveis>=0),
  consolidado INTEGER NOT NULL DEFAULT 0 CHECK(consolidado IN (0,1)),
  item_importacao_id INTEGER REFERENCES item_importacao(id) ON DELETE RESTRICT,
  localizador_origem TEXT,
  row_version INTEGER NOT NULL DEFAULT 1 CHECK(row_version>0),
  criado_em TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
  UNIQUE(rodada_id,versao),
  UNIQUE(rodada_id,hash_conteudo)
) STRICT;

CREATE TABLE relatorio (
  id INTEGER PRIMARY KEY,
  rodada_id INTEGER NOT NULL REFERENCES rodada(id) ON DELETE RESTRICT,
  resumo_rodada_id INTEGER REFERENCES resumo_rodada(id) ON DELETE RESTRICT,
  versao INTEGER NOT NULL CHECK(versao>0),
  produzido_em TEXT,
  titulo TEXT NOT NULL,
  hash_conteudo TEXT NOT NULL CHECK(length(hash_conteudo)=64),
  sintese TEXT NOT NULL,
  conclusoes TEXT,
  limitacoes TEXT,
  cobertura_participantes TEXT NOT NULL CHECK(cobertura_participantes IN ('completa','parcial','desconhecida')),
  consolidado INTEGER NOT NULL DEFAULT 0 CHECK(consolidado IN (0,1)),
  item_importacao_id INTEGER REFERENCES item_importacao(id) ON DELETE RESTRICT,
  localizador_origem TEXT,
  row_version INTEGER NOT NULL DEFAULT 1 CHECK(row_version>0),
  criado_em TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
  UNIQUE(rodada_id,versao),
  UNIQUE(rodada_id,hash_conteudo)
) STRICT;

CREATE TABLE item_relatorio (
  relatorio_id INTEGER NOT NULL REFERENCES relatorio(id) ON DELETE RESTRICT,
  oportunidade_id INTEGER NOT NULL REFERENCES oportunidade(id) ON DELETE RESTRICT,
  revisao_id INTEGER REFERENCES revisao_anuncio(id) ON DELETE RESTRICT,
  avaliacao_id INTEGER REFERENCES avaliacao(id) ON DELETE RESTRICT,
  participacao TEXT NOT NULL DEFAULT 'considerada' CHECK(participacao IN ('considerada','apenas_citada')),
  nova_na_rodada INTEGER CHECK(nova_na_rodada IS NULL OR nova_na_rodada IN (0,1)),
  nivel_informacao TEXT,
  tratamento TEXT NOT NULL DEFAULT 'pendente' CHECK(tratamento IN ('avaliada','parcial','pendente','nao_reavaliada')),
  grupo_destaque TEXT,
  ordem INTEGER CHECK(ordem IS NULL OR ordem>0),
  justificativa TEXT,
  item_importacao_id INTEGER REFERENCES item_importacao(id) ON DELETE RESTRICT,
  localizador_origem TEXT,
  row_version INTEGER NOT NULL DEFAULT 1 CHECK(row_version>0),
  criado_em TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
  PRIMARY KEY(relatorio_id,oportunidade_id),
  UNIQUE(relatorio_id,ordem)
) STRICT;

CREATE TABLE relatorio_sugestao (
  relatorio_id INTEGER NOT NULL REFERENCES relatorio(id) ON DELETE RESTRICT,
  sugestao_id INTEGER NOT NULL REFERENCES sugestao_melhoria(id) ON DELETE RESTRICT,
  ordem INTEGER CHECK(ordem IS NULL OR ordem>0),
  contexto_apresentacao TEXT,
  item_importacao_id INTEGER REFERENCES item_importacao(id) ON DELETE RESTRICT,
  localizador_origem TEXT,
  row_version INTEGER NOT NULL DEFAULT 1 CHECK(row_version>0),
  criado_em TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
  PRIMARY KEY(relatorio_id,sugestao_id)
) STRICT;

CREATE TABLE lote_importacao (
  id INTEGER PRIMARY KEY,
  chave_origem TEXT NOT NULL UNIQUE,
  iniciado_em TEXT NOT NULL,
  finalizado_em TEXT,
  versao_importador TEXT NOT NULL,
  estado TEXT NOT NULL CHECK(estado IN ('preparado','parcial','concluido','falhou')),
  recorte_importado TEXT NOT NULL,
  conclusao TEXT,
  row_version INTEGER NOT NULL DEFAULT 1 CHECK(row_version>0),
  criado_em TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now'))
) STRICT;

CREATE TABLE item_importacao (
  id INTEGER PRIMARY KEY,
  chave_origem TEXT NOT NULL UNIQUE,
  lote_id INTEGER NOT NULL REFERENCES lote_importacao(id) ON DELETE RESTRICT,
  caminho_original TEXT NOT NULL,
  sha256 TEXT NOT NULL CHECK(length(sha256)=64),
  secoes_incluidas TEXT NOT NULL,
  formato_detectado TEXT NOT NULL,
  estado TEXT NOT NULL CHECK(estado IN ('assimilado','parcial','pendente','excluido')),
  resultado_assimilacao TEXT,
  validado_em TEXT,
  descarte_liberado_em TEXT,
  row_version INTEGER NOT NULL DEFAULT 1 CHECK(row_version>0),
  criado_em TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now'))
) STRICT;

CREATE TABLE divergencia_importacao (
  id INTEGER PRIMARY KEY,
  chave_divergencia TEXT NOT NULL UNIQUE,
  lote_id INTEGER NOT NULL REFERENCES lote_importacao(id) ON DELETE RESTRICT,
  oportunidade_id INTEGER REFERENCES oportunidade(id) ON DELETE RESTRICT,
  rodada_id INTEGER REFERENCES rodada(id) ON DELETE RESTRICT,
  tipo TEXT NOT NULL,
  descricao TEXT NOT NULL,
  estado TEXT NOT NULL DEFAULT 'pendente' CHECK(estado IN ('pendente','resolvida')),
  decisao TEXT,
  resolvida_em TEXT,
  item_importacao_id INTEGER REFERENCES item_importacao(id) ON DELETE RESTRICT,
  localizador_origem TEXT,
  row_version INTEGER NOT NULL DEFAULT 1 CHECK(row_version>0),
  criado_em TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
  CHECK(oportunidade_id IS NULL OR rodada_id IS NULL)
) STRICT;

CREATE TABLE declaracao_divergente (
  id INTEGER PRIMARY KEY,
  chave_declaracao TEXT NOT NULL UNIQUE,
  divergencia_id INTEGER NOT NULL REFERENCES divergencia_importacao(id) ON DELETE RESTRICT,
  item_importacao_id INTEGER NOT NULL REFERENCES item_importacao(id) ON DELETE RESTRICT,
  localizador_origem TEXT NOT NULL,
  declaracao TEXT NOT NULL,
  row_version INTEGER NOT NULL DEFAULT 1 CHECK(row_version>0),
  criado_em TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now'))
) STRICT;

CREATE TABLE operation_receipt (
  operation_key TEXT PRIMARY KEY,
  payload_hash TEXT NOT NULL,
  result_json TEXT NOT NULL,
  committed_at TEXT NOT NULL
) STRICT;

CREATE TRIGGER guard_0_insert BEFORE INSERT ON avaliacao
WHEN NEW.revisao_id IS NOT NULL AND NOT EXISTS(SELECT 1 FROM revisao_anuncio r WHERE r.id=NEW.revisao_id AND r.oportunidade_id=NEW.oportunidade_id)
BEGIN
  SELECT RAISE(ABORT,'evaluation_revision_mismatch');
END;

CREATE TRIGGER guard_0_update BEFORE UPDATE ON avaliacao
WHEN NEW.revisao_id IS NOT NULL AND NOT EXISTS(SELECT 1 FROM revisao_anuncio r WHERE r.id=NEW.revisao_id AND r.oportunidade_id=NEW.oportunidade_id)
BEGIN
  SELECT RAISE(ABORT,'evaluation_revision_mismatch');
END;

CREATE TRIGGER guard_1_insert BEFORE INSERT ON avaliacao
WHEN EXISTS(SELECT 1 FROM avaliacao a WHERE a.chave_avaliacao=NEW.chave_avaliacao AND (a.oportunidade_id<>NEW.oportunidade_id OR a.rodada_id<>NEW.rodada_id))
BEGIN
  SELECT RAISE(ABORT,'evaluation_identity_mismatch');
END;

CREATE TRIGGER guard_1_update BEFORE UPDATE ON avaliacao
WHEN EXISTS(SELECT 1 FROM avaliacao a WHERE a.chave_avaliacao=NEW.chave_avaliacao AND (a.oportunidade_id<>NEW.oportunidade_id OR a.rodada_id<>NEW.rodada_id))
BEGIN
  SELECT RAISE(ABORT,'evaluation_identity_mismatch');
END;

CREATE TRIGGER guard_2_insert BEFORE INSERT ON resultado_requisito
WHEN NOT EXISTS(SELECT 1 FROM avaliacao a JOIN requisito q ON q.id=NEW.requisito_id JOIN grupo_requisito g ON g.id=q.grupo_id WHERE a.id=NEW.avaliacao_id AND a.revisao_id=g.revisao_id)
BEGIN
  SELECT RAISE(ABORT,'requirement_revision_mismatch');
END;

CREATE TRIGGER guard_2_update BEFORE UPDATE ON resultado_requisito
WHEN NOT EXISTS(SELECT 1 FROM avaliacao a JOIN requisito q ON q.id=NEW.requisito_id JOIN grupo_requisito g ON g.id=q.grupo_id WHERE a.id=NEW.avaliacao_id AND a.revisao_id=g.revisao_id)
BEGIN
  SELECT RAISE(ABORT,'requirement_revision_mismatch');
END;

CREATE TRIGGER guard_3_insert BEFORE INSERT ON relatorio
WHEN NEW.resumo_rodada_id IS NOT NULL AND NOT EXISTS(SELECT 1 FROM resumo_rodada s WHERE s.id=NEW.resumo_rodada_id AND s.rodada_id=NEW.rodada_id)
BEGIN
  SELECT RAISE(ABORT,'report_summary_round_mismatch');
END;

CREATE TRIGGER guard_3_update BEFORE UPDATE ON relatorio
WHEN NEW.resumo_rodada_id IS NOT NULL AND NOT EXISTS(SELECT 1 FROM resumo_rodada s WHERE s.id=NEW.resumo_rodada_id AND s.rodada_id=NEW.rodada_id)
BEGIN
  SELECT RAISE(ABORT,'report_summary_round_mismatch');
END;

CREATE TRIGGER guard_4_insert BEFORE INSERT ON item_relatorio
WHEN NEW.revisao_id IS NOT NULL AND NOT EXISTS(SELECT 1 FROM revisao_anuncio r WHERE r.id=NEW.revisao_id AND r.oportunidade_id=NEW.oportunidade_id)
BEGIN
  SELECT RAISE(ABORT,'participant_revision_mismatch');
END;

CREATE TRIGGER guard_4_update BEFORE UPDATE ON item_relatorio
WHEN NEW.revisao_id IS NOT NULL AND NOT EXISTS(SELECT 1 FROM revisao_anuncio r WHERE r.id=NEW.revisao_id AND r.oportunidade_id=NEW.oportunidade_id)
BEGIN
  SELECT RAISE(ABORT,'participant_revision_mismatch');
END;

CREATE TRIGGER guard_5_insert BEFORE INSERT ON item_relatorio
WHEN NEW.avaliacao_id IS NOT NULL AND NOT EXISTS(SELECT 1 FROM avaliacao a WHERE a.id=NEW.avaliacao_id AND a.oportunidade_id=NEW.oportunidade_id AND (NEW.revisao_id IS NULL OR a.revisao_id IS NULL OR a.revisao_id=NEW.revisao_id))
BEGIN
  SELECT RAISE(ABORT,'participant_evaluation_mismatch');
END;

CREATE TRIGGER guard_5_update BEFORE UPDATE ON item_relatorio
WHEN NEW.avaliacao_id IS NOT NULL AND NOT EXISTS(SELECT 1 FROM avaliacao a WHERE a.id=NEW.avaliacao_id AND a.oportunidade_id=NEW.oportunidade_id AND (NEW.revisao_id IS NULL OR a.revisao_id IS NULL OR a.revisao_id=NEW.revisao_id))
BEGIN
  SELECT RAISE(ABORT,'participant_evaluation_mismatch');
END;

CREATE TRIGGER guard_6_insert BEFORE INSERT ON sugestao_melhoria
WHEN NEW.avaliacao_id IS NOT NULL AND NOT EXISTS(SELECT 1 FROM avaliacao a WHERE a.id=NEW.avaliacao_id AND a.rodada_id=NEW.rodada_id)
BEGIN
  SELECT RAISE(ABORT,'suggestion_round_mismatch');
END;

CREATE TRIGGER guard_6_update BEFORE UPDATE ON sugestao_melhoria
WHEN NEW.avaliacao_id IS NOT NULL AND NOT EXISTS(SELECT 1 FROM avaliacao a WHERE a.id=NEW.avaliacao_id AND a.rodada_id=NEW.rodada_id)
BEGIN
  SELECT RAISE(ABORT,'suggestion_round_mismatch');
END;

CREATE TRIGGER guard_7_insert BEFORE INSERT ON sugestao_melhoria
WHEN NEW.resultado_requisito_id IS NOT NULL AND NOT EXISTS(SELECT 1 FROM resultado_requisito r WHERE r.id=NEW.resultado_requisito_id AND r.avaliacao_id=NEW.avaliacao_id)
BEGIN
  SELECT RAISE(ABORT,'suggestion_result_mismatch');
END;

CREATE TRIGGER guard_7_update BEFORE UPDATE ON sugestao_melhoria
WHEN NEW.resultado_requisito_id IS NOT NULL AND NOT EXISTS(SELECT 1 FROM resultado_requisito r WHERE r.id=NEW.resultado_requisito_id AND r.avaliacao_id=NEW.avaliacao_id)
BEGIN
  SELECT RAISE(ABORT,'suggestion_result_mismatch');
END;

CREATE TRIGGER guard_8_insert BEFORE INSERT ON sugestao_melhoria
WHEN EXISTS(SELECT 1 FROM sugestao_melhoria s WHERE s.chave_sugestao=NEW.chave_sugestao AND (s.rodada_id<>NEW.rodada_id OR s.avaliacao_id IS NOT NEW.avaliacao_id OR s.resultado_requisito_id IS NOT NEW.resultado_requisito_id))
BEGIN
  SELECT RAISE(ABORT,'suggestion_identity_mismatch');
END;

CREATE TRIGGER guard_8_update BEFORE UPDATE ON sugestao_melhoria
WHEN EXISTS(SELECT 1 FROM sugestao_melhoria s WHERE s.chave_sugestao=NEW.chave_sugestao AND (s.rodada_id<>NEW.rodada_id OR s.avaliacao_id IS NOT NEW.avaliacao_id OR s.resultado_requisito_id IS NOT NEW.resultado_requisito_id))
BEGIN
  SELECT RAISE(ABORT,'suggestion_identity_mismatch');
END;

CREATE TRIGGER frozen_revisao_anuncio_update BEFORE UPDATE ON revisao_anuncio
WHEN OLD.consolidado=1
BEGIN
  SELECT RAISE(ABORT,'immutable_snapshot');
END;

CREATE TRIGGER frozen_revisao_anuncio_delete BEFORE DELETE ON revisao_anuncio
WHEN OLD.consolidado=1
BEGIN
  SELECT RAISE(ABORT,'immutable_snapshot');
END;

CREATE TRIGGER frozen_avaliacao_update BEFORE UPDATE ON avaliacao
WHEN OLD.consolidado=1
BEGIN
  SELECT RAISE(ABORT,'immutable_snapshot');
END;

CREATE TRIGGER frozen_avaliacao_delete BEFORE DELETE ON avaliacao
WHEN OLD.consolidado=1
BEGIN
  SELECT RAISE(ABORT,'immutable_snapshot');
END;

CREATE TRIGGER frozen_resumo_rodada_update BEFORE UPDATE ON resumo_rodada
WHEN OLD.consolidado=1
BEGIN
  SELECT RAISE(ABORT,'immutable_snapshot');
END;

CREATE TRIGGER frozen_resumo_rodada_delete BEFORE DELETE ON resumo_rodada
WHEN OLD.consolidado=1
BEGIN
  SELECT RAISE(ABORT,'immutable_snapshot');
END;

CREATE TRIGGER frozen_relatorio_update BEFORE UPDATE ON relatorio
WHEN OLD.consolidado=1
BEGIN
  SELECT RAISE(ABORT,'immutable_snapshot');
END;

CREATE TRIGGER frozen_relatorio_delete BEFORE DELETE ON relatorio
WHEN OLD.consolidado=1
BEGIN
  SELECT RAISE(ABORT,'immutable_snapshot');
END;

CREATE TRIGGER frozen_sugestao_melhoria_update BEFORE UPDATE ON sugestao_melhoria
WHEN OLD.consolidado=1
BEGIN
  SELECT RAISE(ABORT,'immutable_snapshot');
END;

CREATE TRIGGER frozen_sugestao_melhoria_delete BEFORE DELETE ON sugestao_melhoria
WHEN OLD.consolidado=1
BEGIN
  SELECT RAISE(ABORT,'immutable_snapshot');
END;

CREATE TRIGGER frozen_child_remuneracao_insert BEFORE INSERT ON remuneracao
WHEN EXISTS(SELECT 1 FROM revisao_anuncio p WHERE p.id=NEW.revisao_id AND p.consolidado=1)
BEGIN
  SELECT RAISE(ABORT,'immutable_snapshot_child');
END;

CREATE TRIGGER frozen_child_remuneracao_update BEFORE UPDATE ON remuneracao
WHEN EXISTS(SELECT 1 FROM revisao_anuncio p WHERE p.id=OLD.revisao_id AND p.consolidado=1) OR EXISTS(SELECT 1 FROM revisao_anuncio p WHERE p.id=NEW.revisao_id AND p.consolidado=1)
BEGIN
  SELECT RAISE(ABORT,'immutable_snapshot_child');
END;

CREATE TRIGGER frozen_child_remuneracao_delete BEFORE DELETE ON remuneracao
WHEN EXISTS(SELECT 1 FROM revisao_anuncio p WHERE p.id=OLD.revisao_id AND p.consolidado=1)
BEGIN
  SELECT RAISE(ABORT,'immutable_snapshot_child');
END;

CREATE TRIGGER frozen_child_restricao_geografica_insert BEFORE INSERT ON restricao_geografica
WHEN EXISTS(SELECT 1 FROM revisao_anuncio p WHERE p.id=NEW.revisao_id AND p.consolidado=1)
BEGIN
  SELECT RAISE(ABORT,'immutable_snapshot_child');
END;

CREATE TRIGGER frozen_child_restricao_geografica_update BEFORE UPDATE ON restricao_geografica
WHEN EXISTS(SELECT 1 FROM revisao_anuncio p WHERE p.id=OLD.revisao_id AND p.consolidado=1) OR EXISTS(SELECT 1 FROM revisao_anuncio p WHERE p.id=NEW.revisao_id AND p.consolidado=1)
BEGIN
  SELECT RAISE(ABORT,'immutable_snapshot_child');
END;

CREATE TRIGGER frozen_child_restricao_geografica_delete BEFORE DELETE ON restricao_geografica
WHEN EXISTS(SELECT 1 FROM revisao_anuncio p WHERE p.id=OLD.revisao_id AND p.consolidado=1)
BEGIN
  SELECT RAISE(ABORT,'immutable_snapshot_child');
END;

CREATE TRIGGER frozen_child_grupo_requisito_insert BEFORE INSERT ON grupo_requisito
WHEN EXISTS(SELECT 1 FROM revisao_anuncio p WHERE p.id=NEW.revisao_id AND p.consolidado=1)
BEGIN
  SELECT RAISE(ABORT,'immutable_snapshot_child');
END;

CREATE TRIGGER frozen_child_grupo_requisito_update BEFORE UPDATE ON grupo_requisito
WHEN EXISTS(SELECT 1 FROM revisao_anuncio p WHERE p.id=OLD.revisao_id AND p.consolidado=1) OR EXISTS(SELECT 1 FROM revisao_anuncio p WHERE p.id=NEW.revisao_id AND p.consolidado=1)
BEGIN
  SELECT RAISE(ABORT,'immutable_snapshot_child');
END;

CREATE TRIGGER frozen_child_grupo_requisito_delete BEFORE DELETE ON grupo_requisito
WHEN EXISTS(SELECT 1 FROM revisao_anuncio p WHERE p.id=OLD.revisao_id AND p.consolidado=1)
BEGIN
  SELECT RAISE(ABORT,'immutable_snapshot_child');
END;

CREATE TRIGGER frozen_child_requisito_insert BEFORE INSERT ON requisito
WHEN EXISTS(SELECT 1 FROM grupo_requisito g JOIN revisao_anuncio r ON r.id=g.revisao_id WHERE g.id=NEW.grupo_id AND r.consolidado=1)
BEGIN
  SELECT RAISE(ABORT,'immutable_snapshot_child');
END;

CREATE TRIGGER frozen_child_requisito_update BEFORE UPDATE ON requisito
WHEN EXISTS(SELECT 1 FROM grupo_requisito g JOIN revisao_anuncio r ON r.id=g.revisao_id WHERE g.id=OLD.grupo_id AND r.consolidado=1) OR EXISTS(SELECT 1 FROM grupo_requisito g JOIN revisao_anuncio r ON r.id=g.revisao_id WHERE g.id=NEW.grupo_id AND r.consolidado=1)
BEGIN
  SELECT RAISE(ABORT,'immutable_snapshot_child');
END;

CREATE TRIGGER frozen_child_requisito_delete BEFORE DELETE ON requisito
WHEN EXISTS(SELECT 1 FROM grupo_requisito g JOIN revisao_anuncio r ON r.id=g.revisao_id WHERE g.id=OLD.grupo_id AND r.consolidado=1)
BEGIN
  SELECT RAISE(ABORT,'immutable_snapshot_child');
END;

CREATE TRIGGER frozen_child_requisito_tema_insert BEFORE INSERT ON requisito_tema
WHEN EXISTS(SELECT 1 FROM requisito q JOIN grupo_requisito g ON g.id=q.grupo_id JOIN revisao_anuncio r ON r.id=g.revisao_id WHERE q.id=NEW.requisito_id AND r.consolidado=1)
BEGIN
  SELECT RAISE(ABORT,'immutable_snapshot_child');
END;

CREATE TRIGGER frozen_child_requisito_tema_update BEFORE UPDATE ON requisito_tema
WHEN EXISTS(SELECT 1 FROM requisito q JOIN grupo_requisito g ON g.id=q.grupo_id JOIN revisao_anuncio r ON r.id=g.revisao_id WHERE q.id=OLD.requisito_id AND r.consolidado=1) OR EXISTS(SELECT 1 FROM requisito q JOIN grupo_requisito g ON g.id=q.grupo_id JOIN revisao_anuncio r ON r.id=g.revisao_id WHERE q.id=NEW.requisito_id AND r.consolidado=1)
BEGIN
  SELECT RAISE(ABORT,'immutable_snapshot_child');
END;

CREATE TRIGGER frozen_child_requisito_tema_delete BEFORE DELETE ON requisito_tema
WHEN EXISTS(SELECT 1 FROM requisito q JOIN grupo_requisito g ON g.id=q.grupo_id JOIN revisao_anuncio r ON r.id=g.revisao_id WHERE q.id=OLD.requisito_id AND r.consolidado=1)
BEGIN
  SELECT RAISE(ABORT,'immutable_snapshot_child');
END;

CREATE TRIGGER frozen_child_resultado_requisito_insert BEFORE INSERT ON resultado_requisito
WHEN EXISTS(SELECT 1 FROM avaliacao p WHERE p.id=NEW.avaliacao_id AND p.consolidado=1)
BEGIN
  SELECT RAISE(ABORT,'immutable_snapshot_child');
END;

CREATE TRIGGER frozen_child_resultado_requisito_update BEFORE UPDATE ON resultado_requisito
WHEN EXISTS(SELECT 1 FROM avaliacao p WHERE p.id=OLD.avaliacao_id AND p.consolidado=1) OR EXISTS(SELECT 1 FROM avaliacao p WHERE p.id=NEW.avaliacao_id AND p.consolidado=1)
BEGIN
  SELECT RAISE(ABORT,'immutable_snapshot_child');
END;

CREATE TRIGGER frozen_child_resultado_requisito_delete BEFORE DELETE ON resultado_requisito
WHEN EXISTS(SELECT 1 FROM avaliacao p WHERE p.id=OLD.avaliacao_id AND p.consolidado=1)
BEGIN
  SELECT RAISE(ABORT,'immutable_snapshot_child');
END;

CREATE TRIGGER frozen_child_avaliacao_evidencia_insert BEFORE INSERT ON avaliacao_evidencia
WHEN EXISTS(SELECT 1 FROM avaliacao p WHERE p.id=NEW.avaliacao_id AND p.consolidado=1)
BEGIN
  SELECT RAISE(ABORT,'immutable_snapshot_child');
END;

CREATE TRIGGER frozen_child_avaliacao_evidencia_update BEFORE UPDATE ON avaliacao_evidencia
WHEN EXISTS(SELECT 1 FROM avaliacao p WHERE p.id=OLD.avaliacao_id AND p.consolidado=1) OR EXISTS(SELECT 1 FROM avaliacao p WHERE p.id=NEW.avaliacao_id AND p.consolidado=1)
BEGIN
  SELECT RAISE(ABORT,'immutable_snapshot_child');
END;

CREATE TRIGGER frozen_child_avaliacao_evidencia_delete BEFORE DELETE ON avaliacao_evidencia
WHEN EXISTS(SELECT 1 FROM avaliacao p WHERE p.id=OLD.avaliacao_id AND p.consolidado=1)
BEGIN
  SELECT RAISE(ABORT,'immutable_snapshot_child');
END;

CREATE TRIGGER frozen_child_resultado_evidencia_insert BEFORE INSERT ON resultado_evidencia
WHEN EXISTS(SELECT 1 FROM resultado_requisito q JOIN avaliacao a ON a.id=q.avaliacao_id WHERE q.id=NEW.resultado_id AND a.consolidado=1)
BEGIN
  SELECT RAISE(ABORT,'immutable_snapshot_child');
END;

CREATE TRIGGER frozen_child_resultado_evidencia_update BEFORE UPDATE ON resultado_evidencia
WHEN EXISTS(SELECT 1 FROM resultado_requisito q JOIN avaliacao a ON a.id=q.avaliacao_id WHERE q.id=OLD.resultado_id AND a.consolidado=1) OR EXISTS(SELECT 1 FROM resultado_requisito q JOIN avaliacao a ON a.id=q.avaliacao_id WHERE q.id=NEW.resultado_id AND a.consolidado=1)
BEGIN
  SELECT RAISE(ABORT,'immutable_snapshot_child');
END;

CREATE TRIGGER frozen_child_resultado_evidencia_delete BEFORE DELETE ON resultado_evidencia
WHEN EXISTS(SELECT 1 FROM resultado_requisito q JOIN avaliacao a ON a.id=q.avaliacao_id WHERE q.id=OLD.resultado_id AND a.consolidado=1)
BEGIN
  SELECT RAISE(ABORT,'immutable_snapshot_child');
END;

CREATE TRIGGER frozen_child_item_relatorio_insert BEFORE INSERT ON item_relatorio
WHEN EXISTS(SELECT 1 FROM relatorio p WHERE p.id=NEW.relatorio_id AND p.consolidado=1)
BEGIN
  SELECT RAISE(ABORT,'immutable_snapshot_child');
END;

CREATE TRIGGER frozen_child_item_relatorio_update BEFORE UPDATE ON item_relatorio
WHEN EXISTS(SELECT 1 FROM relatorio p WHERE p.id=OLD.relatorio_id AND p.consolidado=1) OR EXISTS(SELECT 1 FROM relatorio p WHERE p.id=NEW.relatorio_id AND p.consolidado=1)
BEGIN
  SELECT RAISE(ABORT,'immutable_snapshot_child');
END;

CREATE TRIGGER frozen_child_item_relatorio_delete BEFORE DELETE ON item_relatorio
WHEN EXISTS(SELECT 1 FROM relatorio p WHERE p.id=OLD.relatorio_id AND p.consolidado=1)
BEGIN
  SELECT RAISE(ABORT,'immutable_snapshot_child');
END;

CREATE TRIGGER frozen_child_relatorio_sugestao_insert BEFORE INSERT ON relatorio_sugestao
WHEN EXISTS(SELECT 1 FROM relatorio p WHERE p.id=NEW.relatorio_id AND p.consolidado=1)
BEGIN
  SELECT RAISE(ABORT,'immutable_snapshot_child');
END;

CREATE TRIGGER frozen_child_relatorio_sugestao_update BEFORE UPDATE ON relatorio_sugestao
WHEN EXISTS(SELECT 1 FROM relatorio p WHERE p.id=OLD.relatorio_id AND p.consolidado=1) OR EXISTS(SELECT 1 FROM relatorio p WHERE p.id=NEW.relatorio_id AND p.consolidado=1)
BEGIN
  SELECT RAISE(ABORT,'immutable_snapshot_child');
END;

CREATE TRIGGER frozen_child_relatorio_sugestao_delete BEFORE DELETE ON relatorio_sugestao
WHEN EXISTS(SELECT 1 FROM relatorio p WHERE p.id=OLD.relatorio_id AND p.consolidado=1)
BEGIN
  SELECT RAISE(ABORT,'immutable_snapshot_child');
END;

CREATE INDEX idx_identificador_oportunidade_oportunidade_id ON identificador_oportunidade(oportunidade_id);

CREATE INDEX idx_observacao_fonte_fonte_id ON observacao_fonte(fonte_id);

CREATE INDEX idx_observacao_fonte_rodada_id ON observacao_fonte(rodada_id);

CREATE INDEX idx_ocorrencia_oportunidade_oportunidade_id ON ocorrencia_oportunidade(oportunidade_id);

CREATE INDEX idx_ocorrencia_oportunidade_observacao_fonte_id ON ocorrencia_oportunidade(observacao_fonte_id);

CREATE INDEX idx_revisao_anuncio_oportunidade_id ON revisao_anuncio(oportunidade_id);

CREATE INDEX idx_revisao_anuncio_observacao_principal_id ON revisao_anuncio(observacao_principal_id);

CREATE INDEX idx_restricao_geografica_revisao_id ON restricao_geografica(revisao_id);

CREATE INDEX idx_restricao_geografica_observacao_fonte_id ON restricao_geografica(observacao_fonte_id);

CREATE INDEX idx_remuneracao_revisao_id ON remuneracao(revisao_id);

CREATE INDEX idx_remuneracao_observacao_fonte_id ON remuneracao(observacao_fonte_id);

CREATE INDEX idx_grupo_requisito_revisao_id ON grupo_requisito(revisao_id);

CREATE INDEX idx_requisito_grupo_id ON requisito(grupo_id);

CREATE INDEX idx_requisito_observacao_fonte_id ON requisito(observacao_fonte_id);

CREATE INDEX idx_requisito_tema_requisito_id ON requisito_tema(requisito_id);

CREATE INDEX idx_requisito_tema_tema_id ON requisito_tema(tema_id);

CREATE INDEX idx_avaliacao_oportunidade_id ON avaliacao(oportunidade_id);

CREATE INDEX idx_avaliacao_revisao_id ON avaliacao(revisao_id);

CREATE INDEX idx_avaliacao_rodada_id ON avaliacao(rodada_id);

CREATE INDEX idx_resultado_requisito_avaliacao_id ON resultado_requisito(avaliacao_id);

CREATE INDEX idx_resultado_requisito_requisito_id ON resultado_requisito(requisito_id);

CREATE INDEX idx_evidencia_observacao_fonte_id ON evidencia(observacao_fonte_id);

CREATE INDEX idx_avaliacao_evidencia_avaliacao_id ON avaliacao_evidencia(avaliacao_id);

CREATE INDEX idx_avaliacao_evidencia_evidencia_id ON avaliacao_evidencia(evidencia_id);

CREATE INDEX idx_resultado_evidencia_resultado_id ON resultado_evidencia(resultado_id);

CREATE INDEX idx_resultado_evidencia_evidencia_id ON resultado_evidencia(evidencia_id);

CREATE INDEX idx_sugestao_melhoria_rodada_id ON sugestao_melhoria(rodada_id);

CREATE INDEX idx_sugestao_melhoria_avaliacao_id ON sugestao_melhoria(avaliacao_id);

CREATE INDEX idx_sugestao_melhoria_resultado_requisito_id ON sugestao_melhoria(resultado_requisito_id);

CREATE INDEX idx_sugestao_melhoria_tema_id ON sugestao_melhoria(tema_id);

CREATE INDEX idx_resumo_rodada_rodada_id ON resumo_rodada(rodada_id);

CREATE INDEX idx_relatorio_rodada_id ON relatorio(rodada_id);

CREATE INDEX idx_relatorio_resumo_rodada_id ON relatorio(resumo_rodada_id);

CREATE INDEX idx_item_relatorio_relatorio_id ON item_relatorio(relatorio_id);

CREATE INDEX idx_item_relatorio_oportunidade_id ON item_relatorio(oportunidade_id);

CREATE INDEX idx_item_relatorio_revisao_id ON item_relatorio(revisao_id);

CREATE INDEX idx_item_relatorio_avaliacao_id ON item_relatorio(avaliacao_id);

CREATE INDEX idx_relatorio_sugestao_relatorio_id ON relatorio_sugestao(relatorio_id);

CREATE INDEX idx_relatorio_sugestao_sugestao_id ON relatorio_sugestao(sugestao_id);

CREATE INDEX idx_item_importacao_lote_id ON item_importacao(lote_id);

CREATE INDEX idx_divergencia_importacao_lote_id ON divergencia_importacao(lote_id);

CREATE INDEX idx_divergencia_importacao_oportunidade_id ON divergencia_importacao(oportunidade_id);

CREATE INDEX idx_divergencia_importacao_rodada_id ON divergencia_importacao(rodada_id);

CREATE INDEX idx_declaracao_divergente_divergencia_id ON declaracao_divergente(divergencia_id);

CREATE INDEX idx_declaracao_divergente_item_importacao_id ON declaracao_divergente(item_importacao_id);
