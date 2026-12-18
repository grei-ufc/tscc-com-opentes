---
hide:
  - navigation
  - toc
---

<div class="grei-hero" markdown>

<span class="tag">GREI-UFC · Projeto OpenTES</span>

# Co-simulação PADE + OMNeT++ + Mosaik

Valide **agentes autônomos de Smart Grids** sobre uma rede de comunicação *realista* — com atraso, jitter, perda de pacotes e filas finitas — em três containers Docker sincronizados em *lock-step*.

[Primeira simulação :material-rocket-launch:](tutorials/primeira-simulacao-streamlit.md){ .md-button .md-button--primary }
[Entender a arquitetura](explanation/visao-geral.md){ .md-button }
[Referência](reference/variaveis-ambiente.md){ .md-button }

<p class="grei-badges" markdown>
![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![C++](https://img.shields.io/badge/C%2B%2B-00599C?logo=cplusplus&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)
![ZeroMQ](https://img.shields.io/badge/ZeroMQ-DF0000?logo=zeromq&logoColor=white)
![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)
</p>

</div>

<div class="grei-stats" markdown>
<div markdown><strong>4</strong><span>topologias</span></div>
<div markdown><strong>12</strong><span>perfis de canal</span></div>
<div markdown><strong>x000</strong><span>nós (máx.)</span></div>
<div markdown><strong>3</strong><span>containers</span></div>
<div markdown><strong>2</strong><span>interfaces (Web + CLI)</span></div>
</div>

Redes elétricas inteligentes (*Smart Grids*) dependem de **agentes** para controle de seus recursos, e que trocam mensagens por uma infraestrutura de comunicação real. Validar estratégias de controle e negociação com um canal *ideal* (sem atraso, sem perda) produz resultados otimistas demais. O `tscc-com-opentes` propõe então isso acoplando três simuladores de domínios diferentes:

<div class="grid cards" markdown>

-   :material-robot: **PADE — camada cognitiva**

    ---

    Agentes FIPA-ACL em Python (*Twisted*). Decidem **o que** enviar e **para quem**.

    [:octicons-arrow-right-24: Camada cognitiva](explanation/camada-cognitiva-pade.md)

-   :material-lan: **OMNeT++ — camada física**

    ---

    Simulador de eventos discretos em C++. Decide **se, quando e com que atraso** a mensagem chega: latência, jitter, PER/BER, fila finita.

    [:octicons-arrow-right-24: Física de rede](explanation/fisica-de-rede.md)

-   :material-sync: **Mosaik — orquestrador**

    ---

    Co-simulação em *lock-step*: os dois mundos avançam sempre o mesmo passo, ligados por **ZeroMQ REQ/REP**.

    [:octicons-arrow-right-24: Sincronismo](explanation/sincronismo-lockstep.md)

</div>

## Visão em uma figura

```mermaid
flowchart LR
    UI["Menu<br/>Streamlit / CLI"] -->|variáveis de ambiente| DC["docker compose"]
    DC --> PADE
    DC --> OMNET
    DC --> MOSAIK
    PADE["PADE<br/>agentes FIPA-ACL"] <-->|val_out / val_in| MOSAIK["Mosaik<br/>orquestrador lock-step"]
    MOSAIK <-->|ZeroMQ REQ/REP| OMNET["OMNeT++<br/>física de rede"]
    MOSAIK --> RES["results.csv<br/>+ dashboards SVG"]
```

Este site documenta o projeto do **GREI-UFC** (Grupo de Redes Elétricas Inteligentes — Universidade Federal do Ceará), desenvolvido no âmbito do projeto **OpenTES**.

## O que a plataforma entrega

* **Topologias dinâmicas e escaláveis:** estrela, anel bidirecional, árvore radial e híbrida.
* **12 perfis de canal** em `Profiles.ned`: Cabeada, 5G, Wireless, 4G, 2G, Fibra, Celular 2G/3G/4G/5G, RF Mesh e PLC.
* **Física de rede realista:** atraso por distância, jitter, PER nativo do canal, BER espacial escalonado pelo *payload*, fila finita (*buffer overflow*) e roteamento multi-salto por BFS.
* **Duas interfaces de operação:** web (**Streamlit**) e terminal (**CLI**), ambas produzindo as mesmas variáveis de ambiente para o `docker compose`.
* **Telemetria** (matplotlib → SVG) com latência, jitter, *payload*, PDR, tabelas e mapa espacial da rede.

## Como este site está organizado?

Seguindo a metodologia **Diátaxis**, o conteúdo está em quatro quadrantes:

<div class="grid cards quad" markdown>

-   :material-school: **Tutoriais** — *comece por aqui*

    ---

    1. [Sua primeira simulação (Streamlit)](tutorials/primeira-simulacao-streamlit.md)
    2. [Simulação pelo terminal (CLI)](tutorials/simulacao-via-terminal.md)
    3. [Lendo os dashboards](tutorials/lendo-os-dashboards.md)
    4. [Redes Árvore e Híbrida](tutorials/topologias-arvore-hibrida.md)

-   :material-tools: **Guias práticos**

    ---

    [Instalar pré-requisitos](how-to/instalar-prerequisitos.md) · [Rodar sem menu](how-to/executar-docker-compose.md) · [Reproduzir experimentos](how-to/reproduzir-experimento.md) · [Adicionar perfil de canal](how-to/adicionar-perfil-de-canal.md) · [Criar topologia](how-to/adicionar-nova-topologia.md) · [Depurar](how-to/depurar-cosimulacao.md)

-   :material-book-open-variant: **Referência técnica**

    ---

    [Variáveis de ambiente](reference/variaveis-ambiente.md) · [Protocolo ZeroMQ](reference/protocolo-zmq.md) · [Perfis de canal](reference/perfis-de-canal.md) · [Módulos C++/NED](reference/modulos-omnet.md) · [API Python](reference/api-mosaik.md) · [Artefatos](reference/artefatos-gerados.md) · [FAQ](reference/solucao-problemas.md) · [Glossário](reference/glossario.md)

-   :material-lightbulb-on: **Explicação e conceitos**

    ---

    [Arquitetura](explanation/visao-geral.md) · [Lock-step](explanation/sincronismo-lockstep.md) · [PADE/FIPA-ACL](explanation/camada-cognitiva-pade.md) · [Física de rede](explanation/fisica-de-rede.md) · [Roteamento](explanation/roteamento-multi-salto.md) · [Topologias](explanation/topologias-smart-grid.md) · [Reprodutibilidade](explanation/reprodutibilidade-cosim.md)

</div>

## Início rápido

```bash
git clone https://github.com/grei-ufc/tscc-com-opentes.git
cd tscc-com-opentes
pip install streamlit plotly
streamlit run menu-streamlit.py      # http://localhost:8501
```

Configure topologia, número de agentes e tecnologias de enlace, clique em **Iniciar simulação** e acompanhe os gráficos na aba **Resultados**. Detalhes no [Tutorial 1](tutorials/primeira-simulacao-streamlit.md).

## Pré-requisitos

| Item | Versão | Para quê |
| :--- | :--- | :--- |
| **Docker** | ≥ 24 | Executa os três containers (PADE, OMNeT++, Mosaik) |
| **Docker Compose** | ≥ 2.20 | Orquestra os containers (`docker compose`) |
| **Python (host)** | ≥ 3.10 | Roda `menu.py`, `menu-streamlit.py` e os testes |
| `streamlit`, `plotly` | recentes | Somente para a interface web |


## Licença

Distribuído sob a licença **MIT** (Smart Grids Research Group — UFC). Veja o arquivo `LICENSE` do repositório.
