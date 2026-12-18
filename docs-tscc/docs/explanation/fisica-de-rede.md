# Física de Rede no OMNeT++

O módulo `AgentNode.cc` é o coração da "realidade" da simulação. Este texto explica **cada efeito físico modelado**, de onde vem cada número e quais simplificações foram adotadas. Os parâmetros por tecnologia estão em [Perfis de canal](../reference/perfis-de-canal.md).

## Visão do caminho de um pacote

```mermaid
flowchart TD
    IN["val_in injetado<br/>(JSON ACL)"] --> PARSE["processInjectedData()<br/>separa por ‹|||›, lê receivers"]
    PARSE --> MAP["mapPadeToOmnet() → destId"]
    MAP --> RT{"destId na<br/>routingTable?"}
    RT -- não --> DISC1["ignorado<br/>(sem rota)"]
    RT -- sim --> TX["transmitPacket(porta do próximo salto)"]
    TX --> BUSY{"canal ocupado<br/>ou fila não vazia?"}
    BUSY -- não --> SEND["send() com delay = base + ruído"]
    BUSY -- sim --> Q{"fila ≥ 5?"}
    Q -- sim --> DROP1["descarta<br/>packets_dropped++ (overflow)"]
    Q -- não --> ENQ["enfileira"]
    SEND --> RX["handleMessage() no vizinho"]
    RX --> LOSS{"hasBitError()<br/>ou sorteio &lt; pDrop?"}
    LOSS -- sim --> DROP2["descarta<br/>packets_dropped++"]
    LOSS -- não --> DEST{"sou o destino?"}
    DEST -- não --> FWD["packets_forwarded++<br/>transmitPacket(próximo salto)"]
    DEST -- sim --> DELIV["packets_received++<br/>latência, jitter, val_out"]
```

## 1. Atraso de propagação por distância

Cada nó tem coordenadas `xPos`, `yPos` (metros, plano cartesiano). Na inicialização, para cada porta o nó calcula a distância euclidiana $d$ até o vizinho do outro lado do enlace e **soma** ao atraso nominal do canal:

$$
\text{baseDelay}_p = \text{delay}_{\text{canal}} + d \cdot k,\qquad
k=\begin{cases}5\times10^{-9}\ \text{s/m} & \text{meio guiado (Fibra/Cabeada)}\\ 5\times10^{-5}\ \text{s/m} & \text{demais meios}\end{cases}
$$

* **Meio guiado:** um canal cujo tipo contém `Fibra` ou `Wired` no nome. Usa ~5 ns/m (velocidade de propagação ≈ 2·10⁸ m/s).
* **Demais meios** usam 50 µs/m: um modelo **didático** (muito maior que a luz no ar) que faz a distância importar nas escalas de 100–1000 m dos cenários.

## 2. Jitter dinâmico

Em **cada transmissão**, o atraso efetivo do canal é reescrito:

$$
\text{delay}_{\text{tx}} = \max\!\big(0{,}1\ \text{ms},\ \text{baseDelay} + U(0,1)\cdot 0{,}25\cdot\text{baseDelay}\big)\quad\text{se baseDelay} > 1{,}5\ \text{ms}
$$

Para `baseDelay ≤ 1,5 ms` (cabeada, curtas distâncias) não há ruído. O jitter é, portanto, **até +25 %** sobre o atraso base, por pacote.

!!! note "Sobre `truncnormal` e `exponential` no NED"
    `Profiles.ned` declara atrasos estocásticos (`truncnormal(5ms, 1ms)`, `exponential(200ms)`). No `ned.DatarateChannel` do OMNeT++ esses parâmetros são avaliados **na criação do canal**, então cada enlace recebe um valor-base sorteado; o C++ então soma a distância e o ruído por pacote. Os canais da árvore/híbrida (`Fibra`, `Celular*`, `RFMesh`, `PLC`) têm atraso **fixo**.

## 3. Perda de pacotes

A perda é avaliada **por salto, no receptor**, combinando duas fontes:

1. **PER nativo do canal** — `pkt->hasBitError()`: o `DatarateChannel` marca o pacote com erro conforme o parâmetro `per` do perfil.
2. **Atenuação espacial (BER)** — função da distância do salto anterior e do tamanho do pacote:

