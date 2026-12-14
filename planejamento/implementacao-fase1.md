# Implementação da fase 1 — relatórios do JobSearch

Detalhamento do [plano principal](sistema-jobsearch.md), com o [modelo lógico](modelo-logico.md) como referência. As etapas 1–6 foram implementadas em 14/12/2026; consulte a [validação da entrega](../docs/validacao-fase1.md) e o [guia de uso](../docs/uso.md). As especificações abaixo preservam os critérios de aceitação. A etapa 7 permanece condicionada à reescrita dos schedulers pelo usuário.

## Resultado esperado

O agente e o usuário poderão gravar e consultar relatórios estruturados pela mesma CLI de CRUD. A base manterá as oportunidades, versões dos anúncios, requisitos, avaliações, evidências citadas e sugestões necessárias para análises estatísticas por SQL e Python.

A primeira entrega útil atravessa um relatório inteiro. A importação ampla será feita depois de validar esse percurso e suas consultas analíticas.

## Limites mantidos

- Resultados são resultados da busca e das avaliações. Não importar envios, respostas, convites ou decisões de seleção.
- PDFs e currículos não são entradas nem alvos de descarte. Cursos, histórico escolar e inventário GitHub permanecem na fase 2.
- Citações de GitHub pertinentes ao relatório continuam como fonte/evidência; não criam um cadastro de conhecimentos.
- A CLI não coleta fontes, avalia vagas, agenda tarefas, atualiza checkpoints ou altera o GitHub/Gmail.
- Os três schedulers e seus arquivos internos ficam intactos. A reescrita será feita pelo usuário.
- Alterações de implementação serão entregues localmente. Este plano não inclui commit, push ou publicação.

## Base técnica proposta

