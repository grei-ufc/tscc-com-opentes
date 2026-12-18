# Como Instalar os Pré-requisitos

Este guia leva um computador "limpo" até o ponto em que `streamlit run menu-streamlit.py` e `docker compose up` funcionam.

## Problema

Você precisa de **Docker**, **Docker Compose** e **Python** (somente para as interfaces e testes) com as versões mínimas exigidas pelo projeto.

## Solução

### 1. Instalar o Docker

=== "Linux (Ubuntu/Debian)"

    Siga o guia oficial do *Docker Engine* e instale também o plugin Compose v2:

    ```bash
    # após adicionar o repositório oficial da Docker:
    sudo apt-get install docker-ce docker-ce-cli containerd.io docker-compose-plugin
    sudo usermod -aG docker "$USER"     # permite usar docker sem sudo
    newgrp docker
    ```

=== "Windows"

    Instale o **Docker Desktop** com o backend **WSL 2**. Reserve memória suficiente para o WSL (a compilação do OMNeT++ é pesada).

=== "macOS"

    Instale o **Docker Desktop**. Em Apple Silicon a imagem `omnetpp/omnetpp:u22.04-6.0` pode rodar sob emulação `amd64` (mais lenta).

### 2. Conferir as versões

```bash
docker --version             # ≥ 24
docker compose version       # ≥ 2.20
python3 --version            # ≥ 3.10
```

!!! warning "É `docker compose`, não `docker-compose`"
    O projeto usa a sintaxe do **Compose v2** (`docker compose …`, com espaço). O `menu.py` e o `menu-streamlit.py` invocam exatamente `docker compose`.

### 3. Instalar as dependências do host

Apenas para a interface web:

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\Activate.ps1
pip install streamlit plotly
```

O `menu.py` (CLI) **não** exige nada além da biblioteca padrão.

### 4. Primeira construção (cache)

A primeira execução:

1. baixa `python:3.12.11-slim` (2×) e `omnetpp/omnetpp:u22.04-6.0` (imagem grande);
2. instala pacotes (`libzmq5-dev`, `nlohmann-json3-dev`, `cppzmq`…);
3. compila os módulos C++ do OMNeT++ **a cada subida do container** (`opp_makemake … && make`).

Pré-construa as imagens para não esperar na primeira simulação:

```bash
docker compose build
```

## Verificação

```bash
docker compose config        # valida o YAML e mostra variáveis resolvidas
```

---

## Guias Relacionados

* **Tutorial:** [Sua primeira simulação](../tutorials/primeira-simulacao-streamlit.md)
* **Referência:** [Docker Compose e Dockerfiles](../reference/docker-compose-dockerfiles.md)
* **Problemas comuns:** [FAQ](../reference/solucao-problemas.md)
