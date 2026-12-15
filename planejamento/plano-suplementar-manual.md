# Plano suplementar — conclusão manual da assimilação do legado

Este roteiro começa depois dos commits `10ab558`, `2f100d3` e `26757f7`.
Seu objetivo é concluir o que ficou pendente, aproveitando a estrutura já
implementada. Não é necessário reconstruir o sistema nem migrar novamente os
13 valores de pretensão já recuperados.

As instruções abaixo são para você executar. A criação deste plano não executou
cargas, mudanças de código, alterações em schedulers ou commits.

## 1. Entenda o ponto de partida

Leia, nesta ordem:

1. [Estado da implementação](../docs/implementacao-lacunas.md).
2. [Guia dos novos dados](../docs/detalhes-candidaturas.md).
3. [Auditoria](../auditoria/2026-12-15/relatorio.md), para consultar um achado específico.

As migrações 009/010 já estão aplicadas. Existem entidades para pretensões,
respostas, documentos, consentimentos, pendências, links e métricas. O que falta
é completar a interpretação das fontes e ligar cada informação ao destino certo.

O último resultado registrado tinha **2.869 recortes não vazios pendentes**.
Não são necessariamente 2.869 informações ausentes. Um recorte pode já estar
representado em várias tabelas; outro pode conter dez fatos ainda não separados.
Use esse número somente como referência histórica e consulte a contagem atual.

O trabalho está concluído quando cada fato relevante tiver destino verificável,
exclusão de escopo justificada ou uma dúvida específica documentada. “Ainda não
revisei” não deve ser a justificativa final de uma pendência.

## 2. Prepare um ambiente de trabalho seguro

Abra PowerShell em `E:\JobSearch`. Use o Python da `.venv`.

```powershell
Set-Location E:\JobSearch
$loteLegado = Get-Date -Format 'yyyyMMdd-HHmmss'
$baseTeste = "E:\Bancos\JobSearch\homologacao\suplemento-$loteLegado.sqlite3"
$pastaLote = "E:\Bancos\JobSearch\importacoes\suplemento-$loteLegado"

.\.venv\Scripts\python.exe -m jobsearch.maintenance --db E:\Bancos\JobSearch\jobsearch.sqlite3 backup --destination $baseTeste
.\.venv\Scripts\python.exe -m jobsearch.maintenance --db $baseTeste check
.\.venv\Scripts\python.exe -m unittest discover -v
New-Item -ItemType Directory -Path $pastaLote
```

Confira o código de saída depois de cada comando. Se ocorrer erro, resolva antes
de avançar. O backup é consistente mesmo com a base operacional em uso; a carga
de teste deve apontar explicitamente para `$baseTeste`.

Antes de alterar código, consulte `git status`, a branch e o histórico recente.
Os checkpoints e descobertas de outras execuções podem estar modificados: não
misture esses arquivos com suas alterações. Não mude as migrações 001–010 já
aplicadas; qualquer mudança de schema precisa de uma migração nova com o próximo
número disponível.

**Preservar durante todo o trabalho:** PDFs, currículos, documentos escolares,
fontes legadas e configuração/fluxo do scheduler GitHub. Não é necessário fazer
novas consultas em portais para a carga histórica. Dúvidas que dependem disso
devem ser identificadas separadamente.

## 3. Corrija primeiro os pontos que atrapalham a revisão incremental

Faça estes ajustes antes de reexecutar globalmente os importadores. Eles foram
identificados pela leitura do código atual; os testes propostos ainda devem ser
escritos e executados por você.

