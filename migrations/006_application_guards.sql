-- A correction of the currently adopted fact adopts its complete corrected state
-- as part of sealing it. Direct SQL cannot leave a superseded current pointer.
CREATE TRIGGER application_adopt_current_rectification AFTER UPDATE OF consolidado ON evento_candidatura
WHEN OLD.consolidado=0 AND NEW.consolidado=1 AND EXISTS(
 SELECT 1 FROM candidatura c WHERE c.id=NEW.candidatura_id AND c.evento_atual_id=NEW.retifica_evento_id)
BEGIN
 UPDATE candidatura SET evento_atual_id=NEW.id,etapa_atual_id=NEW.etapa_id,
 resultado=NEW.resultado,motivo=NEW.motivo,row_version=row_version+1
 WHERE id=NEW.candidatura_id;
END;

CREATE TRIGGER application_date_insert BEFORE INSERT ON evento_candidatura
WHEN NEW.ocorrido_em IS NOT NULL AND (julianday(NEW.ocorrido_em) IS NULL
 OR (NEW.precisao_data='dia' AND (length(NEW.ocorrido_em)<>10 OR date(NEW.ocorrido_em)<>NEW.ocorrido_em)))
BEGIN
 SELECT RAISE(ABORT,'application_invalid_date');
END;

CREATE TRIGGER application_date_update BEFORE UPDATE ON evento_candidatura
WHEN NEW.ocorrido_em IS NOT NULL AND (julianday(NEW.ocorrido_em) IS NULL
 OR (NEW.precisao_data='dia' AND (length(NEW.ocorrido_em)<>10 OR date(NEW.ocorrido_em)<>NEW.ocorrido_em)))
BEGIN
 SELECT RAISE(ABORT,'application_invalid_date');
END;
