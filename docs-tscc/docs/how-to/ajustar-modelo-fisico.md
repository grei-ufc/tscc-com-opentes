# Como Ajustar o Modelo Físico (C++)

Todos os parâmetros "mágicos" da física de rede estão em `omnet-dir/AgentNode.cc`. Este guia lista onde alterar cada um e como recompilar.

## Problema

Você precisa calibrar atraso por distância, perda espacial, tamanho de fila, jitter ou roteamento.

## Solução

### 1. Tabela de parâmetros editáveis

| Efeito | Constante / trecho em `AgentNode.cc` | Valor atual |
| :--- | :--- | :--- |
| Atraso de propagação (não guiado) | `dist * (guided ? 5e-9 : 0.00005)` em `initialize()` | 50 µs/m |
| Atraso de propagação (guiado) | idem | 5 ns/m |
| Perda espacial base | `(dist / 100.0) * 0.015` | 1,5 % / 100 m |
| Escala por *payload* | `packetSize / 15000.0` | 15 000 B |
| Teto da perda | `std::min(0.99, …)` | 99 % |
| Limite da fila | `getLength() >= 5` em `transmitPacket()` | 5 pacotes/porta |
| Jitter | `dist_prob(rng) * baseDelay * 0.25` | até +25 % |
| Limiar de jitter | `baseDelay > 0.0015` | 1,5 ms |
| Atraso mínimo | `std::max(0.0001, …)` | 0,1 ms |
| Meio guiado | `isGuidedMedium()` — nome contém `Fibra` ou `Wired` | — |

!!! tip "Prefira parâmetros NED"
    Se for variar um valor por experimento, transforme-o em parâmetro do `AgentNode.ned` (ex.: `int queueLimit = default(5);`) e leia com `par("queueLimit")` em vez de recompilar a cada alteração.

### 2. Exemplo: aumentar a fila para 20 pacotes

```cpp
// transmitPacket()
if (txQueues[portIndex]->getLength() >= 20) {
```

### 3. Exemplo: custo por tecnologia no roteamento

A BFS atual ignora atraso. Para um *Dijkstra* por atraso, substitua `buildRoutingTable()` mantendo a mesma saída (`routingTable[nome] = porta inicial`), usando `getChannelDelay(og->getTransmissionChannel())` como peso.

### 4. Recompilar

O `docker-compose.yml` compila **a cada subida** do container `omnet_sim` (`opp_makemake -f --deep -o sim_exec -lzmq && make`), então basta:

```bash
docker compose up --build --force-recreate …
```

Como `./omnet-dir` é um volume, o código-fonte editado no host é o que compila.

!!! warning "Artefatos gerados"
    `AgentPacket_m.h/.cc` são gerados a partir de `AgentPacket.msg` pelo `opp_msgtool` durante o `make`; `Makefile` é gerado por `opp_makemake`. Não os edite à mão — mude o `.msg` e recompile. O `.gitignore` ignora `omnet-dir/out/`, `sim_exec`, `*.o` e `*.d`.

### 5. Atualizar os testes

O teste C++ (`tests/test_validation_suite.py`) compila `AgentNode.cc` contra **mocks** do OMNeT++ definidos no próprio arquivo. Se você usar novas chamadas da API OMNeT++, estenda os mocks (`MOCK_OMNETPP_H`). Veja [Suíte de testes](../reference/testes.md).

### 6. Manter o emulador coerente

O `tests/omnet_zmq_emulator.py` reproduz a física em Python (perfis de canal, 5 pacotes de fila, `dist * 0.00005`, jitter ±25 %). Alterou o C++? Atualize o emulador para manter os testes E2E representativos.

---

## Guias Relacionados

* 💡 **Conceito:** [Física de rede no OMNeT++](../explanation/fisica-de-rede.md) · [Roteamento multi-salto](../explanation/roteamento-multi-salto.md)
* 📖 **Referência:** [Módulos OMNeT++](../reference/modulos-omnet.md)
