# Baldros/Atlas-Desktop-Agent

- Repositório: [GitHub](https://github.com/Baldros/Atlas-Desktop-Agent)
- Visibilidade: private; branch padrão consultada: `main`.
- Prioridade de navegação: **P1**, estabelecida em 2026-12-09 conforme a utilidade para as buscas iniciais; ajustar conforme uso.
- Natureza: Projeto; verificar atribuição.
- Linguagem principal nos metadados GitHub: Go.
- Último push informado: 2026-12-07T14:09:31Z.
- Leitura geral: 2026-12-09; metadados, árvore recursiva e README (linhas 1–120 ou até o fim).
- SHA da árvore (não é SHA de commit): `c482ae9ed150e7b3cd33ec24037d47bc5659641f`.
- README: [README.md](https://github.com/Baldros/Atlas-Desktop-Agent/blob/main/README.md); SHA do arquivo `593173c001d85f12aaf276a42320e86aa2815a6b`.

## Finalidade e rota de consulta

Host de agentes com control-plane Go, UI Electron/React e cliente Flutter; contratos e processos externos de agentes.

## Estrutura da raiz

- [.github/](https://github.com/Baldros/Atlas-Desktop-Agent/tree/main/.github)
- [.gitignore](https://github.com/Baldros/Atlas-Desktop-Agent/blob/main/.gitignore)
- [.mcp.json](https://github.com/Baldros/Atlas-Desktop-Agent/blob/main/.mcp.json)
- [Core-Desktop-Agent/](https://github.com/Baldros/Atlas-Desktop-Agent/tree/main/Core-Desktop-Agent)
- [Mobile-Desktop-Agent/](https://github.com/Baldros/Atlas-Desktop-Agent/tree/main/Mobile-Desktop-Agent)
- [README.md](https://github.com/Baldros/Atlas-Desktop-Agent/blob/main/README.md)
- [UI-Desktop-Agent/](https://github.com/Baldros/Atlas-Desktop-Agent/tree/main/UI-Desktop-Agent)
- [build_all.mjs](https://github.com/Baldros/Atlas-Desktop-Agent/blob/main/build_all.mjs)
- [docs/](https://github.com/Baldros/Atlas-Desktop-Agent/tree/main/docs)
- [start_mobile_api.cmd](https://github.com/Baldros/Atlas-Desktop-Agent/blob/main/start_mobile_api.cmd)
- [start_mobile_api.sh](https://github.com/Baldros/Atlas-Desktop-Agent/blob/main/start_mobile_api.sh)

## Caminhos para investigação dirigida

- [Core-Desktop-Agent/cmd/atlasd/main.go](https://github.com/Baldros/Atlas-Desktop-Agent/blob/main/Core-Desktop-Agent/cmd/atlasd/main.go)
- [Core-Desktop-Agent/internal/agentd](https://github.com/Baldros/Atlas-Desktop-Agent/tree/main/Core-Desktop-Agent/internal/agentd)
- [UI-Desktop-Agent](https://github.com/Baldros/Atlas-Desktop-Agent/tree/main/UI-Desktop-Agent)
- [Mobile-Desktop-Agent](https://github.com/Baldros/Atlas-Desktop-Agent/tree/main/Mobile-Desktop-Agent)
- [docs](https://github.com/Baldros/Atlas-Desktop-Agent/tree/main/docs)
- [Core-Desktop-Agent/README.md](https://github.com/Baldros/Atlas-Desktop-Agent/blob/main/Core-Desktop-Agent/README.md)
- [Core-Desktop-Agent/docs/AGENTD_ABI.md](https://github.com/Baldros/Atlas-Desktop-Agent/blob/main/Core-Desktop-Agent/docs/AGENTD_ABI.md)
- [Core-Desktop-Agent/docs/CAPABILITIES.md](https://github.com/Baldros/Atlas-Desktop-Agent/blob/main/Core-Desktop-Agent/docs/CAPABILITIES.md)
- [Core-Desktop-Agent/docs/HTTP_CONTRACT.md](https://github.com/Baldros/Atlas-Desktop-Agent/blob/main/Core-Desktop-Agent/docs/HTTP_CONTRACT.md)
- [Core-Desktop-Agent/docs/MEMORY.md](https://github.com/Baldros/Atlas-Desktop-Agent/blob/main/Core-Desktop-Agent/docs/MEMORY.md)
- [Core-Desktop-Agent/docs/NATIVE_SCHEDULER.md](https://github.com/Baldros/Atlas-Desktop-Agent/blob/main/Core-Desktop-Agent/docs/NATIVE_SCHEDULER.md)
- [Core-Desktop-Agent/docs/README.md](https://github.com/Baldros/Atlas-Desktop-Agent/blob/main/Core-Desktop-Agent/docs/README.md)
- [Core-Desktop-Agent/docs/SCHEDULER_BACKEND_API.md](https://github.com/Baldros/Atlas-Desktop-Agent/blob/main/Core-Desktop-Agent/docs/SCHEDULER_BACKEND_API.md)
- [Core-Desktop-Agent/docs/SCHEDULER_DECISIONS.md](https://github.com/Baldros/Atlas-Desktop-Agent/blob/main/Core-Desktop-Agent/docs/SCHEDULER_DECISIONS.md)
- [Core-Desktop-Agent/docs/SCHEDULER_TAREFAS_PROPOSTA.md](https://github.com/Baldros/Atlas-Desktop-Agent/blob/main/Core-Desktop-Agent/docs/SCHEDULER_TAREFAS_PROPOSTA.md)
- [Core-Desktop-Agent/docs/SCHEDULER.md](https://github.com/Baldros/Atlas-Desktop-Agent/blob/main/Core-Desktop-Agent/docs/SCHEDULER.md)

## Limites e manutenção

Esta ficha descreve o repositório, não as capacidades de André. Os caminhos foram observados na árvore; listá-los não significa auditar seus conteúdos. A leitura inicial é de navegação, não revisão integral do código. Revalidar implementação, atribuição e testes para cada oportunidade. Curso, fork, intenção documentada e código gerado não comprovam automaticamente experiência profissional.

Registrar novas rotas em `referencias/descobertas/` com requisito, caminho e fonte, sem avaliação permanente da pessoa. A atualização semanal incorpora essas descobertas e ajusta a prioridade com motivo e data.
## Revalidação do inventário — 2026-12-13

Metadados e branch padrão `main` reconfirmados pelo MCP GitHub; privado. Árvore `c482ae9ed150e7b3cd33ec24037d47bc5659641f` reconfirmada (SHA de árvore, não de commit); sem mudança em relação ao snapshot de09/12. Blob do README `593173c001d85f12aaf276a42320e86aa2815a6b` reconfirmado pela árvore.

Último push informado: `2026-12-07T14:09:31Z`. Metadado de push sem alteração frente à referência anterior. A releitura desta rodada foi de inventário; o corpo inteiro dos arquivos não foi relido por isso. [Snapshot](../evidencias/repositorios-2026-12-13.json).

### Rotas consolidadas das oportunidades

| Caminho | Leitura dirigida / alcance | Por que abrir / limite |
|---|---|---|
| [Core-Desktop-Agent/internal/scheduler/dispatcher.go](https://github.com/Baldros/Atlas-Desktop-Agent/blob/main/Core-Desktop-Agent/internal/scheduler/dispatcher.go) | 1–200; leitura mapa13 | Execução de job por broker, eventos, falhas e resumo; começar aqui antes da documentação extensa de scheduler. |
| [.github/workflows/ci.yml](https://github.com/Baldros/Atlas-Desktop-Agent/blob/main/.github/workflows/ci.yml) | 1–180; leitura e-mail13, SHA reconfirmado | Configuração de build/testes Go/UI/Flutter; não prova sucesso dos runs nem deploy contínuo. |

Presente em 3 das sete notas incorporadas (contagem de notas, não de vagas nem pessoas). Prioridade de navegação P1 mantida pela pertinência das rotas aos requisitos observados, sem nota pessoal de capacidade.

[Rotas e SHAs por arquivo](../evidencias/rotas-2026-12-13.json). Testes e código não executados; autoria, produção e experiência continuam questões de cada oportunidade.
