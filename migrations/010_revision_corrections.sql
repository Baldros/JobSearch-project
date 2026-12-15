-- Retain the sealed original and explicitly relate corrections to their source.
CREATE TABLE correcao_revisao (
 anterior_id INTEGER PRIMARY KEY REFERENCES revisao_anuncio(id),
 corrigida_id INTEGER NOT NULL UNIQUE REFERENCES revisao_anuncio(id),
 motivo TEXT NOT NULL,
 row_version INTEGER NOT NULL DEFAULT 1,
 CHECK(corrigida_id>anterior_id)
) STRICT;
CREATE TRIGGER correcao_mesma_oportunidade BEFORE INSERT ON correcao_revisao
WHEN (SELECT oportunidade_id FROM revisao_anuncio WHERE id=NEW.anterior_id)<>
     (SELECT oportunidade_id FROM revisao_anuncio WHERE id=NEW.corrigida_id)
BEGIN SELECT RAISE(ABORT,'oportunidades_diferentes'); END;
CREATE VIEW v_revisoes_efetivas AS SELECT r.* FROM revisao_anuncio r
WHERE NOT EXISTS(SELECT 1 FROM correcao_revisao c WHERE c.anterior_id=r.id);
CREATE VIEW v_correcao_revisao AS
WITH RECURSIVE caminho(anterior_id,corrigida_id) AS (
 SELECT anterior_id,corrigida_id FROM correcao_revisao
 UNION ALL SELECT x.anterior_id,c.corrigida_id FROM caminho x
 JOIN correcao_revisao c ON c.anterior_id=x.corrigida_id
)
SELECT anterior_id,corrigida_id FROM caminho x
WHERE NOT EXISTS(SELECT 1 FROM correcao_revisao c WHERE c.anterior_id=x.corrigida_id);
