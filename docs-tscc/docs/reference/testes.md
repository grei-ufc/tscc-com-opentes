# Suíte de Testes

Arquivos: `tests/test_validation_suite.py` e `tests/omnet_zmq_emulator.py`.

## Testes

| Teste | Tipo | Verifica |
| :--- | :--- | :--- |
| `test_cpp_agentnode_and_mosaikbridge_physics` | C++ (Zig `c++ -std=c++17` + mocks) | Compila o `AgentNode.cc` real contra mocks do OMNeT++; atraso espacial, PER, fila de 5, semente; busca `mosaik_step`/`time_resolution` no `MosaikBridge.cc` |
| `test_e2e_anel_topology` | E2E | Anel N=5 com emulador |
| `test_e2e_malha_topology` | E2E | Malha N=5 com emulador |
| `test_e2e_estrela_topology` | E2E | Estrela N=20 com emulador |

Os E2E iniciam `pade_<topologia>.py` e `omnet_zmq_emulator.py` como subprocessos, executam `scenario.py` (timeout 60 s) e o plotador, e validam contagens e artefatos. Portas livres são escolhidas dinamicamente (`_get_free_port`).

## Emulador (`omnet_zmq_emulator.py`)

| Aspecto | Comportamento |
| :--- | :--- |
| Protocolo | Mesmas ações `connect`/`create`/`step` do `MosaikBridge` |
| Topologia | Lê `DynamicNetwork.ned`, `posicoes.json`, `links.json` |
| Canais | `sample_channel_profile`: `Link_Wired/5G/Wireless/4G/2G` (outros → 1 ms, PER 0) |
| Física | Atraso espacial `dist × 0,00005`, jitter ±25 %, fila de 5, PER + perda espacial |
| Roteamento | **Apenas vizinhos diretos** (sem multi-salto) |
| Controle | `RANDOM_SEED` (42), `SIM_STEPS`, `OMNET_PORT` |

## Estado observado

Ao executar a suíte em um ambiente Python limpo (Mosaik 3.6.0, PADE, Zig), foram observados:

* `test_cpp_…` **falha na compilação**: os mocks não definem `cComponentType`, `getArrivalGate` e `getIndex`, usados pelo `AgentNode.cc` multi-salto atual.
* `test_e2e_*` **falham** fora do Docker: o `scenario.py` fixa `'PadeSim': {'connect': 'pade:5678'}` e grava em `/omnet-dir/`, caminhos que a suíte não provê.

Além disso, por leitura do código: o teste da malha espera **5** nós, mas `_montar_central_periferico` cria $N+1$; e os testes de estrela/anel procuram arquivos `.png`, enquanto esses plotadores gravam `.svg`. Ajustes sugeridos em [Discrepâncias conhecidas](discrepancias-conhecidas.md).

## Cobertura

| Área | Coberta? |
| :--- | :--- |
| Física C++ (estrela/anel/malha) | Parcial (mocks) |
| Árvore e híbrida (multi-salto, BFS) | ❌ |
| Streamlit / CLI | ❌ |
| Dashboards (conteúdo dos gráficos) | Apenas existência de arquivos |

---

## Veja também

* 🎓 [Tutorial 5](../tutorials/validando-com-pytest.md) · 🛠️ [Rodar testes e usar o emulador](../how-to/rodar-testes-emulador.md)
