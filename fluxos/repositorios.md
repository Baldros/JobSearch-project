# Atualizar o mapa dos repositórios

Leia OPERACAO.md, referencias/repositorios.md e referencias/descobertas/. O objetivo é manter rotas de navegação, não uma matriz de capacidades pessoais.

1. Identificar a conta GitHub pelo MCP e listar todos os repositórios de Baldros, públicos e privados acessíveis. Na conexão validada, page_offset funciona como número de página: 0, 1, 2...; a listagem inicial retornou 100, 14 e 0. Verificar IDs novos e continuar até não haver resultados; não assumir limite de 100.
2. Comparar com o último snapshot em referencias/evidencias/. Coletar metadados, branch padrão e SHA da árvore. Essa SHA é de árvore, não de commit. Mudanças em push/README/árvore orientam releitura dirigida.
3. Novos projetos recebem ficha geral com finalidade, origem/fork, visibilidade, branch, raiz, principais caminhos e data da consulta. READMEs extensos podem exigir leitura de seções posteriores; documentar a extensão real da leitura.
4. Incorporar notas das buscas e revisar prioridades. P1: projetos mais úteis aos requisitos recorrentes e às avaliações atuais; P2: visão geral e aprofundamento sob demanda; P3: estudos/acervos/forks/perfil/vazios, sem exclusão automática. Recência é um sinal complementar, não substitui pertinência. Ajustar prioridades com motivo e data.
5. Aprofundar primeiro P1 alterados e projetos apontados por vagas/descobertas, lendo subárvores, entradas, módulos e testes relevantes. Evitar reler tudo. Se README e código divergirem, registrar a divergência e conferir implementação.
6. Atualizar fichas e índice. Guardar novo snapshot datado, preservando anteriores. Registrar notas incorporadas e relatório em operacao/atualizacoes-mapa/ com cobertura e motivos das mudanças.
7. Repositório que deixou de aparecer não deve ser apagado: marcar acesso não confirmado e revalidar identificação. Erro de acesso preserva última referência e marca desatualização; repositório vazio tem status próprio, sem falha silenciosa.
8. Não guardar habilidades atribuídas, níveis, senioridade ou conclusões permanentes sobre André. Não promover estudo/fork a experiência profissional sem evidência. Não modificar repositórios remotos.
9. Apresentar neste chat mudanças relevantes no mapa e falhas que afetem as avaliações.
