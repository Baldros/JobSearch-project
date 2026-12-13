# Mapa dos repositórios

Leitura geral inicial: 2026-12-09. Inventário revalidado em **2026-12-13** (America/Sao_Paulo): **114 repositórios**, 89 públicos e 25 privados, via MCP GitHub. Páginas 0, 1 e 2: 100, 14 e 0 resultados. [Snapshot atual](evidencias/repositorios-2026-12-13.json); [snapshot anterior preservado](evidencias/repositorios-2026-12-09.json).

Mapa de navegação, sem inventário de capacidades, níveis pessoais ou senioridade. Cada avaliação consulta evidências atuais. README descreve o projeto, não comprova sua implementação.

## Consulta e evolução

Use `rg -n -i "termo|sinônimo" referencias/repositorios.md referencias/repositorios`, abra as fichas candidatas e siga caminhos pelo MCP. Se nada aparecer, pesquise no GitHub: ausência neste mapa não implica ausência no portfólio.

- **P1:** aprofundamento inicial nas áreas prioritárias de IA e software; ler código dirigido pelos requisitos da vaga.
- **P2:** raiz e README mapeados; aprofundar conforme as oportunidades.
- **P3:** estudos, acervos, perfil, forks ou repositórios vazios; atribuição e conteúdo precisam de verificação, sem exclusão automática.

Prioridades medem utilidade de navegação, nunca domínio pessoal. Evoluem conforme requisitos das vagas, frequência de consulta, mudanças estruturais e novos projetos. As buscas escrevem descobertas em `referencias/descobertas/`; a atualização semanal incorpora essas rotas e ajusta prioridades, com data e motivo. Estudos e forks podem ser promovidos quando relevantes. Preservar referências anteriores em falhas de acesso.

## Entradas rápidas

| Assunto | Começar por |
|---|---|
| LangGraph, agentes e orquestração | TeamLeader, Researcher-Agent, Summarizer, atlas-abi, Atlas-Desktop-Agent |
| RAG, ingestão, busca híbrida, vetores | RagSystem, Rag-Project, RAG-MCP, Ingestion-App, Web-Rag-System |
| MCP, contratos, APIs, cache | mcp-bacen, mcp-sidra, whatsapp-reader, social-media-agent |
| Backend, streaming e protocolos | Atlas-Desktop-Agent, mobile-app, codex-mobile-app, gate-app |
| Dados, ETL, SQL e dashboards | monitoring-system, iplanrio-desafio-data-eng, CALIPSO, ProjetoExtensao_PrefeituraPopRua |
| React web, TypeScript e desktop | monitoring-system (frontend/app/page.tsx + backend/app.py), codex-mobile-app, Ingestion-App, gate-app, Personal-Site-Professional |
| Áudio, transcrição e vídeo | transcriptor, Video-Translator, Capture-System, editor-app, Music-Transcriptor |
| PPO, quantização e inferência local | Models, Proximal-Policy-Optimization, Google-TurboQuant-Algorithm, note-llm |
| R, regressão e inferência (estudos) | Bacharelado-UFRJ → Análise de Regressão - UFRJ/Laboratórios/Laboratório4.ipynb |
| Testes de contrato / casos extremos | mcp-bacen → tests/client.test.ts; TeamLeader → tests/test_tools.py |
| Avaliação de recuperação (sem avaliação de geração LLM) | RagSystem → scripts/run_eval.py + eval/python_docs.json |

## Consolidação de 2026-12-13

Sete notas de descobertas incorporadas. Vinte e sete rotas foram verificadas em onze projetos; os demais continuam com a visão geral. Nenhuma mudança de árvore, README, branch padrão ou visibilidade em relação a 09/12. Em codex-mobile-app, o push passou de 07/12 para 10/12, mas a árvore padrão e o README mantiveram os SHAs; não inferir mudança de código a partir do push.

