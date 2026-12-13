# Baldros/Admin-Assistant

- Repositório: [GitHub](https://github.com/Baldros/Admin-Assistant)
- Visibilidade: public; branch padrão consultada: `main`.
- Prioridade de navegação: **P2**, estabelecida em 2026-12-09 conforme a utilidade para as buscas iniciais; ajustar conforme uso.
- Natureza: Projeto; verificar atribuição.
- Linguagem principal nos metadados GitHub: Python.
- Último push informado: 2026-06-06T01:09:45Z.
- Leitura geral: 2026-12-09; metadados, árvore recursiva e README (linhas 1–120 ou até o fim).
- SHA da árvore (não é SHA de commit): `d6a1139cd23af18e1438f07ca8bc464e7717c2bc`.
- README: [README.md](https://github.com/Baldros/Admin-Assistant/blob/main/README.md); SHA do arquivo `e8ff41186b8ed6ecb24ca8f3db5c3ee77937ff23`.

## Finalidade e rota de consulta

Agente de administração e monitoramento de contas cloud e IA, com playbooks e ferramentas de leitura.

## Estrutura da raiz

- [.gitignore](https://github.com/Baldros/Admin-Assistant/blob/main/.gitignore)
- [README.md](https://github.com/Baldros/Admin-Assistant/blob/main/README.md)
- [admin_assistant/](https://github.com/Baldros/Admin-Assistant/tree/main/admin_assistant)
- [docs/](https://github.com/Baldros/Admin-Assistant/tree/main/docs)
- [pyproject.toml](https://github.com/Baldros/Admin-Assistant/blob/main/pyproject.toml)
- [requirements.txt](https://github.com/Baldros/Admin-Assistant/blob/main/requirements.txt)
- [tests/](https://github.com/Baldros/Admin-Assistant/tree/main/tests)

## Caminhos para investigação dirigida

- [admin_assistant/__init__.py](https://github.com/Baldros/Admin-Assistant/blob/main/admin_assistant/__init__.py)
- [admin_assistant/agents/__init__.py](https://github.com/Baldros/Admin-Assistant/blob/main/admin_assistant/agents/__init__.py)
- [admin_assistant/agents/middleware.py](https://github.com/Baldros/Admin-Assistant/blob/main/admin_assistant/agents/middleware.py)
- [admin_assistant/agents/providers.py](https://github.com/Baldros/Admin-Assistant/blob/main/admin_assistant/agents/providers.py)
- [admin_assistant/agents/single_agent.py](https://github.com/Baldros/Admin-Assistant/blob/main/admin_assistant/agents/single_agent.py)
- [admin_assistant/agents/supervisor.py](https://github.com/Baldros/Admin-Assistant/blob/main/admin_assistant/agents/supervisor.py)
- [admin_assistant/agents/tool_catalog.py](https://github.com/Baldros/Admin-Assistant/blob/main/admin_assistant/agents/tool_catalog.py)
- [admin_assistant/entrypoints/__init__.py](https://github.com/Baldros/Admin-Assistant/blob/main/admin_assistant/entrypoints/__init__.py)
- [admin_assistant/entrypoints/repl.py](https://github.com/Baldros/Admin-Assistant/blob/main/admin_assistant/entrypoints/repl.py)
- [admin_assistant/entrypoints/run_billing_monitor.py](https://github.com/Baldros/Admin-Assistant/blob/main/admin_assistant/entrypoints/run_billing_monitor.py)
- [admin_assistant/llm/__init__.py](https://github.com/Baldros/Admin-Assistant/blob/main/admin_assistant/llm/__init__.py)
- [admin_assistant/llm/base.py](https://github.com/Baldros/Admin-Assistant/blob/main/admin_assistant/llm/base.py)
- [admin_assistant/llm/config.py](https://github.com/Baldros/Admin-Assistant/blob/main/admin_assistant/llm/config.py)
- [admin_assistant/llm/llamacpp_backend.py](https://github.com/Baldros/Admin-Assistant/blob/main/admin_assistant/llm/llamacpp_backend.py)
- [admin_assistant/llm/ollama_backend.py](https://github.com/Baldros/Admin-Assistant/blob/main/admin_assistant/llm/ollama_backend.py)
- [admin_assistant/tools/__init__.py](https://github.com/Baldros/Admin-Assistant/blob/main/admin_assistant/tools/__init__.py)

## Limites e manutenção

Esta ficha descreve o repositório, não as capacidades de André. Os caminhos foram observados na árvore; listá-los não significa auditar seus conteúdos. A leitura inicial é de navegação, não revisão integral do código. Revalidar implementação, atribuição e testes para cada oportunidade. Curso, fork, intenção documentada e código gerado não comprovam automaticamente experiência profissional.

Registrar novas rotas em `referencias/descobertas/` com requisito, caminho e fonte, sem avaliação permanente da pessoa. A atualização semanal incorpora essas descobertas e ajusta a prioridade com motivo e data.
## Revalidação do inventário — 2026-12-13

Metadados e branch padrão `main` reconfirmados pelo MCP GitHub; público. Árvore `d6a1139cd23af18e1438f07ca8bc464e7717c2bc` reconfirmada (SHA de árvore, não de commit); sem mudança em relação ao snapshot de09/12. Blob do README `e8ff41186b8ed6ecb24ca8f3db5c3ee77937ff23` reconfirmado pela árvore.

Último push informado: `2026-06-06T01:09:45Z`. Metadado de push sem alteração frente à referência anterior. A releitura desta rodada foi de inventário; o corpo inteiro dos arquivos não foi relido por isso. [Snapshot](../evidencias/repositorios-2026-12-13.json).
