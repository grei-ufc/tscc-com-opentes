# Como Rodar os Testes e Usar o Emulador

O `tests/omnet_zmq_emulator.py` é um servidor ZMQ `REP` em Python que **imita** o `MosaikBridge.cc` + `AgentNode.cc`, permitindo rodar PADE + Mosaik + plotadores **sem Docker e sem compilar o OMNeT++**.

## Problema

Você quer iterar rápido na lógica Python (agentes, cenário, gráficos) ou validar mudanças em CI.

## Solução

### 1. Rodar a suíte `pytest`

```bash
pip install pytest pandas matplotlib numpy pyzmq mosaik==3.6.0 mosaik-api-v3==3.0.14 pade-agents twisted ziglang
pytest -v tests/test_validation_suite.py
```

Veja [Tutorial 5](../tutorials/validando-com-pytest.md) para entender cada teste.

!!! warning "Estado atual da suíte"
    Na revisão que originou esta documentação, os testes **falham fora do estado idealizado**: o `scenario.py` fixa `pade:5678` (não resolve fora do Docker) e o *mock* C++ não implementa `cComponentType`, `getArrivalGate` e `cGate::getIndex`, usados pelo `AgentNode.cc` atual. Veja [Discrepâncias conhecidas](../reference/discrepancias-conhecidas.md) para os ajustes sugeridos.

### 2. Subir o emulador manualmente

Em três terminais, com as mesmas variáveis de ambiente:

```bash
export TOPOLOGY=anel NUM_PERIFERICOS=5 TIPOS_REDE=Link_Wired,Link_5G,Link_4G
export OMNET_HOST=127.0.0.1 OMNET_PORT=5555 OMNET_DIR=$PWD/omnet-dir
export RANDOM_SEED=42 SIM_STEPS=20
export PADE_PORT=5678 AMS_PORT=8000
```

```bash
# terminal 1 — agentes
cd pade-dir/pade_agents && python pade_anel.py
```

```bash
# terminal 2 — emulador (lê DynamicNetwork.ned/links.json/posicoes.json)
python tests/omnet_zmq_emulator.py
```

```bash
# terminal 3 — orquestrador
cd mosaik-dir && python scenario.py
```

!!! note "Detalhes do emulador"
    * Porta: `OMNET_PORT` (a suíte escolhe uma livre a partir de 16000).
    * Lê a topologia **gerada pelo `scenario.py`** (`parse_dynamic_network_ned`), então o `scenario.py` precisa criar `DynamicNetwork.ned` em um caminho gravável — por padrão `/omnet-dir/…` (crie-o ou ajuste `arquivo_saida`).
    * Reproduz perfis de canal (`sample_channel_profile`), atraso espacial, jitter ±25 %, fila de 5 e perdas.
    * `SIM_STEPS` limita o número de passos servidos; `RANDOM_SEED` (padrão 42) semeia o RNG.
    * Os perfis embutidos cobrem os cinco `Link_*`; **qualquer outro tipo de canal** (Fibra, Celular*, RFMesh, PLC) cai no padrão `1 ms / PER 0`.
    * O emulador entrega mensagens apenas a **vizinhos diretos** (itera os *gates* do remetente): não implementa o roteamento multi-salto do `AgentNode.cc`, portanto **não representa** árvore e híbrida.

### 3. Escolher portas livres

O PADE exige **uma porta por agente** a partir de `PADE_PORT` (5678, 5679, …). A suíte usa `_get_free_port(inicio, span)` para encontrar blocos livres; faça o mesmo ao rodar vários experimentos em paralelo.

### 4. Windows

Os scripts `pade_anel.py`, `pade_star.py` e `pade_malha.py` injetam um *shim* de `fcntl` em `sys.modules` quando `sys.platform == 'win32'`, permitindo rodar o PADE localmente no Windows.

### 5. Integrar em CI (GitHub Actions)

```yaml
- uses: actions/setup-python@v5
  with: { python-version: '3.12' }
- run: pip install pytest pandas matplotlib numpy pyzmq mosaik==3.6.0 mosaik-api-v3==3.0.14 pade-agents twisted ziglang
- run: pytest -v tests/test_validation_suite.py
```

---

## Guias Relacionados

* 🎓 **Tutorial:** [Validando com pytest](../tutorials/validando-com-pytest.md)
* 📖 **Referência:** [Suíte de testes](../reference/testes.md)
* 🛠️ **Guia:** [Depurar a co-simulação](depurar-cosimulacao.md)