| Pergunta concreta | Ficha / caminho inicial | Limite da rota |
|---|---|---|
| Agentes, delegação e falhas | [TeamLeader](repositorios/TeamLeader.md): agent.py, tools.py, tests/test_tools.py | Testes com host falso; não são evals de qualidade LLM. |
| Memória e estado de conversas | [Summarizer](repositorios/Summarizer.md): agent.py | Fluxo fold/compress; distinguir definição do agente e transporte. |
| RAG híbrido e PostgreSQL | [RagSystem](repositorios/RagSystem.md): retrieval/hybrid.py, db/connection.py | Não comprova PostGIS, tuning ou cloud. |
| Métrica de recuperação | [RagSystem](repositorios/RagSystem.md): scripts/run_eval.py, eval/python_docs.json | Executor chama Recall@K, mas calcula fração de consultas com alguma URL esperada; não mede respostas LLM. |
| PDF, citações e FTS5 | [Rag-Project](repositorios/Rag-Project.md): kb/retrieval/search.py | Consultar recuperação sem reler toda a CLI. |
| ETL, SQL, API e React web | [monitoring-system](repositorios/monitoring-system.md): ETL/pipeline.py, ETL/analytics.py, backend/app.py, frontend/app/page.tsx | Ficha contém faixas de rotas; SQL/React não demonstram Qlik, Power BI, Excel ou jQuery. |
| Contratos MCP e casos extremos | [mcp-bacen](repositorios/mcp-bacen.md): src/mcp/tools.ts, src/bacen/client.ts, tests/client.test.ts | Testes estáticos não foram executados. |
| Execução agendada e qualidade | [Atlas-Desktop-Agent](repositorios/Atlas-Desktop-Agent.md): dispatcher.go e .github/workflows/ci.yml | Configuração CI não prova runs ou deploy; scheduler não resume toda a arquitetura. |
| Aprovações e workspaces | [codex-mobile-app](repositorios/codex-mobile-app.md): pathPolicy.ts e AppServerBridgeService.ts 200–250 | Allowlist específica; README declara ausência de autenticação HTTP. |
| Áudio/ASR | [transcriptor](repositorios/transcriptor.md): src/transcriptor/transcriber.py | Automação ASR não comprova transcrição humana. |
| Qualidade de dados científicos | [CALIPSO](repositorios/CALIPSO.md): processamento_dados.py | README declara código legado adaptado; verificar atribuição dirigida. |
| R e regressão como estudo | [Bacharelado-UFRJ](repositorios/Bacharelado-UFRJ.md): Laboratórios/Laboratório4.ipynb | P3 → P2 por consulta real na avaliação de dados, não por diploma ou experiência. Caminho .r corrigido na ficha; começar pelo notebook. |

**Prioridades após revisão:** P1:20, P2:53, P3:41. P1 mantido por recorrência de perguntas reais de agentes/RAG, contratos, dados e full stack; CALIPSO permanece P2 sob demanda. A promoção do estudo Bacharelado-UFRJ preserva sua natureza. GoogleAssistant continua vazio (409), com metadados acessíveis.

[Relatório e critérios](../operacao/atualizacoes-mapa/2026-12-13.md), [rotas, SHAs e extensão das leituras](evidencias/rotas-2026-12-13.json). Revalidar evidências atuais a cada oportunidade; não há registro permanente de capacidades, domínio ou senioridade da pessoa.

## Agentes, MCP, integrações e automação

