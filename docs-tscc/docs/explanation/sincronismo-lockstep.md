# Sincronismo Lock-Step: Mosaik + ZeroMQ

O ponto mais delicado de qualquer co-simulação é **o tempo**. Este documento explica como o Mosaik mantém PADE e OMNeT++ no mesmo passo e por que uma mensagem enviada em `t` só pode ser vista pelo agente destinatário em `t+1` (ou mais tarde).

## Dois relógios, um maestro

* **Mosaik** conta **passos inteiros** (`t = 0, 1, 2, …`). Cada passo vale `time_resolution` segundos — o padrão do Mosaik é **1 s por passo**.
* **OMNeT++** tem um relógio contínuo (`simTime()`), em segundos, avançado por eventos.
* O `MosaikBridge.cc` é o elo: a cada requisição `step` ele **agenda** um evento `next_step` em `simTime() + time_resolution`. Quando esse evento dispara, tudo que ocorreu na janela já foi processado e o resultado é devolvido ao Mosaik.

```mermaid
sequenceDiagram
    participant M as Mosaik (t)
    participant W as OmnetAdapter
    participant B as MosaikBridge (REP)
    participant N as AgentNodes

    M->>W: step(t, inputs)
    W->>B: {"action":"step","time":t,"inputs":{…},"time_resolution":1.0}
    B->>N: applyInputs → val_in dos nós
    Note over B,N: OMNeT++ roda eventos de simTime até simTime+1 s
    B-->>W: {"status":"ok","mosaik_step":t,"data":{nó:{…}}}
    W->>W: confere mosaik_step == t
    W-->>M: retorna t+1
```

## ZeroMQ REQ/REP: sincronismo por construção

O padrão **REQ/REP** é *estritamente alternado*: um `REQ` só pode enviar de novo depois de receber a resposta do `REP`. Do lado C++ (`MosaikBridge::handleMessage`), depois de enviar a resposta do passo `t` a thread **bloqueia em `socket.recv()`** esperando o próximo `step`. Resultado: o OMNeT++ **não avança** enquanto o Mosaik não pedir. O contrário também vale: o Mosaik só segue quando o OMNeT++ responde.


### Auditoria do passo

Além do bloqueio, o ACK devolve `mosaik_step`. O `OmnetAdapter.step()` compara com o `time` enviado e imprime `DESSINCRONIZAÇÃO` se divergirem. É um *cinto e suspensório*: na prática nunca deve disparar, mas documenta a garantia.

### Handshake de inicialização

O socket `REQ` do ZeroMQ **não descobre** o servidor. Se o OMNeT++ ainda estiver compilando, o primeiro `recv` só falha após o timeout inteiro e o socket fica preso. Por isso o `OmnetAdapter`:

1. **não** conecta no `init()` (só guarda host/porta);
2. no primeiro `create()` sonda o servidor com uma mensagem inócua `{"action":"connect","src":"_probe","dest":"_probe"}` e um **socket novo a cada tentativa**, por até `OMNET_STARTUP_TIMEOUT_S` (180 s);
3. se `OMNET_HOST` for loopback (`127.0.0.1`, `localhost`…), também tenta o serviço `omnet_sim`.

## Fluxo de dados entre simuladores

No `scenario.py`, para **cada agente** são criadas duas entidades (uma no PADE, outra no OMNeT++) e três conexões:

```python
world.connect(agente_pade, node_omnet, ('val_out', 'val_in'))           # (1) mesmo passo
world.connect(node_omnet, agente_pade, ('val_out', 'val_in'),
              time_shifted=True, initial_data={'val_out': ''})          # (2) deslocada
world.connect(node_omnet, monitor, 'status', 'packets_sent', …)         # (3) telemetria
```

* **(1)** PADE → OMNeT++: o `val_out` do agente (mensagens ACL serializadas) vira o `val_in` do nó de rede **no mesmo passo**.
* **(2)** OMNeT++ → PADE: o `val_out` do nó (mensagens **entregues**) volta ao `val_in` do agente com `time_shifted=True`, isto é, **no passo seguinte**. Isso quebra o ciclo de dependência (um laço sem atraso travaria o Mosaik) e o `initial_data` `''` alimenta o passo 0.
* **(3)** OMNeT++ → Coletor: métricas gravadas em `results.csv`.

```mermaid
flowchart LR
    subgraph t["Passo t"]
        A1["PADE.agir(t)<br/>→ val_out"] --> B1["OMNeT++ STEP(t)<br/>simula [t, t+1) s"]
    end
    B1 -- "val_out entregue<br/>(time_shifted)" --> A2
    subgraph t1["Passo t+1"]
        A2["PADE.step(t+1)<br/>react(val_in)"] --> B2["OMNeT++ STEP(t+1)"]
    end
```

### Consequência prática:

Um agente que envia em `t` recebe a resposta do destinatário, no melhor caso, em **`t+2`**: a mensagem é entregue durante o STEP `t`, vista pelo destino em `t+1`, que responde em `t+1`; a resposta é entregue durante o STEP `t+1` e vista pelo emissor em `t+2`.

!!! tip "Atrasos maiores que `time_resolution`"
    A latência física **não** é quantizada pelo passo. Um pacote 2G com 1,3 s de atraso é entregue durante o STEP seguinte e aparece no `val_out` do nó daquele passo. O Mosaik apenas "enxerga" a entrega na granularidade de 1 passo.

## O que cada lado faz em um passo

| Etapa | PADE (`MosaikSim.step`) | OMNeT++ (`MosaikBridge`) |
| :--- | :--- | :--- |
| 1 | Lê `val_in` de cada agente, separa por `\|\|\|` e chama `receber_mensagem_da_rede()` | `applyInputs()` copia `val_in` para cada `AgentNode` |
| 2 | Chama `agir(t)` (ou `disparar_broadcast(t)`) | `handleParameterChange("val_in")` → `processInjectedData()` cria pacotes |
| 3 | `get_data()` entrega e **zera** `val_out` | Roda eventos até `next_step` |
| 4 | Retorna `time + 1` | Lê e **zera** `val_out`, `latencies_out`, etc.; responde o ACK |

!!! danger "Separador de mensagens: `|||`"
    Várias mensagens ACL no mesmo passo são concatenadas com `|||`. O PADE valida cada fragmento (`startswith("{")` e `endswith("}")`) e ignora fragmentos corrompidos. Evite `|||` dentro do conteúdo das mensagens.

## Resolução de tempo

O Mosaik envia `time_resolution` no `init()` do simulador e o wrapper o repassa em **todo `step`**. O `MosaikBridge` usa esse valor para agendar `next_step`. Se você alterar a resolução do `World`, o OMNeT++ acompanha automaticamente.

---

## Veja também

* **Anterior:** [Visão geral e arquitetura](visao-geral.md) · **Próximo:** [Camada cognitiva: PADE e FIPA-ACL](camada-cognitiva-pade.md)
* **Referência:** [Protocolo ZeroMQ Mosaik ↔ OMNeT++](../reference/protocolo-zmq.md)
* **Guia:** [Alterar o número de passos](../how-to/alterar-numero-de-passos.md) · [Depurar a co-simulação](../how-to/depurar-cosimulacao.md)
