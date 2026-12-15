# Ingestão incremental de relatórios

A ingestão é manutenção explícita. A CLI `python -m jobsearch` permanece CRUD;
`python -m jobsearch.legacy` prepara ou carrega entradas, sem coletar fontes novas.
Os schedulers de e-mail e busca ativa gravam novas rodadas pelo CRUD, seguindo
`fluxos/registro-relatorios.md`; esta manutenção atende apenas a assimilação do legado.

## Preparação do legado conhecido

```powershell
.\.venv\Scripts\python.exe -m jobsearch.legacy prepare --project E:\JobSearch --output E:\Bancos\JobSearch\importacoes\LOTE-NOVO
.\.venv\Scripts\python.exe -m jobsearch.legacy load --db E:\Bancos\JobSearch\homologacao\BASE-EXISTENTE.sqlite3 --input E:\Bancos\JobSearch\importacoes\LOTE-NOVO
```

`prepare` reconhece os relatórios regulares de e-mail e busca ativa de 10–14/12/2026,
o teste amostral de 09/12, suas coletas JSON e as seções pertinentes das fichas.
Lê somente Markdown/JSON, nunca PDFs. Arquivos de candidaturas e seções de
retorno/envio são excluídos. Campos de acompanhamento, autenticação e checkpoints
das coletas não fazem parte do contrato. Evidências de código são assimiladas
somente quando já citadas pela avaliação. Nenhuma consulta externa é executada.

Cada execução deve usar diretório novo. Um arquivo preparado com conteúdo
diferente não é sobrescrito. O resultado é inspecionável antes da carga; o
manifesto registra hash, caminho, recorte e assimilação parcial de cada fonte.
Arquivos mistos permanecem parciais. Nenhum estado do manifesto autoriza descarte.

Uma carga com entradas novas cria backup prévio. Cada relatório é uma transação:
uma falha desfaz todos os seus registros e seu recibo. Relatórios anteriores
confirmados no mesmo lote permanecem gravados. Corrigir e repetir a carga retoma
os relatórios pendentes. Verifique o código de saída, não apenas as primeiras linhas.

## Identificação e versões

- Identificadores têm `provedor`, `escopo`, `valor`; todos apontam diretamente para
  uma oportunidade. IDs confirmados de LinkedIn/Catho e aliases declarados são
  reutilizados. Sem correspondência confirmada, não há fusão por título/empresa.
- Dois IDs que já apontem para oportunidades diferentes geram conflito e rollback.
  A ferramenta não escolhe um vencedor nem funde históricos automaticamente.
- Mesma entrada lógica reutiliza o recibo. Mudanças apenas de parser, caminho de
  origem, ordem dos participantes/fontes ou normalização de Unicode/quebras de
  linha não geram novas entidades. Fontes e identificadores repetidos reutilizam
  suas chaves naturais. Não existe uma métrica de duplicações.
- Fonte adicional vincula a oportunidade existente. Novo relatório registra outra
  participação. Conteúdo substancial novo cria revisão/avaliação/relatório
  versionado. A avaliação inclui o hash da revisão em sua identidade de conteúdo.
- Dica inalterada mantém sua identidade no contexto original; relatórios adicionais
  usam `relatorio_sugestao`. Outra ação cria versão da dica. Uma dica vinculada a um
  resultado específico continua presa àquele resultado; outro resultado exige nova
  identidade contextual.
- Não há deduplicação semântica por IA. Reescrita livre da prosa pode representar
  conteúdo novo; preservar chaves estáveis e revisar a entrada normalizada faz parte
  do contrato. Formatos legados desconhecidos exigem adaptação e validação do leitor.

As garantias combinam constraints SQL, hashes canônicos, `BEGIN IMMEDIATE` e recibo
na mesma transação. Gravações concorrentes não criam outra raiz para o mesmo ID.
SQL direto exige `PRAGMA foreign_keys=ON`; use as conexões do projeto para escrita.

## Contrato normalizado `jobsearch.report.v1`

O [exemplo completo](exemplos/relatorio.report.json) contém valores fictícios para
homologação e representa alternativas, remuneração, resultados, evidências e dica.
Estrutura principal:

