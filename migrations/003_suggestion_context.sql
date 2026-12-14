-- An assessment can be revised without changing its logical identity. A changed
-- suggestion follows that identity while prior report links keep their versions.
DROP TRIGGER guard_8_insert;
DROP TRIGGER guard_8_update;

CREATE TRIGGER guard_8_insert BEFORE INSERT ON sugestao_melhoria
WHEN EXISTS (
 SELECT 1 FROM sugestao_melhoria s
 LEFT JOIN avaliacao old_a ON old_a.id=s.avaliacao_id
 LEFT JOIN avaliacao new_a ON new_a.id=NEW.avaliacao_id
 WHERE s.chave_sugestao=NEW.chave_sugestao AND (
 s.rodada_id<>NEW.rodada_id OR
 old_a.chave_avaliacao IS NOT new_a.chave_avaliacao OR
 s.resultado_requisito_id IS NOT NEW.resultado_requisito_id))
BEGIN
 SELECT RAISE(ABORT,'suggestion_identity_mismatch');
END;

CREATE TRIGGER guard_8_update BEFORE UPDATE ON sugestao_melhoria
WHEN EXISTS (
 SELECT 1 FROM sugestao_melhoria s
 LEFT JOIN avaliacao old_a ON old_a.id=s.avaliacao_id
 LEFT JOIN avaliacao new_a ON new_a.id=NEW.avaliacao_id
 WHERE s.chave_sugestao=NEW.chave_sugestao AND (
 s.rodada_id<>NEW.rodada_id OR
 old_a.chave_avaliacao IS NOT new_a.chave_avaliacao OR
 s.resultado_requisito_id IS NOT NEW.resultado_requisito_id))
BEGIN
 SELECT RAISE(ABORT,'suggestion_identity_mismatch');
END;
