# Descobertas para navegação — busca ativa de 2026-12-10

> Consolidação semanal: incorporada em 2026-12-13. [Relatório](../../operacao/atualizacoes-mapa/2026-12-13.md). Texto original abaixo preservado como histórico.


Motivo: vagas FullStack, SearchApi, Enumerate e BriteCore pedem integração de agentes com aplicações, MCP, execução agendada e dados. Usar os requisitos concretos para aprofundar rotas, sem reabrir todos os 114 repositórios a cada busca.

Fontes: [evidências atuais e SHAs](../../oportunidades/evidencias/2026-12-10-busca-ativa.md), [relatório](../../oportunidades/execucoes/2026-12-10-busca-ativa.md).

| Pergunta de navegação | Rota consultada | Motivo para a atualização semanal |
|---|---|---|
| Agente executado por job agendado | Atlas-Desktop-Agent: Core-Desktop-Agent/internal/scheduler/dispatcher.go | Entrada concreta além dos documentos de scheduler: broker, eventos, erros e resumo. Consultar o restante do scheduler somente quando a vaga exigir política de execução/retry. |
| Permissões e intervenção humana em integração Codex | codex-mobile-app: backend/src/pathPolicy.ts e backend/src/appServer/AppServerBridgeService.ts | Allowlist, aprovação pendente e cancelamento; apontar trechos 210–237 na bridge para evitar leitura linear. Não equivale a auditoria completa de segurança. |
| Aplicação web React + API Python | monitoring-system: frontend/app/page.tsx e backend/app.py | Acrescentar à rota rápida de React/full-stack. Frontend 210–330 contém fetch, estado, filtros e cancelamento; backend 130–170 e 230–320 contém acesso DuckDB/serving. Não confundir React Native com web. |
| Delegação e tratamento de falhas | TeamLeader: tools.py e tests/test_tools.py | Entrada de implementação e testes dirigidos; testes somente inspecionados. |
| Recuperação híbrida e rastreabilidade | RagSystem: src/rag_project/retrieval/hybrid.py | Lexical + vetorial + RRF + trace; separar de benchmarks/evals de qualidade ainda não verificados. |
| Contratos de ferramentas MCP | mcp-bacen: src/mcp/tools.ts | Schemas e handlers concretos, além do README. |

Sugestão ao fluxo semanal: manter navegação prioritária destes caminhos conforme recorrência das perguntas e mudanças reais; monitoring-system merece ligação também na entrada rápida React/full-stack. Não é necessário promover repositórios por recência isolada. Continuar com raiz/README nos demais até uma vaga justificar aprofundamento. As prioridades pertencem ao mapa, nunca à pessoa.

Esta nota não altera o mapa compartilhado. Não registra domínio, nível, senioridade, experiência profissional ou perfil pessoal. Autoria e produção seguem pendentes nas avaliações individuais.

## Incorporação ao mapa — 2026-12-13

Rotas pertinentes incorporadas às fichas e ao índice, com SHAs e limites em [evidências da consolidação](../evidencias/rotas-2026-12-13.json). Nenhuma avaliação pessoal foi convertida em perfil permanente.