$$
p_{\text{base}} = \frac{d}{100}\cdot 0{,}015
\qquad
p_{\text{drop}} = \min\!\Big(0{,}99,\; p_{\text{base}}\cdot\max\!\big(1,\tfrac{\text{bytes}}{15000}\big)\Big)
$$

Ou seja, ≈ **1,5 % a cada 100 m**, escalado linearmente quando o *payload* excede 15 000 bytes. Em **meios guiados** $p_{\text{base}}=0$: só vale o PER do canal.

O pacote é descartado se `hasBitError()` **ou** `U(0,1) < p_drop`. A contagem vai para `packets_dropped` do nó **receptor** (o que perdeu).


## 4. Fila finita e *buffer overflow*

Cada porta de saída tem uma `cPacketQueue`. Em `transmitPacket()`:

* canal livre **e** fila vazia → envia imediatamente e agenda `endTx` para o fim da transmissão;
* senão, se a fila tem **≥ 5 pacotes** → **descarta** (`packets_dropped++`);
* senão → enfileira. A cada `endTx` o próximo pacote da fila é enviado.

A taxa do canal (`datarate`) define o tempo de transmissão ($\text{bytes}\cdot 8/\text{datarate}$) e, portanto, **quão rápido a fila enche**. Em canais lentos (2G a 250 kbps, Celular2G a 100 kbps) uma rajada de *broadcast* provoca overflow.

!!! warning "Contagem de `packets_sent`"
    `packets_sent` é incrementado em `processInjectedData()` **logo após** `transmitPacket()`, inclusive quando o pacote foi descartado por overflow. Portanto `sent` representa *pacotes que o agente tentou enviar*, não os efetivamente colocados no fio.

## 5. Latência e jitter medidos

No destino final (`destId == myAgentId`):

$$
\text{latência} = \text{simTime()} - \text{pkt->getCreationTime()},\qquad
\text{jitter}_{s} = |\text{latência}_{n} - \text{latência}_{n-1}|_{\text{mesma origem } s}
$$

* A latência é **fim-a-fim** (soma de todos os saltos, filas e transmissões), pois o `AgentPacket` é criado na origem e reencaminhado sem recriação.
* O jitter só existe a partir do **segundo** pacote da mesma origem naquele destino (o primeiro vale 0).
* Os valores de cada passo são concatenados em `latencies_out`, `packet_sizes_out` e `jitters_out` (separados por `|||`) e **zerados** pelo `MosaikBridge` após a leitura.

## 6. Métricas acumuladas por nó

| Parâmetro NED | Incrementa quando… |
| :--- | :--- |
| `packets_sent` | o agente local injeta uma mensagem (um por destinatário) |
| `packets_received` | o pacote chega ao destino final e é aceito |
| `packets_forwarded` | pacote de passagem é aceito e reencaminhado |
| `packets_dropped` | overflow, perda no receptor, ou **sem rota** para o destino |

São contadores **cumulativos** (nunca zerados). Os dashboards, por isso, usam o **máximo** por nó e **somam** entre nós.

## 7. Aleatoriedade

O gerador é um `std::mt19937`:

* com `RANDOM_SEED` definido no ambiente do processo OMNeT++: semente = `RANDOM_SEED + getId()` (cada nó tem um fluxo distinto, porém reprodutível);
* sem `RANDOM_SEED`: `std::random_device` (entropia do hardware).

Veja [Reprodutibilidade](reprodutibilidade-cosim.md) para as ressalvas de uso no Docker.

## Simplificações conscientes

* Sem modelo de colisão/CSMA, handover, mobilidade ou potência de transmissão.
* Perda e atraso espaciais são **modelos empíricos simples**, não de propagação eletromagnética.
* Enlaces são **ponto-a-ponto**, **full-duplex** e sem *backpressure* além do limite de 5 pacotes.
* Roteamento **estático** e sem custo por tecnologia (veja [Roteamento multi-salto](roteamento-multi-salto.md)).

---

## Veja também

* **Anterior:** [Camada cognitiva](camada-cognitiva-pade.md) · **Próximo:** [Roteamento multi-salto](roteamento-multi-salto.md)
* **Referência:** [Perfis de canal](../reference/perfis-de-canal.md) · [Módulos OMNeT++](../reference/modulos-omnet.md)
* **Guia:** [Ajustar o modelo físico (C++)](../how-to/ajustar-modelo-fisico.md)