| Item | Proposta |
|---|---|
| Linguagem | Python 3.13, com tipagem e interfaces explícitas. |
| Bibliotecas | Biblioteca padrão: sqlite3, argparse, json, decimal, datetime, pathlib, unittest e módulos de suporte. Não exigir framework de CLI ou servidor. |
| Organização | Pacote `jobsearch/`, migrações SQL numeradas, testes e documentação no projeto. |
| Operação | `python -m jobsearch` como entrada da CLI de dados. Executável curto pode ser exposto pelo empacotamento sem mudar o contrato. |
| Base operacional | `E:\Bancos\JobSearch\jobsearch.sqlite3`, configurável. |
| Homologação | Base distinta em `E:\Bancos\JobSearch\homologacao\`; testes automatizados usam arquivos temporários isolados e nunca a base operacional por padrão. |
| Backups | Em `E:\Bancos\JobSearch\backups\`, criados de forma consistente antes de alterações estruturais e importações operacionais. |
| Dados intermediários | Manifestos e entradas normalizadas da migração em `E:\Bancos\JobSearch\importacoes\<lote>\`, fora do Git. |
| Configuração | Caminho por `--db`, depois variável `JOBSEARCH_DB`, depois configuração local explícita. Configuração de exemplo versionada; erro de caminho não cria base vazia. |

**Ambiente verificado em leitura em 14/12/2026.** O executável real disponível usa Python 3.13.12 e SQLite 3.50.4. `E:\Bancos` existe; a subpasta `JobSearch` e a base proposta ainda não existem. O alias `py` do WindowsApps falhou nesta sessão; a criação futura do ambiente virtual usará o executável real, e as operações seguintes usarão o Python do ambiente virtual.

**Conexões e transações.** Habilitar FKs em toda conexão, antes de abrir transação, configurar tempo de espera limitado e adotar uma única política explícita de BEGIN/COMMIT/ROLLBACK. Testar rollback de DDL e gravação em lote; não depender de commits implícitos de diferentes APIs. A documentação do [sqlite3 do Python](https://docs.python.org/3.13/library/sqlite3.html) descreve esses controles.

**Journal inicial.** Usar rollback journal/DELETE nesta entrega. O runtime local é anterior às correções citadas para o WAL-reset bug na [documentação do SQLite](https://www.sqlite.org/wal.html#walreset); habilitar WAL não faz parte da primeira entrega. Isso permite usar o ambiente existente sem adicionar uma atualização de SDK ao escopo.

**Manutenção separada do CRUD.** Inicialização do banco, aplicação de migrações, backup e importação do legado são ferramentas de manutenção do projeto, separadas da CLI operacional de dados. A CLI pública continua limitada ao CRUD e às leituras das visões.

## Ordem das entregas

| Etapa | Entrega concreta | Depende de | Evidência de conclusão |
|---|---|---|---|
| 1 | Contrato físico e casos de aceitação | Modelo lógico revisado | Campos, chaves, estados, política de atualização e dados de teste definidos sem ampliar o escopo. |
| 2 | Banco versionado e acesso consistente | 1 | Base isolada criada pelas migrações, integridade validada e atualização/restauração ensaiadas. |
| 3 | CLI CRUD e relatório completo | 2 | Criar, consultar e corrigir o percurso completo de um relatório, com transação em lote e erros verificáveis. |
| 4 | Visões analíticas e validação do percurso | 3 | Cobertura 6/17 e demais recortes reproduzíveis por SQL, sem multiplicar oportunidades ou fabricar valores. |
| 5 | Preparação e importação do legado em homologação | 4 | Recorte importado, reimportação sem duplicação, divergências e cobertura documentadas. |
| 6 | Base operacional e documentação de uso | 5 | Base em E:\Bancos validada, backup restaurável e exemplos do CRUD prontos para usuário/agente. |
| 7 | Transição dos escritores e descarte elegível | Reescrita dos schedulers pelo usuário e 6 | Nova gravação real confirmada no banco, reconciliação final e retirada somente dos arquivos liberados. |

As etapas 1 a 6 entregam o sistema de armazenamento da fase 1. A etapa 7 tem uma dependência externa explícita: a reescrita dos schedulers prevista pelo usuário. O armazenamento pode ser entregue antes dela; o descarte não será antecipado.

## Etapa 1 — contrato físico e casos de aceitação

**Entregar**

- Expandir os atributos agrupados nos diagramas em colunas tipadas: identificadores, datas/precisão, enums, valores monetários exatos, nulabilidade e valores desconhecidos.
- Mapear as 27 tabelas lógicas para migrações SQL, com índices de busca e integridade. Tabelas técnicas de versão de schema e de identificação de operações não são novas entidades do domínio.
- Fixar quais registros são mutáveis e quais representam versões históricas. Atualização de uma revisão/avaliação já usada por um relatório preserva a versão anterior; não muda retroativamente a interpretação do relatório.
- Definir controle de versão para atualização concorrente e exclusão restrita de registros referenciados. Arquivar oportunidade é atualização explícita; não excluir histórico em cascata.
- Manter campos de data/precisão e classificação ausentes quando não há informação. Registrar estruturação parcial em vez de fabricar requisitos, temas, datas ou dicas.
- Preparar casos mínimos revisados, derivados dos relatórios pertinentes, com somente o conteúdo necessário à validação.

**Casos que devem existir desde o início**

1. Uma vaga com duas fontes e participação em duas rodadas.
2. Participante pendente com descrição/requisitos disponíveis, sem avaliação.
3. Grupo de requisitos alternativos Python OU C# OU Java.
4. Avaliação com evidência geral e outra com pareamento explícito por requisito.
5. Sugestão contextual de apresentar evidência, outra de verificar informação e uma avaliação sem sugestão.
6. Relatório de cobertura nominal parcial e contagens declaradas conhecidas.
7. O recorte de 13/12: 17 novas, seis novas avaliadas, duas retomadas avaliadas e oito avaliações completas no total.
8. Aliases confirmados e duas declarações legadas incompatíveis.

**Passa quando**

Cada caso possui representação inequívoca no contrato e pode ser usado como entrada de teste. Os dados de teste não incluem PDFs, corpos integrais de e-mail nem inventários da fase 2.

## Etapa 2 — banco versionado e conexões

**Entregar**

- Inicialização deliberada do banco e aplicação de migrações numeradas, com histórico e checksum. Migração já aplicada não é editada para corrigir comportamento.
- Abertura de banco existente para operações normais. Caminho inexistente, schema desconhecido/mais novo e migração pendente produzem erro explicativo.
- Tabelas STRICT, PK/FK/UNIQUE/CHECK e índices. Referências compostas ou triggers garantem a consistência de oportunidade, revisão, avaliação e rodada onde necessário.
- Tratamento de aliases sem ciclos/cadeias; chave composta de item de relatório; unicidade de IDs externos; valores monetários exatos.
- Backup consistente antes de migração de base preenchida. Usar a API `Connection.backup()` e restaurar em outro destino para verificar a recuperação, conforme a [API de backup do SQLite](https://www.sqlite.org/backup.html).
- Operações administrativas separadas do CRUD de dados.

**Validar**

- Criar base vazia pelas migrações e verificar `integrity_check` e `foreign_key_check`.
- Aplicar novamente o histórico sem repetir DDL; detectar mudança de checksum e schema mais novo.
- Falhar no meio de uma migração e conservar o estado consistente anterior.
- Atualizar uma base preenchida e preservar seus registros.
- Restaurar um backup em outro arquivo e repetir consultas de aceitação.
- Executar inserções inválidas por SQL direto, com FKs habilitadas, e verificar a rejeição pela base.

## Etapa 3 — CLI CRUD e primeiro relatório completo

**Contrato proposto**

| Operação | Comportamento |
|---|---|
| create | Inserir uma entidade registrada com campos permitidos, validando tipos e referências. |
| get | Consultar por PK simples ou composta. |
| list | Filtrar e ordenar por campos permitidos, com paginação e ordem estável. Visões analíticas também são leituras. |
| update | Atualizar registro mutável com versão esperada; rejeitar versão obsoleta ou alteração incompatível com a preservação histórica. |
| delete | Excluir registro sem dependentes; retornar conflito quando a integridade impedir. Nenhuma exclusão recursiva implícita. |
| batch | Aplicar várias operações CRUD numa transação: todas confirmam ou nenhuma confirma. |

Entradas e saídas estruturadas usarão JSON UTF-8. A apresentação legível atenderá o uso manual. `stdout` estruturado não recebe mensagens de diagnóstico; erros e avisos vão para `stderr`, com categoria/código estáveis. Valores são parâmetros SQL; entidade, campo, ordenação e operador são escolhidos de listas permitidas.

A identificação de uma gravação em lote permite reconhecer sua repetição após resposta incerta. Reutilizar a mesma identidade com outro conteúdo é conflito; retentativa não pode duplicar relatório ou avaliação.

**Primeiro percurso útil**

Criar uma rodada, fontes observadas, oportunidades e revisões com requisitos; registrar avaliações, resultados por requisito, evidências e sugestões; criar o relatório e seus participantes; consultar o conjunto completo e seus vínculos. Nenhuma busca externa ocorre nesse percurso.

**Validar**

- CRUD de PK simples/composta e round-trip de acentos, texto multilinha e valores desconhecidos.
- Falha numa operação intermediária de batch desfaz todas as suas operações.
- Duas conexões com versão esperada diferente não sobrescrevem alterações; bloqueio tem espera limitada e erro claro.
- Erro de campo, chave inexistente, conflito de unicidade e referência inválida têm resultados estáveis e códigos de saída distintos.
- Usuário e agente obtêm os mesmos dados pela CLI e por uma conexão SQL configurada corretamente.
- Atualização de metadado mutável funciona; alterações históricas seguem a política de nova versão; delete não remove pais referenciados.

**Passa quando**

Um relatório completo é gravado e lido sem recorrer ao Markdown original, e o teste de falha comprova que não há relatório parcialmente gravado como concluído.

## Etapa 4 — visões SQL e validação estatística

**Entregar**

Visões SQL versionadas para participação por relatório, cobertura das novas, resultados por requisito, requisitos por assunto e sugestões por tipo/assunto. Nomes finais serão definidos com o schema; as definições obedecem ao contrato analítico do modelo.

**Verificações obrigatórias**

- **6/17:** contar somente avaliações completas das novas realizadas naquela rodada. Duas retomadas compõem o total de oito avaliações e ficam fora desse numerador.
- Reapresentar parecer antigo não é avaliação nova.
- Várias fontes e reaparições não multiplicam a oportunidade única.
- Participante sem avaliação conserva a revisão/requisitos usados no relatório.
- Fonte consultada só para validação não vira origem de descoberta.
- Banco de talentos fica distinguível de vaga; e-mail amplo fica separado da busca ativa internacional/remota.
- Requisitos alternativos e desejáveis não entram como exigências cumulativas.
- Desconhecido e ausência de pareamento não são incompatibilidade.
- Sugestões são agrupadas com a motivação e o contexto; ausência de dica não cria uma dica automática.
- Dados monetários só são agregados quando comparáveis, com ausência explícita.
- Cobertura parcial não produz taxa de população completa sem numerador e denominador conhecidos do mesmo universo.

**Passa quando**

As consultas reproduzem os casos de aceitação, e seus resultados são obtidos tanto por SQL quanto pela leitura das visões na CLI. Nenhuma consulta da fase 1 calcula taxa de entrevista, resposta de recrutador ou contratação.

## Etapa 5 — preparar e importar o legado em homologação

**Separar duas responsabilidades**

1. **Preparação assistida e revisão.** Ler relatórios e seus complementos, identificar versões reais dos formatos e produzir entradas normalizadas com proveniência por seção/chave. A interpretação de narrativa ambígua é revisada pelo agente/usuário e documentada.
2. **Importação determinística.** Validar entradas normalizadas e gravá-las com as mesmas regras da base. O importador não avalia vagas, não inventa pareamentos nem gera dicas retroativas.

A ferramenta de migração será um componente do projeto, separado da CLI operacional. Seus módulos podem separar leitura de formatos, normalização, validação e carga. Não é um novo scheduler.

**Recorte de entrada**

- Relatórios de e-mail e busca ativa.
- Seções pertinentes das fichas de oportunidades e evidências citadas.
- JSONs de coleta quando necessários para recuperar participantes, origens e contagens.
- Excluir relatórios/seções de candidaturas, PDFs e conteúdos de inventário/conhecimentos.

O campo legado `version: 1` não identifica sozinho o formato. Cada leitor reconhece a estrutura efetivamente presente e rejeita formato desconhecido com localização e motivo.

**Idempotência e mudanças**

A carga incremental resolve primeiro as chaves estáveis de domínio e reutiliza os IDs existentes. A localização original é proveniência, não identidade da entidade. O hash do arquivo detecta alteração da entrada; o hash de conteúdo normalizado detecta mudança substantiva. Reimportar a mesma entrada é no-op e não cria outra oportunidade, revisão, requisito, relação, avaliação, dica ou divergência.

- Uma vaga exige identificador confiável de provedor/escopo/valor ou chave provisória de origem explicitamente revisada. Título e empresa não bastam; uma entrada sem identidade suficiente fica pendente, sem criar registro especulativo.
- Vários IDs confirmados da mesma vaga apontam diretamente para a mesma oportunidade. Vários IDs já associados a oportunidades diferentes exigem reconciliação antes de gravar.
- Rodada tem chave lógica estável; data, janela ou nome de arquivo isolados não bastam.
- Relatório/resumo e revisão do anúncio usam unicidade por entidade/contexto e conteúdo normalizado. Uma nova fonte não recria a vaga nem a revisão.
- Avaliação tem chave estável da análise e versão. Reapresentação reutiliza o ID; avaliação efetivamente nova tem contexto explícito. Conclusão textual igual não basta para confundir análises distintas.
- Remuneração e geografia têm unicidade da declaração por revisão, observação de origem e conteúdo; reprocessar os filhos de uma revisão não os duplica.
- A chave de uma sugestão permanece estável em seu contexto; o hash representa o conteúdo de uma versão. Alteração substantiva cria versão sob a mesma chave, e reapresentação usa vínculo com o relatório.
- Associações têm pares únicos. Sugestões e demais identidades com campos opcionais usam índices parciais/de expressão ou chave de contexto obrigatória, cobrindo NULL.
- Hashes de domínio ignoram caminho do arquivo, CRLF/LF, ordem de chaves JSON e timestamps técnicos de importação, preservando datas de fatos, ordem quando significativa e diferenças entre desconhecido/não informado/condição declarada.
- Mudança de parser é proveniência e não cria versão de domínio por si só. Uma extração corrigida é identificada como correção; não é apresentada como mudança real da vaga.
- Repetições descartadas não viram registros de duplicata nem uma dimensão de estatística. Controle técnico mínimo da carga serve apenas à retomada.
- Ausência de um registro num lote incremental não o exclui. Em atualização parcial de metadados mutáveis, campo ausente não apaga valor existente; correções e valores explicitamente desconhecidos seguem o contrato e a origem declarada.

A resolução final das identidades ocorre dentro da transação de escrita, com índices únicos protegendo a concorrência. Não confirmar oportunidades sem seus identificadores exigidos nem deixar linhas órfãs após conflito. A operação e seu recibo confirmam juntos: repetição da mesma chave/payload retorna o resultado anterior, e a mesma chave com outro payload é conflito.

Usar ON CONFLICT direcionado à identidade quando a decisão for reaproveitar/atualizar. Não usar IGNORE genérico para ocultar erro de campo/FK nem REPLACE para apagar e recriar registros referenciados. [UPSERT](https://www.sqlite.org/lang_upsert.html), [restrições UNIQUE](https://www.sqlite.org/lang_createtable.html#unique_constraints).

**Unidade transacional**

Preparar/validar fora da transação; gravar uma rodada/relatório e seus vínculos em transação própria. Uma falha não desfaz os lotes concluídos nem avança indevidamente o estado do lote incompleto. O relatório do lote distingue concluído, parcial e não assimilado.

**Saída de validação**

Manifesto com arquivos/seções lidos, hashes, registros assimilados, aliases, participantes conhecidos/ausentes, valores não estruturados e declarações conflitantes. As informações essenciais do manifesto ficam nas tabelas de importação. Não usar uma cópia integral de todos os arquivos brutos como substituto do modelo.

**Passa quando**

- O recorte de 13/12 reproduz os vínculos e o resultado 6/17.
- O caso Catho mantém os identificadores locais como aliases confirmados.
- O caso Vindler conserva as declarações incompatíveis sem escolher o último parágrafo.
- Importar a mesma entrada repetidamente mantém os mesmos IDs e o mesmo conjunto de linhas de negócio.
- Conteúdo igual vindo de dois arquivos, cópia renomeada, CRLF/LF ou ordem de chaves diferente não cria entidades/versões.
- Parser atualizado sem mudança de fatos conserva IDs e versões.
- Dica sem tema/resultado opcional importada duas vezes continua sendo uma só.
- Nova fonte de vaga conhecida acrescenta vínculo, sem nova oportunidade/revisão/avaliação.
- Mudança efetiva de salário/requisitos cria uma revisão nova e mantém a anterior.
- Duas cargas concorrentes da mesma entrada confirmam somente um conjunto de registros, sem oportunidade órfã.
- Resposta perdida seguida de retentativa retorna o recibo/resultado existente, sem duplicar.
- Identificadores contraditórios ou ausentes não são fundidos ou inventados para encerrar a carga.
- Formato não reconhecido ou seção mista não causa perda nem descarte automático.

## Etapa 6 — base operacional e uso documentado

**Entregar**

- Conferência final do caminho e do inventário atual; não sobrescrever base preexistente.
- Criação/configuração explícita da base operacional em `E:\Bancos\JobSearch\`.
- Backup consistente se já houver dados antes de uma migração/importação; importação validada do recorte em unidades retomáveis.
- Novas verificações de integridade e consultas de aceitação na base operacional.
- Documentação de configuração, ambiente virtual, manutenção, CLI de dados e exemplos de uma rodada nova.
- Exemplo de consulta Python em modo somente leitura com FKs/configuração de conexão documentadas.
- Atualização das instruções do projeto para permitir os destinos de dados autorizados e explicar o CRUD. Editar somente o `AGENTS.md` do projeto, preservando as regras globais.

O pacote, migrações, testes e documentação serão versionáveis. Base, backups, entradas de migração, arquivos locais de configuração e resultados operacionais ficam fora do Git. Os dados da fase 2 e PDFs ainda presentes no projeto ficam preservados; a fase 1 não reorganiza esses diretórios.

**Passa quando**

O usuário/agente consegue abrir e consultar um relatório real pela CLI, as visões produzem as contagens esperadas, um backup é restaurado com sucesso em outro destino e os schedulers atuais continuam com a configuração intacta.

## Etapa 7 — transição condicionada e descarte elegível

Esta etapa depende da reescrita dos schedulers pelo usuário. As etapas anteriores não alteram seus arquivos internos.

1. Disponibilizar exemplos curtos das operações CRUD para que os prompts passem a gravar relatórios no banco.
2. Após a reescrita, acompanhar uma gravação real, confirmando relatório, participantes, avaliações e contagens.
3. Comparar o inventário final com os hashes do último lote: arquivos que os schedulers antigos ainda modificaram exigem reconciliação.
4. Confirmar que os fluxos não dependem mais dos arquivos candidatos ao descarte.
5. Retirar somente relatórios/dados integralmente assimilados e liberados no manifesto. Arquivos com conteúdo de candidatura, PDFs, dados da fase 2 e controles ainda usados ficam preservados.
6. Manter backup e histórico Git; não fazer reset, limpar histórico ou remover referências como forma de concluir a migração.

**Passa quando**

Uma rodada real está íntegra no banco e não existem gravações da fase 1 perdidas entre a última importação e o corte. Enquanto a dependência externa não for cumprida, entregar o armazenamento e registrar o descarte como pendente de transição.

## Organização proposta do código

Estrutura orientativa para a implementação, sem arquivos criados nesta etapa:

```text
E:\JobSearch\
  jobsearch/
    __main__.py
    cli.py
    db/                 # conexões, CRUD e aplicação de migrações
    legacy/             # leitores, normalização, validação e carga
    maintenance.py      # inicialização, backup e verificação
  migrations/           # SQL numerado e imutável, incluindo visões
  tests/
    fixtures/           # dados mínimos dos casos de aceitação
  docs/                 # uso, configuração e contrato da CLI
  planejamento/         # plano e modelo lógico para revisão
