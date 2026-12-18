# Tutorial 3: Lendo os Dashboards

Depois de uma simulação, o `scenario.py` chama automaticamente o script de plotagem da topologia. Neste tutorial você aprende **quais arquivos** são gerados, **o que cada painel mostra** e **como os números são calculados** — para não tirar conclusões erradas.

## Passo 1: Identificar os arquivos gerados

Tudo é salvo em `mosaik-dir/`. Os scripts atuais geram **SVG** (vetorial, texto editável):

| Topologia | Script | Arquivos |
| :--- | :--- | :--- |
| `estrela` | `plot_results_star.py` | `grafico_trafego_Geral.svg`, `grafico_trafego_<Tec>.svg`, `grafico_trafego_Geral_<painel>_<Topologia>.svg` |
| `anel` | `plot_results_anel.py` | idem + `grafico_trafego_Anel.svg` (visão por agente-roteador) |
| `arvore` | `plot_results_arvore.py` | idem + `grafico_trafego_Arvore.svg` (visão por camada) |
| `hibrida` | `plot_results_hibrida.py` | idem + visão por camada da híbrida |


`<Tec>` ∈ {`Cabeada`, `5G`, `Wireless`, `4G`, `2G`, `Fibra`, `3G`, `RF Mesh`, `PLC`} — **apenas as tecnologias realmente presentes** em `links.json`.

## Passo 2: Entender a origem dos dados

Os dashboards leem três artefatos do OMNeT++ e um CSV do Mosaik:

```mermaid
flowchart LR
    L["links.json<br/>(enlace → tecnologia)"] --> P["plot_results_*.py"]
    POS["posicoes.json<br/>(x, y, camada)"] --> P
    C["config.json<br/>(parâmetros)"] --> P
    R["results.csv<br/>(Tempo, Origem, Atributo, Valor)"] --> P
    P --> S["grafico_*.svg"]
```

`results.csv` é *long format*: uma linha por (passo, nó, atributo). `Origem` tem prefixo `OmnetSim-0.` + id do nó. Os scripts fazem `pivot_table` para ter uma linha por (Tempo, Nó).

## Passo 3: Ler os painéis

Cada dashboard "executivo" tem cerca de seis visões:

| Painel | O que mostra | Como interpretar |
| :--- | :--- | :--- |
| **Latência** | Latência média (ms) ao longo do tempo, por tecnologia ou camada | Tende a ser alta em 2G/Celular2G e baixa em cabeada/fibra |
| **Payload** | Tamanho médio das mensagens (bytes) por tecnologia | Mensagens ACL serializadas têm algumas centenas de bytes |
| **Jitter** | Distribuição de $|\Delta\text{latência}|$ entre pacotes consecutivos da mesma origem | Enlaces estocásticos (2G) têm cauda longa |
| **PDR** | *Packet Delivery Ratio* — entregues vs. descartados | Perdas por PER, BER espacial e overflow |
| **Tabela** | Resumo numérico por tecnologia/camada | Para o texto do artigo |
| **Mapa** | Posição dos nós e enlaces, coloridos pela tecnologia; *heatmap* de latência média por nó | Identifica regiões problemáticas |

Cada painel também é salvo **isolado** como `grafico_trafego_Geral_<painel>_<Topologia>.svg` (com o nome da topologia no título), pronto para figuras de artigo. Na interface Streamlit eles ganham rótulos como *Heatmap de latência (mapa)*, *Latência temporal*, *Payload médio por tecnologia*, *Taxa de entrega global (PDR)* e *Distribuição de jitter*.

## Passo 4: Entender como a tecnologia é atribuída a cada amostra

* **Estrela / anel:** a tecnologia de uma mensagem é a do **enlace** entre remetente e receptor (`links.json`).
* **Árvore / híbrida (multi-salto):** o remetente da mensagem é a **origem**, não o vizinho. Os scripts atribuem a tecnologia do **último salto** — o enlace por onde o pacote chegou ao receptor — por busca no grafo de enlaces (`_tech_ultimo_salto`).

!!! tip "Contadores são cumulativos"
    `packets_sent/received/dropped/forwarded` crescem a cada passo. Os dashboards usam o **máximo** de cada nó e **somam entre nós**. Não some todos os passos — você contaria várias vezes.

!!! info "PDR por salto (árvore/híbrida)"
    "Entrega por salto" de uma camada = (recebidos + encaminhados) / (recebidos + encaminhados + descartados) nos nós da camada. Não é igual à probabilidade de entrega fim-a-fim.

## Passo 5: Conferir a "conservação de tráfego"

Uma checagem útil: o total que **entra** na rede deve ser igual ao que **sai**:

$$
\sum \text{sent} \;=\; \sum \text{received} \;+\; \sum \text{dropped}_{\text{(perda/overflow/sem rota)}} \;+\; \text{em trânsito ao final}
$$

(Nas topologias multi-salto, $\text{forwarded}$ conta o mesmo pacote em vários nós intermediários e **não** entra nessa soma.) Veja o `results.csv` com pandas:

```python
import pandas as pd
df = pd.read_csv("mosaik-dir/results.csv")
ultimo = df[(df.Tempo == df.Tempo.max()) & df.Atributo.isin(
    ["packets_sent", "packets_received", "packets_dropped"])]
print(ultimo.pivot_table(index="Origem", columns="Atributo", values="Valor", aggfunc="first"))
```

---

## Próximos passos

* **Continue:** [Tutorial 4: Redes Árvore e Híbrida](topologias-arvore-hibrida.md)
* **Referência:** [Artefatos gerados](../reference/artefatos-gerados.md) · [API dos dashboards](../reference/api-dashboards.md)
* **Guia:** [Exportar e editar os gráficos](../how-to/exportar-graficos.md)