| Repositório / ficha | Prioridade | Natureza / linguagem principal | Finalidade |
|---|---|---|---|
| [Atlas-Desktop-Agent](repositorios/Atlas-Desktop-Agent.md) | P1 | Projeto; verificar atribuição / Go | Host de agentes com control-plane Go, UI Electron/React e cliente Flutter; contratos e processos externos de agentes. |
| [TeamLeader](repositorios/TeamLeader.md) | P1 | Projeto; verificar atribuição / Python | Agente supervisor do Atlas, com descoberta de agentes, delegação e avaliação de resultados. |
| [Researcher-Agent](repositorios/Researcher-Agent.md) | P1 | Projeto; verificar atribuição / Python | Agente de pesquisa web e YouTube com deepagents, LangChain/LangGraph e ferramentas de sumarização. |
| [Googler-Agent](repositorios/Googler-Agent.md) | P2 | Projeto; verificar atribuição / Python | Agente e ferramentas de integração Google; entrada em googler/agent.py. |
| [FileSystem-Agent](repositorios/FileSystem-Agent.md) | P2 | Projeto; verificar atribuição / Python | Ferramentas Python de filesystem, rede, sistema operacional e terminal. |
| [Summarizer](repositorios/Summarizer.md) | P1 | Projeto; verificar atribuição / Python | Agente de compactação de histórico do Atlas, com pipeline LangGraph e saída para memória do host. |
| [atlas-abi](repositorios/atlas-abi.md) | P1 | Projeto; verificar atribuição / Python | Pacote Python compartilhado do protocolo de agentes Atlas, adaptadores, validação e comunicação. |
| [Tester-Fabric](repositorios/Tester-Fabric.md) | P1 | Projeto; verificar atribuição / Python | Harness e testes de conformidade de agentes para o host Atlas. |
| [Admin-Assistant](repositorios/Admin-Assistant.md) | P2 | Projeto; verificar atribuição / Python | Agente de administração e monitoramento de contas cloud e IA, com playbooks e ferramentas de leitura. |
| [mcp-bacen](repositorios/mcp-bacen.md) | P1 | Projeto; verificar atribuição / TypeScript | Servidor MCP TypeScript para SGS e PTAX do Banco Central, cache, contratos e UI. |
| [mcp-sidra](repositorios/mcp-sidra.md) | P1 | Projeto; verificar atribuição / TypeScript | Servidor MCP TypeScript para IBGE/SIDRA, planejamento de consultas, cache, contratos e UI. |
| [RAG-MCP](repositorios/RAG-MCP.md) | P1 | Projeto; verificar atribuição / TypeScript | Servidor MCP TypeScript que encapsula a CLI do RAG local sem acessar diretamente seus bancos e modelos. |
| [whatsapp-reader](repositorios/whatsapp-reader.md) | P1 | Projeto; verificar atribuição / Python | Importação de exportações WhatsApp, SQLite FTS5, CLI, chat e servidor MCP. |
| [social-media-agent](repositorios/social-media-agent.md) | P1 | Projeto; verificar atribuição / Python | Bridge HTTP e MCP Python para APIs oficiais de LinkedIn e TikTok; operações explícitas e dados locais. |
| [gate-app](repositorios/gate-app.md) | P1 | Projeto; verificar atribuição / TypeScript | Gerenciador local de serviços, com daemon TypeScript, UI Electron/React e contratos compartilhados. |
| [CLI-Functions](repositorios/CLI-Functions.md) | P2 | Projeto; verificar atribuição / Python | Coleção de CLIs e instruções para integrações GitHub, Google, Steam e YouTube. |
| [FirstAgent](repositorios/FirstAgent.md) | P2 | Projeto; verificar atribuição / Python | Protótipo de agente com ferramentas, Ollama, entrada de voz e síntese de fala. |
| [Personal-Agent](repositorios/Personal-Agent.md) | P2 | Projeto; verificar atribuição / Python | Protótipo de agente pessoal com ferramentas e integrações Google. |
| [ARIS](repositorios/ARIS.md) | P2 | Projeto; verificar atribuição / Python | Assistente jurídico com agentes e ferramentas de e-mail, web e CLI. |
| [AgenteAgno](repositorios/AgenteAgno.md) | P2 | Projeto; verificar atribuição / Python | Aplicação de agente jurídico descrita para equipe corporativa. |
| [MicrosoftCommunication](repositorios/MicrosoftCommunication.md) | P2 | Projeto; verificar atribuição / Python | Script de integração com serviços Microsoft. |
| [AgentEspecializado-DireitoConstitucional](repositorios/AgentEspecializado-DireitoConstitucional.md) | P2 | Projeto; verificar atribuição / Jupyter Notebook | Protótipo de RAG jurídico com OpenAI e LlamaIndex descrito no README. |
| [agents-config](repositorios/agents-config.md) | P2 | Projeto; verificar atribuição / Python | Instruções e skills globais compartilhadas entre agentes de programação, com sincronização. |
| [GoogleAssistant](repositorios/GoogleAssistant.md) | P3 | Vazio / árvore indisponível / — | Repositório vazio na consulta inicial: GitHub retornou 409 ao solicitar a árvore. |