```

O agrupamento final dos módulos pode mudar para manter interfaces claras. Não criar servidor, framework web, serviço de coleta, gestor de candidaturas ou protótipo de conhecimentos nesta entrega.

## Verificação e conclusão

Os testes relevantes são integração com SQLite real e arquivos isolados, cenários do modelo e round-trips da CLI. Usar `unittest` da biblioteca padrão. Não executar testes/código dos repositórios analisados para validar este sistema.

Uma falha só motiva ampliar/repetir testes quando houver mudança ou preocupação não resolvida. A aprovação de uma etapa depende da evidência descrita, não de contar arquivos ou produzir cobertura artificial de linhas.

A entrega de armazenamento é concluída pelas etapas 1 a 6. A etapa 7 será executada quando a dependência de integração estiver cumprida; PDFs, conhecimentos e retornos de seleção continuam fora do escopo. Pendências de informação do legado são resultado documentado da importação, sem conclusões fabricadas.

## Situação do planejamento

O recorte funcional está definido. Este detalhamento, o contrato de CRUD e a política de preservação histórica são propostas para a revisão final do usuário. Não há necessidade de decidir antecipadamente todos os valores conflitantes do legado.

A implementação foi autorizada e executada em 14/12/2026. O banco operacional, a homologação, as entradas normalizadas e o backup restaurado estão em `E:\Bancos\JobSearch\`. Arquivos legados permanecem preservados para a transição.
