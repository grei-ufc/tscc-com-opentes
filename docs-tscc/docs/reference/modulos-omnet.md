# Módulos OMNeT++ (C++ / NED / msg)

## Arquivos

| Arquivo | Tipo | Função |
| :--- | :--- | :--- |
| `AgentNode.ned` | NED | Módulo simples `AgentNode` (parâmetros e `inout port[]`) |
| `AgentNode.cc` | C++ | Lógica de nó: injeção, roteamento, filas, perdas, métricas |
| `MosaikBridge.cc` | C++ | Servidor ZMQ `REP`, ponte com o Mosaik |
| `AgentPacket.msg` | msg | Pacote `AgentPacket` (`srcAgent`, `destAgent`, `payload`) |
| `Profiles.ned` | NED | Canais `Link_*`, `Fibra`, `Celular*`, `RFMesh`, `PLC` |
| `Network.ned` | NED | `MosaikBridge` e `CoSimulationNetwork` (exemplo estático) |
| `DynamicNetwork.ned` | NED | **Gerado** pelo `scenario.py` |
| `omnetpp.ini` | ini | `network = DynamicNetwork`, `cSequentialScheduler`, `sim-time-limit = 1000s`, `**.agent_id = ""` |

## `AgentNode` — parâmetros NED

| Parâmetro | Tipo | Mutável | Papel |
| :--- | :--- | :--- | :--- |
| `agent_id` | string | — | Reservado (o C++ usa o nome do módulo) |
| `status` | string | ✅ | `idle` |
| `val_in` | string | ✅ | **Entrada**: JSON(s) ACL do PADE |
| `val_out` | string | ✅ | **Saída**: mensagens entregues (`\|\|\|`) |
| `xPos`, `yPos` | double | — | Posição (m) |
| `packets_sent/received/dropped/forwarded` | double | ✅ | Contadores cumulativos |
| `last_latency`, `last_packet_size`, `current_jitter` | double | ✅ | Última medição |
| `latencies_out`, `packet_sizes_out`, `jitters_out` | string | ✅ | Medições do passo (zeradas pelo Bridge) |
| `data_out` | double | ✅ | Reservado |
| `port[]` | `inout` | — | Portas de enlace (vetor dinâmico) |

## `AgentNode.cc` — principais métodos

| Método | O que faz |
| :--- | :--- |
| `initialize()` | Semeia o RNG; descobre vizinhos, distâncias e atrasos-base por porta; monta `routingTable` e chama `buildRoutingTable()` |
| `handleParameterChange("val_in")` | Dispara `processInjectedData()` quando o Bridge escreve `val_in` |
| `processInjectedData()` | Separa por `\|\|\|`, extrai `receivers`, mapeia para IDs, cria `AgentPacket` por destinatário e transmite |
| `mapPadeToOmnet()` | `AgenteCentral→agent_central`, `AgenteP_i→agent_p_i`, outros inalterados |
| `buildRoutingTable()` | BFS multi-salto: destino → porta de saída |
| `transmitPacket()` | Fila finita (5), jitter dinâmico, `send()` |
| `handleMessage()` | `endTx` (libera fila) ou recepção: perda por salto, encaminhamento ou entrega |
| `isGuidedMedium()` | Canal cujo nome contém `Fibra`/`Wired` |
| `finish()` | Libera recursos |

Detalhes dos efeitos: [Física de rede](../explanation/fisica-de-rede.md) e [Roteamento](../explanation/roteamento-multi-salto.md).

## `MosaikBridge`

* `initialize()`: abre o socket `REP` em `tcp://*:5555` e **bloqueia** esperando o primeiro `step`, atendendo `connect`/`create` no caminho.
* Ao receber `step`: guarda `currentMosaikStep`, `timeResolution`, aplica `inputs` (`applyInputs`) e agenda `next_step`.
* `handleMessage(next_step)`: monta o ACK com os dados de **todos** os submódulos, zera os buffers de saída, responde e **bloqueia** no próximo `recv`.
* Ações aceitas: `create`, `connect`, `step`, `stop`. Protocolo: [ZeroMQ](protocolo-zmq.md).

## Compilação

```bash
opp_makemake -f --deep -o sim_exec -lzmq && make
./sim_exec -u Cmdenv -c General
```

Dependências: `libzmq5-dev`, `cppzmq`, `nlohmann-json3-dev` (instalados pelo `omnet-dir/Dockerfile`).

---

## Veja também

* 🛠️ [Ajustar o modelo físico](../how-to/ajustar-modelo-fisico.md)
* 📖 [Perfis de canal](perfis-de-canal.md)
