# Navegação adaptativa — busca ativa de 2026-12-11

> Consolidação semanal: incorporada em 2026-12-13. [Relatório](../../operacao/atualizacoes-mapa/2026-12-13.md). Texto original abaixo preservado como histórico.


Motivo: Ruvixx/Azumo/Somnio/Enveritas pedem ferramentas, backend, RAG e confiabilidade. O mapa direcionou nove arquivos de seis projetos; não foi necessário reler os 114 repositórios.

- **Pergunta: há suíte de avaliação LLM?** RagSystem/eval/python_docs.json é um fixture de três consultas e URLs esperadas. Não confundir essa entrada com suíte de model-as-judge, regressões de qualidade ou resultados de produção. Quando a vaga exigir avaliação, procurar também executor/métricas/testes pertinentes, com nova pergunta concreta.
- **Pergunta: ferramentas de agentes tratam falhas?** TeamLeader/tools.py e tests/test_tools.py apontam para status, exceções e testes de contrato. Esses testes não medem qualidade do LLM e não foram executados.
- **Backend/API Python:** monitoring-system/backend/app.py tem rotas em torno de 305 (health), 477 (busca), 547 (atividades), 616/765 (estatísticas) e 803 (detalhes). Rota mais precisa que ler o arquivo inteiro a cada oportunidade.
- **PostgreSQL:** RagSystem/src/rag_project/db/connection.py mostra psycopg/pgvector e falhas de conexão; não é evidência de PostGIS, tuning de stored procedures ou operação cloud.
- **Go/agendamento:** Atlas-Desktop-Agent/Core-Desktop-Agent/internal/scheduler/dispatcher.go é uma entrada pequena para execução por broker; não equivale à arquitetura backend inteira nem a meses de produção.
- **Permissões:** codex-mobile-app/backend/src/pathPolicy.ts mostra allowlist específica; não extrapolar para segurança empresarial completa.

[Evidências e SHAs](../../oportunidades/evidencias/2026-12-11-busca-ativa.md). Somente o fluxo semanal consolida novas rotas/prioridades no mapa compartilhado. Esta nota registra navegação e limites, sem capacidade, domínio, senioridade ou perfil pessoal.

## Incorporação ao mapa — 2026-12-13

Rotas pertinentes incorporadas às fichas e ao índice, com SHAs e limites em [evidências da consolidação](../evidencias/rotas-2026-12-13.json). Nenhuma avaliação pessoal foi convertida em perfil permanente.
