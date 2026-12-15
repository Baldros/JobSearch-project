"""Conservative readers of the known legacy formats.

Only dated search/assessment sections are selected. Unknown classifications and
fine-grained pairings remain absent; this reader never evaluates a candidate.
"""
from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from pathlib import Path
from typing import Any

from jobsearch.core import Conflict, InvalidInput, canonical, digest, dumps, normalize_url
from jobsearch.legacy.load import FORMAT, PARSER_VERSION

LINK=re.compile(r'\[([^\]]+)\]\(([^\s)]+)\)')
ITEM=re.compile(r'(?:^|/)itens/([^/)]+)\.md')
DATE=re.compile(r'\d{4}-\d{2}-\d{2}')
ISO=re.compile(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z')


def fold(text: str) -> str:
    return ''.join(c for c in unicodedata.normalize('NFKD',text) if not unicodedata.combining(c)).lower()


def sections(text: str) -> list[dict[str,str]]:
    result=[]
    stack: list[tuple[int,str]]=[]
    title=''
    lines=[]
    for line in text.splitlines():
        heading=re.match(r'^(#{1,6})\s+(.+)$',line)
        if heading:
            result.append({'heading':title,'path':' > '.join(x[1] for x in stack),'body':'\n'.join(lines).strip()})
            level=len(heading[1])
            stack=[entry for entry in stack if entry[0]<level]
            title=heading[2]
            stack.append((level,title))
            lines=[]
        else:
            lines.append(line)
    result.append({'heading':title,'path':' > '.join(x[1] for x in stack),'body':'\n'.join(lines).strip()})
    return result


def excluded_heading(heading: str) -> bool:
    return bool(re.search(r'candidatur|acompanhamento|retorno da selecao|boas.vindas|formulario|curriculo|documentos ufrj|confirmacao (?:recebida|da inscricao|e boas)|envio manual|autenticacao',fold(heading)))


def scrub_paragraphs(text: str) -> str:
    """Remove factual application updates, not generic search limitations."""
    blocks=[]
    for paragraph in re.split(r'\n\s*\n',text):
        normalized=fold(paragraph)
        positive=re.search(r'candidaturas?.{0,45}(?:enviad|confirmad|recebid)|(?:negativa|rejeicao).{0,35}(?:britecore|candidatur)|teste.{0,30}prio|curriculo.{0,30}anexad',normalized)
        negative=re.search(r'nao houve|nenhuma|nenhum formulario|sem envio|nao enviada|nao aceita',normalized)
        if positive and not negative:
            continue
        blocks.append(paragraph)
    return '\n\n'.join(blocks).strip()


def search_text(text: str) -> tuple[str,bool]:
    kept=[]
    removed=False
    for part in sections(text):
        if excluded_heading(part['path']):
            removed=True
            continue
        body=scrub_paragraphs(part['body'])
        removed |= body!=part['body']
        if part['heading']:
            kept.append('## '+part['heading']+'\n\n'+body)
        elif body:
            kept.append(body)
    return '\n\n'.join(kept).strip(),removed


def assessment_section(text: str,date: str,kind: str) -> tuple[str,str] | None:
    selected=[]
    headers=[]
    for part in sections(text):
        path=fold(part['path'])
        if excluded_heading(part['path']):
            continue
        if date in part['path'] and re.search(r'avalia|parecer|verificacao|triagem de prazo',path):
            if kind=='busca_ativa' and ('e-mail' in path or 'email' in path):
                continue
            if kind=='email' and 'busca ativa' in path:
                continue
            body=scrub_paragraphs(part['body'])
            if body:
                selected.append(body)
                headers.append(part['heading'])
    return ('\n\n'.join(selected),'; '.join(headers)) if selected else None


def labeled(text: str,label: str) -> str | None:
    pattern=re.compile(r'\*\*'+re.escape(label)+r'\s*:?\*\*\s*:?\s*(.*?)(?=\n\s*\n|\n\s*\*\*|\Z)',re.I|re.S)
    match=pattern.search(text)
    if match:
        return match[1].strip()
    match=re.search(re.escape(label)+r'(?: sugerido)?\s*:\s*(.+?)(?=\n\s*\n|\Z)',text,re.I|re.S)
    return match[1].strip() if match else None


TOPICS=[('python','Python',r'\bpython\b'),('java','Java',r'\bjava\b'),('dotnet','.NET / C#',r'\.net\b|c#'),
        ('react','React',r'\breact\b'),('rag','RAG',r'\brag\b'),('llm','LLMs',r'\bllms?\b'),
        ('postgresql','PostgreSQL',r'\bpostgres(?:ql)?\b'),('sql','SQL',r'\bsql\b'),
        ('testes','Testes',r'\btestes?\b'),('aws','AWS',r'\baws\b'),('azure','Azure',r'\bazure\b'),
        ('ingles','Inglês',r'\bingles\b'),('typescript','TypeScript',r'\btypescript\b')]


def requirement(text: str) -> dict[str,Any]:
    return {'enunciado':text,'categoria':'declarado_na_fonte','temas':[
        {'codigo':code,'nome':name,'categoria':'assunto_da_vaga',
         'criterio':'Ocorrência literal no enunciado; não determina domínio pessoal ou obrigatoriedade.'}
        for code,name,pattern in TOPICS if re.search(pattern,fold(text))]}


def groups(text: str) -> list[dict[str,Any]]:
    value=labeled(text,'Requisitos')
    if not value:
        return []
    # This explicit alternative occurs in the source and is not an inferred skill profile.
    backend=re.search(r'Backend Python,\s*C#/\.NET ou Java',value,re.I)
    result=[]
    if backend:
        result.append({'operador':'qualquer','importancia':'nao_informada',
                       'requisitos':[requirement(t) for t in ('Backend Python','Backend C#/.NET','Backend Java')]})
        value=value[:backend.start()]+value[backend.end():]
        parts=[v.strip(' ,.;') for v in value.split(',') if v.strip(' ,.;')]
    else:
        # A paragraph is retained as one declared requirement if its logical grouping is unknown.
        parts=[value]
    if parts:
        result.append({'operador':'todos' if backend else 'indeterminado','importancia':'nao_informada',
                       'requisitos':[requirement(t) for t in parts]})
    return result


def classify(text: str,status: str='') -> dict[str,Any]:
    intro=fold(status+' '+text[:600])
    state='inconclusiva' if re.search(r'inconclusiv|somente.indexad',intro) else 'preliminar' if 'preliminar' in intro else 'completa'
    eligibility='condicional' if 'condicional' in intro else 'incompativel' if re.search(r'incompativ|fora (?:da busca|do ranking)|job not found|nao encontrad|encerrad|prazo.{0,20}vencid',intro) else 'desconhecida'
    priority=re.search(r'prioridade(?: nesta rodada)?\s*\*?\*?\s*:?\s*\*?\*?\s*(media.alta|media.baixa|alta|media|baixa)',fold(text))
    confidence=re.search(r'confianca\s*\*?\*?\s*:?\s*\*?\*?\s*(alta|media|baixa)',fold(text))
    return {'estado':state,'elegibilidade':eligibility,
            'prioridade':re.sub(r'[^a-z]+','_',priority[1]) if priority else None,
            'prioridade_declarada':priority[0] if priority else None,
            'confianca':confidence[1] if confidence else None}


def tip(text: str,key: str) -> dict[str,Any] | None:
    action=labeled(text,'Próximo passo')
    if not action:
        return None
    action=scrub_paragraphs(action)
    if not action:
        return None
    normalized=fold(action)
    kind='verificar_informacao' if re.search(r'confirmar|conferir|verificar|esclarecer|recuperar',normalized) else 'apresentar_evidencia' if re.search(r'exemplos|evidencias|entregas|portfolio',normalized) else None
    if not kind:
        return None  # Original next step remains in the assessment; no invented classification.
    return {'chave_sugestao':key+':proximo_passo','tipo':kind,'acao_sugerida':action,
            'motivo':'Próximo passo explicitamente registrado na avaliação de origem.'}


def citations(text: str) -> list[dict[str,Any]]:
    result=[]
    for label,url in LINK.findall(text):
        if not url.startswith(('https://','http://')):
            continue
        try:
            url=normalize_url(url)
        except InvalidInput:
            continue
        if url not in {x['fonte']['url'] for x in result}:
            result.append({'fonte':{'url':url,'tipo':'codigo' if 'github.com/' in url else 'documentacao',
                                   'resultado_acesso':'nao_informado','alcance':'Citação no trecho histórico, não uma nova consulta.'},
                           'tipo':'citacao_documentada','descricao_observada':label,
                           'limites':'Atribuição geral na avaliação; nenhum pareamento por requisito foi inventado.'})
    return result


def conditions(text: str) -> dict[str,Any]:
    """Extract explicit condition labels only; avoid treating commentary as an offer."""
    value=labeled(text,'Condições') or text
    if not value:
        return {}
    normalized=fold(value)
    result: dict[str,Any]={}
    if re.search(r'\bhibrid[oa]\b',normalized):
        result['modalidade']='hibrido'
    elif re.search(r'\bremot[oa]\b',normalized) and not re.search(r'nao (?:e |ha |constitui |confirma(?:cao de )?)(?:[^.;]{0,25})remot',normalized):
        result['modalidade']='remoto'
    elif re.search(r'\bpresencial\b',normalized) and not re.search(r'nao.{0,15}presencial',normalized):
        result['modalidade']='presencial'
    if re.search(r'(?:exclusiv[oa]|residentes?|incluindo|aceita|somente).{0,35}brasil',normalized):
        result['restricoes_geograficas']=[{'regra':'inclusao','pais_iso':'BR','texto_fonte':value}]
    for pattern,field in [(r'\b(?:CLT|PJ|contractor|freelancer)\b','vinculo'), (r'\b\d+(?:[–-]\d+)?\s*h/(?:semana|dia)|\btempo integral\b','jornada'), (r'\b(?:Eastern Time|CST|CET|Pacific)\b','sobreposicao_fuso')]:
        found=re.search(pattern,value,re.I)
        if found and not re.search(r'nao.{0,12}$',fold(value[max(0,found.start()-15):found.start()])):
            result[field]=found[0]
    deadline=re.search(r'prazo\s*:?\s*(\d{2})/(\d{2})/(\d{4})',value,re.I)
    if deadline:result['prazo']=f'{deadline[3]}-{deadline[2]}-{deadline[1]}'
    wages=[]
    # Values without an explicit currency or contextual certainty remain in the text.
    if not re.search(r'indexad|agregador|pretensao|formulario|nao e oferta',normalized):
        for match in re.finditer(r'(BRL|USD|EUR|R\$)\s*(\d[\d.]*(?:,\d{1,2})?)(?:\s*(?:–|—|-|a)\s*(\d[\d.]*(?:,\d{1,2})?))?',value):
            def minor(amount: str) -> int:
                whole,_,fraction=amount.replace('.','').partition(',')
                return int(whole)*100+int((fraction+'00')[:2])
            low=minor(match[2]); high=minor(match[3]) if match[3] else low
            tail=fold(value[match.end():match.end()+20])
            period='mes' if re.match(r'\s*(?:/mes|mensal)',tail) else 'ano' if re.match(r'\s*(?:/ano|anual)',tail) else 'hora' if re.match(r'\s*(?:/h\b|/hora|por hora)',tail) else None
            floor=bool(re.search(r'a partir de\s*$',fold(value[max(0,match.start()-15):match.start()])))
            ceiling=bool(re.search(r'ate\s*$',fold(value[max(0,match.start()-6):match.start()])))
            wages.append({'moeda':'BRL' if match[1]=='R$' else match[1],'periodicidade':period,
                          'minimo_minor':None if ceiling else low,'maximo_minor':None if floor else high,'escala':2,'natureza':'piso_base' if floor else 'auxilio_internet' if re.search(r'internet\s*$',fold(value[max(0,match.start()-15):match.start()])) else 'bolsa' if re.search(r'bolsa\s*$',fold(value[max(0,match.start()-15):match.start()])) else None,'texto_fonte':value})
    if wages:
        result['remuneracoes']=wages
    return result


def identifiers(local_id: str) -> list[dict[str,str]]:
    result=[{'provedor':'legado','escopo':'jobsearch','valor':local_id}]
    match=re.fullmatch(r'(linkedin|catho)-(\d+)',local_id)
    if match:
        result.append({'provedor':match[1],'escopo':'global','valor':match[2]})
    return result


def mentions(text: str) -> dict[str,dict[str,Any]]:
    result={}
    heading=''
    for line in text.splitlines():
        if line.startswith('#'):
            heading=line.lstrip('# ')
        if not line.startswith('|'):
            continue
        for label,url in LINK.findall(line):
            match=ITEM.search(url)
            if not match:
                continue
            order=re.match(r'\|\s*(\d+)\b',line)
            result.setdefault(match[1],{'titulo':label,'contexto':heading,'ordem':int(order[1]) if order else None})
    return result


class Preparer:
    def __init__(self,root: Path):
        self.root=root.resolve()
        self.cache: dict[str,str]={}
        self.files: dict[str,dict[str,Any]]={}
        self.aliases: dict[str,str]={}
        self.alias_groups: dict[str,set[str]]={}
        self.seen: set[str]=set()
        self._discover_aliases()

    def read(self,path: Path,scope: str, *, partial: bool=True) -> str:
        relative=path.resolve().relative_to(self.root).as_posix()
        if path.suffix not in ('.md','.json'):
            raise InvalidInput('Preparação aceita apenas Markdown/JSON do recorte; nunca PDFs.')
        if relative not in self.cache:
            raw=path.read_bytes()
            self.cache[relative]=raw.decode('utf-8-sig')
        self.files[relative]={'arquivo':relative,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
            'secoes_incluidas':scope,'formato':path.suffix.lstrip('.'),'parcial':partial}
        return self.cache[relative]

    def _discover_aliases(self) -> None:
        for path in sorted((self.root/'oportunidades/coletas').glob('*.json')):
            data=json.loads(path.read_text(encoding='utf-8-sig'))
            for record in data.get('additional_existing_records',[]):
                if isinstance(record,dict) and record.get('canonical_id') and record.get('ats'):
                    owner=record['canonical_id']
                    members={owner,record['ats'],*record.get('aliases',[])}
                    for member in members:
                        if member in self.aliases and self.aliases[member]!=owner:
                            raise Conflict('Declarações de aliases incompatíveis; preparação interrompida.')
                        self.aliases[member]=owner
                    self.alias_groups.setdefault(owner,set()).update(members)

    def owner(self,key: str) -> str:
        return self.aliases.get(key,key)

    def evidence_citations(self,text: str,ficha: Path) -> list[dict[str,Any]]:
        result=citations(text)
        for _,link in LINK.findall(text):
            if not link.startswith('../evidencias/') or not link.endswith('.md'):
                continue
            path=(ficha.parent/link).resolve()
            if path.parent != (self.root/'oportunidades/evidencias').resolve() or not path.is_file():
                continue
            note=self.read(path,'evidências já citadas pela avaliação; sem inventário de capacidades')
            for block in re.split(r'\n\s*\n',note):
                for evidence in citations(block):
                    url=evidence['fonte']['url']
                    if 'github.com/' not in url:
                        continue
                    evidence['trecho_relevante']=block
                    evidence['limites']='Nota de evidências citada como conjunto. Não atribui cada arquivo a um requisito nem comprova autoria/produção.'
                    evidence['_origem']={'arquivo':path.relative_to(self.root).as_posix(),'localizador':evidence['descricao_observada']}
                    evidence['arquivo_citado']=evidence['descricao_observada']
                    sha=re.search(r'\b[0-9a-f]{40}\b',block)
                    if sha:
                        evidence['sha']=sha[0]
                        evidence['sha_tipo']='blob' if 'sha de arquivo' in fold(block) else 'outro'
                    lines=re.search(r'(?:intervalo solicitado|linhas)\s+([0-9]+[–—-][0-9]+)',block,re.I)
                    if lines:
                        evidence['intervalo_linhas']=lines[1]
                    if not any(e.get('fonte',{}).get('url')==url for e in result):
                        result.append(evidence)
        return result

    def report(self,path: Path,date: str,kind: str) -> dict[str,Any]:
        self.files={}
        original=self.read(path,'relatório de busca sem seções de candidatura',partial=False)
        text,excluded=search_text(original)
        self.files[path.relative_to(self.root).as_posix()]['parcial']=excluded
        collection=self.root/'oportunidades/coletas'/path.with_suffix('.json').name
        data={}
        if collection.exists():
            data=json.loads(self.read(collection,'participantes/fontes/contagens de busca; demais campos excluídos'))
            if not any(k in data for k in ('records','ads','candidates')):
                raise InvalidInput(f'Formato de coleta não reconhecido: {collection.name}')
        window=data.get('window',{})
        started=data.get('started_at') or window.get('end_iso') or (ISO.search(text)[0] if ISO.search(text) else None)
        origin=f"legacy:{data.get('automation_id',kind)}:{started or digest({'title':original.splitlines()[0],'kind':kind})}"
        listed=mentions(text)
        entries=data.get('records',data.get('ads',data.get('candidates',[])))
        entries=list(entries)+[r for r in data.get('additional_ad_records',[]) if isinstance(r,dict) and r.get('id')]
        if not entries:
            entries=[{'id':key,'title':info['titulo'],'_table_context':info['contexto']} for key,info in listed.items()]
        if path.name=='2026-12-09-implantacao-amostra.md':
            # The sample does not enumerate its 18 email IDs. Only these three
            # explicitly attributable records are recoverable; coverage stays partial.
            entries=[{'id':key} for key in ('linkedin-4497322176','greenhouse-nortal-5268685007',
                                           'epam-ai-platform-engineer-bltg25pcso9lrff4wm0')]
        # Some rounds assess backlog items that are absent from that day's ads.
        present={self.owner(r['id']) for r in entries}
        references=list(data.get('assessed_ids',[]))+list(data.get('preliminary_assessment_ids',[]))
        references += [r for r in data.get('additional_existing_records',[]) if isinstance(r,str)]
        for key in references:
            if self.owner(key) not in present:
                entries.append({'id':key,'previously_indexed':True})
                present.add(self.owner(key))
        by_id={}
        for record in entries:
            key=self.owner(record['id'])
            if key not in by_id:
                by_id[key]=dict(record,id=key,_all_ids={record['id'],key})
            else:
                by_id[key]['_all_ids'].add(record['id'])
                for field in ('origins','sources','message_ids'):
                    by_id[key][field]=by_id[key].get(field,[])+record.get(field,[])
        counts=data.get('counts',{})
        assessed={self.owner(key) for key in data.get('assessed_ids',[])}
        preliminary={self.owner(key) for key in data.get('preliminary_assessment_ids',[])}
        warnings=[]
        participants=[]
        for key,record in sorted(by_id.items()):
            ficha=self.root/'oportunidades/itens'/f'{key}.md'
            raw=self.read(ficha,f'cabeçalho e avaliação de busca da rodada {date}/{kind}') if ficha.exists() else ''
            heading=raw.splitlines()[0].lstrip('# ') if raw else ''
            title=record.get('title') or heading
            pair=assessment_section(raw,date,kind) if raw else None
            status=record.get('status','')
            explicit_assessed=record['id'] in assessed or key in assessed
            explicit_preliminary=key in preliminary
            if data.get('candidates'):
                explicit_assessed=record.get('group') in ('conditional','excluded') or ('pendente' not in fold(status) and bool(status))
            if data.get('records'):
                explicit_assessed=status not in ('pending','deadline_elapsed','')
            if not data and listed.get(key):
                context=fold(listed[key]['contexto'])
                explicit_assessed=bool(pair) and 'banco de talentos' not in fold(title)
            if path.name=='2026-12-09-implantacao-amostra.md':
                explicit_assessed=bool(pair)
            assessment_text_value=pair[0] if pair else None
            talent_pool=bool(re.search(r'banco de talentos|evergreen talent pipeline',fold(assessment_text_value or title)))
            if talent_pool and not data:
                explicit_assessed=False
            if (explicit_assessed or explicit_preliminary) and not assessment_text_value:
                warnings.append({'tipo':'avaliacao_nao_estruturada','id':key,'motivo':'Não localizada seção de avaliação datada compatível; texto do relatório preservado.'})
            new=None
            if isinstance(record.get('previously_indexed'),bool):
                new=not record['previously_indexed']
            elif isinstance(record.get('new_record'),bool):
                new=record['new_record']
            elif kind=='busca_ativa':
                new=key not in self.seen
            elif date!='2026-12-10' and data.get('ads'):
                new=key not in self.seen
                # The report explicitly attributes this prior inclusion to another chat.
                if 'outro chat' in fold(text) and 'google' in fold(record.get('company','')):
                    new=False
            elif key in self.seen:
                new=False
            all_ids=set(record['_all_ids'])|self.alias_groups.get(key,set())
            ids=[]
            for local_id in sorted(all_ids):
                for ident in identifiers(local_id):
                    if ident not in ids:
                        ids.append(ident)
            sources=[]
            url=record.get('url')
            if not url and key.startswith('linkedin-'):
                url=f'https://www.linkedin.com/jobs/view/{key.removeprefix("linkedin-")}/'
            if url:
                try:
                    url=normalize_url(url)
                    sources.append({'url':url,'tipo':'mensagem' if 'mail.google.com' in url else 'anuncio',
                        'papel':'descoberta' if kind=='busca_ativa' or 'mail.google.com' in url else 'validacao',
                        'observada_em':date,'resultado_acesso':'nao_informado',
                        'informacao_relevante':f'URL citada no registro da rodada; título declarado: {title or "não informado"}. Sem nova verificação nesta importação.'})
                except InvalidInput:
                    warnings.append({'tipo':'url_excluida','id':key})
            origins=record.get('origins',record.get('sources',[]))
            origins+= [{'message_id':mid} for mid in record.get('message_ids',[])]
            if record.get('message_id'):
                origins.append(record)
            for source in origins:
                mid=source.get('message_id')
                gmail=source.get('gmail_url') or source.get('url')
                if not gmail and mid:
                    gmail='https://mail.google.com/mail/u/?authuser=amorimandre2012%40gmail.com#all/'+mid
                if not gmail or 'mail.google.com' not in gmail:
                    continue
                try:
                    gmail=normalize_url(gmail)
                except InvalidInput:
                    continue
                candidate={'url':gmail,'tipo':'mensagem','papel':'descoberta','observada_em':date,
                    'resultado_acesso':'alerta','informacao_relevante':'Mensagem de origem identificada na coleta; corpo não armazenado.'}
                if candidate not in sources:
                    sources.append(candidate)
            origin_info={'arquivo':ficha.relative_to(self.root).as_posix(),'localizador':pair[1] if pair else 'cabeçalho/condições declaradas'} if raw else {}
            person={'chave':key,'identificadores':ids,'tipo':'banco_talentos' if talent_pool or 'talent_pool' in status else 'vaga',
                'fontes':sources,'item':{'nova_na_rodada':int(new) if new is not None else None,'participacao':'considerada',
                    'nivel_informacao':'avaliacao_documentada' if pair else 'alerta_ou_cabecalho','tratamento':'pendente'}}
            if title:
                revision={'titulo':title,'empresa_declarada':record.get('company'), 'observada_em':date,
                          'resumo':labeled(assessment_text_value,'Condições') if assessment_text_value else None,'_origem':origin_info}
                if assessment_text_value:
                    revision['grupos_requisitos']=groups(assessment_text_value)
                    revision.update(conditions(assessment_text_value))
                person['revisao']=revision
            if assessment_text_value and (explicit_assessed or explicit_preliminary or (not data and explicit_assessed)):
                classification=classify(assessment_text_value,status)
                if explicit_preliminary:
                    classification['estado']='preliminar'
                assessment_key=origin+':'+key+':avaliacao'
                assessment=dict(classification,chave_avaliacao=assessment_key,avaliada_em=date,precisao_data='dia',
                    justificativa=assessment_text_value,proximo_passo=labeled(assessment_text_value,'Próximo passo'),
                    evidencias=self.evidence_citations(assessment_text_value,ficha),_origem=origin_info)
                suggestion=tip(assessment_text_value,assessment_key)
                if suggestion:
                    assessment['sugestoes']=[suggestion]
                person['avaliacao']=assessment
                person['item']['tratamento']='avaliada' if classification['estado']=='completa' else 'parcial'
            mention=listed.get(key)
            if mention:
                person['item']['grupo_destaque']=mention['contexto']
                if mention['ordem']:
                    person['item']['ordem']=mention['ordem']
            participants.append(person)
        self.seen.update(by_id)
        full=counts.get('full_assessment_records',counts.get('full_assessments',counts.get('assessments')))
        if full is None and data.get('candidates'):
            full=counts.get('conditional_assessments',0)+counts.get('outside_ranking',0)
        if full is None and counts.get('conditional_assessments') is not None:
            full=counts['conditional_assessments']
        declared_new=counts.get('new_records')
        if date=='2026-12-10' and kind=='email' and '769 fichas novas e 18 fichas existentes' in text:
            declared_new=769
        if not data and date=='2026-12-10' and kind=='busca_ativa':
            declared_new,full=8,9
        summary={'origem_declaracao':'Contagens declaradas no relatório/coleta; participantes consolidados por aliases confirmados.',
            'universo_referencia':'Rodada documentada, não todo o mercado ou caixa de e-mail.',
            'mensagens_lidas':counts.get('messages_in_window',counts.get('messages')),
            'oportunidades_distintas':len(participants),'novas':declared_new,
            'avaliacoes_completas':full,'preliminares':counts.get('preliminary_indexed_source_assessments'),
            'pendentes':counts.get('pending_evaluation_records',counts.get('pendingEvaluations',counts.get('pending_evaluations'))),
            'fontes_inacessiveis':counts.get('failed_description_attempts')}
        report={'titulo':original.splitlines()[0].lstrip('# '),'sintese':text,
            'limitacoes':'Participantes oriundos das consultas documentadas. Estruturação fina ausente quando a prosa não declara o pareamento.',
            'cobertura_participantes':'completa' if data or (date=='2026-12-10' and kind=='busca_ativa' and len(participants)==10) else 'parcial'}
        divergences=[]
        if date=='2026-12-10' and kind=='email':
            key='linkedin-4497322176'
            file=self.root/'oportunidades/itens'/f'{key}.md'
            if file.exists():
                raw=self.read(file,'avaliação 09/12 e declaração genérica pendente 10/12')
                older=assessment_section(raw,'2026-12-09','email')
                pending=next((p for p in sections(raw) if 'Situação após coleta de 2026-12-10' in p['heading']),None)
                if older and pending:
                    relative=file.relative_to(self.root).as_posix()
                    divergences=[{'chave':'legacy:vindler:avaliacao-vs-pendente','participante':key,'tipo':'estado_legado_divergente',
                        'descricao':'Avaliação datada de 09/12 e texto genérico posterior de pendência coexistem; importação não decide um estado global.',
                        'declaracoes':[{'arquivo':relative,'localizador':older[1],'texto':older[0]},
                                       {'arquivo':relative,'localizador':pending['heading'],'texto':pending['body']}]}]
        return canonical({'format':FORMAT,'preparador':PARSER_VERSION,
            'rodada':{'chave_origem':origin,'tipo_busca':kind,'iniciada_em':started,
                'fim':data.get('run_finished_at',data.get('completed_at')),'janela_inicio':window.get('start_iso'),
                'janela_fim':window.get('end_iso'),'criterios_aplicados':'E-mail: todas áreas/modalidades.' if kind=='email' else 'Busca ativa: internacional, 100% remoto do Brasil, IA/software, sem piso salarial.',
                'versao_criterios':'legado-documentado','cobertura_declarada':'parcial' if not data else 'completa',
                'limites':'Cobertura declarada das consultas; não cobre toda a internet/caixa.'},
            'relatorio':report,'resumo':summary,'participantes':participants,'proveniencia':list(self.files.values()),
            'warnings':warnings,'divergencias':divergences})


def prepare_project(root: Path,destination: Path) -> list[dict[str,Any]]:
    preparer=Preparer(root)
    reports=[]
    for path in (root/'oportunidades/execucoes').glob('*.md'):
        match=re.fullmatch(r'(\d{4}-\d{2}-\d{2})-(email|busca-ativa)\.md',path.name)
        if match:
            reports.append((match[1],0 if match[2]=='email' else 1,path,match[2].replace('-','_')))
        elif path.name=='2026-12-09-implantacao-amostra.md':
            reports.append(('2026-12-09',0,path,'manual'))
    destination.mkdir(parents=True,exist_ok=True)
    results=[]
    for date,_,path,kind in sorted(reports):
        bundle=preparer.report(path,date,kind)
        output=destination/(date+'-'+kind+'.report.json')
        content=json.dumps(bundle,ensure_ascii=False,sort_keys=True,indent=2)+'\n'
        if output.exists():
            if output.read_text(encoding='utf-8')!=content:
                raise Conflict('A preparação mudou; use outro diretório de saída para preservar a tentativa anterior.')
        else:
            with output.open('x',encoding='utf-8',newline='\n') as stream:
                stream.write(content)
        results.append({'file':str(output),'participantes':len(bundle['participantes']),
                        'avaliacoes':sum('avaliacao' in p for p in bundle['participantes']),'warnings':len(bundle['warnings'])})
    return results
