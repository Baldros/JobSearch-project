# Rotas consultadas — 2026-12-15 — busca ativa

Nota de navegação própria, pendente de consolidação semanal. Não altera prioridades ou o mapa compartilhado.

- **Backend/API e SQL:** monitoring-system/backend/app.py, linhas 477–552, para validação, paginação e cursor; RagSystem/src/rag_project/db/connection.py, 1–150, para psycopg/pgvector. Isso não comprova SQLAlchemy ou frameworks WSGI.
- **ETL e validação de dados:** monitoring-system/ETL/pipeline.py, 1–175, valida lista de pacotes/shards e organiza etapas. Não confundir validações programadas com precisão/velocidade de anotação humana de imagens ou com auditoria completa da transformação.
- **Agentes e recuperação:** TeamLeader/tools.py e tests/test_tools.py, 1–160; RagSystem/src/rag_project/retrieval/hybrid.py, 1–160. Contratos de ferramenta e busca híbrida não são avaliação de respostas LLM em produção.
- **Frontend e HTTP:** monitoring-system/frontend/app/page.tsx, 250–350, contém hooks React/TypeScript, fetch, cancelamento e erros; a faixa não comprova todo o escopo HTML5/CSS.
- **Contratos de dados:** mcp-bacen/tests/client.test.ts, 1–160, usa mocks para paginação/cache/limites e MCP. Testes lidos, sem execução.

Oito arquivos em quatro repositórios foram relidos pelo MCP GitHub. SHAs, fontes, faixas e limites estão nas evidências ligadas ao relatório **10, versão 1, rodada 10**, da base operacional. O registro de avaliações desta rodada é exclusivamente o banco, via CRUD; não há relatório paralelo nesta nota.
