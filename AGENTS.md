# JobSearch

Leia OPERACAO.md e o fluxo correspondente em fluxos/ antes de uma execução agendada.

- Este projeto pesquisa e avalia oportunidades; não envia candidaturas ou mensagens.
- Use o MCP Gmail para a conta amorimandre2012@gmail.com e o MCP GitHub para Baldros. Não substitua GitHub MCP por gh.
- referencias/repositorios.md é um mapa de navegação adaptativo dos repositórios. Não criar cadastro de capacidades, níveis de domínio, senioridade ou perfil pessoal congelado.
- Avalie requisitos com evidências atuais, diferenciando código consultado, documentação declarativa, atribuição e incerteza.
- E-mail: avaliar todas as áreas e modalidades. Busca ativa: IA e software, internacional, 100% remoto do Brasil, sem piso salarial inicial.
- Nos fluxos de e-mail e busca ativa, consulte a base pela CLI para identidades e avaliações; leia `fluxos/registro-relatorios.md`. Histórico e fichas legados são consulta complementar, sem novas gravações de relatórios em Markdown.
- Escreva apenas neste projeto. Não modificar os repositórios analisados nem fazer commit, push ou publicar registros.
- Exceção autorizada para o armazenamento da fase 1: banco, backups, homologação e entradas normalizadas em `E:\Bancos\JobSearch\`. Código e instruções permanecem neste projeto. Leia `docs/uso.md` e `docs/ingestao.md` antes de operar a base.
- A CLI `python -m jobsearch` faz somente CRUD. Identidades confirmadas e versões históricas evitam duplicações; não fundir por semelhança de título. A expansão permite sites, candidaturas, etapas, resultados, motivos e propostas conforme `docs/candidaturas.md`; PDFs, currículos e inventário de conhecimentos continuam fora da ingestão.
- Há uma candidatura por oportunidade e várias oportunidades por site. Mudanças de andamento usam evento/fonte/estado atual coerentes na mesma transação; repetir mensagens não cria outro fato. Etapas internas pertencem à vaga. Não transformar falta de confirmação em envio, reprovação ou proposta.
- Cadastro de site pode ser registrado durante candidatura expressamente autorizada. O scheduler de e-mail também acompanha processos pelo CRUD conforme `fluxos/acompanhamento-email.md`, com consulta prévia e sem duplicar eventos. A busca ativa mantém seu escopo; o scheduler GitHub permanece intacto. O acompanhamento não autoriza candidaturas, mensagens, testes ou login automático.
- Os schedulers de e-mail e busca ativa gravam relatórios pela CLI; checkpoints continuam em `operacao/estado-*.json` e só avançam após confirmação do banco. Preserve os registros legados. A configuração e o fluxo do scheduler de referências GitHub permanecem independentes e inalterados.
- Descobertas de navegação vão para referencias/descobertas/ em notas próprias. Só o fluxo de atualização consolida o mapa compartilhado.
- Siga o protocolo global Forja se for realmente necessário criar um script suplementar. Os fluxos atuais usam ferramentas existentes e não exigem scripts.
