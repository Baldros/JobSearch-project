# Baldros/CALIPSO

- Repositório: [GitHub](https://github.com/Baldros/CALIPSO)
- Visibilidade: public; branch padrão consultada: `main`.
- Prioridade de navegação: **P2**, estabelecida em 2026-12-09 conforme a utilidade para as buscas iniciais; ajustar conforme uso.
- Natureza: Projeto; verificar atribuição.
- Linguagem principal nos metadados GitHub: Jupyter Notebook.
- Último push informado: 2024-04-29T21:22:50Z.
- Leitura geral: 2026-12-09; metadados, árvore recursiva e README (linhas 1–120 ou até o fim).
- SHA da árvore (não é SHA de commit): `9f4596756338e2af8e2e9a9dd6bcc2438b56e9d1`.
- README: [README.md](https://github.com/Baldros/CALIPSO/blob/main/README.md); SHA do arquivo `10457f45bded89116fcbf3ec86741ca263456b3b`.

## Finalidade e rota de consulta

Pesquisa com dados de satélite CALIPSO, processamento, extração e gráficos; há adaptações de código legado explicitadas no README.

## Estrutura da raiz

- [.gitattributes](https://github.com/Baldros/CALIPSO/blob/main/.gitattributes)
- [.ipynb_checkpoints/](https://github.com/Baldros/CALIPSO/tree/main/.ipynb_checkpoints)
- [Dicas dados calipso.docx](https://github.com/Baldros/CALIPSO/blob/main/Dicas%20dados%20calipso.docx)
- [DownloadCalipso(Provisório).ipynb](https://github.com/Baldros/CALIPSO/blob/main/DownloadCalipso(Provis%C3%B3rio).ipynb)
- [Download_DadosCalipso.ipynb](https://github.com/Baldros/CALIPSO/blob/main/Download_DadosCalipso.ipynb)
- [ETL/](https://github.com/Baldros/CALIPSO/tree/main/ETL)
- [ExtractTables_LV3.ipynb](https://github.com/Baldros/CALIPSO/blob/main/ExtractTables_LV3.ipynb)
- [Extract_LV3.ipynb](https://github.com/Baldros/CALIPSO/blob/main/Extract_LV3.ipynb)
- [Hysplit_automation.ipynb](https://github.com/Baldros/CALIPSO/blob/main/Hysplit_automation.ipynb)
- [ImportTrables.ipynb](https://github.com/Baldros/CALIPSO/blob/main/ImportTrables.ipynb)
- [L2VFM_V1.ipynb](https://github.com/Baldros/CALIPSO/blob/main/L2VFM_V1.ipynb)
- [L3VFM_V1.ipynb](https://github.com/Baldros/CALIPSO/blob/main/L3VFM_V1.ipynb)
- [L3VFM_V2(Bahia).ipynb](https://github.com/Baldros/CALIPSO/blob/main/L3VFM_V2(Bahia).ipynb)
- [L3VFM_V2(MAR).ipynb](https://github.com/Baldros/CALIPSO/blob/main/L3VFM_V2(MAR).ipynb)
- [README.md](https://github.com/Baldros/CALIPSO/blob/main/README.md)
- [areas.txt](https://github.com/Baldros/CALIPSO/blob/main/areas.txt)
- [bahia_info(antigo).json](https://github.com/Baldros/CALIPSO/blob/main/bahia_info(antigo).json)
- [bahia_info.json](https://github.com/Baldros/CALIPSO/blob/main/bahia_info.json)
- [conection.py](https://github.com/Baldros/CALIPSO/blob/main/conection.py)
- [info.exemplo.json](https://github.com/Baldros/CALIPSO/blob/main/info.exemplo.json)
- [plot_graficos.py](https://github.com/Baldros/CALIPSO/blob/main/plot_graficos.py)
- [processamento_dados.py](https://github.com/Baldros/CALIPSO/blob/main/processamento_dados.py)

## Caminhos para investigação dirigida

- [conection.py](https://github.com/Baldros/CALIPSO/blob/main/conection.py)
- [plot_graficos.py](https://github.com/Baldros/CALIPSO/blob/main/plot_graficos.py)
- [processamento_dados.py](https://github.com/Baldros/CALIPSO/blob/main/processamento_dados.py)
- [README.md](https://github.com/Baldros/CALIPSO/blob/main/README.md)
- [ETL/CRUD_functions.py](https://github.com/Baldros/CALIPSO/blob/main/ETL/CRUD_functions.py)

## Limites e manutenção

Esta ficha descreve o repositório, não as capacidades de André. Os caminhos foram observados na árvore; listá-los não significa auditar seus conteúdos. A leitura inicial é de navegação, não revisão integral do código. Revalidar implementação, atribuição e testes para cada oportunidade. Curso, fork, intenção documentada e código gerado não comprovam automaticamente experiência profissional.

Registrar novas rotas em `referencias/descobertas/` com requisito, caminho e fonte, sem avaliação permanente da pessoa. A atualização semanal incorpora essas descobertas e ajusta a prioridade com motivo e data.
## Revalidação do inventário — 2026-12-13

Metadados e branch padrão `main` reconfirmados pelo MCP GitHub; público. Árvore `9f4596756338e2af8e2e9a9dd6bcc2438b56e9d1` reconfirmada (SHA de árvore, não de commit); sem mudança em relação ao snapshot de09/12. Blob do README `10457f45bded89116fcbf3ec86741ca263456b3b` reconfirmado pela árvore.

Último push informado: `2024-04-29T21:22:50Z`. Metadado de push sem alteração frente à referência anterior. A releitura desta rodada foi de inventário; o corpo inteiro dos arquivos não foi relido por isso. [Snapshot](../evidencias/repositorios-2026-12-13.json).

### Rotas consolidadas das oportunidades

| Caminho | Leitura dirigida / alcance | Por que abrir / limite |
|---|---|---|
| [processamento_dados.py](https://github.com/Baldros/CALIPSO/blob/main/processamento_dados.py) | 1–130; leitura mapa13 | NumPy/pandas/HDF, máscara de qualidade, cortes espaciais e dados faltantes. |
| [README.md](https://github.com/Baldros/CALIPSO/blob/main/README.md) | 1–120; leitura mapa13 | Declara adaptações de código legado e atribuição; verificar trechos/commits antes de associar contribuições individuais. |

Presente em 1 das sete notas incorporadas (contagem de notas, não de vagas nem pessoas). Prioridade de navegação P2 mantida em P2 para investigação científica sob demanda, sem nota pessoal de capacidade.

[Rotas e SHAs por arquivo](../evidencias/rotas-2026-12-13.json). Testes e código não executados; autoria, produção e experiência continuam questões de cada oportunidade.