## RAG, busca, dados e aplicações web

| Repositório / ficha | Prioridade | Natureza / linguagem principal | Finalidade |
|---|---|---|---|
| [RagSystem](repositorios/RagSystem.md) | P1 | Projeto; verificar atribuição / Python | Ingestão de documentação web, descoberta e extração, indexação e busca híbrida com PostgreSQL/pgvector. |
| [Rag-Project](repositorios/Rag-Project.md) | P1 | Projeto; verificar atribuição / Python | RAG local de PDFs com CLI, SQLite FTS5, Chroma, ingestão e gestão explícita de sessões. |
| [Web-Rag-System](repositorios/Web-Rag-System.md) | P1 | Projeto; verificar atribuição / Python | Protótipo MCP de descoberta de documentação, busca de URLs e leitura de páginas. |
| [Ingestion-App](repositorios/Ingestion-App.md) | P1 | Projeto; verificar atribuição / TypeScript | Interface Electron/React para ingestão, consulta e monitoramento do RAG por sua CLI. |
| [monitoring-system](repositorios/monitoring-system.md) | P1 | Projeto; verificar atribuição / TypeScript | Radar CNPJ: ETL Python, DuckDB, API FastAPI e interface React/TypeScript. |
| [Sinal-Aberto](repositorios/Sinal-Aberto.md) | P2 | Projeto; verificar atribuição / Python | MCP de contexto urbano com fontes públicas, ingestão, localização e indicação de incerteza. |
| [iplanrio-desafio-data-eng](repositorios/iplanrio-desafio-data-eng.md) | P3 | Fork; verificar contribuições / Python | Fork com solução de desafio ELT: Python, Polars, DuckDB, dbt, Prefect, FastAPI e Docker; verificar contribuições próprias. |
| [CNPJProject](repositorios/CNPJProject.md) | P2 | Projeto; verificar atribuição / Python | Aplicação de busca de CNPJ por endereço. |
| [CNPJ_Project](repositorios/CNPJ_Project.md) | P2 | Projeto; verificar atribuição / Python | Aplicação e funções auxiliares relacionadas a dados CNPJ. |
| [EnterpriseSearch](repositorios/EnterpriseSearch.md) | P2 | Projeto; verificar atribuição / Python | Aplicação de consulta a dados CNPJ, com arquivos tabulares na raiz. |
| [PersonalSite](repositorios/PersonalSite.md) | P2 | Projeto; verificar atribuição / Python | Protótipo de site pessoal com aplicação, páginas e módulo de agente. |
| [Personal_Site](repositorios/Personal_Site.md) | P2 | Projeto; verificar atribuição / Python | Portfólio Streamlit com agente Atlas, LangChain e integrações MCP. |
| [Personal-Site-Professional](repositorios/Personal-Site-Professional.md) | P2 | Projeto; verificar atribuição / TypeScript | Portfólio Astro/React/TypeScript; integração Atlas descrita como preview/mock no README. |
| [Projeto-Financeiro](repositorios/Projeto-Financeiro.md) | P2 | Projeto; verificar atribuição / Python | Dashboard Streamlit e Plotly para exploração de extratos CSV locais. |
| [InfluencersSpreadsheet](repositorios/InfluencersSpreadsheet.md) | P2 | Projeto; verificar atribuição / Jupyter Notebook | Exploração e tratamento de dados de influenciadores, com scripts de aplicação. |
| [WebAplicattions-and-Solutions](repositorios/WebAplicattions-and-Solutions.md) | P2 | Projeto; verificar atribuição / Jupyter Notebook | Notebooks de pequenas aplicações web, transcrição, TTS e ferramentas de vídeo. |
| [social-media-bridge-site](repositorios/social-media-bridge-site.md) | P2 | Projeto; verificar atribuição / HTML | Site público estático da bridge de redes sociais, separado do código privado. |

