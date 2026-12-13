# Baldros/transcriptor

- Repositório: [GitHub](https://github.com/Baldros/transcriptor)
- Visibilidade: public; branch padrão consultada: `main`.
- Prioridade de navegação: **P1**, estabelecida em 2026-12-09 conforme a utilidade para as buscas iniciais; ajustar conforme uso.
- Natureza: Projeto; verificar atribuição.
- Linguagem principal nos metadados GitHub: Python.
- Último push informado: 2026-09-29T14:03:08Z.
- Leitura geral: 2026-12-09; metadados, árvore recursiva e README (linhas 1–120 ou até o fim).
- SHA da árvore (não é SHA de commit): `5106ebbed70dd94280b55790eb51f1d94fc40672`.
- README: [README.md](https://github.com/Baldros/transcriptor/blob/main/README.md); SHA do arquivo `25b2671f19465f176382d2ce167178bf80bbaa6f`.

## Finalidade e rota de consulta

CLI de transcrição local de áudio com modelos Hugging Face, segmentação VAD e diagnóstico.

## Estrutura da raiz

- [.gitignore](https://github.com/Baldros/transcriptor/blob/main/.gitignore)
- [README.md](https://github.com/Baldros/transcriptor/blob/main/README.md)
- [pyproject.toml](https://github.com/Baldros/transcriptor/blob/main/pyproject.toml)
- [requirements.lock.txt](https://github.com/Baldros/transcriptor/blob/main/requirements.lock.txt)
- [src/](https://github.com/Baldros/transcriptor/tree/main/src)
- [tests/](https://github.com/Baldros/transcriptor/tree/main/tests)

## Caminhos para investigação dirigida

- [src/transcriptor/__init__.py](https://github.com/Baldros/transcriptor/blob/main/src/transcriptor/__init__.py)
- [src/transcriptor/__main__.py](https://github.com/Baldros/transcriptor/blob/main/src/transcriptor/__main__.py)
- [src/transcriptor/audio.py](https://github.com/Baldros/transcriptor/blob/main/src/transcriptor/audio.py)
- [src/transcriptor/cli.py](https://github.com/Baldros/transcriptor/blob/main/src/transcriptor/cli.py)
- [src/transcriptor/doctor.py](https://github.com/Baldros/transcriptor/blob/main/src/transcriptor/doctor.py)
- [src/transcriptor/models.py](https://github.com/Baldros/transcriptor/blob/main/src/transcriptor/models.py)
- [src/transcriptor/segment.py](https://github.com/Baldros/transcriptor/blob/main/src/transcriptor/segment.py)
- [src/transcriptor/transcriber.py](https://github.com/Baldros/transcriptor/blob/main/src/transcriptor/transcriber.py)
- [pyproject.toml](https://github.com/Baldros/transcriptor/blob/main/pyproject.toml)
- [README.md](https://github.com/Baldros/transcriptor/blob/main/README.md)
- [tests/test_audio.py](https://github.com/Baldros/transcriptor/blob/main/tests/test_audio.py)
- [tests/test_cli.py](https://github.com/Baldros/transcriptor/blob/main/tests/test_cli.py)
- [tests/test_segment.py](https://github.com/Baldros/transcriptor/blob/main/tests/test_segment.py)

## Limites e manutenção

Esta ficha descreve o repositório, não as capacidades de André. Os caminhos foram observados na árvore; listá-los não significa auditar seus conteúdos. A leitura inicial é de navegação, não revisão integral do código. Revalidar implementação, atribuição e testes para cada oportunidade. Curso, fork, intenção documentada e código gerado não comprovam automaticamente experiência profissional.

Registrar novas rotas em `referencias/descobertas/` com requisito, caminho e fonte, sem avaliação permanente da pessoa. A atualização semanal incorpora essas descobertas e ajusta a prioridade com motivo e data.
## Revalidação do inventário — 2026-12-13

Metadados e branch padrão `main` reconfirmados pelo MCP GitHub; público. Árvore `5106ebbed70dd94280b55790eb51f1d94fc40672` reconfirmada (SHA de árvore, não de commit); sem mudança em relação ao snapshot de09/12. Blob do README `25b2671f19465f176382d2ce167178bf80bbaa6f` reconfirmado pela árvore.

Último push informado: `2026-09-29T14:03:08Z`. Metadado de push sem alteração frente à referência anterior. A releitura desta rodada foi de inventário; o corpo inteiro dos arquivos não foi relido por isso. [Snapshot](../evidencias/repositorios-2026-12-13.json).

### Rotas consolidadas das oportunidades

| Caminho | Leitura dirigida / alcance | Por que abrir / limite |
|---|---|---|
| [src/transcriptor/transcriber.py](https://github.com/Baldros/transcriptor/blob/main/src/transcriptor/transcriber.py) | 1–160; leitura mapa13 | ASR Hugging Face/Whisper, segmentos e gestão de recursos; não comprova escuta, digitação ou anotação humana. |

Presente em 2 das sete notas incorporadas (contagem de notas, não de vagas nem pessoas). Prioridade de navegação P1 mantida pela pertinência das rotas aos requisitos observados, sem nota pessoal de capacidade.

[Rotas e SHAs por arquivo](../evidencias/rotas-2026-12-13.json). Testes e código não executados; autoria, produção e experiência continuam questões de cada oportunidade.
