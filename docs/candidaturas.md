# Sites, candidaturas e propostas pela CLI

Use `.\.venv\Scripts\python.exe -m jobsearch` a partir de `E:\JobSearch`.
A configuração local aponta para `E:\Bancos\JobSearch\jobsearch.sqlite3`;
`--db` escolhe explicitamente outra base existente. A interface continua CRUD.

## Consultar

```powershell
.\.venv\Scripts\python.exe -m jobsearch --json list site
.\.venv\Scripts\python.exe -m jobsearch --json list oportunidade --where '{"site_url":"https://www.jobbol.com.br/"}'
.\.venv\Scripts\python.exe -m jobsearch --json list v_candidaturas --where '{"situacao_envio":"aplicado"}'
.\.venv\Scripts\python.exe -m jobsearch --json list candidatura --where '{"oportunidade_id":123}'
.\.venv\Scripts\python.exe -m jobsearch --json list v_historico_candidatura --where '{"candidatura_id":12}'
.\.venv\Scripts\python.exe -m jobsearch --json list v_observacoes_pendentes
.\.venv\Scripts\python.exe -m jobsearch --json list v_propostas --where '{"versao_vigente":1}'
```

IDs são ilustrativos; consulte os reais. Percorra `next_offset` até esgotar a consulta.
Histórico informa `consolidado`, `retificado`, `estado_atual` e quantidade de fontes.
`v_eventos_efetivos` mostra fatos confirmados não retificados. Ordenar por data/ID
para apresentação não escolhe automaticamente o estado atual.

## Sites e contas

`site.url` é PK textual; `oportunidade.site_url` é FK nullable **sem UNIQUE**.
Um site atende várias oportunidades. User/password, descrição, nome, forma de acesso
e datas conhecidas são opcionais. Senha é texto simples conforme escolha do usuário;
não há senha mestra. Credenciais não documentadas permanecem NULL.

Corpo de exemplo para `create site --file site.json`:

```json
{"url":"https://portal.example/login","user":null,"password":null,"description":"Portal da empresa; acesso via LinkedIn"}
```

Depois, `update oportunidade --key ID --expected-version VERSAO --file vinculo.json`
aceita `{"site_url":"https://portal.example/login"}`. Chaves textuais são JSON:

```powershell
.\.venv\Scripts\python.exe -m jobsearch --json get site --key '"https://www.catho.com.br/"'
```

`update site` recebe somente os campos alterados e exige a `row_version` consultada.
Omitir senha conserva seu valor; `{"password":null}` limpa explicitamente o campo.
`create` com mesma chave e valores diferentes exige correção explícita.

URLs de cadastro aceitam páginas normais de login e preservam caminhos/tenants.
Tracking conhecido é removido; tokens temporários são rejeitados. Para mudar a URL
primária, crie/reutilize o destino e transfira as oportunidades num batch com versões
esperadas. Excluir site referenciado falha por FK; não há exclusão em cascata.

## Criar e avançar um processo manualmente

Há no máximo uma candidatura por oportunidade. Etapas básicas: `oportunidade`,
`aplicado`, `encerrado`. Etapas próprias usam `classe="interna"` e chave/nome locais,
criadas quando necessário. Duas entrevistas podem ser eventos distintos na mesma etapa.
Resultados: `em_andamento`, `contratado`, `reprovado`, `desistencia`, `cancelado`,
`nao_informado`. Motivo é texto informado ou NULL. Situação do anúncio e avaliação de
compatibilidade permanecem separadas do andamento da candidatura.

Os exemplos completos foram testados pela CLI:

- [Criar site, duas vagas e um processo aplicado](exemplos/candidatura-criar.batch.json).
- [Avançar para entrevista com gestor](exemplos/candidatura-atualizar.batch.json).

Use os exemplos **somente numa base nova de demonstração**: contêm dados fictícios e
o segundo espera IDs/versões do primeiro.

```powershell
.\.venv\Scripts\python.exe -m jobsearch.maintenance --db E:\Bancos\JobSearch\homologacao\exemplo-candidaturas.sqlite3 init
.\.venv\Scripts\python.exe -m jobsearch --db E:\Bancos\JobSearch\homologacao\exemplo-candidaturas.sqlite3 --json batch --file docs\exemplos\candidatura-criar.batch.json --operation-key exemplo-processo-criar
.\.venv\Scripts\python.exe -m jobsearch --db E:\Bancos\JobSearch\homologacao\exemplo-candidaturas.sqlite3 --json batch --file docs\exemplos\candidatura-atualizar.batch.json --operation-key exemplo-processo-avancar
```

Para uma atualização real, consulte IDs/versões e adapte o lote:

1. Criar/reutilizar etapa e observação de origem.
2. Criar evento com etapa, resultado e motivo completos, chave estável e data/precisão conhecida.
3. Vincular a fonte em `evento_observacao`.
4. Consolidar o evento depois dos vínculos.
5. Atualizar candidatura com evento/etapa/resultado/motivo correspondentes e versão esperada, no mesmo batch.

