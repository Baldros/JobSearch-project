# Validação da expansão — 14/12/2026

Base: `E:\Bancos\JobSearch\jobsearch.sqlite3`. Migrações 004–008 aplicadas após
homologação de uma cópia preenchida. Os registros anteriores foram comparados
linha a linha e preservados, exceto pelo incremento da row_version das oportunidades
que receberam o novo vínculo de site.

| Registros da expansão | Quantidade |
|---|---:|
| Sites | 20 |
| Candidaturas/processos | 31 |
| Etapas locais / eventos | 37 / 37 |
| Observações / vínculos evento-fonte | 41 / 45 |
| Propostas / condições | 0 / 0 |
| Observação sem vaga identificada | 1 |

Foram conciliados 30 itens parciais de manifesto. O total de oportunidades passou
de 885 para 886: Miner, antes fora da ingestão automática, agora tem seu processo
de preparação registrado. Isso não o marcou como enviado.

Há 17 envios confirmados (16 em andamento e um reprovado), seis desistências de
estágios antes do envio, cinco preparações explicitamente sem envio e três com envio
ainda não confirmado. Outras 855 oportunidades continuam sem processo conhecido.

Casos conferidos: BCG enviada após rascunho; BTG confirmada por e-mail posterior;
BriteCore reprovado com motivo desconhecido; PRIO com teste solicitado, sem conclusão
presumida; BairesDev/Alignerr sem envio confirmado; Jobbol Cloud enviado após preparação.
A divergência THS entre execução de 11/12 e data exibida 12/12 foi preservada com
data do fato desconhecida. Um aviso genérico Jobbol está pendente, sem associação.

Credenciais reais não estavam explicitamente documentadas e permanecem vazias.
Descrições iniciais indicam o contexto de portal de candidatura e podem ser editadas.
Não houve proposta inequívoca no corpus: pretensões/faixas de anúncios não viraram
ofertas. Propostas, revisões e benefícios foram exercitados com dados fictícios.

Reimportar o lote retornou `reused`, sem mudança de contagens de negócio ou recibos.
Integridade e FKs passaram. A aceitação da fase 1 permanece 6/17, com duas retomadas
e oito avaliações completas no relatório de 13/12.

Backups anterior e expandido foram restaurados e conferidos em arquivos distintos,
todos sob `E:\Bancos\JobSearch`:

- `backups/pre-candidaturas-2026-12-14.sqlite3`
- `homologacao/restauracao-pre-candidaturas-2026-12-14.sqlite3`
- `backups/candidaturas-validada-2026-12-14-v2.sqlite3`
- `homologacao/restauracao-candidaturas-2026-12-14-v2.sqlite3`

Entradas, manifesto e resultado `validacao-v2.json` ficam em `importacoes/2026-12-14-candidaturas/`.
As confirmações adicionais BCG/IOB acrescentaram duas fontes, sem outro evento ou
processo. A primeira preparação, backups e validação continuam preservados.
Os testes cobrem SQLite real, CLI por subprocesso, exemplos, concorrência, rollback,
unicidade, estado incompleto, retificações, fontes repetidas, mensagens antigas,
valores monetários e imutabilidade das condições. A fase 1 mantém sua cobertura.

**36 testes passaram.** Hashes de 29 arquivos protegidos (PDFs, schedulers,
checkpoints e fluxo de referências) permaneceram idênticos aos do início da execução.

O acompanhamento agendado específico permanece em aberto. Schedulers e checkpoints
não foram alterados nesta expansão. PDFs e acervo legado permanecem preservados.
