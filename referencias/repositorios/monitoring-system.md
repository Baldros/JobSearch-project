# Baldros/monitoring-system

- Repositório: [GitHub](https://github.com/Baldros/monitoring-system)
- Visibilidade: private; branch padrão consultada: `main`.
- Prioridade de navegação: **P1**, estabelecida em 2026-12-09 conforme a utilidade para as buscas iniciais; ajustar conforme uso.
- Natureza: Projeto; verificar atribuição.
- Linguagem principal nos metadados GitHub: TypeScript.
- Último push informado: 2026-12-07T12:11:41Z.
- Leitura geral: 2026-12-09; metadados, árvore recursiva e README (linhas 1–120 ou até o fim).
- SHA da árvore (não é SHA de commit): `61979968198d6596b28dbb0dfcca63bb8c072b0b`.
- README: [README.md](https://github.com/Baldros/monitoring-system/blob/main/README.md); SHA do arquivo `8ce4567b685326eba9fb0c4615559215c54a70ba`.

## Finalidade e rota de consulta

Radar CNPJ: ETL Python, DuckDB, API FastAPI e interface React/TypeScript.

## Estrutura da raiz

- [.github/](https://github.com/Baldros/monitoring-system/tree/main/.github)
- [.gitignore](https://github.com/Baldros/monitoring-system/blob/main/.gitignore)
- [ETL/](https://github.com/Baldros/monitoring-system/tree/main/ETL)
- [README.md](https://github.com/Baldros/monitoring-system/blob/main/README.md)
- [backend/](https://github.com/Baldros/monitoring-system/tree/main/backend)
- [docs/](https://github.com/Baldros/monitoring-system/tree/main/docs)
- [frontend/](https://github.com/Baldros/monitoring-system/tree/main/frontend)
- [requirements.txt](https://github.com/Baldros/monitoring-system/blob/main/requirements.txt)
- [tests/](https://github.com/Baldros/monitoring-system/tree/main/tests)

## Caminhos para investigação dirigida

- [ETL/pipeline.py](https://github.com/Baldros/monitoring-system/blob/main/ETL/pipeline.py)
- [ETL/serving.py](https://github.com/Baldros/monitoring-system/blob/main/ETL/serving.py)
- [backend/app.py](https://github.com/Baldros/monitoring-system/blob/main/backend/app.py)
- [frontend](https://github.com/Baldros/monitoring-system/tree/main/frontend)
- [tests](https://github.com/Baldros/monitoring-system/tree/main/tests)
- [README.md](https://github.com/Baldros/monitoring-system/blob/main/README.md)
- [backend/__init__.py](https://github.com/Baldros/monitoring-system/blob/main/backend/__init__.py)
- [backend/README.md](https://github.com/Baldros/monitoring-system/blob/main/backend/README.md)
- [ETL/analytics.py](https://github.com/Baldros/monitoring-system/blob/main/ETL/analytics.py)
- [ETL/config.py](https://github.com/Baldros/monitoring-system/blob/main/ETL/config.py)
- [ETL/extractor.py](https://github.com/Baldros/monitoring-system/blob/main/ETL/extractor.py)
- [ETL/loader.py](https://github.com/Baldros/monitoring-system/blob/main/ETL/loader.py)
- [ETL/transformation.py](https://github.com/Baldros/monitoring-system/blob/main/ETL/transformation.py)
- [ETL/ui.py](https://github.com/Baldros/monitoring-system/blob/main/ETL/ui.py)
- [ETL/webdav_client.py](https://github.com/Baldros/monitoring-system/blob/main/ETL/webdav_client.py)
- [frontend/cloudflare-env.d.ts](https://github.com/Baldros/monitoring-system/blob/main/frontend/cloudflare-env.d.ts)

## Limites e manutenção

Esta ficha descreve o repositório, não as capacidades de André. Os caminhos foram observados na árvore; listá-los não significa auditar seus conteúdos. A leitura inicial é de navegação, não revisão integral do código. Revalidar implementação, atribuição e testes para cada oportunidade. Curso, fork, intenção documentada e código gerado não comprovam automaticamente experiência profissional.

Registrar novas rotas em `referencias/descobertas/` com requisito, caminho e fonte, sem avaliação permanente da pessoa. A atualização semanal incorpora essas descobertas e ajusta a prioridade com motivo e data.
## Revalidação do inventário — 2026-12-13

Metadados e branch padrão `main` reconfirmados pelo MCP GitHub; privado. Árvore `61979968198d6596b28dbb0dfcca63bb8c072b0b` reconfirmada (SHA de árvore, não de commit); sem mudança em relação ao snapshot de09/12. Blob do README `8ce4567b685326eba9fb0c4615559215c54a70ba` reconfirmado pela árvore.

Último push informado: `2026-12-07T12:11:41Z`. Metadado de push sem alteração frente à referência anterior. A releitura desta rodada foi de inventário; o corpo inteiro dos arquivos não foi relido por isso. [Snapshot](../evidencias/repositorios-2026-12-13.json).

### Rotas consolidadas das oportunidades

| Caminho | Leitura dirigida / alcance | Por que abrir / limite |
|---|---|---|
| [ETL/pipeline.py](https://github.com/Baldros/monitoring-system/blob/main/ETL/pipeline.py) | 1–150; leitura mapa13 | Orquestração do ETL mensal e seleção/validação de pacotes; não executar para inspecionar. |
| [ETL/analytics.py](https://github.com/Baldros/monitoring-system/blob/main/ETL/analytics.py) | 1–180; leitura mapa13 | Materialização de agregações SQL por níveis geográficos/dimensões. |
| [backend/app.py](https://github.com/Baldros/monitoring-system/blob/main/backend/app.py) | 300–330; 470–505; 610–640; 760–825; leitura mapa13 | Rotas health, busca de empresas, dashboard estatístico, localizações e detalhes; acesso DuckDB em 1–160 relido pelo e-mail13. |
| [frontend/app/page.tsx](https://github.com/Baldros/monitoring-system/blob/main/frontend/app/page.tsx) | 250–350; leitura e-mail13, SHA reconfirmado | UI web React/TS: fetch, AbortController, paginação e falhas; não confundir com React Native ou jQuery. |

Presente em 5 das sete notas incorporadas (contagem de notas, não de vagas nem pessoas). Prioridade de navegação P1 mantida pela pertinência das rotas aos requisitos observados, sem nota pessoal de capacidade.

[Rotas e SHAs por arquivo](../evidencias/rotas-2026-12-13.json). Testes e código não executados; autoria, produção e experiência continuam questões de cada oportunidade.
