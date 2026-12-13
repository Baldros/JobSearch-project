# Evidências dirigidas — busca ativa de 2026-12-11

Leitura nova pelo MCP GitHub autenticado como Baldros. Nove arquivos de seis repositórios, selecionados a partir do mapa e das perguntas dos anúncios. Código lido é evidência de implementação nos trechos, não cadastro de capacidades pessoais.

| Repositório / arquivo | SHA de arquivo | Conteúdo observado |
|---|---|---|
| [Baldros/Atlas-Desktop-Agent/Core-Desktop-Agent/internal/scheduler/dispatcher.go](https://github.com/Baldros/Atlas-Desktop-Agent/blob/main/Core-Desktop-Agent/internal/scheduler/dispatcher.go) | `58be2523ba640229822ea360310fadd20b0c5bd5` | Go: despacho de ScheduledJob pelo broker, parsing de payload, tratamento de eventos e erros; arquivo completo. |
| [Baldros/TeamLeader/tools.py](https://github.com/Baldros/TeamLeader/blob/main/tools.py) | `33095d667938e6f48fb64efc8fe0a40007a4e9ab` | Delegação por ferramentas LangChain, status explícitos e falhas; arquivo completo. |
| [Baldros/TeamLeader/tests/test_tools.py](https://github.com/Baldros/TeamLeader/blob/main/tests/test_tools.py) | `afc7954a6b9137efb9e8f77c6e2186b2aa615941` | Testes de contrato com host falso, roteamento e falhas; somente inspeção, sem execução. |
| [Baldros/RagSystem/src/rag_project/retrieval/hybrid.py](https://github.com/Baldros/RagSystem/blob/main/src/rag_project/retrieval/hybrid.py) | `d62e172c3ae64222e6d19f1153ab2d8e35b333e2` | Busca lexical/vetorial, fusão RRF e persistência de trace; arquivo completo. |
| [Baldros/RagSystem/src/rag_project/db/connection.py](https://github.com/Baldros/RagSystem/blob/main/src/rag_project/db/connection.py) | `baf8a6e8ca5a26beb22ab0e3d831c11d7faacd4f` | Conexão psycopg/pgvector, SQL parametrizado e diagnóstico de falhas; arquivo completo. |
| [Baldros/RagSystem/eval/python_docs.json](https://github.com/Baldros/RagSystem/blob/main/eval/python_docs.json) | `ab4140bf0d8f4898e18131997cf9ebb72a280875` | Fixture com três consultas e expected_urls; não comprova suíte LLM de produção, model-as-judge ou métricas. |
| [Baldros/mcp-bacen/src/mcp/tools.ts](https://github.com/Baldros/mcp-bacen/blob/main/src/mcp/tools.ts) | `3c49ff11279f79066ec6ac8339bc1c0c05f64b1b` | Registro de ferramentas MCP com schemas Zod e safeTool; arquivo completo. |
| [Baldros/monitoring-system/backend/app.py](https://github.com/Baldros/monitoring-system/blob/main/backend/app.py) | `d0538a478237b66f7554a517c915028cff10e661` | FastAPI/Pydantic, conexão DuckDB e verificações; linhas 1–160 e rotas 305, 477, 547, 616, 765 e 803 com seus corpos iniciais. |
| [Baldros/codex-mobile-app/backend/src/pathPolicy.ts](https://github.com/Baldros/codex-mobile-app/blob/main/backend/src/pathPolicy.ts) | `dbc64ddcba784d4ff49865a98c066584bad7ee73` | Allowlist e contenção de caminhos por path.relative; arquivo completo. |

Não foram executados testes, código, modelos, serviços ou instalações. Testes inspecionados não são testes aprovados. Não foram confirmados autoria integral, contribuições individuais, graduação, experiência profissional, duração ou produção. A consulta ao diretório eval mostrou o fixture listado; não foi uma auditoria de todas as avaliações existentes nos 114 repositórios. A leitura não permite concluir ausência de habilidade ou de outras evidências.

As fichas são avaliações datadas por oportunidade. Inglês, tempo profissional e condições pessoais não foram herdados de rankings anteriores. Não se inferiu perfil/senioridade permanente.
