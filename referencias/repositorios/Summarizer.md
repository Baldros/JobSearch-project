# Baldros/Summarizer

- Repositório: [GitHub](https://github.com/Baldros/Summarizer)
- Visibilidade: private; branch padrão consultada: `main`.
- Prioridade de navegação: **P1**, estabelecida em 2026-12-09 conforme a utilidade para as buscas iniciais; ajustar conforme uso.
- Natureza: Projeto; verificar atribuição.
- Linguagem principal nos metadados GitHub: Python.
- Último push informado: 2026-09-09T10:47:00Z.
- Leitura geral: 2026-12-09; metadados, árvore recursiva e README (linhas 1–120 ou até o fim).
- SHA da árvore (não é SHA de commit): `30e91dd739cc66c9a1bdd46f1e36485766ef44db`.
- README: [README.md](https://github.com/Baldros/Summarizer/blob/main/README.md); SHA do arquivo `ba3f86b8e9cd23242b7e894043e6ca2781742793`.

## Finalidade e rota de consulta

Agente de compactação de histórico do Atlas, com pipeline LangGraph e saída para memória do host.

## Estrutura da raiz

- [README.md](https://github.com/Baldros/Summarizer/blob/main/README.md)
- [Skill/](https://github.com/Baldros/Summarizer/tree/main/Skill)
- [agent.py](https://github.com/Baldros/Summarizer/blob/main/agent.py)
- [agentd_main.py](https://github.com/Baldros/Summarizer/blob/main/agentd_main.py)
- [chat.py](https://github.com/Baldros/Summarizer/blob/main/chat.py)
- [config.py](https://github.com/Baldros/Summarizer/blob/main/config.py)
- [docs/](https://github.com/Baldros/Summarizer/tree/main/docs)
- [manifest.json](https://github.com/Baldros/Summarizer/blob/main/manifest.json)
- [producer.py](https://github.com/Baldros/Summarizer/blob/main/producer.py)
- [requirements.txt](https://github.com/Baldros/Summarizer/blob/main/requirements.txt)
- [schemas/](https://github.com/Baldros/Summarizer/tree/main/schemas)
- [tests/](https://github.com/Baldros/Summarizer/tree/main/tests)
- [utils/](https://github.com/Baldros/Summarizer/tree/main/utils)

## Caminhos para investigação dirigida

- [agent.py](https://github.com/Baldros/Summarizer/blob/main/agent.py)
- [producer.py](https://github.com/Baldros/Summarizer/blob/main/producer.py)
- [utils/SummaryFunctions.py](https://github.com/Baldros/Summarizer/blob/main/utils/SummaryFunctions.py)
- [tests/test_fold_pipeline.py](https://github.com/Baldros/Summarizer/blob/main/tests/test_fold_pipeline.py)
- [agentd_main.py](https://github.com/Baldros/Summarizer/blob/main/agentd_main.py)
- [chat.py](https://github.com/Baldros/Summarizer/blob/main/chat.py)
- [config.py](https://github.com/Baldros/Summarizer/blob/main/config.py)
- [README.md](https://github.com/Baldros/Summarizer/blob/main/README.md)
- [schemas/__init__.py](https://github.com/Baldros/Summarizer/blob/main/schemas/__init__.py)
- [schemas/fold_schemas.py](https://github.com/Baldros/Summarizer/blob/main/schemas/fold_schemas.py)
- [Skill/SKILL.md](https://github.com/Baldros/Summarizer/blob/main/Skill/SKILL.md)
- [tests/test_abi_conformance.py](https://github.com/Baldros/Summarizer/blob/main/tests/test_abi_conformance.py)
- [tests/test_fold_schemas.py](https://github.com/Baldros/Summarizer/blob/main/tests/test_fold_schemas.py)
- [tests/test_summary_functions.py](https://github.com/Baldros/Summarizer/blob/main/tests/test_summary_functions.py)
- [docs/ATLASD_INTEGRATION.md](https://github.com/Baldros/Summarizer/blob/main/docs/ATLASD_INTEGRATION.md)
- [docs/DESIGN.md](https://github.com/Baldros/Summarizer/blob/main/docs/DESIGN.md)

## Limites e manutenção

Esta ficha descreve o repositório, não as capacidades de André. Os caminhos foram observados na árvore; listá-los não significa auditar seus conteúdos. A leitura inicial é de navegação, não revisão integral do código. Revalidar implementação, atribuição e testes para cada oportunidade. Curso, fork, intenção documentada e código gerado não comprovam automaticamente experiência profissional.

Registrar novas rotas em `referencias/descobertas/` com requisito, caminho e fonte, sem avaliação permanente da pessoa. A atualização semanal incorpora essas descobertas e ajusta a prioridade com motivo e data.
## Revalidação do inventário — 2026-12-13

Metadados e branch padrão `main` reconfirmados pelo MCP GitHub; privado. Árvore `30e91dd739cc66c9a1bdd46f1e36485766ef44db` reconfirmada (SHA de árvore, não de commit); sem mudança em relação ao snapshot de09/12. Blob do README `ba3f86b8e9cd23242b7e894043e6ca2781742793` reconfirmado pela árvore.

Último push informado: `2026-09-09T10:47:00Z`. Metadado de push sem alteração frente à referência anterior. A releitura desta rodada foi de inventário; o corpo inteiro dos arquivos não foi relido por isso. [Snapshot](../evidencias/repositorios-2026-12-13.json).

### Rotas consolidadas das oportunidades

| Caminho | Leitura dirigida / alcance | Por que abrir / limite |
|---|---|---|
| [agent.py](https://github.com/Baldros/Summarizer/blob/main/agent.py) | 1–180; leitura mapa13 | Estado e fluxo LangGraph de fold/compress para resumo limitado; ler esta entrada para memória de conversas. |

Presente em 1 das sete notas incorporadas (contagem de notas, não de vagas nem pessoas). Prioridade de navegação P1 mantida pela pertinência das rotas aos requisitos observados, sem nota pessoal de capacidade.

[Rotas e SHAs por arquivo](../evidencias/rotas-2026-12-13.json). Testes e código não executados; autoria, produção e experiência continuam questões de cada oportunidade.
