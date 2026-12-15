"""Prepare reviewable complementary CRUD batches; never collect or interpret PDFs.

Reviewed facts are separate from the complete source ledger. Unclassified source
sections remain pending, so copying text never certifies semantic assimilation.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

from jobsearch.core import Conflict, InvalidInput, digest, normalize_url
from jobsearch.db.connection import database_path, open_database
from jobsearch.db.store import Store
from jobsearch.legacy.prepare import sections


def prepare(root: Path, store: Store) -> list[dict]:
    operations: list[dict] = []
    bundle = json.loads((root / 'data/legado-complementar.json').read_text(encoding='utf-8'))
    if bundle.get('format') != 'jobsearch.enrichment.v1':
        raise InvalidInput('Formato complementar desconhecido.')
    for index, fact in enumerate(bundle['registros']):
        identities = store.list('identificador_oportunidade', {
            'provedor': 'legado', 'escopo': 'jobsearch', 'valor': fact['oportunidade']})['rows']
        if len(identities) != 1:
            raise Conflict('Identidade legada não resolvida: ' + fact['oportunidade'])
        op = store.get('oportunidade', identities[0]['oportunidade_id'])
        apps = store.list('candidatura', {'oportunidade_id': op['id']})['rows']
        if len(apps) != 1:
            raise Conflict('Candidatura não resolvida: ' + fact['oportunidade'])
        data = dict(fact['data'], candidatura_id=apps[0]['id'])
        if fact['entity'] == 'consentimento_cadastro':
            data['site_url'] = op['site_url']
        source = fact['fonte']
        raw = (root / source['arquivo']).read_text(encoding='utf-8-sig')
        if source['trecho'] not in raw:
            raise Conflict('Fonte revisada mudou: ' + source['arquivo'])
        alias = f'f{index}'
        operations += [
            {'op': 'create', 'entity': fact['entity'], 'data': data, 'as': alias},
            {'op': 'create', 'entity': 'observacao_candidatura', 'as': alias+'s', 'data': {
                'produtor': 'legado-complementar', 'escopo': 'jobsearch',
                'chave_origem': digest({'arquivo': source['arquivo'], 'trecho': source['trecho']}),
                **source}},
            {'op': 'create', 'entity': fact['entity']+'_fonte', 'data': {
                'registro_id': {'$ref': alias+'.id'}, 'observacao_id': {'$ref': alias+'s.id'}}}]
    # Capture all source sections with a conservative decision. This is not a
    # substitute for extracting the domain fields and cannot authorize disposal.
    for path in sorted((root / 'oportunidades').rglob('*')):
        if not path.is_file() or path.suffix not in ('.md', '.json'):
            continue
        raw = path.read_bytes()
        relative = path.relative_to(root).as_posix()
        parts = sections(raw.decode('utf-8-sig')) if path.suffix == '.md' else [
            {'heading': 'JSON', 'body': raw.decode('utf-8-sig')}]
        for index, part in enumerate(parts):
            if not part['body']:
                continue
            operations.append({'op': 'create', 'entity': 'conciliacao_trecho', 'data': {
                'arquivo': relative, 'sha256': hashlib.sha256(raw).hexdigest(),
                'localizador': f'{index}: {part["heading"]}', 'categoria': 'conteudo_legado',
                'decisao': 'pendente', 'justificativa':
                    'Exige conciliação por fato; presença no inventário não prova assimilação.'}})
    site=store._find('site',{'url':'https://applicants.bairesdev.com/'})
    if site and site['estado_cadastro']=='criado':
        operations.append({'op':'update','entity':'site','key':site['url'],'expected_version':site['row_version'],'data':{'estado_cadastro':'ativo','observacoes':'Ativo segundo e-mail de 12/12; gravação/testes não verificados. Fonte: linkedin-4500095205.md, acompanhamento de 12/12.'}})
    operations.extend(alias_operations(store))
    operations.extend(report_operations(root, store))
    operations.extend(correction_operations(store))
    return operations


def report_operations(root: Path, store: Store) -> list[dict]:
    """Keep interactive narratives without fabricating another application event."""
    result = []
    for path in sorted((root/'oportunidades/execucoes').glob('*-candidaturas.md')):
        text = path.read_text(encoding='utf-8-sig')
        alias = 'manual'+path.name[:10].replace('-','')
        result.extend([
            {'op':'create','entity':'rodada','as':alias,'data':{
                'chave_origem':'legacy:interactive:'+path.stem,'tipo_busca':'manual',
                'criterios_aplicados':'Execução interativa histórica; não autoriza nova ação.'}},
            {'op':'create','entity':'relatorio','as':alias+'r','data':{
                'rodada_id':{'$ref':alias+'.id'},'titulo':text.splitlines()[0].lstrip('# '),
                'sintese':text,'cobertura_participantes':'parcial','consolidado':0,
                'limitacoes':'Narrativa histórica. Consulta de estados atuais exige candidatura/eventos; metadados de conhecimento não constituem perfil.'}}])
        keys = set(re.findall(r'(?:itens/)([^/)]+)\.md',text))
        keys.update('linkedin-'+x for x in re.findall(r'\b(4\d{9})\b',text))
        ops = set()
        for key in sorted(keys):
            ids=store.list('identificador_oportunidade',{'provedor':'legado','escopo':'jobsearch','valor':key})['rows']
            if ids: ops.add(ids[0]['oportunidade_id'])
        for op in sorted(ops):
            result.append({'op':'create','entity':'item_relatorio','data':{
                'relatorio_id':{'$ref':alias+'r.id'},'oportunidade_id':op,'participacao':'apenas_citada'}})
        exists=store.con.execute('SELECT 1 FROM relatorio r JOIN rodada d ON d.id=r.rodada_id WHERE d.chave_origem=? AND r.sintese=? AND r.consolidado=1',('legacy:interactive:'+path.stem,text.strip())).fetchone()
        if not exists:
            result.append({'op':'update','entity':'relatorio','key':{'$ref':alias+'r.id'},'expected_version':1,'data':{'consolidado':1}})
    for r in store.con.execute('SELECT r.id,s.* FROM relatorio r JOIN resumo_rodada s ON s.id=r.resumo_rodada_id'):
        for code in ('mensagens_lidas','oportunidades_distintas','novas','retomadas','avaliacoes_completas','preliminares','pendentes','fontes_inacessiveis'):
            if r[code] is None: continue
            backlog = code=='pendentes' and r['pendentes']>r['oportunidades_distintas']
            result.append({'op':'create','entity':'metrica_relatorio','data':{
                'relatorio_id':r[0],'codigo':code,'valor':r[code],'unidade':'contagem',
                'escopo':'estoque_acumulado' if backlog else 'rodada',
                'populacao':'Fila acumulada declarada no legado' if backlog else 'Participantes/mensagens da rodada documentada',
                'fonte':r['origem_declaracao'] or 'resumo_rodada'}})
    return result


def correction_operations(store: Store) -> list[dict]:
    """Reviewed semantic corrections; sealed originals remain available."""
    result=[]
    fixes={910:({}, {3:{'maximo_minor':None,'natureza':'piso_base'},4:{'natureza':'faixa_alerta'}}),
           985:({}, {8:{'natureza':'bolsa'},9:{'natureza':'auxilio_internet'}}),
           929:({'modalidade':None}, {}),945:({'modalidade':'remoto'}, {})}
    technical={'id','row_version','criado_em','hash_conteudo','hash_declaracao','consolidado'}
    for old_id,(changes,wages) in fixes.items():
        previous=store._find('correcao_revisao',{'anterior_id':old_id})
        if previous: continue
        old=store.get('revisao_anuncio',old_id)
        scalar={k:v for k,v in old.items() if k not in technical}
        alias='corrected'+str(old_id)
        scalar.update(changes)
        scalar['_conteudo']={'original':old['hash_conteudo'],'correcao':changes,'remuneracoes':wages}
        result.append({'op':'create','entity':'revisao_anuncio','as':alias,'data':scalar})
        for table in ('remuneracao','restricao_geografica','grupo_requisito'):
            for child in store.con.execute('SELECT * FROM '+table+' WHERE revisao_id=?',(old_id,)):
                data={k:v for k,v in dict(child).items() if k not in technical}
                data['revisao_id']={'$ref':alias+'.id'}
                if table=='remuneracao':data.update(wages.get(child['id'],{}))
                ca=alias+table+str(child['id'])
                result.append({'op':'create','entity':table,'as':ca,'data':data})
                if table=='grupo_requisito':
                    for req in store.con.execute('SELECT * FROM requisito WHERE grupo_id=?',(child['id'],)):
                        rd={k:v for k,v in dict(req).items() if k not in technical}
                        rd['grupo_id']={'$ref':ca+'.id'}
                        result.append({'op':'create','entity':'requisito','data':rd})
        if old_id==945:
            result.append({'op':'create','entity':'condicao_presenca','data':{
                'revisao_id':{'$ref':alias+'.id'},'obrigatoria':1,'frequencia':'mensal',
                'local':'São Paulo ou Rio de Janeiro','texto_fonte':old['resumo']}})
        result.extend([
            {'op':'update','entity':'revisao_anuncio','key':{'$ref':alias+'.id'},'expected_version':1,'data':{'consolidado':1}},
            {'op':'create','entity':'correcao_revisao','data':{'anterior_id':old_id,
                'corrigida_id':{'$ref':alias+'.id'},'motivo':'Correção de extração documentada na auditoria de 15/12/2026.'}}])
    return result


def write_new(path: Path, value: object) -> None:
    text = json.dumps(value, ensure_ascii=False, indent=2) + '\n'
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        if path.read_text(encoding='utf-8') != text:
            raise Conflict('Destino existente difere; preserve a tentativa e use outro.')
    else:
        with path.open('x', encoding='utf-8') as stream:
            stream.write(text)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', type=Path, required=True)
    parser.add_argument('--db', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    con = open_database(database_path(args.db), readonly=True)
    try:
        operations = prepare(args.project.resolve(), Store(con))
        write_new(args.output, operations)
        print(json.dumps({'operations': len(operations), 'output': str(args.output)}))
    finally:
        con.close()





def alias_operations(store: Store) -> list[dict]:
    reviewed = [
      ('linkedin-4500229925','catho','global','39601255'),
      ('linkedin-4500488724','inhire','deloitte','cd5c24e9-51ac-4d98-b8d7-43ebc5cd0f3f'),
      ('linkedin-4484276094','inhire','contabilizei','2528ced3-5a05-496c-a007-181eb5f0a83e'),
      ('linkedin-4498939253','ashby','SearchApi','49bcea08-b6b0-46c4-87c2-57f896cce7dd'),
      ('linkedin-4494696802','btg','carreiras','6271353004'),
      ('linkedin-4466580963','bcg','studenttalent','790315804297'),
      ('linkedin-4466580963','bcg','careers','57982'),
      ('linkedin-4501310161','jobbol','global','230903'),
      ('linkedin-4493232099','fullstack','talent','7925ae46-c53b-4ba2-9590-47deccf85a1e'),
      ('linkedin-4501525590','quickin','iob','6b1afc66967e2f00125d7157'),
      ('linkedin-4501562431','greenhouse','capco','8477224'),
      ('linkedin-4500095205','bairesdev','applicants','job545-ref312374'),
      ('linkedin-4501384832','gupy','prio','13020406'),
      ('linkedin-4492655776','gupy','vemsergran','12879290'),
      ('linkedin-4501335385','infojobs','global','12298710'),
      ('linkedin-4501521853','talkpush','careers','4646')]
    operations=[]
    for key,provider,scope,value in reviewed:
        identity=store.list('identificador_oportunidade',{'provedor':'legado','escopo':'jobsearch','valor':key})['rows']
        if len(identity)!=1: raise Conflict('Alias sem identidade confirmada: '+key)
        operations.append({'op':'create','entity':'identificador_oportunidade','data':{
            'oportunidade_id':identity[0]['oportunidade_id'],'provedor':provider,
            'escopo':scope.lower(),'valor':value}})
    return operations

if __name__ == '__main__':
    main()
