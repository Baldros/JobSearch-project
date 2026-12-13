# Baldros/Rag-Project

- Repositório: [GitHub](https://github.com/Baldros/Rag-Project)
- Visibilidade: public; branch padrão consultada: `main`.
- Prioridade de navegação: **P1**, estabelecida em 2026-12-09 conforme a utilidade para as buscas iniciais; ajustar conforme uso.
- Natureza: Projeto; verificar atribuição.
- Linguagem principal nos metadados GitHub: Python.
- Último push informado: 2026-11-04T18:22:19Z.
- Leitura geral: 2026-12-09; metadados, árvore recursiva e README (linhas 1–120 ou até o fim).
- SHA da árvore (não é SHA de commit): `9efd8487e09e1cf3ac4420373d1b31a42192b007`.
- README: [README.md](https://github.com/Baldros/Rag-Project/blob/main/README.md); SHA do arquivo `1283420ca1e5f4dc887dd03b6e1e65e1c14cd34a`.

## Finalidade e rota de consulta

RAG local de PDFs com CLI, SQLite FTS5, Chroma, ingestão e gestão explícita de sessões.

## Estrutura da raiz

- [.gitignore](https://github.com/Baldros/Rag-Project/blob/main/.gitignore)
- [README.md](https://github.com/Baldros/Rag-Project/blob/main/README.md)
- [docs/](https://github.com/Baldros/Rag-Project/tree/main/docs)
- [kb/](https://github.com/Baldros/Rag-Project/tree/main/kb)
- [requirements.txt](https://github.com/Baldros/Rag-Project/blob/main/requirements.txt)
- [tests/](https://github.com/Baldros/Rag-Project/tree/main/tests)

## Caminhos para investigação dirigida

- [kb/cli.py](https://github.com/Baldros/Rag-Project/blob/main/kb/cli.py)
- [kb/db.py](https://github.com/Baldros/Rag-Project/blob/main/kb/db.py)
- [kb/ingest/pipeline.py](https://github.com/Baldros/Rag-Project/blob/main/kb/ingest/pipeline.py)
- [kb/quality.py](https://github.com/Baldros/Rag-Project/blob/main/kb/quality.py)
- [tests](https://github.com/Baldros/Rag-Project/tree/main/tests)
- [kb/__init__.py](https://github.com/Baldros/Rag-Project/blob/main/kb/__init__.py)
- [kb/collection.py](https://github.com/Baldros/Rag-Project/blob/main/kb/collection.py)
- [kb/config.py](https://github.com/Baldros/Rag-Project/blob/main/kb/config.py)
- [kb/enrich.py](https://github.com/Baldros/Rag-Project/blob/main/kb/enrich.py)
- [kb/health.py](https://github.com/Baldros/Rag-Project/blob/main/kb/health.py)
- [kb/jobs.py](https://github.com/Baldros/Rag-Project/blob/main/kb/jobs.py)
- [kb/llm.py](https://github.com/Baldros/Rag-Project/blob/main/kb/llm.py)
- [kb/models.py](https://github.com/Baldros/Rag-Project/blob/main/kb/models.py)
- [kb/processes.py](https://github.com/Baldros/Rag-Project/blob/main/kb/processes.py)
- [kb/providers.py](https://github.com/Baldros/Rag-Project/blob/main/kb/providers.py)
- [kb/runtime.py](https://github.com/Baldros/Rag-Project/blob/main/kb/runtime.py)

## Limites e manutenção

Esta ficha descreve o repositório, não as capacidades de André. Os caminhos foram observados na árvore; listá-los não significa auditar seus conteúdos. A leitura inicial é de navegação, não revisão integral do código. Revalidar implementação, atribuição e testes para cada oportunidade. Curso, fork, intenção documentada e código gerado não comprovam automaticamente experiência profissional.

Registrar novas rotas em `referencias/descobertas/` com requisito, caminho e fonte, sem avaliação permanente da pessoa. A atualização semanal incorpora essas descobertas e ajusta a prioridade com motivo e data.
## Revalidação do inventário — 2026-12-13

Metadados e branch padrão `main` reconfirmados pelo MCP GitHub; público. Árvore `9efd8487e09e1cf3ac4420373d1b31a42192b007` reconfirmada (SHA de árvore, não de commit); sem mudança em relação ao snapshot de09/12. Blob do README `1283420ca1e5f4dc887dd03b6e1e65e1c14cd34a` reconfirmado pela árvore.

Último push informado: `2026-11-04T18:22:19Z`. Metadado de push sem alteração frente à referência anterior. A releitura desta rodada foi de inventário; o corpo inteiro dos arquivos não foi relido por isso. [Snapshot](../evidencias/repositorios-2026-12-13.json).

### Rotas consolidadas das oportunidades

| Caminho | Leitura dirigida / alcance | Por que abrir / limite |
|---|---|---|
| [kb/retrieval/search.py](https://github.com/Baldros/Rag-Project/blob/main/kb/retrieval/search.py) | 1–200; leitura mapa13 | Citações por página, SQLite FTS5/BM25, canal vetorial e RRF; começar por esta rota para recuperação de PDFs. |

Presente em 1 das sete notas incorporadas (contagem de notas, não de vagas nem pessoas). Prioridade de navegação P1 mantida pela pertinência das rotas aos requisitos observados, sem nota pessoal de capacidade.

[Rotas e SHAs por arquivo](../evidencias/rotas-2026-12-13.json). Testes e código não executados; autoria, produção e experiência continuam questões de cada oportunidade.
