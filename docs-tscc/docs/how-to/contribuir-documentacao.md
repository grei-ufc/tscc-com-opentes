# Como Contribuir com Esta Documentação

Esta documentação usa **MkDocs Material**, organizada pelo framework **Diátaxis** e publicada no **GitHub Pages** (mesmo fluxo do [Guia de Projetos Computacionais do GREI-UFC](https://grei-ufc.github.io/docs-grei/how-to/publicar-github-pages/)).

## Problema

Você quer visualizar, editar e publicar a documentação.

## Solução

### 1. Estrutura do projeto

Esta documentação é um projeto MkDocs **independente** do repositório `tscc-com-opentes`:

```text
docs-tscc/
├── mkdocs.yml              # configuração do site e da navegação
├── pyproject.toml          # dependências (uv)
├── .python-version         # 3.13
├── serve.sh · serve.bat    # atalhos para abrir o site
├── .github/workflows/deploy.yml
├── api-src/                # cópia dos .py do tscc (usada pelo mkdocstrings)
│   ├── mosaik-dir/
│   └── pade-agents/
└── docs/
    ├── index.md
    ├── explanation/        # Conceitos (o "porquê")
    ├── tutorials/          # Aprendizado passo a passo
    ├── how-to/             # Receitas para tarefas
    ├── reference/          # Consulta factual
    ├── assets/             # LOGO.png, favicon.ico
    └── javascripts/mathjax.js
```

!!! important "Não precisa do repositório tscc"
    O `mkdocstrings` lê o código de `api-src/`, uma cópia dos `.py` de `mosaik-dir/` e `pade-dir/pade_agents/`. Para atualizar a referência de API depois de mudar o código, copie os arquivos novamente para `api-src/mosaik-dir/` e `api-src/pade-agents/`.

### 2. Visualizar localmente

```bash
uv sync                # instala mkdocs, mkdocs-material, mkdocstrings, pygments
uv run mkdocs serve    # http://127.0.0.1:8000
```

Ou use `serve.sh` (Linux/macOS) / `serve.bat` (Windows).

### 3. Validar antes de enviar

```bash
uv run mkdocs build --strict    # falha em links quebrados e referências inválidas
```

### 4. Onde escrever cada coisa (Diátaxis)

| Se o texto… | Vai em |
| :--- | :--- |
| ensina uma sequência guiada a um iniciante | `content/tutorials/` |
| resolve uma tarefa específica ("como faço X?") | `content/how-to/` |
| lista fatos (parâmetros, comandos, formatos) | `content/reference/` |
| explica o porquê e o contexto | `content/explanation/` |

Depois, registre a página em `nav:` no `mkdocs.yml`.

### 5. Recursos disponíveis

* **Admonitions** (`!!! note`, `!!! warning`, `??? failure` recolhível);
* **Abas** (`=== "Título"`);
* **Mermaid** (blocos ```` ```mermaid ````);
* **Fórmulas** com MathJax (`$…$`, `$$…$$`);
* **Ícones** (`:material-robot:`, `:simple-python:`);
* **API automática** com `mkdocstrings`: `::: scenario` (módulo) ou `::: omnet_wrapper.OmnetAdapter` (classe).

### 6. Publicar

A cada *push* na `main`, o workflow `.github/workflows/docs.yml` executa, dentro de `docs/`, `uv sync` e `uv run mkdocs gh-deploy --force`, publicando em `https://grei-ufc.github.io/tscc-com-opentes/`. Habilite em **Settings → Pages → Branch `gh-pages`**.

### 7. Manter a documentação fiel ao código

Ao alterar o código, revise as páginas afetadas:

| Mudança | Páginas |
| :--- | :--- |
| Nova variável de ambiente | `reference/variaveis-ambiente.md` |
| Novo canal em `Profiles.ned` | `reference/perfis-de-canal.md` |
| Nova mensagem ZMQ | `reference/protocolo-zmq.md` |
| Correção de uma discrepância | `reference/discrepancias-conhecidas.md` |

---

## Guias Relacionados

* 🎓 **No Guia GREI:** [Tutorial 4: Documentando com MkDocs](https://grei-ufc.github.io/docs-grei/tutorials/documentando-mkdocs/)
* 💡 **Conceito:** [Filosofia Diátaxis](https://grei-ufc.github.io/docs-grei/explanation/filosofia-diataxis/)
