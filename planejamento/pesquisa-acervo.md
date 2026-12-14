# Pesquisa do acervo para a reestruturação

Inspeção exclusivamente em leitura do JobSearch em 13/12/2026, para apoiar o [plano do sistema](sistema-jobsearch.md). Nenhum banco, scheduler ou registro operacional foi alterado. Esta pesquisa partiu do acervo amplo; no recorte atual, somente os achados pertinentes aos relatórios integram a fase 1. Inventário GitHub, conhecimentos e documentos serão tratados na fase 2.

## Relações observadas

- Existem 861 fichas, presentes no índice, com IDs locais distintos. Esse total inclui fichas históricas de aliases e não equivale necessariamente a 861 oportunidades canônicas.
- Uma mensagem pode conter vários anúncios e uma oportunidade pode aparecer em várias mensagens e rodadas. As relações entre mensagens e oportunidades precisam preservar essa multiplicidade.
- Coleta completa e avaliação completa são estados diferentes. As rodadas documentam janela, consultas, cobertura, mensagens, anúncios, avaliações e limites.
- As avaliações incluem condições, elegibilidade, requisitos, lacunas, evidências, prioridade, confiança e próximo passo em texto livre. Evidências de uma rodada podem apoiar várias avaliações, sem pareamento estruturado completo entre cada requisito e arquivo.
- As referências GitHub distinguem presença em árvore, conteúdo efetivamente lido e execução de testes. Árvore, blob e commit não são o mesmo tipo de SHA.

## Casos que precisam ser preservados

- [Catho 38954606](../oportunidades/itens/mail-1a23d4a3b3ce21bb.md): uma ficha canônica e duas fichas antigas preservadas como aliases confirmados. A migração deve preservar a linhagem sem recolocar aliases na fila.
- [IOB](../oportunidades/itens/linkedin-4501525590.md): avaliação condicional e candidatura enviada/confirmada coexistem. Situação do anúncio, conclusão da avaliação, elegibilidade e andamento de candidatura são dimensões distintas.
- A seção `## Fontes` está vazia em 769 fichas, mas existem URLs no cabeçalho e origens nos JSONs de coleta. A ausência nessa seção não comprova ausência de fonte.
- Os JSONs de coleta não têm um formato uniforme, embora declarem `version: 1`: há estruturas com `records`/`message_ids`, `messages`/`ads`/`sources` e `origins`/`additional_ad_records`.
- [Vindler](../oportunidades/itens/linkedin-4497322176.md): uma avaliação de 09/12 é seguida por um trecho genérico de 10/12 que diz pendente; o índice considera a ficha avaliada. A importação não deve decidir pelo último parágrafo.
- Existe [coleta de busca ativa de 11/12](../oportunidades/coletas/2026-12-11-busca-ativa.json) com cobertura concluída e 12 candidatos, mas o [controle da busca ativa](../operacao/estado-busca-ativa.json) ainda aponta para 10/12. Algumas pendências também divergem. Isso requer reconciliação sem avançar automaticamente o checkpoint por inferência.
- O snapshot GitHub de 13/12 contém 114 repositórios com escopos diferentes de árvores e observações. [As rotas](../referencias/evidencias/rotas-2026-12-13.json) distinguem leitura atual, evidência reaproveitada e existência reconfirmada apenas pela árvore.
- [GoogleAssistant](../referencias/repositorios/GoogleAssistant.md) tem metadados acessíveis e árvore com erro 409 por repositório vazio. Esse caso não deve ser convertido em repositório inexistente.

## Recomendações para avaliar no plano

- Separar a identidade interna da oportunidade dos identificadores externos e antigos IDs locais; distinguir alias confirmado de candidato a duplicata.
- Preservar a narrativa integral quando não houver elementos suficientes para extração de campos sem inferência. Guardar origem, arquivo/seção, hash e rodada de importação.
- Importar de forma repetível e registrar conflitos para reconciliação explícita. Datas ausentes ou ambíguas continuam desconhecidas.
- Definir quais atributos serão consultáveis e como exclusões no CRUD interagem com referências e histórico.
- Conferir que todas as 861 fichas foram importadas ou justificadas como aliases preservados, que as relações com as fontes foram mantidas e que repetir a importação não duplica registros.
- As 799 pendências de e-mail observadas são únicas e referenciam fichas existentes. A migração deve preservar a fila e distinguir divergências de controle.
- Conferir os 114 repositórios e os dois snapshots existentes, preservando diferenças de escopo de observação.

As recomendações não constituem um schema aprovado. O local do banco escolhido posteriormente pelo usuário é `E:\Bancos`.

## Decisões posteriores — 14/12/2026

O usuário delimitou a fase 1 ao armazenamento dos relatórios e seus dados: oportunidades, requisitos, resultados da busca e das avaliações e sugestões para análises estatísticas. Retornos de seleção estão fora deste recorte. A fase 2, de conhecimentos, cursos, histórico escolar e mapeamento GitHub, foi adiada. PDFs e currículos estão fora de ingestão e descarte; não há decisão pendente sobre seus binários nesta fase. A [proposta de modelo lógico](modelo-logico.md) foi revisada para esse recorte.
