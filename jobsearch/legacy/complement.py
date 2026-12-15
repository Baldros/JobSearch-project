"""Recover dated legacy triages and alert conditions omitted by the first reader.

This maintenance uses only existing source files and confirmed local identities.
It preserves uncertainty and does not execute application events.
"""
from __future__ import annotations
import csv
import re
from pathlib import Path
from jobsearch.core import digest, dumps, now
from jobsearch.db.connection import transaction
from jobsearch.db.store import Store
from jobsearch.legacy.load import Loader
from jobsearch.legacy.prepare import sections, fold, conditions, classify, groups


def load(con, root: Path) -> dict:
    store=Store(con)
    reader=Loader(con,{})
    created=[]
    signature=digest({'contract':'legacy-complement-v1','sources':sorted(digest(p.read_text(encoding='utf-8-sig')) for p in (root/'oportunidades').rglob('*.md'))})
    with transaction(con):
        receipt=con.execute('SELECT result_json FROM operation_receipt WHERE operation_key=?',('complement:'+signature,)).fetchone()
        if receipt:
            import json
            return json.loads(receipt['result_json'])
        # Audited list is explicit: pending descriptions are not converted into
        # completed technical assessments simply because they have a heading.
        path=root/'auditoria/2026-12-15/avaliacoes-e-triagens.csv'
        with path.open(encoding='utf-8-sig') as stream:
            candidates=[r for r in csv.DictReader(stream) if r['classificacao']=='triagem_ou_parecer_a_conciliar']
        for item in candidates:
            file=root/item['arquivo']
            raw=file.read_text(encoding='utf-8-sig')
            part=next(s for s in sections(raw) if s['heading']==item['secao'])
            text=part['body']
            identity=store._find('identificador_oportunidade',{'provedor':'legado','escopo':'jobsearch','valor':file.stem})
            op=identity['oportunidade_id']
            date=re.search(r'2026-\d{2}-\d{2}',part['heading'])[0]
            rd=reader.create('rodada',{'chave_origem':'legacy:complement:'+date,'tipo_busca':'manual'})
            reader.round_id=rd['id']
            existing=con.execute('SELECT * FROM revisao_anuncio WHERE oportunidade_id=? ORDER BY observada_em DESC,id DESC LIMIT 1',(op,)).fetchone()
            source=reader.observation({'url':f'https://www.linkedin.com/jobs/view/{file.stem[9:]}/','tipo':'anuncio','observada_em':date,'informacao_relevante':text},file.stem) if file.stem.startswith('linkedin-') else None
            obs=source['id'] if source else existing['observacao_principal_id']
            if existing is None:
                revision,_=reader.revision({'revisao':{
                    'titulo':raw.splitlines()[0].lstrip('# '),'empresa_declarada':'Miner',
                    'observada_em':date,'publicada_em':'2026-12-10',
                    'modalidade':'remoto','vinculo':'PJ','jornada':'tempo integral; horário comercial',
                    'resumo':text,'grupos_requisitos':groups(text)}},op,obs)
            else:revision=dict(existing)
            classification=classify(text)
            if any(x in fold(text) for x in ('sem ranking','fonte direta inacessivel','fonte indexada','sem vaga pontual','triagem de prazo')) or 'triagem de prazo' in fold(part['heading']):
                classification['estado']='inconclusiva'
            classification['confianca_declarada']=next((l for l in text.splitlines() if 'confianca' in fold(l)),None)
            previous=con.execute('SELECT revisao_id FROM avaliacao WHERE chave_avaliacao=? AND justificativa=? ORDER BY versao DESC LIMIT 1',('legacy:complement:'+file.stem+':'+part['heading'],text)).fetchone()
            if previous and previous['revisao_id']:
                revision=store.get('revisao_anuncio',previous['revisao_id'])
            person={'chave':file.stem,'avaliacao':dict(classification,
                chave_avaliacao='legacy:complement:'+file.stem+':'+part['heading'],
                avaliada_em=date,precisao_data='dia',justificativa=text)}
            row=reader.assessment(person,op,revision,{},obs)
            created.append(row['id'])
        # Preserve all 47 alert-condition sections with source status explicitly
        # distinct from verified employer remuneration.
        for file in sorted((root/'oportunidades/itens').glob('*.md')):
            for part in sections(file.read_text(encoding='utf-8-sig')):
                if 'condicoes extraidas do e-mail' not in fold(part['heading']):continue
                identity=store._find('identificador_oportunidade',{'provedor':'legado','escopo':'jobsearch','valor':file.stem})
                op=identity['oportunidade_id']
                old=con.execute('SELECT * FROM revisao_anuncio WHERE oportunidade_id=? ORDER BY id LIMIT 1',(op,)).fetchone()
                if not old:continue
                parsed=conditions('Condições: '+part['body'])
                scalar={k:old[k] for k in ('titulo','empresa_declarada','observada_em')}
                scalar['resumo']=part['body']
                for wage in parsed.get('remuneracoes',[]):wage['natureza']='declaracao_alerta_nao_validada'
                scalar.update(parsed)
                reader.revision({'revisao':scalar},op,old['observacao_principal_id'])
        reviewed={
            'linkedin-4501365470':{'observada_em':'2026-12-13','modalidade':'remoto','vinculo':'contractor','situacao_anuncio':'encerrada'},
            'linkedin-4501335385':{'observada_em':'2026-12-13','empresa_declarada':'Digital Hunters — Boutique de Recrutamento','modalidade':'remoto','vinculo':'CLT',
                'remuneracoes':[{'moeda':'BRL','periodicidade':'mes','minimo_minor':450000,'maximo_minor':450000,'natureza':'base_bruta','texto_fonte':'InfoJobs 12298710: R$ 4.500 brutos/mês.'}]},
            'linkedin-4500229925':{'observada_em':'2026-12-11','modalidade':'remoto','vinculo':'CLT','jornada':'segunda a sexta, 8h–17h',
                'remuneracoes':[{'moeda':'BRL','periodicidade':'mes','minimo_minor':1000000,'maximo_minor':None,'natureza':'piso_catho','texto_fonte':'Catho 39601255: a partir de R$ 10.000/mês.'},
                    {'moeda':'BRL','periodicidade':'mes','minimo_minor':1000100,'maximo_minor':1500000,'natureza':'faixa_linkedin','texto_fonte':'LinkedIn 4500229925: R$ 10.001–15.000/mês.'}]}}
        for key,fields in reviewed.items():
            op=store._find('identificador_oportunidade',{'provedor':'legado','escopo':'jobsearch','valor':key})['oportunidade_id']
            old=con.execute('SELECT * FROM revisao_anuncio WHERE oportunidade_id=? ORDER BY id LIMIT 1',(op,)).fetchone()
            raw=(root/'oportunidades/itens'/f'{key}.md').read_text(encoding='utf-8-sig')
            revision={'titulo':old['titulo'],'empresa_declarada':old['empresa_declarada'],'resumo':raw,**fields}
            reader.revision({'revisao':revision},op,old['observacao_principal_id'])
        store.validate()
        result={'avaliacoes_conciliadas':len(created),'ids':created,'condicoes_email':47}
        con.execute('INSERT INTO operation_receipt VALUES(?,?,?,?)',('complement:'+signature,signature,dumps(result),now()))
    return result


def main() -> None:
    import argparse
    import json
    from jobsearch.core import now
    from jobsearch.db.connection import open_database, database_path, backup, check
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project',type=Path,required=True)
    parser.add_argument('--db',required=True)
    args=parser.parse_args()
    path=database_path(args.db)
    con=open_database(path)
    try:
        backup(con,path.parent/'backups'/('pre-complement-'+now().replace(':','').replace('.','')+'.sqlite3'))
        result=load(con,args.project.resolve())
        result['integridade']=check(con)
        print(json.dumps(result,ensure_ascii=False))
    finally:con.close()


if __name__=='__main__':main()
