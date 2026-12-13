# Baldros/TeamLeader

- Repositório: [GitHub](https://github.com/Baldros/TeamLeader)
- Visibilidade: private; branch padrão consultada: `main`.
- Prioridade de navegação: **P1**, estabelecida em 2026-12-09 conforme a utilidade para as buscas iniciais; ajustar conforme uso.
- Natureza: Projeto; verificar atribuição.
- Linguagem principal nos metadados GitHub: Python.
- Último push informado: 2026-06-24T01:33:49Z.
- Leitura geral: 2026-12-09; metadados, árvore recursiva e README (linhas 1–120 ou até o fim).
- SHA da árvore (não é SHA de commit): `7c09bd7c4b25f893a81462856dc58829cb78cd7e`.
- README: [README.md](https://github.com/Baldros/TeamLeader/blob/main/README.md); SHA do arquivo `6f4ffc58a06577ebd041629f74bd6a59f7cf8b1d`.

## Finalidade e rota de consulta

Agente supervisor do Atlas, com descoberta de agentes, delegação e avaliação de resultados.

## Estrutura da raiz

- [.gitignore](https://github.com/Baldros/TeamLeader/blob/main/.gitignore)
- [CLAUDE.md](https://github.com/Baldros/TeamLeader/blob/main/CLAUDE.md)
- [README.md](https://github.com/Baldros/TeamLeader/blob/main/README.md)
- [Skill/](https://github.com/Baldros/TeamLeader/tree/main/Skill)
- [__init__.py](https://github.com/Baldros/TeamLeader/blob/main/__init__.py)
- [agent.py](https://github.com/Baldros/TeamLeader/blob/main/agent.py)
- [agentd_main.py](https://github.com/Baldros/TeamLeader/blob/main/agentd_main.py)
- [config.py](https://github.com/Baldros/TeamLeader/blob/main/config.py)
- [docs/](https://github.com/Baldros/TeamLeader/tree/main/docs)
- [host.py](https://github.com/Baldros/TeamLeader/blob/main/host.py)
- [manifest.json](https://github.com/Baldros/TeamLeader/blob/main/manifest.json)
- [prompts.py](https://github.com/Baldros/TeamLeader/blob/main/prompts.py)
- [requirements.txt](https://github.com/Baldros/TeamLeader/blob/main/requirements.txt)
- [tests/](https://github.com/Baldros/TeamLeader/tree/main/tests)
- [tools.py](https://github.com/Baldros/TeamLeader/blob/main/tools.py)

## Caminhos para investigação dirigida

- [agent.py](https://github.com/Baldros/TeamLeader/blob/main/agent.py)
- [tools.py](https://github.com/Baldros/TeamLeader/blob/main/tools.py)
- [host.py](https://github.com/Baldros/TeamLeader/blob/main/host.py)
- [tests/test_seam.py](https://github.com/Baldros/TeamLeader/blob/main/tests/test_seam.py)
- [__init__.py](https://github.com/Baldros/TeamLeader/blob/main/__init__.py)
- [agentd_main.py](https://github.com/Baldros/TeamLeader/blob/main/agentd_main.py)
- [config.py](https://github.com/Baldros/TeamLeader/blob/main/config.py)
- [prompts.py](https://github.com/Baldros/TeamLeader/blob/main/prompts.py)
- [README.md](https://github.com/Baldros/TeamLeader/blob/main/README.md)
- [Skill/SKILL.md](https://github.com/Baldros/TeamLeader/blob/main/Skill/SKILL.md)
- [tests/__init__.py](https://github.com/Baldros/TeamLeader/blob/main/tests/__init__.py)
- [tests/fakes.py](https://github.com/Baldros/TeamLeader/blob/main/tests/fakes.py)
- [tests/test_build.py](https://github.com/Baldros/TeamLeader/blob/main/tests/test_build.py)
- [tests/test_tools.py](https://github.com/Baldros/TeamLeader/blob/main/tests/test_tools.py)
- [docs/TEAMLEADER-CHARTER.md](https://github.com/Baldros/TeamLeader/blob/main/docs/TEAMLEADER-CHARTER.md)

## Limites e manutenção

Esta ficha descreve o repositório, não as capacidades de André. Os caminhos foram observados na árvore; listá-los não significa auditar seus conteúdos. A leitura inicial é de navegação, não revisão integral do código. Revalidar implementação, atribuição e testes para cada oportunidade. Curso, fork, intenção documentada e código gerado não comprovam automaticamente experiência profissional.

Registrar novas rotas em `referencias/descobertas/` com requisito, caminho e fonte, sem avaliação permanente da pessoa. A atualização semanal incorpora essas descobertas e ajusta a prioridade com motivo e data.
## Revalidação do inventário — 2026-12-13

Metadados e branch padrão `main` reconfirmados pelo MCP GitHub; privado. Árvore `7c09bd7c4b25f893a81462856dc58829cb78cd7e` reconfirmada (SHA de árvore, não de commit); sem mudança em relação ao snapshot de09/12. Blob do README `6f4ffc58a06577ebd041629f74bd6a59f7cf8b1d` reconfirmado pela árvore.

Último push informado: `2026-06-24T01:33:49Z`. Metadado de push sem alteração frente à referência anterior. A releitura desta rodada foi de inventário; o corpo inteiro dos arquivos não foi relido por isso. [Snapshot](../evidencias/repositorios-2026-12-13.json).

### Rotas consolidadas das oportunidades

| Caminho | Leitura dirigida / alcance | Por que abrir / limite |
|---|---|---|
| [agent.py](https://github.com/Baldros/TeamLeader/blob/main/agent.py) | 1–170; leitura mapa13 | Montagem do agente, modelo/ferramentas injetados e middleware; não é uma lista de modelos fixos. |
| [tools.py](https://github.com/Baldros/TeamLeader/blob/main/tools.py) | 1–180; leitura e-mail13, SHA reconfirmado | Delegação, roster e status estruturado de falha no limite com o host. |
| [tests/test_tools.py](https://github.com/Baldros/TeamLeader/blob/main/tests/test_tools.py) | 1–180; leitura mapa13 | Testes com host falso; podem ser pulados sem LangChain. Não equivalem a evals de LLM. |
| [tests/test_seam.py](https://github.com/Baldros/TeamLeader/blob/main/tests/test_seam.py) | árvore; conteúdo não relido; referência anterior preservada | Rota indicada pela avaliação de 10/12; existência e SHA reconfirmados na árvore. Conteúdo não relido nesta rodada. |

Presente em 4 das sete notas incorporadas (contagem de notas, não de vagas nem pessoas). Prioridade de navegação P1 mantida pela pertinência das rotas aos requisitos observados, sem nota pessoal de capacidade.

[Rotas e SHAs por arquivo](../evidencias/rotas-2026-12-13.json). Testes e código não executados; autoria, produção e experiência continuam questões de cada oportunidade.
