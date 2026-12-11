# Evidências dirigidas — busca ativa de 2026-12-10

Consulta nova pelo MCP GitHub autenticado como Baldros. Nove arquivos de seis repositórios, selecionados pelos requisitos das vagas e pelo mapa de navegação. Não é um inventário pessoal; não reutilizar estas conclusões como perfil em outra rodada.

| Repositório / caminho | SHA do arquivo | Observação da leitura |
|---|---|---|
| [Baldros/monitoring-system/frontend/app/page.tsx](https://github.com/Baldros/monitoring-system/blob/main/frontend/app/page.tsx) | `ae36dd83c5d56c8328c962531096a823580471a4` | React/Next.js com estado de filtros, paginação, fetch da API e cancelamento via AbortController; trechos 210–330. |
| [Baldros/monitoring-system/backend/app.py](https://github.com/Baldros/monitoring-system/blob/main/backend/app.py) | `d0538a478237b66f7554a517c915028cff10e661` | FastAPI, modelos Pydantic, DuckDB em leitura, consultas parametrizadas e verificação da camada de serving; trechos 1–170, 230–320. |
| [Baldros/RagSystem/src/rag_project/retrieval/hybrid.py](https://github.com/Baldros/RagSystem/blob/main/src/rag_project/retrieval/hybrid.py) | `d62e172c3ae64222e6d19f1153ab2d8e35b333e2` | Busca lexical e vetorial combinadas por RRF, com persistência de RetrievalTrace; arquivo completo. |
| [Baldros/TeamLeader/tools.py](https://github.com/Baldros/TeamLeader/blob/main/tools.py) | `33095d667938e6f48fb64efc8fe0a40007a4e9ab` | Delegação por HostBridge, status explícito e conversão de exceções em resultado failed; arquivo completo. |
| [Baldros/TeamLeader/tests/test_tools.py](https://github.com/Baldros/TeamLeader/blob/main/tests/test_tools.py) | `afc7954a6b9137efb9e8f77c6e2186b2aa615941` | Testes de roteamento, estados, falhas e uso de fake host; inspeção estática, sem execução. |
| [Baldros/codex-mobile-app/backend/src/pathPolicy.ts](https://github.com/Baldros/codex-mobile-app/blob/main/backend/src/pathPolicy.ts) | `dbc64ddcba784d4ff49865a98c066584bad7ee73` | Allowlist de raízes e validação de contenção por path.relative; arquivo completo. |
| [Baldros/codex-mobile-app/backend/src/appServer/AppServerBridgeService.ts](https://github.com/Baldros/codex-mobile-app/blob/main/backend/src/appServer/AppServerBridgeService.ts) | `5d7b100f1dcdf61025c686afb3e3d9dea54f86ed` | Integração ao Codex app-server, seleção de workspace, pedidos pendentes de aprovação e cancelamento por AbortSignal; trechos 1–190 e 210–237. |
| [Baldros/Atlas-Desktop-Agent/Core-Desktop-Agent/internal/scheduler/dispatcher.go](https://github.com/Baldros/Atlas-Desktop-Agent/blob/main/Core-Desktop-Agent/internal/scheduler/dispatcher.go) | `58be2523ba640229822ea360310fadd20b0c5bd5` | Despacho de ScheduledJob para agente via broker, filtragem de eventos de delegação, retorno de resumo e erros; arquivo completo. Não foi inspecionada a política do relógio/retries. |
| [Baldros/mcp-bacen/src/mcp/tools.ts](https://github.com/Baldros/mcp-bacen/blob/main/src/mcp/tools.ts) | `3c49ff11279f79066ec6ac8339bc1c0c05f64b1b` | Registro de ferramentas MCP com schemas de entrada/saída, handler e safeTool; anotação readOnlyHint e chamadas de cliente. Não comprova isolamento completo; arquivo completo. |

Código consultado comprova somente o que está implementado nos trechos indicados. Autoria integral, contribuições individuais, uso profissional, duração, escala e resultados de produção não foram verificados. Não foram executados testes, projetos, modelos ou instalações. A presença de testes é evidência estática, não um resultado de execução.

As fichas pareiam estes trechos aos requisitos de cada anúncio; não afirmam domínio pessoal, senioridade, inglês, graduação ou certificações.
