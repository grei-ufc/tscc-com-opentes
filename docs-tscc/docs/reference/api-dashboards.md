# API Python — Dashboards (`plot_results_*.py`)

Cada topologia tem seu script; todos expõem `gerar_graficos()` e leem `results.csv` do diretório corrente.

| Script | Topologia | Saída | Particularidade |
| :--- | :--- | :--- | :--- |
| `plot_results_star.py` | estrela (e fallback malha) | SVG | tecnologia = enlace remetente→receptor |
| `plot_results_anel.py` | anel | SVG | visão por agente-roteador, mapa em círculo |
| `plot_results_arvore.py` | árvore | SVG | tecnologia do **último salto**; visão por papel |
| `plot_results_hibrida.py` | híbrida | SVG | idem, com RF mesh |
| `plot_results_malha.py` | malha | PNG (300 dpi) | **não** despachado automaticamente |

## Fontes de dados

| Fonte | Busca em |
| :--- | :--- |
| `results.csv` | diretório corrente |
| `posicoes.json`, `links.json`, `config.json` | `$OMNET_DIR`, `/omnet-dir/`, `../omnet-dir/`, diretório corrente |

## Funções comuns

| Função | Papel |
| :--- | :--- |
| `_path(nome)` | Localiza um arquivo de dados |
| `carregar()` | Carrega CSV e JSONs (árvore/híbrida/anel) |
| `extrair_remetente(msg_str)` | Extrai `sender` do JSON ACL |
| `_exportar_paineis_separados(fig, paineis, prefixo, pad_px)` | Salva cada painel como SVG isolado |
| `_tech_ultimo_salto(adj, receptor, remetente, cache)` | Tecnologia do último enlace do caminho (multi-salto) |
| `_papel(nome)` | Papel do nó pelo prefixo (`raiz`, `sub`, `con`, `med`, `cco`) |
| `_desenhar_mapa(...)` | Mapa com enlaces coloridos e *heatmap* de latência |
| `_kpi`, `_barra_pdr`, `_tabela`, `_grade` | Componentes do painel executivo |

## Configuração de saída

```python
matplotlib.rcParams['svg.fonttype'] = 'none'   # texto editável
```

## `plot_results_arvore`

::: plot_results_arvore

---

## Veja também

* 🎓 [Lendo os dashboards](../tutorials/lendo-os-dashboards.md)
* 🛠️ [Exportar e editar os gráficos](../how-to/exportar-graficos.md)