| Ordem | Onde mexer | O que alterar | Como comprovar |
|---|---|---|---|
| 3.1 | `jobsearch/legacy/complement.py`, função `load`, cálculo de `signature` | A assinatura atual considera os Markdown, mas não a lista CSV de revisão nem as declarações fixas do próprio complemento. Faça a entrada revisada participar da assinatura. Preferencialmente, mova as declarações para um JSON explícito e versionado. Preserve as chaves dos fatos, para uma revisão do lote não duplicar fatos inalterados. | Alterar só a lista revisada deve processar o conteúdo novo; repetir sem mudança deve reutilizar o recibo. Não apagar recibos antigos para forçar execução. |
| 3.2 | Mesmo arquivo, escolha de `existing` e ramo `existing is None` | Remova a suposição geral de que toda oportunidade sem revisão é Miner, PJ, publicada em 10/12. Essas condições são específicas daquele caso. Exija condições explícitas por registro e escolha a revisão temporalmente apropriada, em vez de herdar sempre a mais recente do banco. | Uma oportunidade sem revisão que não seja Miner não recebe empresa, data ou vínculo da Miner; uma avaliação antiga não herda anúncio posterior. |
| 3.3 | `jobsearch/enrichment.py`, função `prepare`, laço que cria `conciliacao_trecho` | Consulte a identidade arquivo/hash/localizador/categoria antes de criar. Se o recorte já existe e foi classificado, preserve sua decisão e justificativa. Hoje o preparador tenta criá-lo outra vez como pendente, o que pode conflitar com a revisão manual. | Marcar um recorte como assimilado e reexecutar a preparação não o reabre nem gera conflito. Fonte com hash diferente cria revisão pendente distinta. |
| 3.4 | `jobsearch/db/store.py`, função `validate`; definição de `v_observacoes_pendentes` nas migrações | A validação atual exige `evento_observacao` para toda observação resolvida. Aceite também os vínculos reais das tabelas `*_fonte` dos detalhes; ajuste a visão para não tratar uma fonte já associada somente a um detalhe como associação faltante. Faça a mudança da visão em migração nova. | Uma fonte ligada à pretensão pode ser resolvida sem criar evento de envio; uma fonte sem vínculo continua rejeitada. |
| 3.5 | `jobsearch/enrichment.py`, `report_operations` | Substitua a regra “pendentes maior que participantes implica estoque” por definição explícita por contador/fonte. Um estoque acumulado pode ser menor que o total da rodada. Não atribua automaticamente todos os outros contadores à população de vagas. | Teste um estoque menor que a rodada e contagem de mensagens com população própria; ambos mantêm o significado correto. |

Crie testes desses casos em `tests/test_details.py` ou em um novo arquivo de
testes do complemento. Para teste de ingestão, prefira fontes pequenas de teste
com resultados esperados explícitos. O fato de a suíte antiga passar não prova
que esses novos cenários estão corretos.

Não altere o CRUD para permitir edição de snapshots selados ou ignorar
`expected_version`. Esses controles devem continuar funcionando.

## 4. Faça um piloto com três oportunidades

Antes de revisar centenas de fichas, conclua três casos do começo ao fim:

- **Deloitte:** pretensão já existe; conferir resposta sobre híbrido SP, idioma,
  currículo e consentimento, com as fontes respectivas.
- **Talkpush:** distinguir remoto com presença mensal; separar respostas já
  preenchidas, pergunta de espanhol pendente e progresso do formulário.
- **THS:** separar pretensão do perfil Catho, piso anunciado e faixa LinkedIn;
  manter o conflito de datas e o uso de currículo estruturado sem anexo fictício.

Para cada uma, siga os passos 5–9. Depois repita o lote e confira que não houve
novo fato ou nova versão de conteúdo igual. Só amplie a revisão quando esse
piloto estiver consistente.

## 5. Abra a fila e monte sua lista de trabalho

```powershell
.\.venv\Scripts\python.exe -m jobsearch --db $baseTeste --json list conciliacao_trecho --where '{"decisao":"pendente"}' --limit 100 --offset 0
```

Continue usando o `next_offset` da resposta até ele ser `null`. Não considere
apenas a primeira página. Para uma exportação completa por script, faça a mesma
paginação e grave o resultado num destino novo do lote.

Use também estes arquivos já existentes:

- `auditoria/2026-12-15/inventario-arquivos.csv`: arquivo, identidade e manifesto.
- `auditoria/2026-12-15/secoes-legadas.csv`: seções e localizadores.
- `auditoria/2026-12-15/trechos-para-conciliacao.csv`: linhas candidatas e categorias.
- `auditoria/2026-12-15/candidaturas-confronto.csv`: roteiro por candidatura.

Esses CSVs são fotografias da auditoria, não filas atualizadas automaticamente.
Não os sobrescreva. Anote novas decisões no banco e, se desejar, exporte uma
planilha de trabalho do lote com: recorte, fato, destino, fonte, dúvida e situação.

Para cada recorte:

1. Abra o arquivo e a seção indicados; confirme se o hash ainda é o esperado.
2. Separe as afirmações. Exemplo: “CLT, remoto, R$ 9 mil e currículo anexado” contém
   condições do anúncio e uma operação de documento; não é um único campo.
