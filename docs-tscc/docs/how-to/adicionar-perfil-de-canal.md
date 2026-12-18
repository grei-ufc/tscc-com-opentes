# Como Adicionar um Perfil de Canal

Exemplo: criar um canal **LoRaWAN** (baixa taxa, alto atraso, perda moderada) e usá-lo nas topologias estrela/anel.

## Problema

Você precisa de uma tecnologia de comunicação que não existe em `Profiles.ned`.

## Solução

### Passo 1: Declarar o canal no NED

Em `omnet-dir/Profiles.ned`:

```ned title="omnet-dir/Profiles.ned"
// 13. LoRaWAN: longo alcance, taxa muito baixa
channel Link_LoRa extends ned.DatarateChannel {
    delay = 120ms;
    datarate = 5kbps;
    per = 0.05;               // 5 % de perda de pacote
}
```

!!! tip "Atrasos estocásticos"
    Use `truncnormal(média, desvio)` ou `exponential(média)` como em `Link_5G` / `Link_2G`. O valor é avaliado na criação do canal; o jitter por pacote é somado no C++ (+0–25 %).

### Passo 2: Usar o novo tipo

```bash
TOPOLOGY=estrela NUM_PERIFERICOS=6 TIPOS_REDE=Link_LoRa,Link_Wired \
docker compose up --build --force-recreate --abort-on-container-exit --exit-code-from mosaik_master
```

O `scenario.py` escreve `{origem}.port++ <--> Link_LoRa <--> {destino}.port++;` no `DynamicNetwork.ned` — qualquer nome de canal válido funciona.

### Passo 3: Fazer os dashboards reconhecerem o canal

Os plotadores traduzem nomes NED para rótulos legíveis e cores. Para as topologias **árvore/híbrida** (`plot_results_arvore.py`, `plot_results_hibrida.py`):

```python
NED_PARA_LABEL = { …, 'Link_LoRa': 'LoRa' }
_COR_TECH      = { …, 'LoRa': '#e377c2' }
```

Tecnologias sem cor definida usam uma `_PALETA_RESERVA`. Em `plot_results_star.py`/`plot_results_anel.py` as tecnologias vêm de uma lista fixa de rótulos (Cabeada, 5G, Wireless, 4G, 2G): inclua o novo rótulo e o mapeamento `Link_LoRa → LoRa` onde o script constrói o mapa nó→tecnologia (`_construir_mapa_no_rede`, `_build_link_map`).

### Passo 4: (Opcional) Expor no menu

Em `menu-streamlit.py` e `menu.py` acrescente em `REDES`:

```python
"Link_LoRa": ("LoRa", "5 kbps · 120ms · 5% perda"),   # Streamlit
"6": ("Link_LoRa", "LoRa", "5 kbps | delay 120 ms | 5 % perda"),   # CLI
```

e uma cor em `CORES_REDE` (Streamlit).

### Passo 5: Meio guiado?

Se o canal for um **cabo/fibra**, inclua `Fibra` ou `Wired` no **nome** do canal (ex.: `Link_WiredCobre`). O `AgentNode::isGuidedMedium()` identifica meio guiado por esse trecho do nome e então: usa 5 ns/m de propagação e **desliga** a perda espacial por distância.

## Verificação

1. `docker compose logs omnet_sim` não mostra erro de carga da rede.
2. No gráfico por tecnologia aparece o novo rótulo e a latência média é coerente com $\approx 120\,\text{ms}$ + propagação.

---

## Guias Relacionados

* 📖 **Referência:** [Perfis de canal](../reference/perfis-de-canal.md)
* 💡 **Conceito:** [Física de rede no OMNeT++](../explanation/fisica-de-rede.md)