## Mobile, áudio, vídeo e jogos

| Repositório / ficha | Prioridade | Natureza / linguagem principal | Finalidade |
|---|---|---|---|
| [codex-mobile-app](repositorios/codex-mobile-app.md) | P1 | Projeto; verificar atribuição / TypeScript | Cliente Android Expo/React Native e bridge TypeScript para Codex, com acesso por WireGuard. |
| [codex-mobile-LinuxApp](repositorios/codex-mobile-LinuxApp.md) | P2 | Projeto; verificar atribuição / TypeScript | Cliente Android e bridge TypeScript para Codex em host Linux, com encaminhamento SSH. |
| [mobile-app](repositorios/mobile-app.md) | P1 | Projeto; verificar atribuição / TypeScript | Bridge TypeScript para múltiplos agentes de programação, com drivers, adaptadores e protocolo canônico. |
| [music-assistant](repositorios/music-assistant.md) | P2 | Projeto; verificar atribuição / JavaScript | Aplicativo Flutter de repertórios e letras com armazenamento local e integração LRCLIB. |
| [transcriptor](repositorios/transcriptor.md) | P1 | Projeto; verificar atribuição / Python | CLI de transcrição local de áudio com modelos Hugging Face, segmentação VAD e diagnóstico. |
| [editor-app](repositorios/editor-app.md) | P2 | Projeto; verificar atribuição / Python | AutoCap: pipeline local de legendagem, revisão, edição e renderização de vídeo. |
| [Video-Translator](repositorios/Video-Translator.md) | P2 | Projeto; verificar atribuição / Python | Pipeline de transcrição, tradução e síntese de voz com OmniVoice. |
| [Omini-Video-Translator](repositorios/Omini-Video-Translator.md) | P2 | Projeto; verificar atribuição / Python | Estrutura de aquisição de dados e tradução de vídeo; sem README na raiz. |
| [Music-Transcriptor](repositorios/Music-Transcriptor.md) | P2 | Projeto; verificar atribuição / Python | Pipeline de áudio para representação musical e escrita de contrato/arquivo musical; consultar src/music_project. |
| [EnglishTutor](repositorios/EnglishTutor.md) | P2 | Projeto; verificar atribuição / Python | Protótipo de tutor de inglês com pipeline STT, LLM via Ollama e TTS. |
| [Capture-System](repositorios/Capture-System.md) | P2 | Projeto; verificar atribuição / Python | Captura de áudio por WebSocket, monitoramento e detecção/treinamento de wake word. |
| [Project-Music](repositorios/Project-Music.md) | P2 | Projeto; verificar atribuição / Jupyter Notebook | Notebooks de processamento e exploração de sinal musical. |
| [GameProject](repositorios/GameProject.md) | P2 | Projeto; verificar atribuição / Rust | Runtime 2D e editor de níveis em Rust/macroquad. |
| [game-forja](repositorios/game-forja.md) | P2 | Projeto; verificar atribuição / Python | Ferramentas e procedimentos de produção de jogos com agentes; integrações Tripo e Unreal em desenvolvimento. |
| [Wav2Lip](repositorios/Wav2Lip.md) | P3 | Fork; verificar contribuições / — | Fork de implementação de sincronização labial baseada em áudio. |
| [wav2lip_288x288](repositorios/wav2lip_288x288.md) | P3 | Fork; verificar contribuições / — | Fork de variante de Wav2Lip com outras resoluções e rotinas de treinamento. |
| [art-project](repositorios/art-project.md) | P2 | Projeto; verificar atribuição / — | Projeto documental; raiz com docs e instruções, sem README. |
| [ReaderProject](repositorios/ReaderProject.md) | P2 | Projeto; verificar atribuição / Python | Aplicação Streamlit para leitura de texto, URL e PDF com geração de áudio. |

