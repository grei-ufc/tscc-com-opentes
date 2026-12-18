# Tutorial 1: Sua Primeira Simulação pelo Streamlit

Neste tutorial você vai subir a interface web, configurar uma **rede em estrela** com 4 periféricos, disparar a co-simulação (três containers Docker) e ver os primeiros gráficos. Ao final você terá rodado PADE + OMNeT++ + Mosaik de ponta a ponta.

!!! note "Antes de começar"
    Você precisa de **Docker ≥ 24**, **Docker Compose ≥ 2.20** e **Python ≥ 3.10**. Se ainda não instalou, siga [Instalar os pré-requisitos](../how-to/instalar-prerequisitos.md). A primeira execução baixa imagens e compila o OMNeT++ — pode levar vários minutos.

## Passo 1: Obter o código

```bash
git clone https://github.com/grei-ufc/tscc-com-opentes.git
cd tscc-com-opentes
```

## Passo 2: Instalar as dependências da interface

A interface roda no **host** (não em container). Instale `streamlit` e `plotly`:

=== "Linux / macOS"

    ```bash
    python3 -m venv .venv
    source .venv/bin/activate
    pip install streamlit plotly
    ```

=== "Windows (PowerShell)"

    ```powershell
    python -m venv .venv
    .venv\Scripts\Activate.ps1
    pip install streamlit plotly
    ```

## Passo 3: Abrir a interface

```bash
streamlit run menu-streamlit.py
```

Abra `http://localhost:8501`. A página tem duas abas: **Configuração** e **Resultados**.

## Passo 4: Configurar a simulação

Na aba **Configuração**:

1. **Topologia:** escolha **Estrela**.
2. **Dimensionamento:** informe **4** periféricos. A legenda mostra `Total: 5 (1 central + 4 periféricos)`.
3. **Tecnologias de enlace:** mantenha as cinco marcadas (Cabeada, 5G, Wireless, 4G, 2G). Elas serão distribuídas **ciclicamente** pelos 4 enlaces: Cabeada, 5G, Wireless e 4G.
4. Observe o **preview** da topologia (mapa interativo em Plotly) com cores por tecnologia.

!!! tip "Tecnologia por agente (opcional)"
    Para fixar a tecnologia de cada periférico manualmente, veja [Escolher a tecnologia de cada enlace](../how-to/tecnologia-por-enlace.md).

## Passo 5: Iniciar

Clique em **Iniciar simulação**. A interface:

1. remove os gráficos `grafico_*` de rodadas anteriores (o `DynamicNetwork.ned` antigo é removido pelo próprio container `omnet_sim` ao iniciar);
2. exporta as variáveis de ambiente (`TOPOLOGY=estrela`, `NUM_PERIFERICOS=4`, `TIPOS_REDE=…`);
3. executa em segundo plano `docker compose up --build --abort-on-container-exit --exit-code-from mosaik_master`;
4. exibe o terminal ao vivo (log do `docker compose`).

Procure no log, nesta ordem:

```text
Aguardando DynamicNetwork.ned...
Rede encontrada! Iniciando simulacao...
[MOSAIK] OMNeT++ respondeu em tcp://omnet_sim:5555 (após … s).
[MOSAIK] ---> STEP t=0: …
…
Gerando gráficos da simulação...
Salvo: grafico_trafego_<…>.svg
```

Quando o `mosaik_master` termina, o `--abort-on-container-exit` derruba os demais containers.

!!! info "Pode fechar a aba do navegador"
    A execução roda em segundo plano, desacoplada do ciclo de re-execução do Streamlit: trocar de aba ou recarregar a página **não** interrompe o `docker compose`.

## Passo 6: Ver os resultados

Abra a aba **Resultados**. Você verá o status da execução e os gráficos `grafico_*.svg` que existirem em `mosaik-dir/`. Para entender cada painel, siga o [Tutorial 3: Lendo os dashboards](lendo-os-dashboards.md).

## Passo 7: Encerrar

Use o botão **Parar / limpar containers** da interface ou, no terminal:

```bash
docker compose down
```

## O que acabou de acontecer?

```mermaid
flowchart LR
    A["Streamlit<br/>(env vars)"] --> B["docker compose up"]
    B --> C["scenario.py<br/>gera .ned + JSONs"]
    C --> D["OMNeT++ compila e roda"]
    D --> E["20 passos lock-step<br/>PADE ⇄ Mosaik ⇄ OMNeT++"]
    E --> F["results.csv"]
    F --> G["plot_results_star.py<br/>grafico_*.svg"]
```

---

## Próximos passos

* **Continue:** [Tutorial 2: Simulação pelo terminal (CLI)](simulacao-via-terminal.md) ou [Tutorial 3: Lendo os dashboards](lendo-os-dashboards.md)
* **Entenda:** [Visão geral e arquitetura](../explanation/visao-geral.md)
* **Algo falhou?** [Depurar a co-simulação](../how-to/depurar-cosimulacao.md) · [FAQ](../reference/solucao-problemas.md)