Um estado incoerente é rejeitado. Dados e recibo são confirmados juntos. Retry usa a
mesma chave/payload; conteúdo corrigido usa outra chave de requisição, preservando a
identidade do processo/fato. Conflito de versão desfaz o lote inteiro.

## Incremental, datas e correções

A chave de evento identifica o acontecimento na candidatura. A observação tem
identidade `produtor + escopo + chave_origem`. Outra mensagem sobre o mesmo envio
acrescenta observação/vínculo, sem outro evento. Não deduplicar somente pela etapa.
Sem identificação segura da vaga/ocorrência, a observação fica pendente.

Data do fato e data de comunicação são distintas. Use precisão `dia` com YYYY-MM-DD,
`instante` com fuso ou `desconhecida` com data NULL. O backend rejeita adoção de evento
antigo e ordem incerta. Sequência explicitamente confirmada apesar de precisão limitada
usa `adocao_explicita=1` e justificativa. Isso não permite voltar a uma data anterior
sem retificar o evento atualmente adotado.

Histórico consolidado e etapas referenciadas são imutáveis. Correção usa novo evento
com `retifica_evento_id`, justificativa e fonte, da mesma candidatura, sem ciclos.
Se corrige o evento atual, sua consolidação adota o estado completo atomicamente e
incrementa a versão da candidatura: não acrescente update redundante com versão antiga.
Para proteger a correção manual contra concorrência, comece o batch com `update`
da candidatura de `data:{}` e versão esperada; ele valida a versão sob o mesmo lock.
Retificar um fato histórico não substitui um avanço posterior. As consultas efetivas
excluem os fatos retificados; o histórico conserva a cadeia.

## Propostas e condições

Crie proposta, condições e consolide ao final. Tipos: `remuneracao`, `bonus`,
`beneficio`, `vinculo`, `jornada`, `modalidade`, `fuso`, `inicio`, `outro`.
Cada condição tem chave local, descrição/fonte/alcance e valores exatos opcionais:

```json
{"proposta_id":12,"chave_condicao":"salario","tipo":"remuneracao","descricao":"Salário mensal oferecido","moeda":"BRL","periodicidade":"mes","minimo_minor":900000,"maximo_minor":900000,"escala":2}
```

Recebimento/aceite/recusa/retirada são eventos ligados por `proposta_id`, com fontes.
Quando não mudam o andamento, use `altera_estado=0` sem atualizar o estado atual.
Condições consolidadas não admitem inclusão, edição ou exclusão de filhos. Mudança
real cria revisão com mesma `chave_proposta`. Forneça `_conteudo` com as condições
completas, como nos agregados da fase 1; hash/versão são calculados pelo CRUD.

`v_propostas` expõe versão vigente, componentes e decisão. Estado atual adotado
prevalece; confirmações efetivas da mesma decisão são conciliáveis. Decisões
divergentes sem estado adotado ficam sem decisão única até reconciliação. Consulte
eventos/fontes; não escolha pelo maior ID. Várias linhas de condições não são novas
ofertas. Não some moedas, periodicidades ou revisões incompatíveis.

## Manutenção do legado

O contrato `jobsearch.applications.v1` contém `registros` com identificadores da
oportunidade, site opcional, metadados da candidatura, eventos com etapas/observações
e propostas com condições. Retificação referencia `retifica_chave_evento`.
Observações de recebimento podem acompanhar propostas. O contrato antigo de
relatórios e suas exclusões não foram alterados.

```powershell
.\.venv\Scripts\python.exe -m jobsearch.applications prepare --project E:\JobSearch --output E:\Bancos\JobSearch\importacoes\LOTE-NOVO\candidaturas.applications.json
.\.venv\Scripts\python.exe -m jobsearch.applications load --db E:\Bancos\JobSearch\homologacao\BASE-EXISTENTE.sqlite3 --file E:\Bancos\JobSearch\importacoes\LOTE-NOVO\candidaturas.applications.json
```

O leitor usa portais revisados e trechos explícitos do corpus conhecido. O manifesto
conserva SHA/recorte e liga observações aos itens de importação. Não transforma
pretensão, salário do anúncio ou oferta paga de destaque em proposta recebida.
Formatos novos exigem revisão do leitor ou entrada normalizada revisada; não há
dedução semântica universal. Ambiguidades permanecem pendentes.

Carga nova faz backup e usa transação/recibo. Parser/manifesto sozinhos não criam
fatos. Contradição com mesma chave é preservada como conflito. Metadados novos podem
preencher ausências; valores conhecidos divergentes são preservados e reportados
para correção explícita. Nenhuma dessas rotinas consulta contas ou envia candidaturas.

O scheduler de e-mail agora também acompanha os processos, seguindo
`../fluxos/acompanhamento-email.md`. Horário e destino foram preservados; busca ativa
e referências GitHub mantêm seus prompts. A mesma CLI continua disponível para
operação manual. PDFs, currículos e inventário de conhecimentos ficam fora da ingestão.

[Modelo](modelo-candidaturas.md) · [Validação](validacao-candidaturas.md)


Detalhes contextuais, pretensões e manutenção complementar: [guia](detalhes-candidaturas.md).
