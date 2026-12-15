# Detalhes de candidatura e correção do legado

As migrações 009 e 010 ampliam a mesma CLI de CRUD. Não criam um coletor nem
autorizam ações em portais. Pretensão, remuneração do anúncio e proposta são
entidades diferentes.

Entidades novas: `pretensao_candidatura`, `resposta_formulario`,
`documento_candidatura`, `consentimento_cadastro`, `pendencia_candidatura` e
`link_candidatura`. Cada uma possui `chave_registro`, `versao`, `hash_conteudo`,
texto original, data/precisão e uma tabela `<entidade>_fonte` ligada a
`observacao_candidatura`. Fontes adicionais não exigem outra cópia do fato.

O primeiro `create` gera versão 1. Repetir o conteúdo reutiliza o registro;
alteração de conteúdo usa outro `create` com a mesma chave e gera nova versão.
Não atualizar o conteúdo de snapshots. As visões `v_<entidade>_atual` selecionam
a última versão consolidada por chave. Para consentimentos, a chave deve
identificar o ato/contexto no site, incluindo a candidatura quando pertinente.

Exemplo de consulta da pretensão da Deloitte:

```powershell
.\.venv\Scripts\python.exe -m jobsearch --json list v_pretensao_candidatura_atual --where '{"candidatura_id":14}'
.\.venv\Scripts\python.exe -m jobsearch --json list pretensao_candidatura_fonte --where '{"registro_id":1}'
.\.venv\Scripts\python.exe -m jobsearch --json list v_pendencia_candidatura_atual --where '{"estado":"aberto"}'
```

O ID do registro da primeira consulta deve ser usado na consulta de fontes;
`1` no segundo comando é apenas ilustrativo. Todas as entidades aceitam os
comandos CRUD e `batch` existentes; atualizações/exclusões exigem versão atual.

Montantes são inteiros com escala. Mínimo sem máximo significa piso sem teto
conhecido. `periodicidade=NULL` não significa mensal. Estado preenchido ou salvo
não comprova envio. O metadado de um PDF não implica ingestão do arquivo: não
inferir upload ou envio a partir da mera existência do caminho.

`metrica_relatorio` separa contagem da rodada de estoque acumulado, com população
e fonte. Não somar versões de relatórios ou misturar os dois escopos.
`condicao_presenca` registra encontro presencial obrigatório mesmo em anúncio
rotulado como remoto. Um filtro estrito deve verificar ambas as informações.

`correcao_revisao` mantém o snapshot original e aponta para uma revisão corrigida
da mesma oportunidade. `v_correcao_revisao` resolve cadeias; `v_revisoes_efetivas`
omite os snapshots substituídos. Relatórios antigos mantêm suas referências
históricas; para leitura corrigida, resolver a revisão pela visão de correções.

## Manutenção complementar

Os fatos revisados estão em `data/legado-complementar.json`, com fonte e trecho
verificados antes da preparação. A preparação é somente leitura do banco:

```powershell
.\.venv\Scripts\python.exe -m jobsearch.enrichment --project E:\JobSearch --db E:\Bancos\JobSearch\homologacao\BASE.sqlite3 --output E:\Bancos\JobSearch\importacoes\LOTE-NOVO\operacoes.json
.\.venv\Scripts\python.exe -m jobsearch --db E:\Bancos\JobSearch\homologacao\BASE.sqlite3 --json batch --file E:\Bancos\JobSearch\importacoes\LOTE-NOVO\operacoes.json --operation-key LOTE-NOVO
.\.venv\Scripts\python.exe -m jobsearch.legacy.complement --project E:\JobSearch --db E:\Bancos\JobSearch\homologacao\BASE.sqlite3
```

Preservar destinos de tentativas anteriores. O arquivo de operações contém IDs
resolvidos para a base consultada: preparar novamente ao trocar a base. Retry do
mesmo lote usa o mesmo recibo; após carga, uma nova preparação reconhece os
snapshots já selados. Alterações com versão obsoleta continuam sendo rejeitadas.

`conciliacao_trecho` inventaria seções não vazias com SHA e localizador. A decisão
inicial é pendente: presença no banco ou no inventário não certifica assimilação
de todos os fatos. A carga complementar recupera fatos revisados e narrativas,
mas não converte automaticamente toda a prosa em requisitos/respostas atômicos.
Os PDFs, documentos de conhecimentos e arquivos legados continuam preservados.
