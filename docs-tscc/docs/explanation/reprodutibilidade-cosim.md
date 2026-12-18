# Reprodutibilidade na Co-Simulação

Reprodutibilidade científica significa que **a mesma configuração produz o mesmo resultado**. Em uma co-simulação com sorteios (posições, perdas, jitter) isso exige controlar **todas** as fontes de aleatoriedade. Este texto mapeia cada uma delas e o que o projeto controla hoje.

## Fontes de aleatoriedade

| # | Fonte | Onde | Controle disponível |
| :--- | :--- | :--- | :--- |
| 1 | Posições dos periféricos (estrela) | `scenario.py` → `random.uniform` | **Sem semente** (usa o `random` global) |
| 2 | Posições da topologia híbrida | `scenario.py` e `pade_hibrida.py` → `random.Random(SEMENTE_HIBRIDA)` | `SEMENTE_HIBRIDA` |
| 3 | Jitter por pacote e sorteio de perda espacial | `AgentNode.cc` → `std::mt19937` | `RANDOM_SEED` (ver ressalva) |
| 4 | Atraso `truncnormal` / `exponential` do NED | OMNeT++ (RNG próprio, sorteado na criação do canal) | Semente do kernel do OMNeT++ (`seed-set`) — não configurada no `omnetpp.ini` |
| 5 | PER do canal (`hasBitError`) | OMNeT++ | idem (4) |
| 6 | Ordem de eventos concorrentes | Twisted / Mosaik | Determinística por construção (lock-step) |

!!! warning "Ressalva sobre `RANDOM_SEED` no Docker"
    O `AgentNode.cc` lê `RANDOM_SEED` com `std::getenv`, **mas o serviço `omnet_sim` do `docker-compose.yml` não declara `environment`** — a variável do *host* não é repassada ao container. Para usá-la, adicione ao serviço:

    ```yaml
    omnet_sim:
      environment:
        - RANDOM_SEED=${RANDOM_SEED:-}
    ```

    Além disso, `scenario.py` **não** lê `RANDOM_SEED`; apenas o emulador de testes e o C++ o fazem.

## O que é determinístico por padrão

* **Anel, árvore e híbrida (com semente fixa):** posições e enlaces são funções puras dos parâmetros.
* **Híbrida:** com `SEMENTE_HIBRIDA` igual, `scenario.py` e `pade_hibrida.py` produzem exatamente os mesmos nós, posições e vizinhos RF mesh. Se as duas sequências de sorteio divergirem, os IDs de vizinhos não casarão com o `.ned` e as mensagens serão ignoradas por "sem rota".
* **Lock-step:** a ordem de troca de mensagens entre Mosaik, PADE e OMNeT++ não depende de *threads*.

## Receita de um experimento reprodutível

1. Fixe **todos** os parâmetros em um arquivo (ex.: `experimento.env`):
    ```bash
    TOPOLOGY=hibrida
    SUBESTACOES=3
    CONCENTRADORES=3
    MEDIDORES_CLUSTER=5
    CELULAR_HIBRIDA=4g
    SEMENTE_HIBRIDA=42
    ```
2. Versione `docker-compose.yml`, `Dockerfile`s e `omnet-dir/Profiles.ned` (a base de imagem `python:3.12.11-slim` e as versões do Mosaik/PADE estão fixadas nos Dockerfiles — exceto `pade-agents`, `pandas`, `matplotlib`, `plotly` e `numpy`).
3. Guarde `omnet-dir/config.json`, `links.json`, `posicoes.json` e `mosaik-dir/results.csv` junto com os gráficos: são a **prova** do cenário executado.
4. Para fixar também o ruído do C++, exponha `RANDOM_SEED` ao container (ressalva acima).

!!! tip "Guia passo a passo"
    [Como reproduzir um experimento](../how-to/reproduzir-experimento.md)

## Reprodutibilidade do ambiente

Os Dockerfiles já fixam versões-chave:

| Container | Fixado | Não fixado |
| :--- | :--- | :--- |
| `mosaik_master` | `python:3.12.11-slim`, `mosaik==3.6.0`, `mosaik-api-v3==3.0.14`, `pyzmq==27.1.0`, `mosaik-csv==2.0.1` | `pandas`, `matplotlib`, `plotly`, `numpy` (e `kaleido` no `docker-compose.yml`) |
| `pade` | `python:3.12.11-slim`, `mosaik-api-v3`, `twisted==24.7.0`, `autobahn==23.6.2`, `pyzmq` | `pade-agents` |
| `omnet_sim` | `omnetpp/omnetpp:u22.04-6.0` | `cppzmq` (clonado do `master`), pacotes `apt` |

---

## Veja também

* **Conceito relacionado:** [Isolamento de ambientes e reprodutibilidade](https://grei-ufc.github.io/docs-grei/explanation/reproducibilidade/) no Guia do GREI-UFC
* **Guia:** [Reproduzir um experimento](../how-to/reproduzir-experimento.md)
* **Referência:** [Variáveis de ambiente](../reference/variaveis-ambiente.md)
