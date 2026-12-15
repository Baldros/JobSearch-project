# Registro das rodadas de e-mail e busca ativa pela CLI

Este procedimento se aplica somente às duas buscas. O scheduler de referências,
seu prompt, horário, fluxo e arquivos não mudam. Leia também `docs/uso.md`,
`docs/schema.md` e o exemplo `docs/exemplos/rodada-agendada.batch.json`.

## Preparação e leitura

Trabalhe em `E:\JobSearch`, com `.\.venv\Scripts\python.exe`. Use sempre o destino
explícito `--db E:\Bancos\JobSearch\jobsearch.sqlite3`, antes do subcomando.
A interface de gravação é `python -m jobsearch`, somente CRUD. Não usar SQL de
escrita, `jobsearch.legacy`, importação de Markdown ou criação de scripts auxiliares
como caminho operacional. Se faltar a base, schema ou permissão, registrar bloqueio;
não inicializar/substituir o banco nem mudar o destino silenciosamente.

```powershell
.\.venv\Scripts\python.exe -m jobsearch --db E:\Bancos\JobSearch\jobsearch.sqlite3 --json list identificador_oportunidade --where '{"provedor":"linkedin","escopo":"global","valor":"ID-REAL"}'
.\.venv\Scripts\python.exe -m jobsearch --db E:\Bancos\JobSearch\jobsearch.sqlite3 --json list v_relatorio_participantes --where '{"oportunidade_id":123}' --limit 100
```

Percorra `next_offset` até esgotar a consulta. Para cada rodada histórica consulte
`relatorio` e use sua maior `versao`; a ordem numérica do ID da oportunidade não
determina atualidade. Consulte avaliação, revisão e resultados pelos IDs retornados.
Inclua aliases `legado/jobsearch/<id-antigo>` ao localizar pendências dos controles.
As fontes compartilhadas usam as mesmas chaves e tipos da base existente.
Não alterar o tipo de uma fonte de anúncio só porque foi citada como evidência.

Fixe início UTC e uma chave `scheduled:<automation_id>:<inicio-UTC>`; retomar a
mesma execução conserva essa chave, janela e identificadores. Uma nova execução
tem outra chave. O mesmo dia pode ter várias rodadas. Antes de escrever, identifique
quais oportunidades já existiam. `nova_na_rodada` refere-se à primeira descoberta
no projeto, não a nova mensagem, fonte, avaliação ou participação.

Use o banco para reconciliar backlog com as filas dos controles e o legado:
pendência antiga já resolvida não exige nova avaliação automática. Uma vaga com
mudança material pode ser retomada com nova avaliação e `nova_na_rodada=0`.
Eventos de envio, retorno ou seleção são separados das tabelas de relatórios.
O fluxo de e-mail também os registra nas tabelas da expansão, seguindo
`fluxos/acompanhamento-email.md`, e deve conferir ambos antes de avançar o checkpoint.
A busca ativa mantém seu escopo atual. PDFs e inventário de conhecimentos não são entradas.

## Gravação e integridade