## Pesquisa, modelagem e análises

| Repositório / ficha | Prioridade | Natureza / linguagem principal | Finalidade |
|---|---|---|---|
| [ProjetoExtensao_PrefeituraPopRua](repositorios/ProjetoExtensao_PrefeituraPopRua.md) | P2 | Projeto; verificar atribuição / Jupyter Notebook | Análise de dados da população de rua, imputação de valores ausentes e visualizações espaciais. |
| [AnalisePluviometrica_EstadoRJ](repositorios/AnalisePluviometrica_EstadoRJ.md) | P2 | Projeto; verificar atribuição / Jupyter Notebook | Investigação estatística de padrões de precipitação no Rio de Janeiro. |
| [CALIPSO](repositorios/CALIPSO.md) | P2 | Projeto; verificar atribuição / Jupyter Notebook | Pesquisa com dados de satélite CALIPSO, processamento, extração e gráficos; há adaptações de código legado explicitadas no README. |
| [BirdCLEFF-2024](repositorios/BirdCLEFF-2024.md) | P2 | Projeto; verificar atribuição / Jupyter Notebook | Exploração e processamento de áudio para a competição BirdCLEF 2024. |
| [Prithvi_WxC](repositorios/Prithvi_WxC.md) | P2 | Projeto; verificar atribuição / Jupyter Notebook | Estudo do modelo fundacional meteorológico Prithvi WxC. |
| [Models](repositorios/Models.md) | P2 | Projeto; verificar atribuição / Python | Implementações de modelos e Visual Transformer em arquivos Python. |
| [Proximal-Policy-Optimization](repositorios/Proximal-Policy-Optimization.md) | P2 | Projeto; verificar atribuição / Python | Implementações de PPO com variantes, agente, treinador e exemplos Gymnasium. |
| [Quantity-Insights](repositorios/Quantity-Insights.md) | P2 | Projeto; verificar atribuição / Jupyter Notebook | Notebooks de análise quantitativa de mercado e Bitcoin. |
| [Financial-Mathematics](repositorios/Financial-Mathematics.md) | P2 | Projeto; verificar atribuição / Jupyter Notebook | Notebooks de mercado e pasta de métodos quantitativos. |
| [Centrale-Nantes-Project](repositorios/Centrale-Nantes-Project.md) | P2 | Projeto; verificar atribuição / Jupyter Notebook | Notebooks de aquisição e exploração de dados de trabalho acadêmico. |
| [tempor-rio](repositorios/tempor-rio.md) | P2 | Projeto; verificar atribuição / Jupyter Notebook | Notebooks e scripts de análise de dados, séries temporais e modelos; sem README na raiz. |
| [projetos](repositorios/projetos.md) | P2 | Projeto; verificar atribuição / Jupyter Notebook | Projetos pessoais; a raiz inclui um notebook de web scraping. |
| [Google-TurboQuant-Algorithm](repositorios/Google-TurboQuant-Algorithm.md) | P2 | Projeto; verificar atribuição / Python | Estudo e replicação de quantização vetorial TurboQuant; árvore contém src e testes apesar de README ainda indicar planejamento. |
| [note-llm](repositorios/note-llm.md) | P2 | Projeto; verificar atribuição / C++ | Cliente C++ direto de llama.cpp para conversação local, KV cache e medição de desempenho. |
| [complexity-guided-architecture-lab](repositorios/complexity-guided-architecture-lab.md) | P2 | Projeto; verificar atribuição / — | Laboratório documental de seleção de arquiteturas neurais guiada por complexidade, geometria e topologia. |
| [research-watch](repositorios/research-watch.md) | P2 | Projeto; verificar atribuição / — | Base documental de acompanhamento de pesquisas em IA, memória, agentes, segurança e fundamentos. |
| [Mesh-Engineering](repositorios/Mesh-Engineering.md) | P2 | Projeto; verificar atribuição / HTML | Estudo teórico de geração e qualidade de malhas triangulares. |

