CREATE VIEW v_eventos_efetivos AS
SELECT e.* FROM evento_candidatura e
WHERE e.consolidado=1 AND NOT EXISTS(
 SELECT 1 FROM evento_candidatura r WHERE r.retifica_evento_id=e.id AND r.consolidado=1);

CREATE VIEW v_candidaturas AS
SELECT o.id AS oportunidade_id,o.site_url,c.id AS candidatura_id,c.row_version,
 c.etapa_atual_id,s.nome AS etapa,s.classe AS classe_etapa,
 coalesce(c.resultado,'nao_informado') AS resultado,c.motivo,c.evento_atual_id,
 e.ocorrido_em,e.precisao_data,c.protocolo,c.escopo_protocolo,
 CASE WHEN EXISTS(SELECT 1 FROM v_eventos_efetivos h JOIN etapa_candidatura t ON t.id=h.etapa_id
 WHERE h.candidatura_id=c.id AND t.classe='aplicado') THEN 'aplicado'
 WHEN s.classe='oportunidade' THEN 'nao_aplicado' ELSE 'nao_informado' END AS situacao_envio,
 CASE WHEN EXISTS(SELECT 1 FROM proposta p WHERE p.candidatura_id=c.id AND p.consolidado=1)
 OR EXISTS(SELECT 1 FROM v_eventos_efetivos h WHERE h.candidatura_id=c.id AND h.tipo='proposta_recebida')
 THEN 1 ELSE NULL END AS proposta_recebida
FROM oportunidade o LEFT JOIN candidatura c ON c.oportunidade_id=o.id
LEFT JOIN etapa_candidatura s ON s.id=c.etapa_atual_id
LEFT JOIN evento_candidatura e ON e.id=c.evento_atual_id;

CREATE VIEW v_historico_candidatura AS
SELECT e.*,s.nome AS etapa,s.classe AS classe_etapa,
 CASE WHEN EXISTS(SELECT 1 FROM evento_candidatura r WHERE r.retifica_evento_id=e.id AND r.consolidado=1) THEN 1 ELSE 0 END AS retificado,
 CASE WHEN c.evento_atual_id=e.id THEN 1 ELSE 0 END AS estado_atual,
 (SELECT count(*) FROM evento_observacao v WHERE v.evento_id=e.id) AS fontes
FROM evento_candidatura e JOIN candidatura c ON c.id=e.candidatura_id
LEFT JOIN etapa_candidatura s ON s.id=e.etapa_id;

CREATE VIEW v_observacoes_pendentes AS
SELECT o.* FROM observacao_candidatura o WHERE o.situacao_associacao='conflito'
 OR NOT EXISTS(SELECT 1 FROM evento_observacao v WHERE v.observacao_id=o.id);

CREATE VIEW v_sites_oportunidades AS
SELECT s.url,s.nome,s.description,s.forma_acesso,s.estado_cadastro,s.cadastrado_em,
 o.id AS oportunidade_id,c.id AS candidatura_id
FROM site s LEFT JOIN oportunidade o ON o.site_url=s.url
LEFT JOIN candidatura c ON c.oportunidade_id=o.id;

CREATE VIEW v_propostas AS
SELECT p.*,x.id AS condicao_id,x.chave_condicao,x.tipo,x.descricao AS condicao,
 x.moeda,x.periodicidade,x.minimo_minor,x.maximo_minor,x.escala,x.fonte,x.alcance,
 CASE WHEN p.versao=(SELECT max(q.versao) FROM proposta q WHERE q.candidatura_id=p.candidatura_id
 AND q.chave_proposta=p.chave_proposta AND q.consolidado=1) THEN 1 ELSE 0 END AS versao_vigente,
 (SELECT e.tipo FROM v_eventos_efetivos e WHERE e.proposta_id=p.id
 AND e.tipo IN ('proposta_aceita','proposta_recusada','proposta_retirada')
 ORDER BY e.ocorrido_em DESC LIMIT 1) AS decisao
FROM proposta p LEFT JOIN condicao_proposta x ON x.proposta_id=p.id WHERE p.consolidado=1;

CREATE VIEW v_resultados_candidaturas AS
SELECT situacao_envio,resultado,count(*) AS oportunidades,count(candidatura_id) AS processos
FROM v_candidaturas GROUP BY situacao_envio,resultado;
