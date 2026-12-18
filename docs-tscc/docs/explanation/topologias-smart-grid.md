# Topologias e Smart Grids

A plataforma suporta quatro topologias. Este texto explica **a motivação de cada uma**, como as posições e enlaces são gerados e o que esperar dos resultados. Parâmetros exatos: [Variáveis de ambiente](../reference/variaveis-ambiente.md).

## Resumo comparativo

| Topologia | `TOPOLOGY` | Script PADE | Nós | Enlaces | Roteamento |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Estrela | `estrela` | `pade_star.py` | $N+1$ | $N$ | 1 salto |
| Anel | `anel` | `pade_anel.py` | $N$ | $N$ (ciclo) | 1 salto (vizinhos) |
| Árvore radial | `arvore` | `pade_arvore.py` | $1+\sum\prod f$ | nós $-1$ | multi-salto |
| Híbrida | `hibrida` | `pade_hibrida.py` | $1+S+SC+SCM$ | variável | multi-salto |

## Estrela

Um **agente central** em $(500, 500)$ e $N$ periféricos em posições **aleatórias uniformes** no quadrado $[0,1000]^2$ (`random.uniform`, sem semente). Os tipos de enlace são atribuídos **ciclicamente** a partir de `TIPOS_REDE`: periférico $i$ usa `TIPOS_REDE[i mod len]`.

```mermaid
flowchart TB
    C(("Central")) --- P1["P1 · Wired"]
    C --- P2["P2 · 5G"]
    C --- P3["P3 · Wireless"]
    C --- P4["P4 · 4G"]
    C --- P5["P5 · 2G"]
```

Sendo uma topologia ideal para *polling* centralizado e SCADA simples. Cada periférico tem seu **próprio enlace** com a central (uma porta por periférico), então o *broadcast* de $N$ receivers gera $N$ pacotes por passo, cada um em sua porta.

## Anel bidirecional

$N$ agentes em um círculo de raio 350 centrado em $(500,500)$:

$$
x_i = 500 + 350\cos\!\left(\tfrac{2\pi i}{N}\right),\qquad y_i = 500 + 350\sin\!\left(\tfrac{2\pi i}{N}\right)
$$

O enlace $i$ liga `agente_i` a `agente_{(i+1) mod N}` com tipo `TIPOS_REDE[i mod len]`. Com $N=2$ gera **1** enlace. Cada agente PADE envia para **anterior e próximo**.

## Árvore radial (IEC 61850 / AMI)

Definida por **fan-out por nível** (`ARVORE_FANOUT="3,2,4"` ⇒ 3 subestações; 2 concentradores por subestação; 4 medidores por concentrador):

```mermaid
flowchart TB
    R(("raiz")) -- Fibra --> S1["sub1_0"]
    R -- Fibra --> S2["sub1_1"]
    S1 -- "Celular (4G)" --> C1["con2_0"]
    S1 -- "Celular (4G)" --> C2["con2_1"]
    C1 -- PLC --> M1["med3_0"]
    C1 -- PLC --> M2["med3_1"]
    C2 -- PLC --> M3["med3_4"]
```

* **Canais por nível:** raiz→sub = `Fibra`; sub→con = `Celular2G/3G/4G/5G` (escolha do usuário); níveis seguintes = `PLC`.
* **Total de nós:** $1 + f_1 + f_1f_2 + f_1f_2f_3$ (ex.: $3,2,4$ ⇒ $1+3+6+24=34$).
* **Nomes:** `sub{d}_{i}`, `con{d}_{i}`, `med{d}_{i}` onde $d$ é o nível (1-based) e $i$ o índice *dentro do nível*; níveis além do 3º reutilizam o prefixo `med`.
* **Posições:** raiz em $(500,150)$; cada nível $d$ em $y=150+280d$ com $x$ equidistribuído.

## Híbrida (CCO → fibra → celular → RF mesh)

Modela uma rede AMI realista com **três tecnologias em camadas**:

```mermaid
flowchart TB
    CCO(("cco")) -- Fibra --> S0["sub0"]
    CCO -- Fibra --> S1["sub1"]
    S0 -- Fibra --- S1
    S1 -- Fibra --- S2["sub2"]
    S2 -- Fibra --- S0
    S0 -- Celular --> K0["con0_0"]
    K0 -. "RF Mesh (malha parcial)" .- M0["med0_0_0"]
    K0 -.- M1["med0_0_1"]
    M0 -.- M1
```

1. **Anel de subestações (Fibra):** $S$ subestações em círculo de raio 2 500 m centrado na origem; `cco` em $(0,0)$ conectado às **duas primeiras** subestações (redundância).
2. **Estrela celular:** cada subestação tem $C$ concentradores sorteados em um **disco de raio 700 m** em torno dela.
3. **Cluster RF mesh:** cada concentrador forma, com seus $M$ medidores (disco de **150 m**), uma **malha parcial**: cada nó liga-se aos até 4 vizinhos mais próximos **dentro de 60 m**, e depois um passo estilo **Kruskal** adiciona as arestas mais curtas necessárias para garantir **conectividade** do cluster.

Total de nós: $1 + S + SC + SCM$ (limite de 500 nos menus).

!!! info "Semente"
    As posições aleatórias vêm de `random.Random(SEMENTE_HIBRIDA)` e **precisam** ser idênticas no `scenario.py` e no `pade_hibrida.py` — por isso a mesma sequência de sorteios é reproduzida nos dois. Veja [Reprodutibilidade](reprodutibilidade-cosim.md).

## Por que Smart Grids?

| Conceito | Mapeamento na plataforma |
| :--- | :--- |
| **CCO** (Centro de Controle) | `cco` / `raiz` |
| **Backbone IEC 61850** | Fibra entre subestações |
| **Backhaul de dados** | Celular 2G–5G até os concentradores (DCU) |
| **AMI de última milha** | PLC de banda estreita ou RF mesh (Wi-SUN / IEEE 802.15.4g) |
| **Telemetria de medidores** | `PROPOSE` de leitura de energia, multi-salto até o CCO |
| **Poll / leitura sob demanda** | `REQUEST` a cada 5 passos; `CONFIRM` como resposta |

---

## Veja também

* **Anterior:** [Roteamento multi-salto](roteamento-multi-salto.md) · **Próximo:** [Reprodutibilidade na co-simulação](reprodutibilidade-cosim.md)
* **Na prática:** [Tutorial 4: Redes Árvore e Híbrida](../tutorials/topologias-arvore-hibrida.md)