| Campo | Conteúdo |
|---|---|
| `format` | Literal `jobsearch.report.v1`. |
| `rodada` | `chave_origem` estável e `tipo_busca` (`email`, `busca_ativa`, `manual`); contexto e datas opcionais do schema. |
| `relatorio` | Título, síntese, limites e `cobertura_participantes` (`completa`/`parcial`). |
| `resumo` | Contagens declaradas opcionais; ausências ficam `null`. |
| `participantes` | Lista sem repetição de `chave`, cada um com identificadores e participação. |
| `proveniencia` | Arquivo, SHA-256, formato, seções incluídas e flag `parcial`; metadados excluídos do hash de negócio. |
| `divergencias` | Declarações incompatíveis ligadas às fontes, sem escolha automática de estado global. |
| `preparador`, `warnings` | Proveniência/limitações da preparação; não criam versões de conteúdo por si sós. |

Cada participante aceita:

| Campo | Conteúdo |
|---|---|
| `chave`, `identificadores`, `tipo` | Chave local, IDs confirmados, `vaga` ou `banco_talentos`. |
| `fontes` | URLs citáveis e observações datadas: papel, acesso, alcance, informação relevante. Sem tracking/tokens. |
| `revisao` | Título e condições do schema; `grupos_requisitos`, `remuneracoes`, `restricoes_geograficas`. |
| `item` | Novidade `1`/`0`/`null`, participação, nível de informação, tratamento, ordem/destaque. |
| `avaliacao` | Chave estável, estado, elegibilidade, justificativa e demais classificações datadas. Contém `resultados`, `evidencias`, `sugestoes` quando houver. |
| `avaliacao_referenciada` | Alternativa à avaliação nova: `chave_avaliacao` + `hash_conteudo` da avaliação existente. Não conta como nova avaliação noutra rodada. |

Grupos preservam `operador` (`todos`, `qualquer`, `indeterminado`) e `importancia`
(`essencial`, `desejavel`, `nao_informada`). Requisitos contêm enunciado e temas
opcionais com critério explícito. Resultados apontam para índices **base zero**
`grupo`/`requisito`, com conclusão e fundamentação. Evidências podem ser gerais ou
anexadas ao resultado específico. Caminho, SHA/tipo e linhas são opcionais.

Dicas precisam de `chave_sugestao` estável e tipo contextual. Também existem
`sugestoes_rodada` e `sugestoes_referenciadas` na raiz. A referência usa chave e hash
da dica já armazenada. `'_origem': {'arquivo': '...', 'localizador': '...'}` liga
revisões/avaliações/evidências ao manifesto sem interferir no conteúdo.

O schema valida campos/enums, coerência da revisão/oportunidade/avaliação, versões
e referências. Moeda usa ISO de três letras; montantes são inteiros minor com escala.
Por exemplo, 123456 com escala 2 significa 1.234,56. Precisão de data desconhecida
não deve receber horário inventado.

## Limites da assimilação atual

Os textos históricos raramente vinculam uma conclusão a cada requisito isolado.
Esses pareamentos não foram inventados: a carga guarda avaliações, justificativas,
lacunas e evidências gerais; `resultado_requisito` permanece vazio no legado atual.
O exemplo e os testes exercitam resultados estruturados para novas gravações.

Parágrafos de requisitos sem lógica explícita são preservados como enunciados de
grupo indeterminado; a alternativa explícita Python OU C#/.NET OU Java é separada.
Temas derivam de menção literal com critério registrado, sem avaliar domínio pessoal.
Condições e dinheiro só são extraídos quando há rótulo e declaração inequívoca;
outros detalhes permanecem na justificativa. Isso limita estatísticas finas do
legado e exige revisão humana para ampliar sua estruturação.

O teste de 09/12 é parcial: somente três fichas atribuíveis, duas avaliações; os
18 IDs de e-mail não estão enumerados no relatório. A ficha Miner mistura avaliação
e candidatura na mesma seção e fica preservada para separação manual posterior.
O e-mail de 10/12 declara 769 novas/18 existentes, mas não identifica a novidade
de cada participante. Esses valores declarados não são distribuídos por suposição;
logo sua taxa de cobertura de novas permanece `NULL`.

Uma divergência da Vindler entre avaliação de 09/12 e pendência genérica de 10/12
foi registrada com ambas as declarações. Hipóteses de aliases continuam separadas.
Não descartar fontes antes de resolver recortes pendentes e concluir a transição
dos schedulers.


Detalhes contextuais, pretensões e manutenção complementar: [guia](detalhes-candidaturas.md).
