# Baldros/codex-mobile-app

- Repositório: [GitHub](https://github.com/Baldros/codex-mobile-app)
- Visibilidade: public; branch padrão consultada: `main`.
- Prioridade de navegação: **P1**, estabelecida em 2026-12-09 conforme a utilidade para as buscas iniciais; ajustar conforme uso.
- Natureza: Projeto; verificar atribuição.
- Linguagem principal nos metadados GitHub: TypeScript.
- Último push informado: 2026-12-07T22:48:15Z.
- Leitura geral: 2026-12-09; metadados, árvore recursiva e README (linhas 1–120 ou até o fim).
- SHA da árvore (não é SHA de commit): `1f1bafc136ee7a61ea5af29e12055b9d5e14c394`.
- README: [README.md](https://github.com/Baldros/codex-mobile-app/blob/main/README.md); SHA do arquivo `533f7a1c23a0e9745f6a2e04ea495bd459e9c2d6`.

## Finalidade e rota de consulta

Cliente Android Expo/React Native e bridge TypeScript para Codex, com acesso por WireGuard.

## Estrutura da raiz

- [.github/](https://github.com/Baldros/codex-mobile-app/tree/main/.github)
- [.gitignore](https://github.com/Baldros/codex-mobile-app/blob/main/.gitignore)
- [README.md](https://github.com/Baldros/codex-mobile-app/blob/main/README.md)
- [RELIABILITY_ATTACHMENTS.md](https://github.com/Baldros/codex-mobile-app/blob/main/RELIABILITY_ATTACHMENTS.md)
- [backend/](https://github.com/Baldros/codex-mobile-app/tree/main/backend)
- [build-guide/](https://github.com/Baldros/codex-mobile-app/tree/main/build-guide)
- [config/](https://github.com/Baldros/codex-mobile-app/tree/main/config)
- [mobile/](https://github.com/Baldros/codex-mobile-app/tree/main/mobile)
- [scripts/](https://github.com/Baldros/codex-mobile-app/tree/main/scripts)

## Caminhos para investigação dirigida

- [backend/src/appServer/AppServerBridgeService.ts](https://github.com/Baldros/codex-mobile-app/blob/main/backend/src/appServer/AppServerBridgeService.ts)
- [backend/src/pathPolicy.ts](https://github.com/Baldros/codex-mobile-app/blob/main/backend/src/pathPolicy.ts)
- [backend/src/runs/RunRegistry.ts](https://github.com/Baldros/codex-mobile-app/blob/main/backend/src/runs/RunRegistry.ts)
- [mobile](https://github.com/Baldros/codex-mobile-app/tree/main/mobile)
- [backend/src](https://github.com/Baldros/codex-mobile-app/tree/main/backend/src)
- [README.md](https://github.com/Baldros/codex-mobile-app/blob/main/README.md)
- [RELIABILITY_ATTACHMENTS.md](https://github.com/Baldros/codex-mobile-app/blob/main/RELIABILITY_ATTACHMENTS.md)
- [backend/README.md](https://github.com/Baldros/codex-mobile-app/blob/main/backend/README.md)
- [build-guide/README.md](https://github.com/Baldros/codex-mobile-app/blob/main/build-guide/README.md)
- [mobile/README.md](https://github.com/Baldros/codex-mobile-app/blob/main/mobile/README.md)
- [backend/src/app.ts](https://github.com/Baldros/codex-mobile-app/blob/main/backend/src/app.ts)
- [backend/src/asyncQueue.ts](https://github.com/Baldros/codex-mobile-app/blob/main/backend/src/asyncQueue.ts)
- [backend/src/config.ts](https://github.com/Baldros/codex-mobile-app/blob/main/backend/src/config.ts)
- [backend/src/errors.ts](https://github.com/Baldros/codex-mobile-app/blob/main/backend/src/errors.ts)
- [backend/src/server.ts](https://github.com/Baldros/codex-mobile-app/blob/main/backend/src/server.ts)
- [backend/src/sse.ts](https://github.com/Baldros/codex-mobile-app/blob/main/backend/src/sse.ts)

## Limites e manutenção

Esta ficha descreve o repositório, não as capacidades de André. Os caminhos foram observados na árvore; listá-los não significa auditar seus conteúdos. A leitura inicial é de navegação, não revisão integral do código. Revalidar implementação, atribuição e testes para cada oportunidade. Curso, fork, intenção documentada e código gerado não comprovam automaticamente experiência profissional.

Registrar novas rotas em `referencias/descobertas/` com requisito, caminho e fonte, sem avaliação permanente da pessoa. A atualização semanal incorpora essas descobertas e ajusta a prioridade com motivo e data.
