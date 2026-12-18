# Estrutura de Arquivos

```text
tscc-com-opentes/
├── menu-streamlit.py             # Interface web (Streamlit)
├── menu.py                       # Interface de linha de comando
├── docker-compose.yml            # Orquestração dos 3 containers
├── README.md · LICENSE · .gitignore
├── images/                       # LOGO.png e ícones SVG (servidor, laptop, roteador)
│
├── pade-dir/
│   ├── Dockerfile
│   └── pade_agents/
│       ├── pade_star.py          # estrela (central + periféricos)
│       ├── pade_malha.py         # malha completa
│       ├── pade_anel.py          # anel bidirecional
│       ├── pade_arvore.py        # árvore radial
│       ├── pade_hibrida.py       # CCO + fibra + celular + RF mesh
│       ├── pade_sim.py           # legado (ver Scripts legados)
│       ├── agent_example_1_mosaik_updated.py   # exemplo legado
│       └── logs/                 # CSVs gerados pelo PADE
│
├── omnet-dir/
│   ├── Dockerfile · Makefile (gerado por opp_makemake)
│   ├── AgentNode.cc · AgentNode.ned
│   ├── MosaikBridge.cc
│   ├── AgentPacket.msg · AgentPacket_m.h/.cc (gerados)
│   ├── Profiles.ned              # 12 perfis de canal
│   ├── Network.ned               # rede estática de exemplo (CoSimulationNetwork)
│   ├── omnetpp.ini
│   └── DynamicNetwork.ned · posicoes.json · links.json · config.json   # GERADOS
│
├── mosaik-dir/
│   ├── Dockerfile
│   ├── scenario.py               # orquestrador principal
│   ├── omnet_wrapper.py          # adaptador Mosaik ↔ OMNeT++ (ZMQ REQ)
│   ├── collector.py              # grava results.csv
│   ├── plot_results_star.py · _malha · _anel · _arvore · _hibrida
│   ├── plot_results.py · first.py · star.py · mosaik_anel.py            # legados
│   └── results.csv · grafico_*.svg                                      # GERADOS
│
├── tests/
│   ├── test_validation_suite.py
│   └── omnet_zmq_emulator.py
│
└── artigo-overleaf/              # main.tex, references.bib, figuras, .zip
```

## Arquivos **gerados** em tempo de execução

| Arquivo | Gerado por | Consumido por |
| :--- | :--- | :--- |
| `omnet-dir/DynamicNetwork.ned` | `scenario.py` | `omnet_sim` (rede) |
| `omnet-dir/posicoes.json` | `scenario.py` | plotadores, Streamlit |
| `omnet-dir/links.json` | `scenario.py` | plotadores |
| `omnet-dir/config.json` | `scenario.py` | plotadores |
| `mosaik-dir/results.csv` | `collector.py` | plotadores |
| `mosaik-dir/grafico_*.svg` | `plot_results_*.py` | usuário, Streamlit |
| `pade-dir/pade_agents/logs/*.csv` | PADE | depuração |
| `omnet-dir/sim_exec`, `out/`, `*.o`, `*.d` | `make` | execução (no `.gitignore`) |

!!! warning "Arquivos gerados versionados"
    O repositório contém exemplos de `DynamicNetwork.ned`, `posicoes.json`, `links.json`, `config.json`, `results.csv` e `logs/*.csv` de rodadas anteriores (por exemplo, um anel de 20 agentes). Eles são **sobrescritos** a cada execução.

## Papel de cada diretório de código

| Diretório | Responsabilidade | Documentação |
| :--- | :--- | :--- |
| `pade-dir/` | Camada cognitiva | [API PADE](api-pade.md) |
| `omnet-dir/` | Camada física | [Módulos OMNeT++](modulos-omnet.md) |
| `mosaik-dir/` | Orquestração e observação | [API Mosaik](api-mosaik.md), [Dashboards](api-dashboards.md) |
| `tests/` | Validação | [Testes](testes.md) |

---

## Veja também

* 📖 [Artefatos gerados](artefatos-gerados.md) · [Docker Compose e Dockerfiles](docker-compose-dockerfiles.md)
