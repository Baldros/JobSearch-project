"""CRUD metadata for contextual, versioned application details."""
FACTS = frozenset("pretensao_candidatura resposta_formulario documento_candidatura consentimento_cadastro pendencia_candidatura link_candidatura".split())
TABLES = {"correcao_revisao"} | FACTS | {t+"_fonte" for t in FACTS} | {"resposta_documento", "condicao_presenca", "metrica_relatorio", "conciliacao_trecho"}
VIEWS = {"v_revisoes_efetivas", "v_correcao_revisao"} | {"v_"+t+"_atual" for t in FACTS}
NATURAL = {t:("candidatura_id","chave_registro","hash_conteudo") for t in FACTS}
NATURAL["consentimento_cadastro"]=("site_url","chave_registro","hash_conteudo")
NATURAL.update({t+"_fonte":("registro_id","observacao_id") for t in FACTS})
NATURAL.update({"correcao_revisao":("anterior_id",),"resposta_documento":("resposta_id","documento_id"),"condicao_presenca":("revisao_id","hash_conteudo"),"metrica_relatorio":("relatorio_id","codigo","escopo"),"conciliacao_trecho":("arquivo","sha256","localizador","categoria")})
VERSION_GROUP = {t:("candidatura_id","chave_registro") for t in FACTS}
VERSION_GROUP["consentimento_cadastro"]=("site_url","chave_registro")


def prepare(entity: str, data: dict) -> dict:
    from jobsearch.core import InvalidInput, normalize_url
    from jobsearch.applications.rules import temporal
    data = dict(data)
    if entity in FACTS:
        if 'chave_registro' in data and not data['chave_registro'].strip():
            raise InvalidInput('chave_registro exige texto não vazio.')
        if data.get('registrada_em'):
            data['registrada_em'] = temporal(data['registrada_em'], data.get('precisao_data','desconhecida'))
        if data.get('precisao_data','desconhecida') != 'desconhecida' and not data.get('registrada_em'):
            raise InvalidInput('Precisão conhecida exige registrada_em.')
        if entity == 'link_candidatura' and 'url' in data:
            data['url'] = normalize_url(data['url'])
    return data
