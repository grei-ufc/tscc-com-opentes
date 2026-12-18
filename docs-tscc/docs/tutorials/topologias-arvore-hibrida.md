# Tutorial 4: Redes Árvore e Híbrida (IEC 61850 / AMI)

Agora você vai simular uma rede **multi-salto**, onde medidores falam com o centro de controle através de subestações e concentradores. Faremos dois experimentos: uma **árvore** e uma **híbrida**, e compararemos as perdas.

!!! note "Pré-requisito"
    Ter concluído o [Tutorial 1](primeira-simulacao-streamlit.md) ou [2](simulacao-via-terminal.md).

## Experimento A: Árvore radial

### Passo 1: Escolher fan-out e celular

No Streamlit, selecione **Árvore** e informe:

* **Fan-out por nível:** `3,2,4`
* **Celular (nível concentrador):** `4g`

A legenda mostra `Fan-out [3, 2, 4] → 34 nós totais`. Conta: `1 + 3 + 3·2 + 3·2·4 = 34`.

Equivalente sem interface:

```bash
TOPOLOGY=arvore NUM_PERIFERICOS=33 ARVORE_FANOUT=3,2,4 CELULAR_ARVORE=4g \
docker compose up --build --abort-on-container-exit --exit-code-from mosaik_master
```

!!! info "Por que `NUM_PERIFERICOS=33`?"
    Nos menus, para árvore/híbrida `NUM_PERIFERICOS = total − 1`. O `scenario.py` **não usa** esse valor para montar essas topologias (só o grava em `config.json`).

### Passo 2: Acompanhar os logs do PADE

Os medidores enviam **leituras** à raiz a cada passo e a raiz imprime linhas como (valores ilustrativos):

```text
[RAIZ t=3] 21/24 leituras recebidas no passo anterior (total acum.=68)
[RAIZ t=5] poll REQUEST enviado a 24 medidores
```

Um valor abaixo de `24/24` indica perda **fim-a-fim** nos enlaces PLC (2 %), celular 4G (0,5 %) e na distância. Os logs do container: `docker compose logs pade`.

### Passo 3: Ler o dashboard por camada

Abra `mosaik-dir/grafico_trafego_Arvore.svg`: nós coloridos por **papel** (Raiz, Subestação, Concentrador e Medidor). Compare a **latência média** por camada: mensagens que vêm de mais longe acumulam o atraso de cada salto.

## Experimento B: Híbrida

### Passo 4: Dimensionar

Selecione **Híbrida**:

| Campo | Valor |
| :--- | :--- |
| Subestações | 3 |
| Concentradores por subestação | 3 |
| Medidores por concentrador | 5 |
| Celular | 4g |
| Semente | 42 |

Total: $1 + 3 + 9 + 45 = 58$ nós.

### Passo 5: Ver o preview

O mapa do Streamlit mostra o **anel de fibra** entre subestações (raio 2 500 m), o CCO no centro ligado a duas subestações, os concentradores em discos de 700 m e os clusters de medidores com **RF mesh**.

### Passo 6: Reproduzir

Rode **duas vezes** com a mesma semente e compare `omnet-dir/posicoes.json`:

```bash
sha256sum omnet-dir/posicoes.json
```

O hash deve ser o mesmo (`SEMENTE_HIBRIDA` controla todas as posições). Mude a semente para `7` e observe as posições mudando. Veja [Reproduzir um experimento](../how-to/reproduzir-experimento.md).

## O que comparar entre A e B

| Pergunta | Onde olhar |
| :--- | :--- |
| Qual tecnologia domina a latência? | `grafico_trafego_Geral.svg` (Celular vs PLC vs RF Mesh) |
| Há *overflow* perto do CCO? | `packets_dropped` do `raiz`/`cco` e subestações |
| O RF mesh é mais confiável que o PLC? | PDR por tecnologia (RF Mesh 3 % vs PLC 2 % de PER) |
| Quantos pacotes de passagem cada camada carrega? | `packets_forwarded` |

!!! warning "Atenção ao tamanho"
    Fan-outs grandes e muitos medidores geram milhares de pacotes por *poll*: o `results.csv` e o tempo de execução crescem rápido. 

---

## Próximos passos

* **Continue:** [Tutorial 5: Validando com pytest](validando-com-pytest.md)
* **Entenda:** [Topologias e Smart Grids](../explanation/topologias-smart-grid.md) · [Roteamento multi-salto](../explanation/roteamento-multi-salto.md)
* **Estenda:** [Criar uma nova topologia](../how-to/adicionar-nova-topologia.md)
