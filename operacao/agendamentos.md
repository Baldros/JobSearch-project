# Agendamentos

Criados e confirmados pela ferramenta de agendamentos do aplicativo em 2026-12-09. Destino: este chat. Fuso acordado e usado no contexto do cliente: **America/Sao_Paulo**.

| Rotina | Horário | Estado confirmado na criação | Identificador |
|---|---|---|---|
| JobSearch — oportunidades por e-mail | Todos os dias, 09:00 | ACTIVE | c5a5c8d9-8272-45fc-9ec8-73a0de427d44 |
| JobSearch — busca internacional remota | Segunda a sexta, 10:00 | ACTIVE | 5fb09260-eb82-4fa6-aeb6-3875e64dc0bf |
| JobSearch — atualizar mapa de repositórios | Domingos, 08:00 | ACTIVE | cd40ea90-be9c-47da-af53-ff5813eca3a9 |

Todos foram criados como agendamentos associados a este chat, com prompts próprios. A ferramenta de visualização foi chamada para cada identificador e confirmou a renderização dos três cartões no aplicativo. A resposta de visualização não expõe campos de próxima execução nem confirma uma rodada automática; esses aspectos não foram declarados como testados.

Os prompts remetem a OPERACAO.md e aos respectivos arquivos de fluxos/. O histórico compartilhado e o mapa ficam em E:\JobSearch. O modelo e esforço seguem os padrões do chat; não foram fixados.

Acesse **Scheduled / Agendados** neste dispositivo para gerenciar os três agendamentos. Não há Page ou Dashboard associado a eles.

Não é necessário um serviço ou script de scheduler próprio. As rotinas locais requerem computador ligado, aplicativo aberto, projeto acessível e conexões disponíveis. Se uma conexão faltar, os fluxos devem registrar coleta incompleta sem avançar indevidamente o checkpoint.

A coleta integral inicial dos e-mails e a primeira busca diversificada serão realizadas pelos agendamentos; os testes da implantação foram amostrais.

## Adaptação do armazenamento — 14/12/2026

Os prompts de e-mail e busca ativa foram adaptados para gravar novas rodadas pela
CLI CRUD em `E:\Bancos\JobSearch\jobsearch.sqlite3`, seguindo
`fluxos/registro-relatorios.md`. Identificadores, horários, estado ACTIVE e chat
de destino são preservados. Não há novos agendamentos.

O scheduler GitHub e `fluxos/repositorios.md` permanecem intactos. Notas para o mapa
continuam em `referencias/descobertas/`. Checkpoints de busca continuam nos JSONs
existentes e não foram avançados durante esta adaptação. Novas execuções apontam
para `last_database_report` após leitura de confirmação pela CLI.

O exemplo completo de lote foi validado via CLI numa base temporária, inclusive
retry idempotente e consulta da cobertura. Isso valida o caminho de gravação;
a primeira execução automática com coleta real permanece por confirmar.
O acervo legado e os PDFs continuam preservados; não houve descarte.

## Andamento das candidaturas pelo e-mail — 14/12/2026

O scheduler de e-mail foi ampliado para registrar acompanhamento na expansão pela
CLI, conforme `fluxos/acompanhamento-email.md`. A identidade da mensagem é separada
da identidade do fato: confirmações adicionais acrescentam fontes ao evento existente.
Datas antigas e ambiguidades não substituem o estado atual por suposição.

Horário diário às 09:00, estado ACTIVE, identificador e chat original são preservados.
O scheduler de busca ativa e o de referências GitHub não recebem alterações.
A adaptação não executa uma coleta real nem avança checkpoints; a primeira rodada
automática com acompanhamento ainda depende da próxima execução.