3. Resolva a oportunidade pelo identificador confirmado e consulte o destino.
4. Classifique cada fato como já representado, novo, contraditório ou fora do escopo.
5. Só feche o recorte quando todos os seus fatos tiverem sido tratados.

Não precisa criar outra entidade se ela já existe. Acrescente uma fonte quando
há confirmação adicional. Não una oportunidades apenas pelo título/empresa.

## 6. Complete requisitos, resultados, evidências e dicas

**Dados:** revise os grupos que ainda contêm um parágrafo inteiro. Separe
requisitos com significado próprio, mantendo as alternativas e a importância
declarada. “Python OU Java” não deve virar duas exigências simultâneas.

Para cada requisito, procure uma conclusão explícita na avaliação. Registre em
`resultado_requisito` a conclusão, fundamentação e lacuna. Ligue as evidências
pertinentes em `resultado_evidencia`. Se não houver pareamento sustentado, registre
a dúvida: citação de um projeto não prova atendimento de todos os requisitos.

**Código, quando necessário:**

- `jobsearch/legacy/prepare.py`: funções `groups`, `labeled`, `assessment_section`,
  `classify`, `tip` e `Preparer.evidence_citations`. Ampliar formatos reconhecidos
  sem dividir indiscriminadamente por vírgulas ou interpretar negação por uma palavra.
- `jobsearch/legacy/load.py`: `Loader.revision`, `Loader.assessment`,
  `Loader.evidence` e `Loader.tip`. O carregador já aceita grupos/resultados;
  confira a preservação das relações quando uma revisão nova substitui a anterior.
- Entradas `jobsearch.report.v1`: preencher `grupos_requisitos`, `resultados`,
  evidências e sugestões. Índices grupo/requisito começam em zero.

Revisão selada não recebe novos requisitos por edição. Prepare uma revisão nova,
uma versão coerente da avaliação e os vínculos necessários. Preserve a chave da
avaliação quando se tratar de enriquecimento do mesmo parecer, com data histórica
e motivo da correção. Não anuncie isso como uma nova avaliação técnica feita hoje.

Para cada evidência, confira fonte, arquivo, SHA e seu tipo, linhas consultadas,
data, alcance e limites. Diferencie código lido, README, configuração CI,
declaração do usuário e teste executado. SHAs não autorizam presumir autoria ou produção.

Transforme dicas explícitas em ações separadas quando tiverem objetivos distintos.
Mantenha a relação com rodada/avaliação/requisito; não duplique a mesma ação só
porque ela aparece em mais de um relatório.

**Aceite:** uma consulta deve recuperar requisito → resultado → evidência e seus
limites. Testar alternativas, requisitos desejáveis, ausência de prova e uma dica
citada por dois relatórios sem duas cópias do mesmo fato.

## 7. Complete os detalhes das candidaturas

Use a ficha e os três relatórios interativos para completar cada família:

| Informação | Destino | Cuidado na revisão |
|---|---|---|
| Pergunta/resposta | `resposta_formulario` e `resposta_formulario_fonte` | Não confundir vazio, não informado, resposta “não” e pergunta pendente. |
| Documento utilizado | `documento_candidatura`, sua fonte e, quando aplicável, `resposta_documento` | Preparado, anexado, selecionado e enviado são operações diferentes. Não abrir/ingerir PDFs nesta etapa. |
| Retenção, privacidade e comunicações | `consentimento_cadastro` e sua fonte | Autorização no chat não comprova execução do aceite no portal. |
| Bloqueio, pausa, retomada | `pendencia_candidatura` e sua fonte | Resolver uma pendência criando outra versão com a mesma chave; não criar outra pendência independente para o mesmo assunto. |
| Etapa/resultado confirmado | `evento_candidatura`, `evento_observacao` e estado coerente de `candidatura` | Consultar o evento já existente antes de criar outro. Etapas internas são específicas da vaga. |

**Onde alterar:** para fatos no formato já suportado, acrescente registros em
`data/legado-complementar.json`, com chave estável, entidade, dados e fonte literal.
Não é necessário modificar código a cada novo registro.

