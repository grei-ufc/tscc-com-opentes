# Interfaces de Operação (CLI e Streamlit)

Ambas montam as mesmas variáveis de ambiente e executam:

```bash
docker compose up --build --abort-on-container-exit --exit-code-from mosaik_master
```

(a CLI acrescenta `--force-recreate`).

## `menu.py` (CLI)

| Comando | Efeito |
| :--- | :--- |
| `python3 menu.py` | Assistente interativo (topologia → dimensionamento → tecnologias → confirmação) |
| `python3 menu.py --parar` | `docker compose down` |

* Só biblioteca padrão; cores ANSI quando o terminal suporta.
* Topologias oferecidas: **estrela, anel, árvore, híbrida** (a malha não é oferecida).
* Limites: máx. **500** nós; anel ≥ 3 agentes; híbrida: subestações 2–20, concentradores 1–20, medidores 1–50, semente 0–999999.
* Pool de tecnologias: 5 canais `Link_*`; ENTER = todos; atribuição por agente opcional.
* Antes de executar remove `DynamicNetwork.ned` e `grafico_*.svg|png`.

## `menu-streamlit.py` (Web)

`streamlit run menu-streamlit.py` → `http://localhost:8501`.

| Elemento | Descrição |
| :--- | :--- |
| Aba **Configuração** | Topologia, dimensionamento, pool de tecnologias, atribuição por agente (até 20 visíveis), preview interativo (Plotly) |
| Aba **Resultados** | Status da execução, terminal ao vivo e galeria de `grafico_*.svg` |
| **Iniciar simulação** | Executa o `docker compose` em segundo plano (`subprocess.Popen` desacoplado) |
| **Parar / limpar containers** | `docker compose down` |

Detalhes:

* O estado da execução é mantido de forma **independente do ciclo de re-execução** do Streamlit.
* Mapas do preview: cores por tecnologia (`CORES_REDE`) e ícones de `images/`.
* Os gráficos `grafico_*.svg` são exibidos com rótulos amigáveis (ex.: *Heatmap de latência (mapa)*, *Latência temporal*, *Payload médio por tecnologia*, *Taxa de entrega global (PDR)*, *Distribuição de jitter*).

## Variáveis que cada interface define

| Topologia | Variáveis exportadas |
| :--- | :--- |
| Estrela / anel | `TOPOLOGY`, `NUM_PERIFERICOS`, `TIPOS_REDE` |
| Árvore | `TOPOLOGY`, `NUM_PERIFERICOS` (= total − 1), `ARVORE_FANOUT`, `CELULAR_ARVORE` |
| Híbrida | `TOPOLOGY`, `NUM_PERIFERICOS`, `SUBESTACOES`, `CONCENTRADORES`, `MEDIDORES_CLUSTER`, `CELULAR_HIBRIDA`, `SEMENTE_HIBRIDA` |

## Rótulos de tecnologias nos menus

| Chave | Rótulo | Descrição mostrada |
| :--- | :--- | :--- |
| `Link_Wired` | Cabeada | 1 Gbps · 1 ms · 0 % |
| `Link_5G` | 5G | 500 Mbps · ~5 ms |
| `Link_Wireless` | Wireless | **100 Mbps · ~15 ms · 3 %** (diverge do NED) |
| `Link_4G` | 4G | 50 Mbps · ~35 ms |
| `Link_2G` | 2G | 250 kbps · ~200 ms |

---

## Veja também

* 🎓 [Tutorial 1](../tutorials/primeira-simulacao-streamlit.md) · [Tutorial 2](../tutorials/simulacao-via-terminal.md)
* 📖 [Variáveis de ambiente](variaveis-ambiente.md)
