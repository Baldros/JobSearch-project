# Implementação das lacunas — estado em 15/12/2026

As migrações 009/010 e a carga complementar foram aplicadas ao banco operacional
em `E:\Bancos\JobSearch\jobsearch.sqlite3`, após homologação em uma cópia nova.
O plano da auditoria **ainda não está integralmente concluído**: a infraestrutura
e a carga revisada estão disponíveis, mas a conciliação semântica completa do
legado continua pendente.

## Aplicado e validado

- CRUD e batch para pretensões, respostas, documentos, consentimentos, pendências
  e links, com versões, fontes e visões de estado atual.
- 13 pretensões, nove respostas revisadas, 15 referências a documentos, seis
  consentimentos, sete pendências e 49 links. Referências a documentos sem prova
  suficiente da operação permanecem com operação não confirmada.
- 16 aliases ATS confirmados e três relatórios interativos preservados no banco.
- 19 avaliações/triagens datadas recuperadas e 47 seções de condições de alerta
  assimiladas em revisões próprias, sem promover o alerta a validação oficial.
- Novas versões dos relatórios importados com condições e prioridades adicionais.
- Correções explícitas para piso Catho, bolsa/auxílio Fingu, modalidade Flash e
  presença mensal Talkpush. Originais selados preservados.
- Revisões contextuais para encerramento Nevada, condições InfoJobs/Digital
  Hunters e faixas THS com fontes declaradas distintas.
- Métricas com escopo de rodada versus estoque acumulado e cadastro BairesDev
  ativo segundo e-mail, sem inferir envio específico ou conclusão de testes.
- Scheduler de e-mail alinhado ao acompanhamento incremental e ao guia novo,
  mantendo horário, status e conversa de destino. Scheduler GitHub inalterado.

## Evidências

Os [resultados de homologação](validacao-lacunas.json) registram reexecução sem
novas linhas de domínio e preservação das candidaturas. Os [resultados da base
operacional](resultado-lacunas-operacional.json) registram backup, entrada,
migrações, contagens e integridade. A suíte passou com 41 testes, incluindo
versionamento, retry, rollback, separação de propostas, limites monetários,
URLs de autenticação, precisão temporal e regressões de negação/modalidade.

Consulta real pela CLI confirmou a pretensão Deloitte: candidatura 14, registro
10, BRL9000/mês CLT, com fonte da linha 27. Nada foi criado como proposta.
Os hashes dos PDFs e de todos os arquivos originais de oportunidades conferidos
no baseline permaneceram iguais. Nenhum commit foi feito.

## Trabalho restante para concluir o plano

Há **2.869 recortes não vazios** inventariados como pendentes em
`conciliacao_trecho`. Esse número inclui recortes possivelmente já representados;
não é uma contagem de fatos comprovadamente ausentes. Nenhum foi marcado como
assimilado apenas porque seu texto ou arquivo foi encontrado.

Ainda é necessário:

1. Conciliar cada recorte com destinos específicos e fechar os cinco arquivos
   sem manifesto sem certificar assimilação apenas por hash.
2. Atomizar os requisitos e mapear resultados/evidências por requisito nos casos
   sustentados pela prosa; completar dicas e metadados de inspeção/proveniência.
3. Completar respostas e operações de documentos além do conjunto revisado,
   consentimentos e cronologia detalhada, inclusive fontes Gmail vinculadas aos
   fatos existentes. Não criar outro evento para uma confirmação adicional.
4. Validar semanticamente o conjunto completo, nas duas direções, e reduzir a
   fila a dúvidas fundamentadas ou exclusões de escopo. O inventário técnico
   sozinho não atende esse critério.

O [guia de operação](detalhes-candidaturas.md) explica as novas entidades e a
manutenção. PDFs e conhecimentos continuam fora da ingestão; os arquivos
legados não têm descarte autorizado por esta implementação.
