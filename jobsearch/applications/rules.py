"""Validation shared by all CLI and maintenance writers of applications."""
from __future__ import annotations

from datetime import datetime, timezone, date
from typing import Any
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

from jobsearch.core import InvalidInput

TABLES = frozenset('site candidatura etapa_candidatura evento_candidatura observacao_candidatura evento_observacao proposta condicao_proposta'.split())
VIEWS = frozenset('v_candidaturas v_eventos_efetivos v_historico_candidatura v_observacoes_pendentes v_sites_oportunidades v_propostas v_resultados_candidaturas'.split())
NATURAL = {'site':('url',),'candidatura':('oportunidade_id',),
 'etapa_candidatura':('candidatura_id','chave_etapa'),
 'evento_candidatura':('candidatura_id','chave_evento'),
 'observacao_candidatura':('produtor','escopo','chave_origem'),
 'evento_observacao':('evento_id','observacao_id'),
 'proposta':('candidatura_id','chave_proposta','hash_conteudo'),
 'condicao_proposta':('proposta_id','chave_condicao')}


def site_url(value: str) -> str:
    """Keep a stable portal/tenant address, including ordinary login pages."""
    if not isinstance(value,str):
        raise InvalidInput('URL do site exige texto.')
    parts=urlsplit(value.strip())
    if parts.scheme not in ('http','https') or not parts.hostname or parts.username or parts.password:
        raise InvalidInput('Site exige URL HTTP(S) sem credenciais na URL.')
    query=[]
    for key,val in parse_qsl(parts.query,keep_blank_values=True):
        if key.lower() in ('token','access_token','code','password','otp','signature'):
            raise InvalidInput('Use o endereço estável do site, sem token temporário.')
        if not key.lower().startswith('utm_') and key.lower() not in ('trk','trackingid'):
            query.append((key,val))
    host=parts.hostname.lower()+(f':{parts.port}' if parts.port else '')
    return urlunsplit((parts.scheme.lower(),host,parts.path or '/',urlencode(sorted(query)),''))


def temporal(value: str, precision: str) -> str:
    try:
        if precision=='dia':
            return date.fromisoformat(value).isoformat()
        if precision=='instante':
            moment=datetime.fromisoformat(value.replace('Z','+00:00'))
            if moment.tzinfo is None:
                raise ValueError('timezone required')
            return moment.astimezone(timezone.utc).isoformat(timespec='milliseconds').replace('+00:00','Z')
    except (ValueError,AttributeError) as exc:
        raise InvalidInput('Data exige YYYY-MM-DD ou instante com fuso, conforme precisao_data.') from exc
    raise InvalidInput('Data conhecida exige precisão dia ou instante.')


def prepare(entity: str, data: dict[str,Any]) -> dict[str,Any]:
    data=dict(data)
    if entity=='site' and 'url' in data:
        data['url']=site_url(data['url'])
    if entity=='oportunidade' and data.get('site_url') is not None:
        data['site_url']=site_url(data['site_url'])
    field='ocorrido_em' if entity=='evento_candidatura' else 'recebida_em' if entity=='proposta' else None
    if field and data.get(field) is not None:
        data[field]=temporal(data[field],data.get('precisao_data','desconhecida'))
    for key in ('chave_evento','chave_etapa','chave_proposta','chave_condicao','chave_origem','produtor','escopo'):
        if key in data and (not isinstance(data[key],str) or not data[key].strip()):
            raise InvalidInput(f'{key} exige texto não vazio.')
    return data
