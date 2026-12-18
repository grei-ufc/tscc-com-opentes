# Tutorial 2: Simulação pelo Terminal (CLI)

O `menu.py` é a alternativa em **linha de comando** ao Streamlit: mesmas topologias, mesmos parâmetros, **sem navegador e sem dependências extras** (usa só a biblioteca padrão do Python). Ideal para servidores remotos, SSH e automação.

## Passo 1: Executar o menu

Na raiz do repositório:

```bash
python3 menu.py
```

Você verá o cabeçalho **Co-Simulação PADE + OMNeT++ + Mosaik — GREI-UFC · Configurador de Cenário (CLI)** e três blocos de perguntas.

## Passo 2: Escolher a topologia

```text
┌─ 1. TOPOLOGIA DE REDE ─────────────────────────────────┐
  [1] Estrela   1 agente central conectado a N periféricos.
  [2] Anel      Cada agente conectado apenas ao próximo, em ciclo fechado.
  [3] Árvore    Árvore radial IEC 61850: raiz → subestações → concentradores → medidores.
  [4] Híbrida   Backbone fibra (anel) + estrela celular + malha RF mesh por cluster.
└────────────────────────────────────────────────────────┘
Escolha [1-4]:
```

Digite `2` para o **anel**.

## Passo 3: Dimensionar

Para o anel, o mínimo é 3 agentes (máximo 500). Pressione **ENTER** para aceitar o padrão (5) ou digite outro valor. A semântica do número muda por topologia:

| Topologia | O número informado é… | Total de nós |
| :--- | :--- | :--- |
| Estrela | nº de **periféricos** | $N+1$ |
| Anel | nº **total** de agentes | $N$ |
| Árvore | derivado do fan-out | $1+\sum$ |
| Híbrida | derivado de subs/cons/meds | $1+S+SC+SCM$ |

## Passo 4: Pool de tecnologias (estrela e anel)

```text
  [1] Cabeada   1 Gbps   | delay 1 ms   |  0 %      perda
  [2] 5G        500 Mbps | delay ~5 ms  |  0,001 % perda
  [3] Wireless  …
  [4] 4G        …
  [5] 2G        …
Tecnologias [1-5]:
```

* **ENTER** seleciona as cinco.
* `1,2,4` seleciona Cabeada, 5G e 4G.
* Depois o menu pergunta *"Definir tecnologia por agente (opcional)? [s/N]"*. Responda `N` para a distribuição cíclica.

Na **árvore** e **híbrida** os canais são **fixos por camada** (Fibra / Celular / PLC ou RF mesh); só o celular (2g/3g/4g/5g) é escolhido.

## Passo 5: Conferir o resumo e confirmar

```text
┌─ RESUMO DA CONFIGURAÇÃO ───────────────────────────────┐
  Topologia           : Anel
  Agentes / Nós       : 5 agentes em ciclo
  Redes               : Cabeada, 5G, Wireless, 4G, 2G
└────────────────────────────────────────────────────────┘
Iniciar simulação? [s/n]:
```

Responda `s`. O menu então:

1. remove o `DynamicNetwork.ned` residual e `grafico_*.svg|png` antigos;
2. chama `docker compose up --build --force-recreate --abort-on-container-exit --exit-code-from mosaik_master` com as variáveis de ambiente;
3. ao final informa *"Co-simulação concluída com sucesso. Os gráficos foram salvos em `mosaik-dir/`"*.

## Passo 6: Parar os containers

```bash
python3 menu.py --parar
```

Equivale a `docker compose down`.

## Passo 7: Abrir os gráficos

Os arquivos ficam em `mosaik-dir/` (`grafico_trafego_Anel.svg`, `grafico_trafego_Geral.svg`, `grafico_trafego_<Tecnologia>.svg`). Abra no navegador ou em Inkscape. Interpretação: [Tutorial 3](lendo-os-dashboards.md).

---

## Próximos passos

* **Continue:** [Tutorial 3: Lendo os dashboards](lendo-os-dashboards.md)
* **Referência:** [Interfaces de operação (CLI e Streamlit)](../reference/interfaces-menu.md)
* **Sem menu nenhum?** [Executar com docker compose](../how-to/executar-docker-compose.md)
