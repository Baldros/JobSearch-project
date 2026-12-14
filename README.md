# JobSearch

Projeto para acompanhar oportunidades recebidas por e-mail e buscar vagas internacionais 100% remotas a partir do Brasil.

O armazenamento da fase 1 usa SQLite em `E:\Bancos\JobSearch\jobsearch.sqlite3`.
Código, migrações e testes ficam neste projeto. A CLI compartilhada faz somente CRUD.
Consulte o [guia de uso](docs/uso.md), o [contrato de ingestão](docs/ingestao.md),
o [schema físico](docs/schema.md) e a [validação da entrega](docs/validacao-fase1.md).
O [modelo lógico com diagramas](planejamento/modelo-logico.md) continua disponível.

A expansão de [sites, candidaturas e propostas](docs/candidaturas.md) permite
consultar e atualizar processos manualmente pela mesma CLI, com etapas específicas
por vaga e histórico incremental. Consulte o [modelo expandido](docs/modelo-candidaturas.md)
e a [validação](docs/validacao-candidaturas.md).

```powershell
.\.venv\Scripts\python.exe -m jobsearch --json list relatorio
.\.venv\Scripts\python.exe -m jobsearch --json list v_cobertura_novas
```

Os schedulers de e-mail e busca ativa usam o [registro pela CLI](fluxos/registro-relatorios.md).
Checkpoints continuam em JSON e só avançam após conferir o relatório no banco.
O scheduler de referências GitHub permanece como estava. Os arquivos legados
permanecem preservados até a validação de uma execução real e reconciliação final.
PDFs, currículos e o inventário de conhecimentos estão fora da ingestão atual.

- [Mapa dos repositórios](referencias/repositorios.md): navegação para encontrar os projetos e arquivos relevantes, com profundidade adaptativa.
- [Histórico de oportunidades](oportunidades/historico.md): índice compartilhado, fontes e avaliações datadas.
- [Operação](OPERACAO.md): critérios comuns e regras de registro.
- [E-mails](fluxos/email.md), [busca ativa](fluxos/busca-ativa.md) e [atualização do mapa](fluxos/repositorios.md).
- [Validação inicial](operacao/validacao-inicial.md) e [agendamentos](operacao/agendamentos.md).

| Rotina | Frequência — America/Sao_Paulo |
|---|---|
| E-mails | Todos os dias às 09:00 |
| Busca ativa | Segunda a sexta às 10:00 |
| Mapa dos repositórios | Domingos às 08:00 |

As execuções voltam a este chat. O computador deve estar ligado e o aplicativo aberto, com o projeto e as conexões disponíveis.

O mapa não armazena capacidades, níveis de domínio ou senioridade. As avaliações usam evidências atuais do GitHub. Resultados antigos descrevem uma oportunidade em uma data, não congelam a evolução de André.
