# Artefatos Gerados (JSON / CSV / SVG / NED)

## `omnet-dir/posicoes.json`

Lista de nós (escrita por `_persistir_mapa_e_config`):

```json
[
  {"id": "agente_1", "x": 850.0, "y": 500.0},
  {"id": "med0_1_2", "x": 123.4, "y": -56.7, "tipo": "Medidor", "camada": "medidor"}
]
```

| Campo | Descrição |
| :--- | :--- |
| `id` | Identificador do nó (= `localname` PADE = nome do submódulo NED) |
| `x`, `y` | Posição em metros |
| `tipo`, `camada` | Presentes em árvore/híbrida (papel do nó) |

## `omnet-dir/links.json`

Lista de enlaces da **rodada atual** (apagado se a topologia não define enlaces):

```json
[{"origem": "agente_1", "destino": "agente_2", "tipo": "Link_Wired"}]
```

## `omnet-dir/config.json`

```json
{
  "topologia": "anel",
  "num_perifericos": 5,
  "tipos_rede": ["Link_Wired", "Link_5G"]
}
```

Árvore/híbrida acrescentam metadados extras (`fanout`, `subestacoes`, `semente`, … conforme `extra_config` de cada `_montar_*`).

## `omnet-dir/DynamicNetwork.ned`

Rede completa gerada por `gerar_topologia_ned`:

```ned
network DynamicNetwork
{
    submodules:
        mosaikBridge: MosaikBridge;
        agente_1: AgentNode { xPos = 850.0; yPos = 500.0; }
        …
    connections:
        agente_1.port++ <--> Link_Wired <--> agente_2.port++;
}
```

Importa `Profiles.ned` e usa `AgentNode`/`MosaikBridge` de `AgentNode.ned`/`Network.ned`.

## `mosaik-dir/results.csv`

Formato **longo**, uma linha por (passo, nó, atributo), escrito pelo `Coletor`:

| Coluna | Exemplo |
| :--- | :--- |
| `Tempo` | `3` |
| `Origem` | `OmnetSim-0.agente_2` |
| `Atributo` | `latencies_out` |
| `Valor` | `0.0123\|\|\|0.0098` |

Atributos coletados: `status`, `packets_sent`, `packets_received`, `packets_dropped`, `packets_forwarded`, `packet_sizes_out`, `latencies_out`, `jitters_out`, `val_out`.

!!! tip "Lendo no pandas"
    ```python
    df = pd.read_csv("mosaik-dir/results.csv")
    wide = df.pivot_table(index=["Tempo", "Origem"], columns="Atributo",
                          values="Valor", aggfunc="first")
    ```
    Colunas de lista (`*_out`) vêm como texto com `|||`; separe com `str.split("|||")`.

## `mosaik-dir/grafico_*.svg`

Veja [Tutorial 3](../tutorials/lendo-os-dashboards.md) e [API dos dashboards](api-dashboards.md).

## `pade-dir/pade_agents/logs/*.csv`

Logs internos do PADE (eventos, mensagens, agentes, sessões). São do **plano de controle** do PADE; não incluem a rede simulada.

---

## Veja também

* 📖 [Estrutura de arquivos](estrutura-arquivos.md) · [Protocolo ZeroMQ](protocolo-zmq.md)
