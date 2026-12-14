# Entrega do armazenamento — 14/12/2026

Etapas 1–6 do [plano](../planejamento/implementacao-fase1.md) implementadas localmente.
Base operacional: `E:\Bancos\JobSearch\jobsearch.sqlite3`.
SQLite 3.50.4, Python 3.13.12, journal DELETE; três migrações SQL aplicadas.

## Acervo assimilado

| Entidade | Quantidade |
|---|---:|
| Rodadas / relatórios | 9 / 9 |
| Oportunidades únicas | 885 |
| Identificadores confirmados/legados | 1696 |
| Participações históricas em relatórios | 1107 |
| Revisões de anúncio | 1001 |
| Requisitos / grupos | 50 / 40 |
| Avaliações | 66 |
| Evidências distintas / vínculos com avaliações | 102 / 487 |
| Sugestões | 47 |
| Declarações monetárias / geográficas estruturadas | 10 / 2 |
| Divergências / declarações preservadas | 1 / 2 |
| Lotes / itens de proveniência | 9 / 1129 |

O recorte compreende oito relatórios regulares de 10–14/12 e o teste parcial de
09/12. Participações, versões, fontes e identificadores não são oportunidades novas.
As diferenças em relação à quantidade de fichas decorrem de aliases confirmados e
da ficha Miner, preservada fora da ingestão automática por misturar avaliação/envio.

As 66 avaliações incluem uma inconclusiva e uma preliminar. O legado não oferece
pareamento inequívoco por requisito; `resultado_requisito` e `resultado_evidencia`
têm zero registros nessa carga. Avaliações gerais e suas lacunas estão preservadas.
As tabelas de resultados específicos são exercitadas com entradas explícitas nos
testes e no exemplo normalizado. Não interpretar zero linhas como ausência de
avaliação ou incapacidade pessoal.

As condições estruturadas cobrem declarações inequívocas nos rótulos reconhecidos;
o texto restante continua nas justificativas. Consulte as [limitações da ingestão](ingestao.md).

## Evidências de validação

- Testes `unittest` com SQLite real: CRUD, lote atômico, recibos, FKs, snapshots e
  filhos imutáveis, aliases conflitantes, concorrência, atualização obsoleta,
  migração com falha/rollback de DDL, checksum alterado e exemplos executáveis.
- Ingestão repetida de todos os nove relatórios: nenhuma mudança nas contagens
  de qualquer tabela de domínio ou de recibos; todos retornaram `reused`.
- Fonte adicional reutiliza oportunidade/revisão/avaliação/dica; mudança substantiva
  conserva as versões históricas. Outra rodada pode referenciar avaliação/dica
  anterior sem contabilizá-la como uma nova avaliação da rodada.
- Aceitação do e-mail de 13/12 (`relatorio_id=7`): **17 novas, seis novas avaliadas,
  duas retomadas, oito completas e uma preliminar; cobertura 6/17 = 35,29%**.
- Base operacional e restauração passaram em `integrity_check` e `foreign_key_check`.
  A restauração manteve todas as contagens e o resultado de aceitação.
- Hashes de 21 PDFs, três arquivos de scheduler e dois controles operacionais
  conferidos contra o início da implementação: **26 preservados, zero diferenças**.

Evidências e entradas normalizadas ficam fora do Git:

| Artefato | Caminho |
|---|---|
| Entradas e manifesto embutido | `E:\Bancos\JobSearch\importacoes\2026-12-14-fase1\` |
| Resultado verificável em JSON | `...\importacoes\2026-12-14-fase1\validacao.json` |
| Homologação do acervo | `...\homologacao\fase1-2026-12-14.sqlite3` |
| Backup final validado | `...\backups\fase1-validada-2026-12-14.sqlite3` |
| Restauração conferida | `...\homologacao\restauracao-fase1-2026-12-14.sqlite3` |

## Transição pendente

A etapa 7 depende da reescrita dos schedulers pelo usuário e de uma nova gravação
real conciliada com a base. Seus prompts/TOMLs e os controles continuam intactos.
Os arquivos Markdown/JSON legados não foram descartados. PDFs e dados de
conhecimentos permanecem fora desta fase. Nenhum commit ou push foi realizado.
