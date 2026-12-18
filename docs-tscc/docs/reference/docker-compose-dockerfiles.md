# Docker Compose e Dockerfiles

## Serviços do `docker-compose.yml`

| Serviço | Imagem / Build | Container | Portas | Volumes | Depende de |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `pade` | `./pade-dir` | `pade` | `5678:5678` | `./pade-dir/pade_agents:/app` | — |
| `omnet_sim` | `./omnet-dir` | `omnet_sim` | `expose 5555` | `./omnet-dir:/root/models` | — |
| `mosaik_master` | `./mosaik-dir` | `mosaik_master` | — | `./mosaik-dir:/app`, `./omnet-dir:/omnet-dir` | `pade`, `omnet_sim` |

Rede: `sim_net` (driver `bridge`). `pade` usa `stdin_open: true` e `tty: true`.

!!! note "`depends_on` não espera prontidão"
    `depends_on` só controla a **ordem de início**. A espera real do OMNeT++ é feita pelo *handshake* do `OmnetAdapter` (até 180 s) e pelo laço `while [ ! -f DynamicNetwork.ned ]` do `omnet_sim`.

### `pade`

Despacha o script conforme `TOPOLOGY`:

| `TOPOLOGY` | Script |
| :--- | :--- |
| `anel` | `pade_anel.py` |
| `arvore` | `pade_arvore.py` |
| `hibrida` | `pade_hibrida.py` |
| qualquer outro (inclui `estrela` e `malha`) | `pade_star.py` |

Variáveis repassadas: `TOPOLOGY`, `NUM_PERIFERICOS`, `TIPOS_REDE`, `ARVORE_FANOUT`, `CELULAR_ARVORE`, `SUBESTACOES`, `CONCENTRADORES`, `MEDIDORES_CLUSTER`, `CELULAR_HIBRIDA`, `SEMENTE_HIBRIDA`.

### `omnet_sim`

```bash
source /root/omnetpp/setenv &&
rm -f /root/models/DynamicNetwork.ned &&
cd /root/models &&
opp_makemake -f --deep -o sim_exec -lzmq &&
make &&
echo 'Aguardando DynamicNetwork.ned...' &&
while [ ! -f /root/models/DynamicNetwork.ned ]; do sleep 1; done &&
echo 'Rede encontrada! Iniciando simulacao...' &&
./sim_exec -u Cmdenv -c General
```

Não recebe nenhuma variável de ambiente (inclusive `RANDOM_SEED`).

### `mosaik_master`

```bash
pip install pandas matplotlib plotly kaleido &&
echo 'Aguardando OMNeT++ compilar...' && sleep 3 &&
python scenario.py
```

* Instala dependências de plotagem **a cada subida** (precisa de acesso à internet).
* O `sleep 3` é só um respiro: a sincronização real é o handshake.
* Recebe as mesmas variáveis que o `pade` (menos nada específico do OMNeT++).

## Dockerfiles

=== "`mosaik-dir/Dockerfile`"

    | Item | Valor |
    | :--- | :--- |
    | Base | `python:3.12.11-slim` |
    | Pacotes | `mosaik==3.6.0`, `mosaik-api-v3==3.0.14`, `mosaik-csv==2.0.1`, `pyzmq==27.1.0`, `pandas`, `matplotlib`, `plotly`, `numpy` |
    | `COPY` | `omnet_wrapper.py` (o restante vem do volume `./mosaik-dir:/app`) |
    | `CMD` | `python` (substituído pelo `command` do compose) |

=== "`pade-dir/Dockerfile`"

    | Item | Valor |
    | :--- | :--- |
    | Base | `python:3.12.11-slim` + `build-essential`, `gcc` |
    | Ferramentas | `pip==24.2`, `setuptools==75.1.0`, `wheel==0.44.0` |
    | Pacotes | `mosaik-api-v3==3.0.14`, `twisted==24.7.0`, `autobahn==23.6.2`, `pyzmq==27.1.0`, `pade-agents`, `ipython==8.26.0` |
    | `EXPOSE` | `5678` |
    | `CMD` | `python3 pade_sim.py` (substituído pelo `command`) |

=== "`omnet-dir/Dockerfile`"

    | Item | Valor |
    | :--- | :--- |
    | Base | `omnetpp/omnetpp:u22.04-6.0` |
    | Pacotes `apt` | `libzmq5-dev`, `git`, `cmake`, `build-essential`, `nlohmann-json3-dev` |
    | `cppzmq` | clonado de `github.com/zeromq/cppzmq` e instalado (`cmake` + `make install`) |
    | `WORKDIR` | `/root/models` · `COPY . /root/models` |
    | Compilação | **não** no build; acontece no `command` do compose |

## Redes, nomes e DNS

Dentro de `sim_net`, os serviços se resolvem pelo nome: `pade:5678` (Mosaik → PADE) e `omnet_sim:5555` (Mosaik → OMNeT++). Por isso o `scenario.py` fixa `'PadeSim': {'connect': 'pade:5678'}` e o wrapper usa `omnet_sim` como padrão.

---

## Veja também

* 💡 **Conceito:** [Visão geral e arquitetura](../explanation/visao-geral.md)
* 🛠️ **Guia:** [Executar com docker compose](../how-to/executar-docker-compose.md)
* 📖 **Referência:** [Variáveis de ambiente](variaveis-ambiente.md)