Para relações que esse formato não suporta — por exemplo `resposta_documento` —
use um arquivo `batch` revisado ou amplie `jobsearch/enrichment.py:prepare` com
referências locais claras. Não acrescente SQL de negócio à CLI principal.
Revise também `jobsearch/applications/prepare.py` caso queira que o leitor antigo
reconheça esses formatos; ele ainda depende de mapas e padrões limitados.

Todo valor deve vir da fonte. Datas de criação no banco não substituem datas dos
fatos. Se um documento tiver versões diferentes, não atribua a versão mais recente
do disco a um envio antigo. A expectativa inicial e as propostas não se misturam.

**Aceite:** conferir os nove cenários de candidatura da tabela de regressões do
[plano original](../auditoria/2026-12-15/plano-correcao.md), incluindo THS, BTG,
BairesDev, Nevada, seis estágios, BriteCore, PRIO e confirmações IOB/BCG/Jobbol.

## 8. Vincule as fontes Gmail sem duplicar eventos

Comece pelos campos `application_updates` e `application_events` dos JSONs
históricos e pelas seções de acompanhamento das fichas. Uma nova consulta ao
Gmail não é pré-requisito para usar as mensagens já documentadas.

1. Consulte `observacao_candidatura` pela conta, produtor `gmail` e `message_id`.
2. Se não existir, registre a origem, trecho, data e link citável quando conhecidos.
3. Localize o fato apoiado pela mensagem. Uma confirmação de envio já registrado
   recebe outro vínculo `evento_observacao`; não recebe outro evento de envio.
4. Para dados do cadastro, associe ao destino correspondente sem transformar
   “perfil ativo” em candidatura enviada.
5. Aviso sem vaga identificável permanece pendente, com razão específica.
6. Adote estado novo só quando houver fato que o sustente; uma mensagem antiga
   não substitui automaticamente estado posterior.

**Código:** confira `jobsearch/applications/load.py:Loader.event` e as regras de
`jobsearch/applications/rules.py`, além de `Store.validate`. A lógica deve funcionar
para entrada manual e para o scheduler, sem escrever um caminho de ingestão que
contorne as garantias do CRUD.

Teste uma mensagem repetida, duas confirmações do mesmo envio, mensagem fora de
ordem, boas-vindas sem entrevista e aviso Jobbol sem identificação. Se alterar o
contrato, atualize `fluxos/acompanhamento-email.md` e os exemplos. O scheduler de
e-mail já foi adaptado; não o recrie e não mexa no de GitHub.

## 9. Feche manifesto, proveniência e métricas

Revisite os cinco arquivos sem manifesto apontados pela auditoria:

- `oportunidades/evidencias/2026-12-10-email.md`;
- `oportunidades/evidencias/2026-12-10-busca-ativa.md`;
- `oportunidades/historico.md`;
- `oportunidades/itens/mail-1a1d451dd715e868.md`;
- `oportunidades/itens/mail-1a2165db20e2ad2c.md`.

Confirme se a situação ainda é a mesma na base atual. Acrescente `item_importacao`
e proveniência para os recortes efetivamente tratados, reutilizando as identidades
existentes. Duas fichas aliases não devem produzir duas oportunidades novas.

**Código:** veja `Loader.import_manifest` e `Loader.provenance` em
`jobsearch/legacy/load.py`, a preparação em `jobsearch/enrichment.py` e as colunas
`item_importacao_id/localizador_origem` dos destinos. O inventário complementar
não preenche sozinho essas relações.

Para métricas, identifique unidade, população, escopo e instante de referência
de cada contador. Preserve as declarações conflitantes em vez de recalcular o
passado por suposição. A amostra de 09/12 não enumera os 18 IDs: registre o limite
de cobertura em vez de inventar os participantes faltantes.

Depois de gravar e conferir os destinos, atualize cada recorte com `update`
usando seu `id` e `row_version` atuais:

- `assimilado`: informar em `destino` tabelas/chaves/versões dos fatos e justificar;
- `fora_escopo`: explicar por que não pertence a relatórios/candidaturas;
- `divergente`: registrar as declarações conflitantes e a decisão ainda aberta;
- `pendente`: informar exatamente o dado ou a prova que falta.

Se uma seção estiver só parcialmente resolvida, mantenha-a pendente e descreva
os destinos já preenchidos e os fatos ainda abertos. Não marque todo o arquivo
como assimilado por ter encontrado um único valor nele.

## 10. Valide cada lote antes de aplicar em produção

