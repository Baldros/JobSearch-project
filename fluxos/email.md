# Avaliar oportunidades recebidas por e-mail

Leia OPERACAO.md, referencias/repositorios.md, oportunidades/historico.md e operacao/estado-email.json.

1. Confirme pelo MCP Gmail que a conta conectada é amorimandre2012@gmail.com. Conta diferente ou erro de autenticação: registrar bloqueio de coleta e não consultar outra conta.
2. Na primeira execução completa, buscar os últimos 30 dias. Depois, partir do fim da última coleta completa menos 48 horas, até o início fixo desta rodada. Usar timestamps nos operadores after:/before: para evitar ambiguidade de fuso. Não filtrar apenas não lidas, INBOX ou uma categoria.
3. Buscar candidatos em duas frentes e unir IDs: (a) termos de recrutamento e oportunidades; (b) remetentes de alertas e recrutadores já identificados. Consulta inicial de referência:
   `-in:spam -in:trash -in:sent -in:drafts {vaga vagas oportunidade oportunidades recrutador recrutamento recruiter recruitment hiring interview entrevista careers "job alert" "job opportunity" "processo seletivo"}`
   Acrescentar a janela. Consulta complementar: remetentes linkedin.com, indeed.com, catho.com.br, vagas.com.br e outros comprovadamente encontrados, sem tratar toda newsletter como vaga. Ler e classificar candidatos para separar marketing, notícias, convites comerciais e oportunidades reais.
4. Paginar até esgotar os resultados das consultas. Ler mensagens relevantes e contexto da thread via MCP. Threads podem vir truncadas pelo limite de mensagens: paginar/listar IDs e ler os omitidos quando necessário. Extrair todos os anúncios dos alertas, inclusive os que não são o título do e-mail.
5. Deduplicar por anúncio/aliases antes de avaliar. Abrir descrição completa da vaga, preferindo página oficial/ATS. Se não for possível, manter pendente ou condicional, com limite explícito.
6. Não restringir a IA/software nem a internacional/remoto: avaliar todas as oportunidades recebidas conforme relevância real. Usar o mapa para escolher os repositórios e verificar evidências atuais pelo MCP GitHub.
7. Registrar fichas e relatório, atualizar o histórico compartilhado, escrever eventuais descobertas de navegação e então atualizar apenas estado-email.json. Se a execução foi amostral ou incompleta, não marcar o período como concluído.
8. Entregar neste chat os destaques novos e mudanças relevantes, com links e justificativa. Se a coleta terminou sem novidades, informar isso brevemente. Não enviar mensagens ou alterar o Gmail.
