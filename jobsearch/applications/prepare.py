"""Conservative reader of the documented application corpus.

Portal associations are reviewed below, not guessed from company names. Only
explicit status excerpts are assimilated; salary expectations and ad conditions
never become offers. Unknown formats remain in the manifest for review.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

from jobsearch.core import Conflict, digest, canonical
from jobsearch.legacy.prepare import sections, fold, identifiers
from jobsearch.applications.load import FORMAT

# Stable portal addresses cited by the known application records. A portal
# association alone does not imply that an account or password was created.
PORTALS={
 'catho-38616088':'https://www.catho.com.br/',
 'linkedin-4500229925':'https://www.catho.com.br/',
 'linkedin-4297221231':'https://www.linkedin.com/',
 'greenhouse-enumerate-4471039009':'https://job-boards.greenhouse.io/enumerate',
 'linkedin-4466580963':'https://studenttalent.bcg.com/',
 'linkedin-4484276094':'https://contabilizei.inhire.app/',
 'linkedin-4500488724':'https://deloitte.inhire.app/',
 'linkedin-4492655776':'https://vemsergran.gupy.io/',
 'linkedin-4493232099':'https://talent.fullstack.com/',
 'linkedin-4494696802':'https://carreiras.btgpactual.com/',
 'linkedin-4498355211':'https://www.alignerr.com/',
 'linkedin-4498939253':'https://jobs.ashbyhq.com/SearchApi/',
 'linkedin-4499880981':'https://nstech.inhire.app/',
 'linkedin-4500095205':'https://applicants.bairesdev.com/',
 'linkedin-4501027657':'https://www.linkedin.com/',
 'linkedin-4501057368':'https://www.jobbol.com.br/',
 'linkedin-4501095856':'https://www.jobbol.com.br/',
 'linkedin-4501310161':'https://www.jobbol.com.br/',
 'linkedin-4501335385':'https://www.infojobs.com.br/',
 'linkedin-4501365470':'https://www.linkedin.com/',
 'linkedin-4501384832':'https://prio.gupy.io/',
 'linkedin-4501521853':'https://talkpush.talkpush.com/',
 'linkedin-4501525590':'https://jobs.quickin.io/iob/',
 'linkedin-4501552099':'https://improvado.applytojob.com/',
 'linkedin-4501562431':'https://job-boards.greenhouse.io/capco',
}
PROTOCOLS={'linkedin-4492655776':'784460120','linkedin-4501384832':'785087844',
           'linkedin-4501057368':'2073862','linkedin-4501095856':'2074056','linkedin-4501525590':'MOZ1595'}
SENT=re.compile(r'candidatura enviada|enviada e confirmada|\*\*enviada\*\*|candidatura finalizada|inscricao feita com sucesso|your application has been successfully received|your application was successfully submitted|cv enviado|agradece a candidatura|confirma recebimento da inscricao|confirma recebimento da candidatura|confirma inscricao|candidatura recebida pelo btg',re.I)
NOT_SENT=re.compile(r'ainda nao enviada|nao enviada|nenhuma candidatura enviada|sem candidatura enviada|sem candidatura confirmada|candidatura nao confirmada|sem confirmacao de envio|sem envio final|sem envio confirmado|ainda sem envio confirmado|nao concluida|perfil ainda nao concluido|botao enviar candidatura segue desabilitado',re.I)


def snippets(text: str,pattern: re.Pattern) -> list[str]:
    result=[]
    # Keep a status clause, not personal/academic data from a mixed paragraph.
    for paragraph in re.split(r'\n\s*\n',text):
        normalized=fold(paragraph)
        matches=list(pattern.finditer(normalized))
        for match in matches:
            if pattern is SENT and re.search(r'(?:nao|nenhuma|sem)\s+(?:nova\s+)?$',normalized[max(0,match.start()-40):match.start()]):
                continue
            start=paragraph.rfind('\n',0,match.start())+1
            if match.start()-start>60:start=match.start()
            end=paragraph.find('. ',match.end())
            if end<0:end=min(len(paragraph),match.end()+200)
            excerpt=paragraph[start:end+1].strip()[:550]
            if excerpt and excerpt not in result:result.append(excerpt)
            break
    return result


def observation(file: str,heading: str,excerpt: str,day: str | None) -> dict:
    return {'produtor':'legado','escopo':'jobsearch','chave_origem':digest({'arquivo':file,'secao':heading,'trecho':excerpt}),
            'arquivo':file,'localizador':heading,'trecho':excerpt,'comunicada_em':day}


def prepare_project(root: Path,destination: Path) -> dict:
    root=root.resolve();records=[];manifest=[];warnings=[];pending=[]
    used=set()
    def read(path: Path,scope: str) -> str:
        relative=path.relative_to(root).as_posix();raw=path.read_bytes();used.add(relative)
        manifest.append({'arquivo':relative,'sha256':hashlib.sha256(raw).hexdigest(),'recorte':scope,'estado':'parcial'})
        return raw.decode('utf-8-sig')
    for key,url in sorted(PORTALS.items()):
        path=root/'oportunidades/itens'/f'{key}.md'
        if not path.is_file():
            warnings.append({'id':key,'motivo':'Ficha conhecida ausente'});continue
        text=read(path,'Somente trechos explícitos de cadastro, preparação, envio e acompanhamento; demais dados excluídos.')
        relative=path.relative_to(root).as_posix();events={}
        site={'url':url,'description':'Portal de candidatura citado no acervo legado; cadastro e envio são verificados separadamente.'}
        for section in sections(text):
            heading=section['heading'];name=fold(heading)
            if not re.search(r'candidatur|envio|inscri|confirmacao|retorno|solicitacao de teste|continuacao|pausa|conta criada|ativacao|^estado$',name):continue
            day_match=re.search(r'2026-\d{2}-\d{2}',heading)
            day=day_match[0] if day_match else None
            body=section['body']
            def add(event_key: str,stage: str,classe: str,result: str,excerpt: str,motive: str | None=None):
                source=observation(relative,heading,excerpt,day)
                if event_key not in events:
                    events[event_key]={'chave_evento':event_key,'tipo':event_key,
                        'etapa':{'chave_etapa':stage,'nome':stage.replace('_',' '),'classe':classe},
                        'resultado':result,'motivo':motive,'ocorrido_em':day,
                        'precisao_data':'dia' if day else 'desconhecida','observacoes':[],
                        'adocao_explicita':1,'justificativa':'Sequência de fatos explícitos revisada no acervo; não é ordem presumida de etapas.'}
                if source not in events[event_key]['observacoes']:events[event_key]['observacoes'].append(source)
            if 'retorno da selecao' in name and key=='linkedin-4297221231':
                add('reprovado','encerrado','encerrado','reprovado',body.split('\n\n')[0])
                continue
            if 'solicitacao de teste' in name and key=='linkedin-4501384832':
                add('teste_solicitado','teste_online_obrigatorio','interna','em_andamento',body.split('\n\n')[0])
                continue
            for excerpt in snippets(body,NOT_SENT):
                add('preparacao','oportunidade','oportunidade','em_andamento',excerpt)
            for excerpt in snippets(body,SENT):
                add('envio_confirmado','aplicado','aplicado','em_andamento',excerpt)
            if 'conta criada' in name and key=='linkedin-4500095205':site['estado_cadastro']='criado'
            if key=='linkedin-4466580963' and 'autenticacao manual' in name:site['estado_cadastro']='criado'
            if key in ('linkedin-4501057368','linkedin-4501095856') and 'conta gratuita' in fold(body):site['estado_cadastro']='criado'
            if 'conta catho encontrada autenticada' in fold(body):site['estado_cadastro']='criado'
            if key=='linkedin-4498355211' and 'login manual' in fold(body):site['forma_acesso']='LinkedIn'
        # One documented conflict of dates is retained, not turned into a timestamp.
        if key=='linkedin-4500229925' and 'envio_confirmado' in events:
            e=events['envio_confirmado'];e['ocorrido_em']=None;e['precisao_data']='desconhecida'
            warnings.append({'id':key,'motivo':'Execução 11/12 e data exibida 12/12 divergem; evento sem dia inferido.'})
        if 'preparacao' in events:
            e=events['preparacao']
            explicit=any(re.search(r'nao enviada|sem envio final|sem candidatura enviada|nenhuma candidatura enviada|nao concluida|botao enviar candidatura segue desabilitado',fold(o['trecho'])) for o in e['observacoes'])
            e['tipo']='nao_enviado' if explicit else 'envio_nao_confirmado'
        if events:
            priority={'preparacao':0,'envio_confirmado':1,'teste_solicitado':2,'reprovado':3}
            record={'chave':key,'identificadores':identifiers(key),'site':site,
                    'eventos':sorted(events.values(),key=lambda e:priority[e['chave_evento']])}
            if key in PROTOCOLS:record['candidatura']={'protocolo':PROTOCOLS[key],'escopo_protocolo':url}
            records.append(record)
        else:
            warnings.append({'id':key,'motivo':'Nenhum status explícito reconhecido; preservado para revisão.'})
    # Explicit user decisions are not employer rejections or failed applications.
    report=root/'oportunidades/execucoes/2026-12-13-candidaturas.md'
    text=read(report,'Decisão expressa de descartar seis estágios; demais seções permanecem no legado.')
    scope=next((s for s in sections(text) if s['heading']=='Escopo atualizado pelo usuário'),None)
    if scope and 'Descartar os seis estágios' in scope['body']:
        for number in ('4501549254','4501570258','4500576754','4491921015','4501398264','4499178504'):
            key='linkedin-'+number
            records.append({'chave':key,'identificadores':identifiers(key),'eventos':[{
                'chave_evento':'desistencia_antes_envio','tipo':'nao_enviado','etapa':{'chave_etapa':'encerrado','nome':'encerrado','classe':'encerrado'},
                'resultado':'desistencia','motivo':'Usuário descartou estágio porque a graduação já foi concluída.',
                'ocorrido_em':'2026-12-13','precisao_data':'dia',
                'observacoes':[observation(report.relative_to(root).as_posix(),scope['heading'],scope['body'].split('\n')[0],'2026-12-13')]}]})
    report=root/'oportunidades/execucoes/2026-12-14-email.md'
    text=read(report,'Aviso Jobbol sem cargo/ID preservado sem associação; confirmações podem apoiar fatos já importados.')
    for line in text.splitlines():
        if line.startswith('- Jobbol enviou aviso genérico'):
            pending.append(observation(report.relative_to(root).as_posix(),'Mudanças de acompanhamento',line,'2026-12-14'))
    # Inventory other actual application sections, including unknown reader shapes.
    for path in sorted((root/'oportunidades').rglob('*.md')):
        relative=path.relative_to(root).as_posix()
        if relative in used:continue
        body=path.read_text(encoding='utf-8-sig')
        is_report=path.parent.name=='execucoes' and 'candidaturas' in path.name
        if is_report or re.search(r'^##+ .*(?:Candidatura|candidatura|[Ee]nvio confirmado)',body,re.M):
            manifest.append({'arquivo':relative,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
                             'estado':'parcial' if is_report else 'pendente','recorte':'Fonte complementar: estados confirmados representados nas fichas; avaliação/perfil e demais seções preservados no legado.' if is_report else 'Formato não classificado automaticamente; preservado para revisão.'})
    bundle=canonical({'format':FORMAT,'preparador':'1.0.0','registros':records,'observacoes_pendentes':pending,
                      'manifesto':manifest,'warnings':warnings})
    destination.parent.mkdir(parents=True,exist_ok=True)
    content=json.dumps(bundle,ensure_ascii=False,sort_keys=True,indent=2)+'\n'
    if destination.exists():
        if destination.read_text(encoding='utf-8')!=content:raise Conflict('Preparação mudou; escolha outro destino para preservar a tentativa.')
    else:
        with destination.open('x',encoding='utf-8',newline='\n') as stream:stream.write(content)
    return {'file':str(destination),'registros':len(records),'eventos':sum(len(r['eventos']) for r in records),
            'fontes':sum(len(e['observacoes']) for r in records for e in r['eventos']),
            'warnings':warnings,'manifesto':len(manifest)}
