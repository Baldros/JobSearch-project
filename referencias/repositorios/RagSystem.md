# Baldros/RagSystem

- Repositório: [GitHub](https://github.com/Baldros/RagSystem)
- Visibilidade: public; branch padrão consultada: `main`.
- Prioridade de navegação: **P1**, estabelecida em 2026-12-09 conforme a utilidade para as buscas iniciais; ajustar conforme uso.
- Natureza: Projeto; verificar atribuição.
- Linguagem principal nos metadados GitHub: Python.
- Último push informado: 2026-05-22T21:36:15Z.
- Leitura geral: 2026-12-09; metadados, árvore recursiva e README (linhas 1–120 ou até o fim).
- SHA da árvore (não é SHA de commit): `a94b396b3cec668008a37903f91bc51654d7dc1f`.
- README: [README.md](https://github.com/Baldros/RagSystem/blob/main/README.md); SHA do arquivo `3f9ae6aa059e08ef59c97eaa4a602b5fe5532592`.

## Finalidade e rota de consulta

Ingestão de documentação web, descoberta e extração, indexação e busca híbrida com PostgreSQL/pgvector.

## Estrutura da raiz

- [.gitignore](https://github.com/Baldros/RagSystem/blob/main/.gitignore)
- [OllamaTerminalChat/](https://github.com/Baldros/RagSystem/tree/main/OllamaTerminalChat)
- [README.md](https://github.com/Baldros/RagSystem/blob/main/README.md)
- [docs/](https://github.com/Baldros/RagSystem/tree/main/docs)
- [eval/](https://github.com/Baldros/RagSystem/tree/main/eval)
- [pyproject.toml](https://github.com/Baldros/RagSystem/blob/main/pyproject.toml)
- [requirements.txt](https://github.com/Baldros/RagSystem/blob/main/requirements.txt)
- [scripts/](https://github.com/Baldros/RagSystem/tree/main/scripts)
- [sql/](https://github.com/Baldros/RagSystem/tree/main/sql)
- [src/](https://github.com/Baldros/RagSystem/tree/main/src)
- [tests/](https://github.com/Baldros/RagSystem/tree/main/tests)

## Caminhos para investigação dirigida

- [src/rag_project](https://github.com/Baldros/RagSystem/tree/main/src/rag_project)
- [scripts/build_vector_store.py](https://github.com/Baldros/RagSystem/blob/main/scripts/build_vector_store.py)
- [scripts/query_rag.py](https://github.com/Baldros/RagSystem/blob/main/scripts/query_rag.py)
- [eval](https://github.com/Baldros/RagSystem/tree/main/eval)
- [sql](https://github.com/Baldros/RagSystem/tree/main/sql)
- [tests](https://github.com/Baldros/RagSystem/tree/main/tests)
- [src/rag_project/__init__.py](https://github.com/Baldros/RagSystem/blob/main/src/rag_project/__init__.py)
- [src/rag_project/config.py](https://github.com/Baldros/RagSystem/blob/main/src/rag_project/config.py)
- [src/rag_project/logging_utils.py](https://github.com/Baldros/RagSystem/blob/main/src/rag_project/logging_utils.py)
- [src/rag_project/models.py](https://github.com/Baldros/RagSystem/blob/main/src/rag_project/models.py)
- [src/rag_project/paths.py](https://github.com/Baldros/RagSystem/blob/main/src/rag_project/paths.py)
- [src/rag_project/db/__init__.py](https://github.com/Baldros/RagSystem/blob/main/src/rag_project/db/__init__.py)
- [src/rag_project/db/connection.py](https://github.com/Baldros/RagSystem/blob/main/src/rag_project/db/connection.py)
- [src/rag_project/db/repositories.py](https://github.com/Baldros/RagSystem/blob/main/src/rag_project/db/repositories.py)
- [src/rag_project/discovery/__init__.py](https://github.com/Baldros/RagSystem/blob/main/src/rag_project/discovery/__init__.py)
- [src/rag_project/discovery/robots.py](https://github.com/Baldros/RagSystem/blob/main/src/rag_project/discovery/robots.py)

## Limites e manutenção

Esta ficha descreve o repositório, não as capacidades de André. Os caminhos foram observados na árvore; listá-los não significa auditar seus conteúdos. A leitura inicial é de navegação, não revisão integral do código. Revalidar implementação, atribuição e testes para cada oportunidade. Curso, fork, intenção documentada e código gerado não comprovam automaticamente experiência profissional.

Registrar novas rotas em `referencias/descobertas/` com requisito, caminho e fonte, sem avaliação permanente da pessoa. A atualização semanal incorpora essas descobertas e ajusta a prioridade com motivo e data.
## Revalidação do inventário — 2026-12-13

Metadados e branch padrão `main` reconfirmados pelo MCP GitHub; público. Árvore `a94b396b3cec668008a37903f91bc51654d7dc1f` reconfirmada (SHA de árvore, não de commit); sem mudança em relação ao snapshot de09/12. Blob do README `3f9ae6aa059e08ef59c97eaa4a602b5fe5532592` reconfirmado pela árvore.

Último push informado: `2026-05-22T21:36:15Z`. Metadado de push sem alteração frente à referência anterior. A releitura desta rodada foi de inventário; o corpo inteiro dos arquivos não foi relido por isso. [Snapshot](../evidencias/repositorios-2026-12-13.json).

### Rotas consolidadas das oportunidades

| Caminho | Leitura dirigida / alcance | Por que abrir / limite |
|---|---|---|
| [src/rag_project/retrieval/hybrid.py](https://github.com/Baldros/RagSystem/blob/main/src/rag_project/retrieval/hybrid.py) | 1–160; leitura e-mail13, SHA reconfirmado | Lexical + vetorial + RRF e trace de recuperação. |
| [src/rag_project/db/connection.py](https://github.com/Baldros/RagSystem/blob/main/src/rag_project/db/connection.py) | 1–150; leitura e-mail13, SHA reconfirmado | psycopg/PostgreSQL e registro pgvector; não prova PostGIS, tuning ou operação cloud. |
| [scripts/run_eval.py](https://github.com/Baldros/RagSystem/blob/main/scripts/run_eval.py) | 1–220; leitura mapa13 | Executor rotulado Recall@K; calcula fração de consultas com ao menos uma URL esperada recuperada. Não avalia geração de LLM. |
| [eval/python_docs.json](https://github.com/Baldros/RagSystem/blob/main/eval/python_docs.json) | 1–160; leitura mapa13 | Fixture de três consultas e URLs esperadas; não constitui suíte geral de qualidade de LLM. |

Presente em 5 das sete notas incorporadas (contagem de notas, não de vagas nem pessoas). Prioridade de navegação P1 mantida pela pertinência das rotas aos requisitos observados, sem nota pessoal de capacidade.

**Precisão da métrica:** README descreve testes de retrieval. O executor nomeia o resultado recall_at_k, porém conta consultas com interseção não vazia entre URLs recuperadas e esperadas. Com vários itens relevantes, isso não é recall por item. O fixture tem três consultas de uma URL cada. Nenhum resultado foi executado e não há LLM-as-a-Judge nesse caminho.

[Rotas e SHAs por arquivo](../evidencias/rotas-2026-12-13.json). Testes e código não executados; autoria, produção e experiência continuam questões de cada oportunidade.
