# Baldros/mcp-bacen

- Repositório: [GitHub](https://github.com/Baldros/mcp-bacen)
- Visibilidade: public; branch padrão consultada: `main`.
- Prioridade de navegação: **P1**, estabelecida em 2026-12-09 conforme a utilidade para as buscas iniciais; ajustar conforme uso.
- Natureza: Projeto; verificar atribuição.
- Linguagem principal nos metadados GitHub: TypeScript.
- Último push informado: 2026-12-09T02:16:46Z.
- Leitura geral: 2026-12-09; metadados, árvore recursiva e README (linhas 1–120 ou até o fim).
- SHA da árvore (não é SHA de commit): `4520ee5fcc9a03f979009a0695aabbedbb12b1f3`.
- README: [README.md](https://github.com/Baldros/mcp-bacen/blob/main/README.md); SHA do arquivo `d4cb67226b5d5209aba30dfae8eba3a62c70e27c`.

## Finalidade e rota de consulta

Servidor MCP TypeScript para SGS e PTAX do Banco Central, cache, contratos e UI.

## Estrutura da raiz

- [.env.example](https://github.com/Baldros/mcp-bacen/blob/main/.env.example)
- [.github/](https://github.com/Baldros/mcp-bacen/tree/main/.github)
- [.gitignore](https://github.com/Baldros/mcp-bacen/blob/main/.gitignore)
- [README.md](https://github.com/Baldros/mcp-bacen/blob/main/README.md)
- [docs/](https://github.com/Baldros/mcp-bacen/tree/main/docs)
- [package-lock.json](https://github.com/Baldros/mcp-bacen/blob/main/package-lock.json)
- [package.json](https://github.com/Baldros/mcp-bacen/blob/main/package.json)
- [public/](https://github.com/Baldros/mcp-bacen/tree/main/public)
- [src/](https://github.com/Baldros/mcp-bacen/tree/main/src)
- [tests/](https://github.com/Baldros/mcp-bacen/tree/main/tests)
- [tsconfig.json](https://github.com/Baldros/mcp-bacen/blob/main/tsconfig.json)

## Caminhos para investigação dirigida

- [src/server.ts](https://github.com/Baldros/mcp-bacen/blob/main/src/server.ts)
- [src/mcp/tools.ts](https://github.com/Baldros/mcp-bacen/blob/main/src/mcp/tools.ts)
- [src/bacen/query.ts](https://github.com/Baldros/mcp-bacen/blob/main/src/bacen/query.ts)
- [src/runtime/cache.ts](https://github.com/Baldros/mcp-bacen/blob/main/src/runtime/cache.ts)
- [tests](https://github.com/Baldros/mcp-bacen/tree/main/tests)
- [src/config.ts](https://github.com/Baldros/mcp-bacen/blob/main/src/config.ts)
- [src/bacen/catalog.ts](https://github.com/Baldros/mcp-bacen/blob/main/src/bacen/catalog.ts)
- [src/bacen/client.ts](https://github.com/Baldros/mcp-bacen/blob/main/src/bacen/client.ts)
- [src/bacen/knowledge.ts](https://github.com/Baldros/mcp-bacen/blob/main/src/bacen/knowledge.ts)
- [src/bacen/types.ts](https://github.com/Baldros/mcp-bacen/blob/main/src/bacen/types.ts)
- [src/mcp/schemas.ts](https://github.com/Baldros/mcp-bacen/blob/main/src/mcp/schemas.ts)
- [src/runtime/response.ts](https://github.com/Baldros/mcp-bacen/blob/main/src/runtime/response.ts)
- [src/runtime/schemas.ts](https://github.com/Baldros/mcp-bacen/blob/main/src/runtime/schemas.ts)
- [README.md](https://github.com/Baldros/mcp-bacen/blob/main/README.md)
- [tests/client.test.ts](https://github.com/Baldros/mcp-bacen/blob/main/tests/client.test.ts)
- [tests/http-widget.test.ts](https://github.com/Baldros/mcp-bacen/blob/main/tests/http-widget.test.ts)

## Limites e manutenção

Esta ficha descreve o repositório, não as capacidades de André. Os caminhos foram observados na árvore; listá-los não significa auditar seus conteúdos. A leitura inicial é de navegação, não revisão integral do código. Revalidar implementação, atribuição e testes para cada oportunidade. Curso, fork, intenção documentada e código gerado não comprovam automaticamente experiência profissional.

Registrar novas rotas em `referencias/descobertas/` com requisito, caminho e fonte, sem avaliação permanente da pessoa. A atualização semanal incorpora essas descobertas e ajusta a prioridade com motivo e data.
