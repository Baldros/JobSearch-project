-- Historical participation is the denominator, never the highlight list.
CREATE VIEW v_relatorio_participantes AS
SELECT r.id AS relatorio_id,r.rodada_id,rd.chave_origem,rd.tipo_busca,r.versao AS versao_relatorio,
 i.oportunidade_id,o.tipo AS tipo_oportunidade,i.revisao_id,v.titulo,v.empresa_declarada,
 v.modalidade,v.vinculo,v.situacao_anuncio,i.participacao,i.nova_na_rodada,
 i.nivel_informacao,i.tratamento,i.ordem,i.grupo_destaque,i.avaliacao_id,
 a.rodada_id AS rodada_avaliacao,a.estado AS estado_avaliacao,a.elegibilidade,a.prioridade,a.confianca,
 CASE WHEN a.rodada_id=r.rodada_id THEN 1 ELSE 0 END AS avaliada_na_rodada
FROM relatorio r JOIN rodada rd ON rd.id=r.rodada_id
JOIN item_relatorio i ON i.relatorio_id=r.id JOIN oportunidade o ON o.id=i.oportunidade_id
LEFT JOIN revisao_anuncio v ON v.id=i.revisao_id LEFT JOIN avaliacao a ON a.id=i.avaliacao_id;

CREATE VIEW v_cobertura_novas AS
WITH counts AS (
 SELECT r.id AS relatorio_id,r.rodada_id,rd.chave_origem,rd.tipo_busca,r.cobertura_participantes,
 s.novas AS novas_declaradas,s.avaliacoes_completas AS completas_declaradas,
 count(CASE WHEN i.participacao='considerada' THEN 1 END) AS participantes,
 count(CASE WHEN i.participacao='considerada' AND i.nova_na_rodada=1 THEN 1 END) AS novas_identificadas,
 count(CASE WHEN i.participacao='considerada' AND i.nova_na_rodada IS NULL THEN 1 END) AS novidade_desconhecida,
 count(CASE WHEN i.participacao='considerada' AND i.nova_na_rodada=1 AND a.estado='completa' AND a.rodada_id=r.rodada_id THEN 1 END) AS novas_avaliadas,
 count(CASE WHEN i.participacao='considerada' AND i.nova_na_rodada=0 AND a.estado='completa' AND a.rodada_id=r.rodada_id THEN 1 END) AS retomadas_avaliadas,
 count(CASE WHEN i.participacao='considerada' AND a.estado='completa' AND a.rodada_id=r.rodada_id THEN 1 END) AS completas_identificadas,
 count(CASE WHEN i.participacao='considerada' AND a.estado='preliminar' AND a.rodada_id=r.rodada_id THEN 1 END) AS preliminares_identificadas
 FROM relatorio r JOIN rodada rd ON rd.id=r.rodada_id
 LEFT JOIN resumo_rodada s ON s.id=r.resumo_rodada_id
 LEFT JOIN item_relatorio i ON i.relatorio_id=r.id LEFT JOIN avaliacao a ON a.id=i.avaliacao_id
 GROUP BY r.id
)
SELECT *,CASE WHEN novas_identificadas>0
 AND ((cobertura_participantes='completa' AND novidade_desconhecida=0) OR novas_declaradas=novas_identificadas)
 AND (completas_declaradas IS NULL OR completas_declaradas=completas_identificadas)
 THEN 1.0*novas_avaliadas/novas_identificadas ELSE NULL END AS taxa_avaliacao_novas
FROM counts;

CREATE VIEW v_requisitos_relatorio AS
SELECT DISTINCT i.relatorio_id,i.oportunidade_id,i.revisao_id,q.id AS requisito_id,q.enunciado,q.categoria,
 g.id AS grupo_id,g.operador,g.importancia,t.id AS tema_id,t.codigo AS tema_codigo,t.nome AS tema
FROM item_relatorio i JOIN grupo_requisito g ON g.revisao_id=i.revisao_id
JOIN requisito q ON q.grupo_id=g.id LEFT JOIN requisito_tema qt ON qt.requisito_id=q.id
LEFT JOIN tema t ON t.id=qt.tema_id WHERE i.participacao='considerada';

CREATE VIEW v_frequencia_requisitos AS
SELECT relatorio_id,tema_id,tema_codigo,tema,importancia,operador,count(DISTINCT oportunidade_id) AS oportunidades
FROM v_requisitos_relatorio WHERE tema_id IS NOT NULL GROUP BY relatorio_id,tema_id,importancia,operador;

CREATE VIEW v_resultados_requisitos AS
SELECT i.relatorio_id,i.oportunidade_id,a.id AS avaliacao_id,a.rodada_id AS rodada_avaliacao,
 r.rodada_id AS rodada_relatorio,x.id AS resultado_id,q.id AS requisito_id,q.enunciado,
 g.importancia,g.operador,x.conclusao,x.fundamentacao,x.lacuna_ou_desconhecido
FROM item_relatorio i JOIN relatorio r ON r.id=i.relatorio_id JOIN avaliacao a ON a.id=i.avaliacao_id
JOIN resultado_requisito x ON x.avaliacao_id=a.id JOIN requisito q ON q.id=x.requisito_id
JOIN grupo_requisito g ON g.id=q.grupo_id;

CREATE VIEW v_sugestoes_relatorio AS
SELECT rs.relatorio_id,s.id AS sugestao_id,s.chave_sugestao,s.versao,s.rodada_id AS rodada_origem,
 s.avaliacao_id,a.oportunidade_id,s.tipo,s.acao_sugerida,s.motivo,s.prioridade,t.codigo AS tema_codigo,t.nome AS tema
FROM relatorio_sugestao rs JOIN sugestao_melhoria s ON s.id=rs.sugestao_id
LEFT JOIN avaliacao a ON a.id=s.avaliacao_id LEFT JOIN tema t ON t.id=s.tema_id;

CREATE VIEW v_condicoes_relatorio AS
SELECT i.relatorio_id,i.oportunidade_id,i.revisao_id,r.modalidade,r.vinculo,r.jornada,r.sobreposicao_fuso,
 m.moeda,m.periodicidade,m.minimo_minor,m.maximo_minor,m.escala,m.natureza,m.observacao_fonte_id
FROM item_relatorio i JOIN revisao_anuncio r ON r.id=i.revisao_id
LEFT JOIN remuneracao m ON m.revisao_id=r.id WHERE i.participacao='considerada';
