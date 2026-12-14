# Evidências dirigidas — busca ativa de 14/12/2026

Leitura nova pelo MCP GitHub dos repositórios de Baldros, orientada pelo mapa de navegação. **Dez arquivos distintos em cinco repositórios**, onze leituras bem-sucedidas por faixas e uma tentativa inválida. Branch padrão devolvida: main. SHAs abaixo são blobs, não commits; não houve execução de testes ou código.

| Arquivo consultado | Faixas solicitadas | SHA do blob | Observação |
|---|---|---|---|
| [agent.py](https://github.com/Baldros/TeamLeader/blob/main/agent.py) | 1–180 | `bbadfd18087cd5c0605f9d5d58c8080e0f50ba62` | Composição do agente via create_agent, middleware e modelo injetado. |
| [tools.py](https://github.com/Baldros/TeamLeader/blob/main/tools.py) | 1–230 | `33095d667938e6f48fb64efc8fe0a40007a4e9ab` | Delegação via HostBridge e renderização de estados/falhas. |
| [tests/test_tools.py](https://github.com/Baldros/TeamLeader/blob/main/tests/test_tools.py) | 1–230 | `afc7954a6b9137efb9e8f77c6e2186b2aa615941` | Testes de contrato, renderização e erro com FakeHost; condicionados a LangChain instalado. |
| [src/rag_project/retrieval/hybrid.py](https://github.com/Baldros/RagSystem/blob/main/src/rag_project/retrieval/hybrid.py) | 1–160 | `d62e172c3ae64222e6d19f1153ab2d8e35b333e2` | Recuperação lexical/vetorial, fusão RRF e persistência de trace. |
| [src/rag_project/db/connection.py](https://github.com/Baldros/RagSystem/blob/main/src/rag_project/db/connection.py) | 1–150 | `baf8a6e8ca5a26beb22ab0e3d831c11d7faacd4f` | psycopg, registro pgvector e tratamento de conexão/execução SQL. |
| [scripts/run_eval.py](https://github.com/Baldros/RagSystem/blob/main/scripts/run_eval.py) | 1–180 | `f2b0c9926f719970a4ef539f943cc70c5be35815` | Fração de consultas com interseção de URLs esperadas; não avalia respostas de LLM. |
| [backend/app.py](https://github.com/Baldros/monitoring-system/blob/main/backend/app.py) | 1–155 + 477–570 | `d0538a478237b66f7554a517c915028cff10e661` | FastAPI, schemas Pydantic, DuckDB e endpoint paginado com validação de parâmetros. |
| [src/bacen/client.ts](https://github.com/Baldros/mcp-bacen/blob/main/src/bacen/client.ts) | 1–200 | `63fffe6806f19b911b6008f62811dc98bb3f48d8` | Cliente HTTP, limites, validação, paginação, proteção de origem de cursor e cache. |
| [tests/client.test.ts](https://github.com/Baldros/mcp-bacen/blob/main/tests/client.test.ts) | 1–210 | `d71695dab5e1a723d11a2fb1089366d29570192a` | Testes Vitest de limites/cache/paginação e contratos MCP com respostas falsas. |
| [backend/src/pathPolicy.ts](https://github.com/Baldros/codex-mobile-app/blob/main/backend/src/pathPolicy.ts) | 1–180 | `dbc64ddcba784d4ff49865a98c066584bad7ee73` | Allowlist de caminhos; não é autenticação de usuário/aplicação. |

A primeira consulta abreviada a RagSystem/retrieval/hybrid.py retornou 404; a ficha local apontou o caminho completo src/rag_project/retrieval/hybrid.py, que foi lido com sucesso. O erro era de rota consultada, não prova de arquivo removido. O mapa compartilhado não foi alterado.

Código e testes existem nos repositórios consultados; isso não comprova autoria individual, experiência profissional, tempo de prática, implantação em produção, inglês ou desempenho. Atribuição e participação devem ser demonstradas ao discutir cada vaga. README e testes não foram usados como prova de execução ou operação real.

A métrica de run_eval.py é acerto por consulta (alguma URL esperada entre recuperadas), embora o programa a nomeie Recall@K. Não constitui suíte de avaliação de geração LLM, segurança, alucinação ou produção.

Dados de formação/idioma citados especificamente na ficha Kaiban são atribuídos aos registros de candidatura de 11–13/12, não inferidos de GitHub nem convertidos em cadastro permanente. [Registro datado](../execucoes/2026-12-13-candidaturas.md).
