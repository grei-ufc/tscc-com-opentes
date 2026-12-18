# API Python — Mosaik (`mosaik-dir/`)

Documentação gerada automaticamente (`mkdocstrings`) a partir dos *docstrings* e do código-fonte. Visão conceitual: [Sincronismo lock-step](../explanation/sincronismo-lockstep.md).

## Resumo

| Módulo | Papel |
| :--- | :--- |
| `scenario` | Lê o ambiente, gera topologia/`.ned`/JSONs, cria entidades, conecta, roda `world.run(until=20)` e despacha os gráficos |
| `omnet_wrapper` | Simulador Mosaik **time-based** `OmnetAdapter` (cliente ZMQ REQ) |
| `collector` | Simulador Mosaik **event-based** `Coletor` → `results.csv` |

### `sim_config` do `scenario.py`

```python
sim_config = {
    'OmnetSim':   {'python': 'omnet_wrapper:OmnetAdapter'},
    'ColetorSim': {'python': 'collector:Coletor'},
    'PadeSim':    {'connect': 'pade:5678'},
}
```

### Funções de montagem

| Função | Topologia |
| :--- | :--- |
| `_montar_central_periferico` | `estrela` e `malha` |
| `_montar_anel` | `anel` |
| `_montar_arvore` | `arvore` |
| `_montar_hibrida` | `hibrida` |
| `_conectar_agentes_mosaik` | Cria PADE+OMNeT++ por nó e as 3 conexões |
| `_persistir_mapa_e_config` | `posicoes.json`, `config.json`, `links.json` |
| `gerar_topologia_ned` | Escreve `DynamicNetwork.ned` |
| `gerar_links_estrela/malha/anel` | Geram a lista de enlaces |
| `_calcular_malha_parcial` | RF mesh: *k* vizinhos (≤ 60 m) + conectividade tipo Kruskal |

## `scenario`

::: scenario

## `omnet_wrapper`

::: omnet_wrapper

## `collector`

::: collector

---

## Veja também

* 📖 [Protocolo ZeroMQ](protocolo-zmq.md) · [Variáveis de ambiente](variaveis-ambiente.md)
