# Baldros/mcp-sidra

- Repositório: [GitHub](https://github.com/Baldros/mcp-sidra)
- Visibilidade: public; branch padrão consultada: `main`.
- Prioridade de navegação: **P1**, estabelecida em 2026-12-09 conforme a utilidade para as buscas iniciais; ajustar conforme uso.
- Natureza: Projeto; verificar atribuição.
- Linguagem principal nos metadados GitHub: TypeScript.
- Último push informado: 2026-12-09T02:16:45Z.
- Leitura geral: 2026-12-09; metadados, árvore recursiva e README (linhas 1–120 ou até o fim).
- SHA da árvore (não é SHA de commit): `947e5fae5ef02006f3a9c2fbb721c67e3a433bb2`.
- README: [README.md](https://github.com/Baldros/mcp-sidra/blob/main/README.md); SHA do arquivo `efe6a8015388270d368caa06e39842cb7d3c9503`.

## Finalidade e rota de consulta

Servidor MCP TypeScript para IBGE/SIDRA, planejamento de consultas, cache, contratos e UI.

## Estrutura da raiz

- [.env.example](https://github.com/Baldros/mcp-sidra/blob/main/.env.example)
- [.github/](https://github.com/Baldros/mcp-sidra/tree/main/.github)
- [.gitignore](https://github.com/Baldros/mcp-sidra/blob/main/.gitignore)
- [README.md](https://github.com/Baldros/mcp-sidra/blob/main/README.md)
- [docs/](https://github.com/Baldros/mcp-sidra/tree/main/docs)
- [package-lock.json](https://github.com/Baldros/mcp-sidra/blob/main/package-lock.json)
- [package.json](https://github.com/Baldros/mcp-sidra/blob/main/package.json)
- [public/](https://github.com/Baldros/mcp-sidra/tree/main/public)
- [src/](https://github.com/Baldros/mcp-sidra/tree/main/src)
- [tests/](https://github.com/Baldros/mcp-sidra/tree/main/tests)
- [tsconfig.json](https://github.com/Baldros/mcp-sidra/blob/main/tsconfig.json)

## Caminhos para investigação dirigida

- [src/server.ts](https://github.com/Baldros/mcp-sidra/blob/main/src/server.ts)
- [src/mcp/tools.ts](https://github.com/Baldros/mcp-sidra/blob/main/src/mcp/tools.ts)
- [src/sidra/planner.ts](https://github.com/Baldros/mcp-sidra/blob/main/src/sidra/planner.ts)
- [src/runtime/cache.ts](https://github.com/Baldros/mcp-sidra/blob/main/src/runtime/cache.ts)
- [tests](https://github.com/Baldros/mcp-sidra/tree/main/tests)
- [src/config.ts](https://github.com/Baldros/mcp-sidra/blob/main/src/config.ts)
- [src/mcp/schemas.ts](https://github.com/Baldros/mcp-sidra/blob/main/src/mcp/schemas.ts)
- [src/mcp/table-summary.ts](https://github.com/Baldros/mcp-sidra/blob/main/src/mcp/table-summary.ts)
- [src/runtime/response.ts](https://github.com/Baldros/mcp-sidra/blob/main/src/runtime/response.ts)
- [src/runtime/schemas.ts](https://github.com/Baldros/mcp-sidra/blob/main/src/runtime/schemas.ts)
- [src/sidra/client.ts](https://github.com/Baldros/mcp-sidra/blob/main/src/sidra/client.ts)
- [src/sidra/knowledge.ts](https://github.com/Baldros/mcp-sidra/blob/main/src/sidra/knowledge.ts)
- [src/sidra/query.ts](https://github.com/Baldros/mcp-sidra/blob/main/src/sidra/query.ts)
- [src/sidra/types.ts](https://github.com/Baldros/mcp-sidra/blob/main/src/sidra/types.ts)
- [README.md](https://github.com/Baldros/mcp-sidra/blob/main/README.md)
- [tests/client.test.ts](https://github.com/Baldros/mcp-sidra/blob/main/tests/client.test.ts)

## Limites e manutenção

Esta ficha descreve o repositório, não as capacidades de André. Os caminhos foram observados na árvore; listá-los não significa auditar seus conteúdos. A leitura inicial é de navegação, não revisão integral do código. Revalidar implementação, atribuição e testes para cada oportunidade. Curso, fork, intenção documentada e código gerado não comprovam automaticamente experiência profissional.

Registrar novas rotas em `referencias/descobertas/` com requisito, caminho e fonte, sem avaliação permanente da pessoa. A atualização semanal incorpora essas descobertas e ajusta a prioridade com motivo e data.
## Revalidação do inventário — 2026-12-13

Metadados e branch padrão `main` reconfirmados pelo MCP GitHub; público. Árvore `947e5fae5ef02006f3a9c2fbb721c67e3a433bb2` reconfirmada (SHA de árvore, não de commit); sem mudança em relação ao snapshot de09/12. Blob do README `efe6a8015388270d368caa06e39842cb7d3c9503` reconfirmado pela árvore.

Último push informado: `2026-12-09T02:16:45Z`. Metadado de push sem alteração frente à referência anterior. A releitura desta rodada foi de inventário; o corpo inteiro dos arquivos não foi relido por isso. [Snapshot](../evidencias/repositorios-2026-12-13.json).