## Estudos, cursos, notas e acervos

| Repositório / ficha | Prioridade | Natureza / linguagem principal | Finalidade |
|---|---|---|---|
| [Material-de-Estudo](repositorios/Material-de-Estudo.md) | P3 | Estudo / referência / R | Acervo de estudos e exemplos separados por linguagem. |
| [Dio_BootCamp](repositorios/Dio_BootCamp.md) | P3 | Estudo / referência / Python | Entregáveis de bootcamp: ETL com IA generativa, dashboards e relatórios Power BI. |
| [dio-lab-open-source](repositorios/dio-lab-open-source.md) | P3 | Fork; verificar contribuições / — | Fork do laboratório didático de contribuição em projetos open source. |
| [HuggingFace-Course-NLP](repositorios/HuggingFace-Course-NLP.md) | P3 | Estudo / referência / Jupyter Notebook | Estudos do curso Hugging Face: Transformers, uso de modelos e fine-tuning. |
| [Supervisioned-Learning](repositorios/Supervisioned-Learning.md) | P3 | Estudo / referência / Jupyter Notebook | Cursos e estudos de aprendizado supervisionado. |
| [Processamento-de-Sinal-de-audio](repositorios/Processamento-de-Sinal-de-audio.md) | P3 | Estudo / referência / — | Estudos de processamento de áudio para aprendizado de máquina. |
| [Books](repositorios/Books.md) | P3 | Estudo / referência / Jupyter Notebook | Notas e implementações organizadas por livro de ML, deep learning e LLM. |
| [python-causality-handbook-ptbr](repositorios/python-causality-handbook-ptbr.md) | P3 | Fork; verificar contribuições / — | Fork de material de inferência causal em português. |
| [MachineLearning-IMPA](repositorios/MachineLearning-IMPA.md) | P3 | Estudo / referência / — | Referência ao curso de Machine Learning do IMPA; na raiz consultada há somente README. |
| [SpeLLM](repositorios/SpeLLM.md) | P3 | Estudo / referência / Jupyter Notebook | Material do curso de LLMs: atividades em código e slides teóricos. |
| [Notas-de-Estudo](repositorios/Notas-de-Estudo.md) | P3 | Estudo / referência / HTML | Vault de fundamentos matemáticos e teóricos, organizado por áreas. |
| [DeepLearning-libs](repositorios/DeepLearning-libs.md) | P3 | Estudo / referência / Jupyter Notebook | Estudos de deep learning organizados por curso, incluindo PyTorch. |
| [MeanFieldGraph.jl](repositorios/MeanFieldGraph.jl.md) | P3 | Fork; verificar contribuições / — | Fork de pacote Julia para estimação em grafos de interação de campo médio. |
| [Transformers-for-NLP-2nd-Edition](repositorios/Transformers-for-NLP-2nd-Edition.md) | P3 | Fork; verificar contribuições / — | Fork dos exemplos do livro sobre Transformers para NLP. |
| [MLResources](repositorios/MLResources.md) | P3 | Fork; verificar contribuições / — | Fork de catálogo de recursos de Machine Learning. |
| [Transformers-for-NLP-and-Computer-Vision-3rd-Edition](repositorios/Transformers-for-NLP-and-Computer-Vision-3rd-Edition.md) | P3 | Fork; verificar contribuições / — | Fork dos exemplos de livro sobre Transformers para NLP e visão computacional. |
| [Data-Engineering-Books](repositorios/Data-Engineering-Books.md) | P3 | Fork; verificar contribuições / — | Fork de acervo bibliográfico de engenharia de dados. |
| [FinMathematics](repositorios/FinMathematics.md) | P3 | Fork; verificar contribuições / — | Fork de acervo bibliográfico de matemática financeira. |
| [Data-Scientist-Books](repositorios/Data-Scientist-Books.md) | P3 | Fork; verificar contribuições / — | Fork de acervo bibliográfico de ciência de dados e aprendizado de máquina. |
| [handson-ml2](repositorios/handson-ml2.md) | P3 | Fork; verificar contribuições / — | Fork dos notebooks didáticos de Hands-On Machine Learning, segunda edição. |
| [Textbooks](repositorios/Textbooks.md) | P3 | Fork; verificar contribuições / — | Fork de acervo de livros de física e matemática. |
| [Reinforcement-Learning](repositorios/Reinforcement-Learning.md) | P3 | Estudo / referência / Jupyter Notebook | Estudos de aprendizado por reforço; inclui apresentação de Gym. |
| [Large-Language-Models](repositorios/Large-Language-Models.md) | P3 | Estudo / referência / Jupyter Notebook | Estudos e implementações separados por ecossistema: LangChain, OpenAI, Ollama, Hugging Face e fine-tuning. |
| [Matematica-Computacional](repositorios/Matematica-Computacional.md) | P3 | Estudo / referência / Jupyter Notebook | Estudos computacionais de álgebra linear e cálculo. |
| [Computer-Vision](repositorios/Computer-Vision.md) | P3 | Estudo / referência / Jupyter Notebook | Estudos de visão computacional, aulas e Visual Transformer. |
| [Neural-Networks](repositorios/Neural-Networks.md) | P3 | Estudo / referência / Jupyter Notebook | Estudos de redes neurais, PyTorch e TensorFlow. |
| [book-based-learning](repositorios/book-based-learning.md) | P3 | Estudo / referência / Jupyter Notebook | Implementações, exercícios e notas organizados por livro. |
| [Bacharelado-UFRJ](repositorios/Bacharelado-UFRJ.md) | P2 | Estudo / referência / Jupyter Notebook | Materiais e códigos da graduação, incluindo regressão e inferência estatística. |
| [Natural-Language-Processing-NLP](repositorios/Natural-Language-Processing-NLP.md) | P3 | Estudo / referência / Jupyter Notebook | Estudos de NLP; raiz com área de modelagem de tópicos. |
| [deepseek-r1-LocalHost](repositorios/deepseek-r1-LocalHost.md) | P3 | Estudo / referência / Python | Scripts locais de modelos DeepSeek; o README inclui conteúdo de upstream, a verificar contra o código. |
| [Huggingface-Course-Agent](repositorios/Huggingface-Course-Agent.md) | P3 | Estudo / referência / — | Referência ao curso de agentes Hugging Face; somente README na raiz consultada. |
| [Langchain-Courses](repositorios/Langchain-Courses.md) | P3 | Estudo / referência / — | Estudos LangChain, incluindo projeto Deep Research com LangGraph. |
| [Deep_Learning-SelfStudy](repositorios/Deep_Learning-SelfStudy.md) | P3 | Estudo / referência / Jupyter Notebook | Estudos autodidatas de redes neurais. |
| [Machine_Learning-SelfStudy](repositorios/Machine_Learning-SelfStudy.md) | P3 | Estudo / referência / Jupyter Notebook | Estudos autodidatas de aprendizado supervisionado e não supervisionado. |
| [DataCamp-Courses](repositorios/DataCamp-Courses.md) | P3 | Estudo / referência / — | Referência a cursos DataCamp; somente README na raiz consultada. |
| [Estudo](repositorios/Estudo.md) | P3 | Estudo / referência / — | Biblioteca de livros, artigos e notas com catálogos por área. |
| [Solucionarios](repositorios/Solucionarios.md) | P3 | Estudo / referência / Python | Resoluções autorais de exercícios matemáticos, organizadas como vault de estudos. |

## Perfil e fontes declarativas

| Repositório / ficha | Prioridade | Natureza / linguagem principal | Finalidade |
|---|---|---|---|
| [Baldros](repositorios/Baldros.md) | P3 | Estudo / referência / — | README do perfil profissional e links para outras fontes; contém declarações do autor. |
