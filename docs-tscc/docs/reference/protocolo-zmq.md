# Protocolo ZeroMQ Mosaik ↔ OMNeT++

Canal **REQ/REP** com mensagens **JSON** (`send_json`/`recv_json` no Python; `nlohmann::json` no C++).

| Papel | Componente | Endereço |
| :--- | :--- | :--- |
| `REQ` (cliente) | `OmnetAdapter` (`omnet_wrapper.py`) | conecta em `tcp://$OMNET_HOST:$OMNET_PORT` |
| `REP` (servidor) | `MosaikBridge` (`MosaikBridge.cc`) | `bind("tcp://*:5555")` — porta fixa |

Cada requisição tem **exatamente uma** resposta e o próximo pedido só sai depois dela.

## Ações

### `connect`

=== "Requisição"

    ```json
    {"action": "connect", "src": "agente_1", "dest": "agente_2"}
    ```

=== "Resposta"

    ```json
    {"status": "ok"}
    ```

O C++ apenas confirma (a topologia vem do `.ned`). O wrapper usa a mesma ação com `src`/`dest` = `_probe` como **sonda de handshake**.

### `create`

=== "Requisição"

    ```json
    {"action": "create", "eid": "agente_1",
     "params": {"node_type": "AgentNode", "eid": "agente_1"}}
    ```

=== "Resposta (sucesso)"

    ```json
    {"status": "ok"}
    ```

=== "Resposta (erro)"

    ```json
    {"status": "error",
     "reason": "Modulo nao encontrado no NED e nem nos tipos registrados."}
    ```

Se o submódulo `eid` já existe na rede dinâmica (caso normal), responde `ok`; senão tenta criar dinamicamente um módulo do tipo `node_type`.

### `step`

=== "Requisição"

    ```json
    {
      "action": "step",
      "time": 3,
      "time_resolution": 1.0,
      "inputs": {
        "agente_1": {
          "val_in": {"PadeSim-0.agente_1": "{\"performative\": \"inform\", …}"}
        }
      }
    }
    ```

=== "Resposta"

    ```json
    {
      "status": "ok",
      "mosaik_step": 3,
      "data": {
        "agente_2": {
          "status": "idle",
          "val_out": "{…}|||{…}",
          "packet_sizes_out": "312.0|||298.0",
          "latencies_out": "0.0123|||0.0098",
          "jitters_out": "0.0|||0.0025",
          "packets_sent": 4.0,
          "packets_received": 4.0,
          "packets_dropped": 0.0,
          "packets_forwarded": 0.0
        }
      }
    }
    ```

* `inputs[nó]["val_in"]` é um dicionário `{origem_mosaik: string}` (formato do Mosaik); o C++ percorre os valores e concatena/injeta.
* `latencies_out` está em **segundos**; `packet_sizes_out`, em **bytes**; os três campos de lista usam `|||` como separador, na mesma ordem das entregas do passo.
* `val_out`, `packet_sizes_out`, `latencies_out` e `jitters_out` são **zerados** após cada resposta; os contadores `packets_*` são **cumulativos**.
* `data` inclui **todos** os submódulos da rede (exceto a própria `mosaikBridge`).

### `stop`

O C++ aceita `{"action":"stop"}` para `endSimulation()`. O `OmnetAdapter` atual **não** envia `stop`: o `finalize()` só fecha o socket; o container `omnet_sim` termina quando o `docker compose` derruba os serviços (ou ao atingir `sim-time-limit`).

## Sequência completa

```mermaid
sequenceDiagram
    participant W as OmnetAdapter (REQ)
    participant B as MosaikBridge (REP)
    W->>B: connect _probe (novo socket por tentativa)
    B-->>W: {status: ok}
    loop para cada AgentNode
        W->>B: create
        B-->>W: {status: ok}
    end
    loop t = 0 … N-1
        W->>B: step(t, inputs, time_resolution)
        Note over B: aplica val_in, agenda next_step em simTime+res
        B-->>W: {status, mosaik_step, data}
    end
```

## Tempos-limite e erros

| Situação | Comportamento |
| :--- | :--- |
| Sem resposta ao `step`/`create` em `OMNET_TIMEOUT_MS` (30 s) | `RuntimeError` (sem *retry*: STEP não é idempotente) |
| Servidor não sobe em `OMNET_STARTUP_TIMEOUT_S` (180 s) | `RuntimeError` no primeiro `create` |
| `mosaik_step` ≠ `time` | Aviso `DESSINCRONIZAÇÃO` no log |
| `status` ≠ `ok` no `step` | Mensagem `ERRO no STEP` e `last_results` anterior mantido |

---

## Veja também

* 💡 **Conceito:** [Sincronismo lock-step](../explanation/sincronismo-lockstep.md)
* 📖 [API Mosaik](api-mosaik.md) · [Módulos OMNeT++](modulos-omnet.md)
