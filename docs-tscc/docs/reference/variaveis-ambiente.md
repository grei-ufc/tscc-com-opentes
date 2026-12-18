# Variáveis de Ambiente

Todas as variáveis que o código lê, onde são lidas e se são repassadas pelo `docker-compose.yml`.

## 1. Variáveis comuns

| Variável | Valores | Padrão | Lida por | No compose? |
| :--- | :--- | :--- | :--- | :--- |
| `TOPOLOGY` | `estrela`, `malha`, `anel`, `arvore`, `hibrida` | `estrela` | `scenario.py`; `docker-compose.yml` (despacho do script PADE) | ✅ `pade`, `mosaik_master` |
| `NUM_PERIFERICOS` | inteiro (menus: 1–500) | `3` | `scenario.py`, `pade_star.py`, `pade_malha.py`, `pade_anel.py` | ✅ |
| `TIPOS_REDE` | lista separada por vírgula de canais NED | compose: todos os 5 `Link_*`; `scenario.py`: `Link_Wired,Link_5G,Link_4G,Link_2G,Link_Wireless` | `scenario.py` | ✅ |

!!! info "Semântica de `NUM_PERIFERICOS`"
    | Topologia | Significado |
    | :--- | :--- |
    | estrela | nº de **periféricos** (total $N+1$) |
    | anel | nº **total** de agentes |
    | malha | no `scenario.py` atual: periféricos (total $N+1$); em `pade_malha.py`: total $N$ — veja [Simular a malha](../how-to/simular-malha-completa.md) |
    | árvore / híbrida | os menus enviam `total − 1`, mas **o valor não é usado** para construir a topologia |

## 2. Árvore (`TOPOLOGY=arvore`)

| Variável | Valores | Padrão | Lida por |
| :--- | :--- | :--- | :--- |
| `ARVORE_FANOUT` | inteiros > 0 separados por vírgula (ex.: `3,2,4`) | `3,2,4` | `scenario.py`, `pade_arvore.py` |
| `CELULAR_ARVORE` | `2g`, `3g`, `4g`, `5g` | `4g` | `scenario.py` (canal do nível sub→con) |

## 3. Híbrida (`TOPOLOGY=hibrida`)

| Variável | Valores | Padrão | Observação |
| :--- | :--- | :--- | :--- |
| `SUBESTACOES` | int (menus: 2–20) | `3` | Subestações no anel de fibra |
| `CONCENTRADORES` | int (menus: 1–20) | `3` | **Por subestação** |
| `MEDIDORES_CLUSTER` | int (menus: 1–50) | `5` | **Por concentrador** |
| `CELULAR_HIBRIDA` | `2g`, `3g`, `4g`, `5g` | `4g` | Backhaul sub→con |
| `SEMENTE_HIBRIDA` | int (menus: 0–999999) | `42` | Semente das posições (deve coincidir em `scenario.py` e `pade_hibrida.py`) |

Total de nós: $1 + S + SC + SCM$ (limite dos menus: 500).

## 4. Rede, portas e tempo (avançadas)

| Variável | Padrão | Lida por | Descrição |
| :--- | :--- | :--- | :--- |
| `OMNET_HOST` | `omnet_sim` | `omnet_wrapper.py` | Host do servidor ZMQ. Em loopback, tenta também `omnet_sim` |
| `OMNET_PORT` | `5555` | `omnet_wrapper.py` | Porta do `REP`. **O C++ está fixo em 5555** |
| `OMNET_STARTUP_TIMEOUT_S` | `180` | `omnet_wrapper.py` | Tempo máximo do handshake inicial |
| `OMNET_TIMEOUT_MS` | `30000` | `omnet_wrapper.py` | Timeout de cada `CREATE`/`STEP` |
| `PADE_PORT` | `5678` | `pade_star/malha/anel.py` | Porta do primeiro agente (a do Mosaik) |
| `AMS_PORT` | `8000` | `pade_star/malha/anel.py` | Porta do AMS do PADE (árvore/híbrida: fixa em 8000) |
| `OMNET_DIR` | — | `plot_results_*.py`, testes | Diretório dos JSONs do OMNeT++ |

## 5. Semente e passos

| Variável | Efeito real | Observação |
| :--- | :--- | :--- |
| `RANDOM_SEED` | `AgentNode.cc` semeia `mt19937` com `RANDOM_SEED + getId()`; o emulador também a usa | **Não** é repassada pelo `docker-compose.yml` ao `omnet_sim` e **não** é lida pelo `scenario.py` |
| `SIM_STEPS` | Apenas o emulador (`omnet_zmq_emulator.py`) | O `scenario.py` fixa `world.run(until=20)` |
| `PADE_HOST` | Definida pelos testes | Não é lida pelo código dos agentes |

## 5.1. Atribuídas só pelos testes

`PYTHONIOENCODING=utf-8` e as portas livres (`PADE_PORT`, `AMS_PORT`, `OMNET_PORT`) são ajustadas por `test_validation_suite.py` em cada rodada.

---

## Veja também

* 🛠️ **Guias:** [Executar com docker compose](../how-to/executar-docker-compose.md) · [Alterar o número de passos](../how-to/alterar-numero-de-passos.md)
* 📖 **Referência:** [Docker Compose e Dockerfiles](docker-compose-dockerfiles.md) · [Discrepâncias conhecidas](discrepancias-conhecidas.md)