Prepare operações JSON de CRUD, em UTF-8, em
`E:\Bancos\JobSearch\operacoes\<fluxo>\<chave-de-execucao-segura>\`.
Use nomes de arquivo válidos no Windows, sem os dois-pontos da chave UTC.
Esses arquivos são requisições/recibos técnicos para retomada, não relatórios
paralelos. Não salvar corpos integrais de mensagens, credenciais ou tracking.
Não criar novas fichas/relatórios/coletas/evidências em oportunidades/.
Notas de navegação continuam em referencias/descobertas/, para o fluxo semanal.

1. Criar/reutilizar `rodada`, `oportunidade` com identificadores confirmados, `fonte`,
   `observacao_fonte` e `ocorrencia_oportunidade`. `create oportunidade` resolve IDs
   no banco dentro da transação; nunca fundir por título/empresa. IDs conflitantes
   impedem a gravação, sem escolher um vencedor por suposição.
2. Criar/reutilizar `revisao_anuncio` e seus filhos: condições, remunerações,
   grupos/requisitos e temas com critério explícito. Essencial/desejável e AND/OR
   devem refletir a descrição. Ausência é NULL/desconhecido, não zero. Valores
   monetários são inteiros com escala, moeda e periodicidade declaradas.
3. Gravar avaliação datada com justificativa, elegibilidade, prioridade, confiança,
   evidências e resultados por requisito fundamentados. Separar suporte, parcial,
   desconhecido e incompatibilidade comprovada. Evidência geral fica ligada à
   avaliação; só fazer vínculo por requisito quando houver fundamento. Guardar
   URL, arquivo, SHA/tipo, linhas e alcance quando disponíveis, sem perfil pessoal.
4. Criar dicas somente quando pertinentes, com ação/motivo/contexto. Reutilizar
   dicas já existentes via `relatorio_sugestao`; não duplicá-las a cada relatório.
5. Criar `resumo_rodada`, `relatorio`, todos os `item_relatorio` (inclusive pendentes,
   inacessíveis e descartados, não só destaques) e vínculos de dicas. Distinguir
   novidade, completa/preliminar/inconclusiva, retomada e cobertura parcial.
   Consultas e paginação/cobertura detalhada cabem nos textos definidos da rodada
   e do relatório. Não adicionar colunas inexistentes para contadores.
6. Selar revisões, avaliações, resumos, dicas e relatório com `consolidado=1`, após
   seus filhos, com `expected_version` atual. Reutilizar snapshots já selados sem
   tentar atualizá-los. Um relatório novo aponta para as versões históricas corretas.

Cada agregado versionado deve receber `_conteudo` com seus fatos e filhos,
incluindo o conjunto de participantes no relatório e a revisão avaliada na
avaliação. A CLI calcula o SHA-256. Não usar só a síntese, data ou um hash arbitrário:
isso ocultaria mudanças nos filhos. Ordenar conjuntos por identificadores estáveis;
não incluir caminho de requisição, hora de retry ou ID aleatório no conteúdo.
`versao`, IDs e `row_version` são gerados; referências locais usam `as`/`$ref`.
O exemplo mostra uma rodada inteiramente nova; adaptar as operações à leitura
prévia, retirando atualizações de selagem para registros já consolidados.

```powershell
.\.venv\Scripts\python.exe -m jobsearch --db E:\Bancos\JobSearch\jobsearch.sqlite3 --json batch --file CAMINHO-ABSOLUTO-DO-LOTE.json --operation-key CHAVE-ESTAVEL-DO-LOTE
```

Até 10000 operações por lote. Preferir um lote atômico completo quando couber;
se precisar dividir, usar partes estáveis e imutáveis (`...:parte:001`, etc.) e um
lote final que consolide o relatório. Nunca selar o relatório antes de completar
seus participantes. Retry após erro de banco ocupado ou resposta perdida usa
**a mesma chave e o mesmo payload**. Conteúdo corrigido usa outra chave de operação,
preservando a rodada lógica e reconciliando as partes já confirmadas.
O recibo e os dados são confirmados juntos. Em conflito de versão/identidade,
reler e corrigir; não trocar o ID para contornar a deduplicação.

## Conferência e checkpoint

Exigir exit code zero e `ok=true`. Reler pela CLI o relatório retornado, confirmar
`consolidado=1`, participantes, avaliações/resultados, sugestões e `v_cobertura_novas`
para aquele `relatorio_id`. Conferir denominadores e ausência de multiplicação de
oportunidades; outra rodada pode referenciar uma avaliação antiga sem contá-la
como nova avaliação da rodada atual. Uma taxa incoerente ou desconhecida não deve
ser preenchida por suposição. No chat, citar fontes externas e IDs do relatório.

Somente então atualizar o controle **do fluxo atual**. Manter nele janela, cursor,
IDs processados e filas de retomada; o controle não substitui o relatório. Adicionar
`last_database_report` com `database`, `rodada_id`, `relatorio_id`, `versao` e
`operation_keys`, além de `report_storage="sqlite"`. Campos antigos `last_run_report`,
`last_collection_file` e referências Markdown são históricos: não criar arquivos
para satisfazê-los; a referência atual passa a ser `last_database_report`.

Se a gravação ou conferência falhar, não avançar a janela concluída. Guardar a
requisição e a pendência de retomada, registrar o bloqueio no chat e preservar o
último checkpoint completo. Coleta parcial pode ser persistida como relatório
parcial, mantendo a janela pendente. Não alterar hoje os controles apenas para
declarar a adaptação; eles avançam na próxima execução real confirmada.

O descarte do legado exige reconciliação final e confirmação de uma gravação real
pelos novos fluxos. Esta adaptação não autoriza apagar arquivos.


## Detalhes e correções do legado

Leia `docs/detalhes-candidaturas.md`. Consulte identidades e fatos atuais pela CLI,
resolva `correcao_revisao` quando necessário e use `metrica_relatorio` com escopo.
Pretensão não é proposta. Respostas, documentos, consentimentos e pendências usam
entidades próprias com fonte; repetir uma mensagem acrescenta fonte ao fato
existente. Registros históricos não autorizam nova ação nem regressão de estado.
Se a fonte não comprova conclusão, mantenha desconhecido. A fila
`conciliacao_trecho` pendente não autoriza descarte ou afirmação de completude.