Para novos detalhes revisados, depois dos ajustes do passo 3:

```powershell
.\.venv\Scripts\python.exe -m jobsearch.enrichment --project E:\JobSearch --db $baseTeste --output "$pastaLote\operacoes.json"
.\.venv\Scripts\python.exe -m jobsearch --db $baseTeste --json batch --file "$pastaLote\operacoes.json" --operation-key "suplemento-$loteLegado"
.\.venv\Scripts\python.exe -m jobsearch.maintenance --db $baseTeste check
```

Esse preparador lê o JSON revisado inteiro e pode incluir inventário e outros
registros existentes. Inspecione o arquivo gerado antes da carga. Para um lote
pequeno, você pode escrever diretamente operações CRUD somente dos fatos revisados.

Guarde as entradas e saídas num destino novo, sem sobrescrever tentativas anteriores.
Se alterar o parser de relatórios, use `jobsearch.legacy prepare/load` conforme
`docs/ingestao.md`; se alterar o complemento, use seu módulo de manutenção. Não
execute todos os importadores sem necessidade: escolha o caminho correspondente
ao dado que mudou e confira seu efeito.

Valide, nesta ordem:

1. Fonte → banco: todos os fatos do lote têm destino ou dúvida específica?
2. Banco → fonte: cada valor novo tem suporte literal e contexto suficiente?
3. Estados: nenhuma candidatura voltou para preparação por causa de texto antigo?
4. Repetição: o mesmo lote e recibo devolvem o resultado anterior?
5. Nova preparação com outra chave: fatos e versões idênticos são reutilizados?
6. Falha no meio: dado, fonte e estado voltam juntos, sem recibo parcial?
7. Versão obsoleta: o CRUD rejeita a atualização?
8. Integridade/FKs e suíte de testes passam?

Não compare somente o total global de linhas: uma correção legítima cria versões.
Compare também identidades lógicas, conteúdo e fontes; explique cada aumento.

## 11. Aplique os lotes aprovados e encerre a revisão

1. Faça backup novo da base operacional com `jobsearch.maintenance backup`.
2. Se houver migração nova, teste-a sobre cópia atualizada da produção e aplique
   com `jobsearch.maintenance migrate` — sem editar checksums de migrações antigas.
3. Prepare novamente os arquivos de operações apontando para a base operacional.
   **Não copie IDs resolvidos em homologação:** podem ser diferentes em produção.
4. Confira versões atuais e conflitos com gravações dos schedulers. Divergência
   de versão exige releitura e revisão do lote, não substituição forçada.
5. Aplique os lotes em transações pequenas, preservando recibos e entradas.
6. Execute `check`, repita consultas de aceitação e registre os resultados.
7. Atualize `docs/implementacao-lacunas.md` e os trechos desatualizados de
   `docs/ingestao.md`. A frase “nenhum commit foi feito” daquele registro é
   histórica; os três commits citados no início deste plano já existem.
8. Registre o que ficou como dúvida de fonte, com arquivo, seção e motivo.
9. Revise o diff e organize commits de código, testes e documentação conforme as
   instruções do projeto. Não inclua checkpoints alheios por conveniência.

Não restaure um backup inteiro sobre a produção para corrigir um lote sem antes
considerar as gravações posteriores: elas podem pertencer a outras execuções.
Prefira correção versionada dos fatos afetados.

### Checklist de conclusão

- [ ] Ajustes 3.1–3.5 implementados e cobertos por testes.
- [ ] Piloto Deloitte/Talkpush/THS validado e repetível.
- [ ] Todos os recortes revisados; nenhum encerrado com justificativa genérica.
- [ ] Requisitos, resultados, evidências e dicas estruturados quando sustentados.
- [ ] Respostas, documentos, consentimentos e pendências reconciliados por contexto.
- [ ] Mensagens históricas ligadas a fatos existentes sem novos envios artificiais.
- [ ] Cinco arquivos sem manifesto tratados e proveniência preenchida.
- [ ] Métricas com população e escopo explícitos; cobertura parcial preservada.
- [ ] Verificações nas duas direções, rollback, retry e versões obsoletas concluídas.
- [ ] Produção validada, documentação atualizada, PDFs e scheduler GitHub preservados.

Este roteiro não inclui apagar os documentos legados. Avalie eventual descarte
separadamente depois da validação completa, considerando as dúvidas ainda abertas.
