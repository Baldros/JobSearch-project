# Baldros/social-media-agent

- Repositório: [GitHub](https://github.com/Baldros/social-media-agent)
- Visibilidade: private; branch padrão consultada: `main`.
- Prioridade de navegação: **P1**, estabelecida em 2026-12-09 conforme a utilidade para as buscas iniciais; ajustar conforme uso.
- Natureza: Projeto; verificar atribuição.
- Linguagem principal nos metadados GitHub: Python.
- Último push informado: 2026-12-08T20:44:47Z.
- Leitura geral: 2026-12-09; metadados, árvore recursiva e README (linhas 1–120 ou até o fim).
- SHA da árvore (não é SHA de commit): `0e3aa3d156646a4ebed3a9873ae2aca4949705b1`.
- README: [README.md](https://github.com/Baldros/social-media-agent/blob/main/README.md); SHA do arquivo `8f41279f16d4fb0541a4b9a2b629c25f0f0d4874`.

## Finalidade e rota de consulta

Bridge HTTP e MCP Python para APIs oficiais de LinkedIn e TikTok; operações explícitas e dados locais.

## Estrutura da raiz

- [.env.example](https://github.com/Baldros/social-media-agent/blob/main/.env.example)
- [.gitignore](https://github.com/Baldros/social-media-agent/blob/main/.gitignore)
- [README.md](https://github.com/Baldros/social-media-agent/blob/main/README.md)
- [docs/](https://github.com/Baldros/social-media-agent/tree/main/docs)
- [pyproject.toml](https://github.com/Baldros/social-media-agent/blob/main/pyproject.toml)
- [requirements.lock](https://github.com/Baldros/social-media-agent/blob/main/requirements.lock)
- [site/](https://github.com/Baldros/social-media-agent/tree/main/site)
- [src/](https://github.com/Baldros/social-media-agent/tree/main/src)
- [tests/](https://github.com/Baldros/social-media-agent/tree/main/tests)

## Caminhos para investigação dirigida

- [src/social_bridge/api.py](https://github.com/Baldros/social-media-agent/blob/main/src/social_bridge/api.py)
- [src/social_bridge/mcp](https://github.com/Baldros/social-media-agent/tree/main/src/social_bridge/mcp)
- [src/social_bridge/db.py](https://github.com/Baldros/social-media-agent/blob/main/src/social_bridge/db.py)
- [docs](https://github.com/Baldros/social-media-agent/tree/main/docs)
- [tests](https://github.com/Baldros/social-media-agent/tree/main/tests)
- [src/social_bridge/__init__.py](https://github.com/Baldros/social-media-agent/blob/main/src/social_bridge/__init__.py)
- [src/social_bridge/__main__.py](https://github.com/Baldros/social-media-agent/blob/main/src/social_bridge/__main__.py)
- [src/social_bridge/app.py](https://github.com/Baldros/social-media-agent/blob/main/src/social_bridge/app.py)
- [src/social_bridge/catalog.py](https://github.com/Baldros/social-media-agent/blob/main/src/social_bridge/catalog.py)
- [src/social_bridge/config.py](https://github.com/Baldros/social-media-agent/blob/main/src/social_bridge/config.py)
- [src/social_bridge/errors.py](https://github.com/Baldros/social-media-agent/blob/main/src/social_bridge/errors.py)
- [src/social_bridge/tiktok_api.py](https://github.com/Baldros/social-media-agent/blob/main/src/social_bridge/tiktok_api.py)
- [src/social_bridge/tiktok_catalog.py](https://github.com/Baldros/social-media-agent/blob/main/src/social_bridge/tiktok_catalog.py)
- [src/social_bridge/mcp/__init__.py](https://github.com/Baldros/social-media-agent/blob/main/src/social_bridge/mcp/__init__.py)
- [src/social_bridge/mcp/auth.py](https://github.com/Baldros/social-media-agent/blob/main/src/social_bridge/mcp/auth.py)
- [src/social_bridge/mcp/client.py](https://github.com/Baldros/social-media-agent/blob/main/src/social_bridge/mcp/client.py)

## Limites e manutenção

Esta ficha descreve o repositório, não as capacidades de André. Os caminhos foram observados na árvore; listá-los não significa auditar seus conteúdos. A leitura inicial é de navegação, não revisão integral do código. Revalidar implementação, atribuição e testes para cada oportunidade. Curso, fork, intenção documentada e código gerado não comprovam automaticamente experiência profissional.

Registrar novas rotas em `referencias/descobertas/` com requisito, caminho e fonte, sem avaliação permanente da pessoa. A atualização semanal incorpora essas descobertas e ajusta a prioridade com motivo e data.
## Revalidação do inventário — 2026-12-13

Metadados e branch padrão `main` reconfirmados pelo MCP GitHub; privado. Árvore `0e3aa3d156646a4ebed3a9873ae2aca4949705b1` reconfirmada (SHA de árvore, não de commit); sem mudança em relação ao snapshot de09/12. Blob do README `8f41279f16d4fb0541a4b9a2b629c25f0f0d4874` reconfirmado pela árvore.

Último push informado: `2026-12-08T20:44:47Z`. Metadado de push sem alteração frente à referência anterior. A releitura desta rodada foi de inventário; o corpo inteiro dos arquivos não foi relido por isso. [Snapshot](../evidencias/repositorios-2026-12-13.json).
