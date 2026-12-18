# Roteamento Multi-Salto (BFS)

Em topologias como estrela e anel (vizinhos adjacentes) toda mensagem vai a um vizinho direto. Nas topologias **árvore** e **híbrida**, um medidor fala com a raiz/CCO **a vários saltos de distância**. Quem resolve o caminho é o `AgentNode.cc`, com roteamento **estático** por caminho mínimo.

## Como a tabela é construída

`AgentNode::buildRoutingTable()` roda uma **busca em largura (BFS)** a partir do próprio nó sobre o grafo formado pelas portas (`port[]`) de todos os `AgentNode`:

```mermaid
flowchart LR
    A["med1_0 (origem)"] -- porta 0 --> B["con1_0"]
    B --> C["sub1_0"]
    C --> D["raiz"]
    style A fill:#2ca02c,color:#fff
    style D fill:#1f4e79,color:#fff
```

Para cada nó alcançável, guarda-se a porta DESTE nó que inicia o caminho. Assim `routingTable["raiz"] = 0` que significa "para chegar à raiz, saia pela porta 0".

* **Métrica:** número de saltos (não considera atraso, banda ou perda).
* **Desempate:** menor número de porta (determinístico).
* **Vizinhos diretos** também são registrados na `initialize()` (`routingTable[vizinho] = porta`) e depois consolidados pela BFS.

## Encaminhamento no caminho

1. Origem: `processInjectedData()` consulta `routingTable[destId]` e chama `transmitPacket()` na porta do próximo salto. Se **não** há rota, a mensagem é ignorada (não conta como enviada).
2. Salto intermediário: em `handleMessage()`, depois de passar pelo teste de perda **daquele salto**, se `destId != myAgentId`:
    * sem entrada na tabela → `packets_dropped++`;
    * com entrada → `packets_forwarded++` e `transmitPacket()` na porta do próximo salto (sujeito à fila finita!).
3. Destino: entrega, mede latência/jitter e escreve em `val_out`.

## Perda **por salto**

Cada salto reavalia perda: o `AgentNode` identifica o **salto anterior** pela porta de chegada (`portNeighbor[arrivalGate->getIndex()]`) para aplicar a penalidade espacial da distância *daquele* enlace e o PER *daquele* canal. Em um caminho de $h$ saltos com perdas independentes $p_i$:

$$
P_{\text{entrega}} = \prod_{i=1}^{h}(1-p_i)
$$

Por isso, na árvore/híbrida, o **PDR dos medidores** (que atravessam enlaces PLC/RF mesh de 2–3 % de perda e backhaul celular) é naturalmente menor do que o PDR "por salto" de cada camada.

## Pacotes `AgentPacket`

Definido em `AgentPacket.msg` e gerado em `AgentPacket_m.{h,cc}`:

| Campo | Significado |
| :--- | :--- |
| `srcAgent` | ID OMNeT++ do agente de **origem** |
| `destAgent` | ID OMNeT++ do agente de **destino final** |
| `payload` | O JSON ACL original |

`byteLength = payload.length()` — o tamanho "no fio" é o tamanho do JSON.

## Broadcast = N unicasts

Uma mensagem ACL com $R$ receivers vira **$R$ pacotes independentes**, cada um com sua rota. Em um *poll* da raiz a todos os medidores, o enlace da raiz para o primeiro salto carrega $R$ pacotes — a fila de 5 pacotes por porta pode estourar. É um comportamento intencional do modelo e uma fonte importante de `packets_dropped`.

## Limitações

* **Estático:** a tabela é calculada uma vez, na inicialização; não reage a falhas.
* **Sem custo por tecnologia:** um caminho de 2 saltos por 2G é preferido a um de 3 saltos por fibra.
* **Caminhos alternativos** (anel, redundância CCO↔2 subestações) só são usados se forem os mais curtos.

---

## Veja também

* **Anterior:** [Física de rede](fisica-de-rede.md) · **Próximo:** [Topologias e Smart Grids](topologias-smart-grid.md)
* **Referência:** [Módulos OMNeT++](../reference/modulos-omnet.md)
