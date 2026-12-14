ALTER TABLE observacao_candidatura ADD COLUMN item_importacao_id INTEGER REFERENCES item_importacao(id) ON DELETE RESTRICT;
CREATE INDEX application_observation_manifest ON observacao_candidatura(item_importacao_id);
