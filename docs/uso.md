# Operação da base de relatórios

A mesma CLI também opera a expansão de [sites, candidaturas e propostas](candidaturas.md).
O guia abaixo conserva o contrato comum de CRUD e manutenção.

Base operacional: `E:\Bancos\JobSearch\jobsearch.sqlite3`. Python 3.13, biblioteca
padrão, sem servidor ou dependências de terceiros. O ambiente `.venv` já está pronto.
Para recriá-lo nesta máquina, use o executável real do Python 3.13 ou `py -V:3.13`
quando o alias estiver funcional, seguido de `-m venv .venv`.

## Configuração

Precedência: `--db`, `JOBSEARCH_DB`, `database.path` em `jobsearch.local.toml`.
Este arquivo local já aponta para a base operacional e é ignorado pelo Git.
`config.example.toml` é o exemplo versionado. Caminhos devem ser absolutos;
abrir um caminho inexistente gera erro e não cria um banco vazio.

Execute os exemplos a partir de `E:\JobSearch`. A CLI sempre retorna JSON:
`ok/data` no sucesso; `ok/error.code/error.message` no erro. `--json` compacta a saída.

## Consultas e CRUD

```powershell
.\.venv\Scripts\python.exe -m jobsearch --json list relatorio
.\.venv\Scripts\python.exe -m jobsearch --json get oportunidade --key 1
.\.venv\Scripts\python.exe -m jobsearch --json list item_relatorio --where '{"relatorio_id":7}' --limit 100 --offset 0 --order oportunidade_id
.\.venv\Scripts\python.exe -m jobsearch --json list v_cobertura_novas
```

Filtros são igualdades com parâmetros, inclusive `null`. Ordenação aceita coluna ou
`-coluna` para decrescente; paginação usa `next_offset`. O limite máximo é 1000.
Visões aceitam `list`; tabelas aceitam os cinco comandos CRUD e `batch`.
Chaves compostas são objetos JSON, por exemplo
`--key '{"relatorio_id":7,"oportunidade_id":1}'` em `item_relatorio`.

`create` recebe um objeto JSON por `--file arquivo.json`, ou `--file -` via stdin.
Exemplo de corpo de oportunidade:

```json
{"tipo":"vaga","identificadores":[{"provedor":"linkedin","escopo":"global","valor":"ID-REAL-DO-ANUNCIO"}]}
```

`update` e `delete` exigem `--key` e `--expected-version` igual à `row_version`
consultada. Em `update`, `--file` contém somente os campos alterados. Por exemplo,
arquivar uma oportunidade usa `{"arquivada_em":"2026-12-14"}`. A versão é incrementada
pela operação; leitura seguida de atualização com versão obsoleta falha com conflito.
Exclusão é restrita por FKs; arquivar preserva os registros históricos.

Revisões, avaliações, relatórios, resumos e sugestões são registros de conteúdo
versionado. Mudanças de conteúdo usam `create` e preservam a versão anterior.
`consolidado=1` sela o registro e seus filhos; a carga do legado faz isso automaticamente.
Não editar um hash para contornar o versionamento.

## Transações em lote

`batch --file operacoes.json --operation-key CHAVE-ESTAVEL` executa uma lista
atômica. Cada operação tem `op`, `entity`, `data` ou `key`; atualizações e exclusões
incluem `expected_version`. `as` nomeia um resultado e `{"$ref":"nome.id"}` permite
referenciá-lo nas operações seguintes. O [exemplo mínimo](exemplos/batch.json)
cria uma rodada, uma oportunidade e sua participação pendente num relatório.
Use-o apenas numa base de exemplos/homologação:

```powershell
.\.venv\Scripts\python.exe -m jobsearch --db E:\Bancos\JobSearch\homologacao\exemplos.sqlite3 --json batch --file docs\exemplos\batch.json --operation-key exemplo-1
```

A chave de operação tem recibo gravado junto à transação. Repetir a mesma chave
e o mesmo conteúdo retorna o resultado anterior; conteúdo diferente com a mesma
chave falha. A unicidade de identidades e conteúdo também protege gravações com
outra chave. Não misturar entidades de tarefas distintas no mesmo lote.

## SQL e Python

As sete visões analíticas estão descritas no [schema](schema.md). São recortes por
`relatorio_id`; se uma rodada tiver mais versões, escolha a versão desejada antes
de somar dados. Não some todas as versões como se fossem buscas independentes.

```python
from jobsearch.db.connection import database_path, open_database

con = open_database(database_path(), readonly=True)
try:
    rows = con.execute('''
        SELECT c.* FROM v_cobertura_novas c
        JOIN relatorio r ON r.id=c.relatorio_id
        WHERE r.versao=(SELECT max(x.versao) FROM relatorio x WHERE x.rodada_id=r.rodada_id)
    ''').fetchall()
    print([dict(row) for row in rows])
finally:
    con.close()
```

Resultados desconhecidos permanecem `NULL`; não convertê-los automaticamente em
zero ou incompatibilidade. Moedas e periodicidades diferentes não são comparáveis
sem tratamento explícito; valores monetários são inteiros divididos por `10**escala`.

## Manutenção separada

```powershell
.\.venv\Scripts\python.exe -m jobsearch.maintenance check
.\.venv\Scripts\python.exe -m jobsearch.maintenance backup --destination E:\Bancos\JobSearch\backups\copia-com-nome-novo.sqlite3
.\.venv\Scripts\python.exe -m jobsearch.maintenance migrate
.\.venv\Scripts\python.exe -m unittest discover -v
```

`init` cria deliberadamente uma base nova, sem sobrescrever arquivos.
`migrate` valida checksums, faz backup antes de aplicar mudanças pendentes e
rejeita migrações já aplicadas que tenham sido editadas. Backups usam a API SQLite,
validam integridade e exigem destino novo. Para ensaiar restauração, use a cópia
num caminho de homologação e execute `check` e as consultas de aceitação nela.
Não substituir a base ativa com conexões abertas.

Conexões habilitam FKs, usam journal DELETE e espera de cinco segundos. Escritas
usam `BEGIN IMMEDIATE`, commit ou rollback explícitos. Códigos de saída:
1 erro geral, 2 entrada inválida, 3 ausente, 4 conflito, 5 integridade, 6 banco ocupado.
Após um erro de banco ocupado, repita a operação com sua chave original.

A CLI não pesquisa fontes, avalia candidatos, envia mensagens ou altera schedulers.
O [contrato de ingestão](ingestao.md) documenta as ferramentas de migração.


Detalhes contextuais, pretensões e manutenção complementar: [guia](detalhes-candidaturas.md).
