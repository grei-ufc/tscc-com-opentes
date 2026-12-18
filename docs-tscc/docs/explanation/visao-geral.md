# Visão Geral e Arquitetura

Este documento explica **por que** a plataforma `IRIS` é construída com três simuladores e **como** eles se encaixam. Os comandos práticos estão nos [Tutoriais](../tutorials/primeira-simulacao-streamlit.md); os valores exatos, na [Referência](../reference/variaveis-ambiente.md).

## O problema: comunicação ideal demais

Sistemas multiagentes aplicados a redes elétricas são frequentemente avaliados supondo comunicação ideal, ou seja, que toda mensagem chega **instantaneamente** e **sem perdas**. Em um sistema real, isso não é verdade: enlaces celulares têm dezenas a centenas de milissegundos de atraso, enlaces PLC e RF mesh perdem pacotes e filas enchem, a comunicação real possui percalços.

Para quantificar o impacto dessas imperfeiçoes na lógica dos agentes, é preciso **simular juntos** os domínios:

| Domínio | Ferramenta | Linguagem | Modelo de tempo |
| :--- | :--- | :--- | :--- |
| Lógica de decisão dos agentes | **PADE** (FIPA-ACL, *Twisted*) | Python | Reativo / por eventos de rede |
| Rede de comunicação | **OMNeT++ 6.0** | C++ | Eventos discretos |
| Coordenação do tempo | **Mosaik 3.6** | Python | Passos discretos (*lock-step*) |

Essa técnica se chama **co-simulação**: cada simulador mantém seu próprio modelo e o orquestrador apenas troca dados entre eles em instantes de sincronização bem definidos.

## Arquitetura em três containers

```mermaid
flowchart LR
    subgraph HOST["Máquina do usuário"]
        MENU["menu-streamlit.py<br/>ou menu.py"]
    end
    subgraph NET["Rede Docker sim_net"]
        PADE["pade<br/>PADE + Twisted<br/>porta 5678"]
        OMNET["omnet_sim<br/>OMNeT++ 6.0 (C++)<br/>ZMQ REP :5555"]
        MOSAIK["mosaik_master<br/>Mosaik 3.6<br/>scenario.py"]
    end
    MENU -- "variáveis de ambiente<br/>docker compose up" --> NET
    MOSAIK <-- "TCP (Mosaik API v3)" --> PADE
    MOSAIK <-- "ZeroMQ REQ/REP (JSON)" --> OMNET
    MOSAIK -- "grava" --> FILES[("omnet-dir/*.json<br/>mosaik-dir/results.csv<br/>grafico_*.svg")]
```

* **`pade`** hospeda todos os agentes da simulação em **um único processo**. Um deles (o *master*) também expõe a API do Mosaik na porta `5678`.
* **`omnet_sim`** compila os módulos C++ (`opp_makemake`), **espera** o arquivo `DynamicNetwork.ned` aparecer e então executa `./sim_exec -u Cmdenv -c General`.
* **`mosaik_master`** é o maestro: executa `scenario.py`, que (1) decide a topologia, (2) escreve `DynamicNetwork.ned` e os JSONs de apoio, (3) cria as entidades, (4) conecta tudo e (5) roda `world.run(until=20)`. Ao final, chama o script de plotagem adequado.

!!! note "Volumes compartilhados"
    O diretório `omnet-dir/` é montado em `omnet_sim` (`/root/models`) **e** em `mosaik_master` (`/omnet-dir`). É assim que o `scenario.py` "entrega" o `DynamicNetwork.ned` ao OMNeT++ e que os dashboards leem `links.json`, `posicoes.json` e `config.json`.

## Sequência de uma execução

```mermaid
sequenceDiagram
    autonumber
    participant U as Usuário (menu)
    participant DC as docker compose
    participant S as mosaik_master (scenario.py)
    participant O as omnet_sim
    participant P as pade

    U->>DC: env vars + up --build
    DC->>P: inicia agentes (script conforme TOPOLOGY)
    DC->>O: compila e aguarda DynamicNetwork.ned
    DC->>S: sleep 3; python scenario.py
    S->>S: gera DynamicNetwork.ned, posicoes/links/config.json
    O->>O: arquivo encontrado → ./sim_exec (MosaikBridge faz bind :5555)
    S->>O: handshake (probe), CREATE de cada AgentNode
    loop t = 0 … 19
        S->>P: step(t, val_in do passo anterior)
        P-->>S: val_out (mensagens ACL em JSON)
        S->>O: STEP(t, inputs=val_out, time_resolution)
        O-->>S: ACK {mosaik_step, data por nó}
    end
    S->>S: plot_results_&lt;topologia&gt;.gerar_graficos()
```

## Camadas e responsabilidades

| Camada | Pergunta que responde | Onde está no código |
| :--- | :--- | :--- |
| **Cognitiva** | *O que enviar? Para quem? Como reagir?* | `pade-dir/pade_agents/pade_*.py` |
| **Física/Enlace/Rede** | *A mensagem chega? Quando? Por qual caminho?* | `omnet-dir/AgentNode.cc`, `Profiles.ned` |
| **Orquestração** | *Quem avança quando? Quem fala com quem?* | `mosaik-dir/scenario.py`, `omnet_wrapper.py` |
| **Observação** | *O que aconteceu? Como visualizar?* | `collector.py`, `plot_results_*.py` |
| **Operação** | *Como configuro e disparo?* | `menu.py`, `menu-streamlit.py`, `docker-compose.yml` |

## Princípios de projeto

1. **Sincronismo por construção.** O `REQ/REP` bloqueante do ZeroMQ impede que Mosaik e OMNeT++ avancem em passos distintos. Mesmo assim, o OMNeT++ devolve `mosaik_step` no ACK e o *wrapper* **audita** cada passo. Veja [Sincronismo lock-step](sincronismo-lockstep.md).
2. **Topologia como dado.** Nada de rede fixa em C++: o `scenario.py` **gera** o `.ned`; o C++ descobre vizinhos, distâncias e rotas lendo a própria topologia instanciada.
3. **Tráfego da simulação ≠ tráfego do sistema PADE.** Apenas mensagens de ontologias específicas são desviadas para o OMNeT++; o resto do PADE (AMS, *sniffer*) segue normal. Veja [Camada cognitiva](camada-cognitiva-pade.md).
4. **Reprodutibilidade configurável.** Sementes para posições (híbrida) e para o RNG de perdas/jitter (C++). Veja [Reprodutibilidade](reprodutibilidade-cosim.md).

---

## Veja também

* **Próximo conceito:** [Sincronismo lock-step (Mosaik + ZeroMQ)](sincronismo-lockstep.md)
* **Na prática:** [Tutorial 1: Sua primeira simulação](../tutorials/primeira-simulacao-streamlit.md)
* **Referência:** [Docker Compose e Dockerfiles](../reference/docker-compose-dockerfiles.md)
