# Baldros/gate-app

- Repositório: [GitHub](https://github.com/Baldros/gate-app)
- Visibilidade: private; branch padrão consultada: `main`.
- Prioridade de navegação: **P1**, estabelecida em 2026-12-09 conforme a utilidade para as buscas iniciais; ajustar conforme uso.
- Natureza: Projeto; verificar atribuição.
- Linguagem principal nos metadados GitHub: TypeScript.
- Último push informado: 2026-12-08T16:27:18Z.
- Leitura geral: 2026-12-09; metadados, árvore recursiva e README (linhas 1–120 ou até o fim).
- SHA da árvore (não é SHA de commit): `533e7a379b69d25141078acbe13443632f88f1d6`.
- README: [README.md](https://github.com/Baldros/gate-app/blob/main/README.md); SHA do arquivo `9edfcf2b743e28329c23b93e9b5d7b1a4da907b4`.

## Finalidade e rota de consulta

Gerenciador local de serviços, com daemon TypeScript, UI Electron/React e contratos compartilhados.

## Estrutura da raiz

- [.github/](https://github.com/Baldros/gate-app/tree/main/.github)
- [.gitignore](https://github.com/Baldros/gate-app/blob/main/.gitignore)
- [README.md](https://github.com/Baldros/gate-app/blob/main/README.md)
- [bun.lock](https://github.com/Baldros/gate-app/blob/main/bun.lock)
- [docs/](https://github.com/Baldros/gate-app/tree/main/docs)
- [package.json](https://github.com/Baldros/gate-app/blob/main/package.json)
- [packages/](https://github.com/Baldros/gate-app/tree/main/packages)
- [tsconfig.base.json](https://github.com/Baldros/gate-app/blob/main/tsconfig.base.json)

## Caminhos para investigação dirigida

- [packages/daemon/src/supervisor.ts](https://github.com/Baldros/gate-app/blob/main/packages/daemon/src/supervisor.ts)
- [packages/daemon/src/api.ts](https://github.com/Baldros/gate-app/blob/main/packages/daemon/src/api.ts)
- [packages/ui](https://github.com/Baldros/gate-app/tree/main/packages/ui)
- [packages/shared](https://github.com/Baldros/gate-app/tree/main/packages/shared)
- [packages/ui/vite.config.ts](https://github.com/Baldros/gate-app/blob/main/packages/ui/vite.config.ts)
- [packages/daemon/scripts/hide-console.ts](https://github.com/Baldros/gate-app/blob/main/packages/daemon/scripts/hide-console.ts)
- [packages/daemon/src/autostart.ts](https://github.com/Baldros/gate-app/blob/main/packages/daemon/src/autostart.ts)
- [packages/daemon/src/health.ts](https://github.com/Baldros/gate-app/blob/main/packages/daemon/src/health.ts)
- [packages/daemon/src/index.ts](https://github.com/Baldros/gate-app/blob/main/packages/daemon/src/index.ts)
- [packages/daemon/src/log.ts](https://github.com/Baldros/gate-app/blob/main/packages/daemon/src/log.ts)
- [packages/daemon/src/logbuffer.ts](https://github.com/Baldros/gate-app/blob/main/packages/daemon/src/logbuffer.ts)
- [packages/daemon/src/paths.ts](https://github.com/Baldros/gate-app/blob/main/packages/daemon/src/paths.ts)
- [packages/daemon/src/procs.ts](https://github.com/Baldros/gate-app/blob/main/packages/daemon/src/procs.ts)
- [packages/daemon/src/registry.test.ts](https://github.com/Baldros/gate-app/blob/main/packages/daemon/src/registry.test.ts)
- [packages/daemon/src/registry.ts](https://github.com/Baldros/gate-app/blob/main/packages/daemon/src/registry.ts)
- [packages/daemon/src/seed.ts](https://github.com/Baldros/gate-app/blob/main/packages/daemon/src/seed.ts)

## Limites e manutenção

Esta ficha descreve o repositório, não as capacidades de André. Os caminhos foram observados na árvore; listá-los não significa auditar seus conteúdos. A leitura inicial é de navegação, não revisão integral do código. Revalidar implementação, atribuição e testes para cada oportunidade. Curso, fork, intenção documentada e código gerado não comprovam automaticamente experiência profissional.

Registrar novas rotas em `referencias/descobertas/` com requisito, caminho e fonte, sem avaliação permanente da pessoa. A atualização semanal incorpora essas descobertas e ajusta a prioridade com motivo e data.
## Revalidação do inventário — 2026-12-13

Metadados e branch padrão `main` reconfirmados pelo MCP GitHub; privado. Árvore `533e7a379b69d25141078acbe13443632f88f1d6` reconfirmada (SHA de árvore, não de commit); sem mudança em relação ao snapshot de09/12. Blob do README `9edfcf2b743e28329c23b93e9b5d7b1a4da907b4` reconfirmado pela árvore.

Último push informado: `2026-12-08T16:27:18Z`. Metadado de push sem alteração frente à referência anterior. A releitura desta rodada foi de inventário; o corpo inteiro dos arquivos não foi relido por isso. [Snapshot](../evidencias/repositorios-2026-12-13.json).
