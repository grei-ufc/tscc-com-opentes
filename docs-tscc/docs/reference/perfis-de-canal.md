# Perfis de Canal (`Profiles.ned`)

Todos estendem `ned.DatarateChannel`. `per` é a probabilidade de um pacote ser marcado com erro (`hasBitError()`).

## Canais para estrela, malha e anel (`TIPOS_REDE`)

| Nome NED | Rótulo | `datarate` | `delay` | `per` |
| :--- | :--- | :--- | :--- | :--- |
| `Link_Wired` | Cabeada | 1 Gbps | 1 ms | 0 |
| `Link_5G` | 5G | 500 Mbps | `truncnormal(5ms, 1ms)` | 0,00001 (0,001 %) |
| `Link_Wireless` | Wireless | 300 Mbps | `truncnormal(2ms, 0.5ms)` | 0,001 (0,1 %) |
| `Link_4G` | 4G | 50 Mbps | `truncnormal(35ms, 8ms)` | 0,005 (0,5 %) |
| `Link_2G` | 2G | 250 kbps | `exponential(200ms)` | 0,15 (15 %) |

## Canais para árvore e híbrida

| Nome NED | Uso | `datarate` | `delay` | `per` |
| :--- | :--- | :--- | :--- | :--- |
| `Fibra` | Backbone IEC 61850 (CCO↔sub, sub↔sub; raiz↔sub) | 1 Gbps | 0,05 ms | 0 |
| `Celular2G` | Backhaul sub→con | 100 kbps | 500 ms | 0,02 |
| `Celular3G` | idem | 2 Mbps | 150 ms | 0,01 |
| `Celular4G` | idem | 50 Mbps | 50 ms | 0,005 |
| `Celular5G` | idem | 200 Mbps | 10 ms | 0,001 |
| `RFMesh` | Cluster de medidores (Wi-SUN / IEEE 802.15.4g) | 150 kbps | 20 ms | 0,03 |
| `PLC` | Última milha na árvore (PLC banda estreita) | 100 kbps | 30 ms | 0,02 |

Mapeamento de `CELULAR_ARVORE` / `CELULAR_HIBRIDA`: `2g→Celular2G`, `3g→Celular3G`, `4g→Celular4G`, `5g→Celular5G`.

## Canal por camada

```mermaid
flowchart LR
    subgraph Árvore
        R1["raiz"] -- Fibra --> S1["sub"] -- "Celular2G–5G" --> C1["con"] -- PLC --> M1["med"]
    end
    subgraph Híbrida
        CC["cco"] -- Fibra --> S2["sub (anel Fibra)"] -- "Celular2G–5G" --> C2["con"] -. RFMesh .- M2["med (malha parcial)"]
    end
```

## Efeitos adicionais aplicados em C++

Sobre o canal do NED, o `AgentNode.cc` soma:

* **Propagação** por distância (5 ns/m em `Fibra`/`Wired`; 50 µs/m nos demais);
* **Jitter** até +25 % (se atraso-base > 1,5 ms);
* **Perda espacial** 1,5 % / 100 m (desligada em `Fibra`/`Wired`).

Detalhes: [Física de rede](../explanation/fisica-de-rede.md).

## Tempo de transmissão

$$
t_{tx} = \frac{8\cdot\text{bytes}}{\text{datarate}}
$$

Para uma mensagem de 400 bytes: 3,2 µs em 1 Gbps; 12,8 ms em 250 kbps (2G); 32 ms em 100 kbps (Celular2G/PLC).

## Inconsistência de rótulos nos menus

`menu.py` e `menu-streamlit.py` descrevem **Wireless** como `100 Mbps · ~15 ms · 3 % perda`. O NED define **300 Mbps · ~2 ms · 0,1 %**. A simulação usa o NED. Veja [Discrepâncias conhecidas](discrepancias-conhecidas.md).

---

## Veja também

* 🛠️ **Guia:** [Adicionar um perfil de canal](../how-to/adicionar-perfil-de-canal.md)
* 💡 **Conceito:** [Física de rede](../explanation/fisica-de-rede.md)
