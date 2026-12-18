# Como Escolher a Tecnologia de Cada Enlace

Por padrão as tecnologias de `TIPOS_REDE` são distribuídas **ciclicamente** pelos enlaces. Este guia mostra como controlar isso.

## Problema

Você quer, por exemplo, que o periférico 1 use fibra, o 2 use 2G e os demais 4G.

## Como a distribuição funciona

No `scenario.py`:

* **Estrela:** enlace $i$ (periférico $i+1$) usa `TIPOS_REDE[i % len(TIPOS_REDE)]`.
* **Anel:** enlace $i$ (`agente_i → agente_{i+1}`) usa `TIPOS_REDE[i % len(TIPOS_REDE)]`.
* **Árvore e híbrida:** canais **fixos por camada** — `TIPOS_REDE` não é usado (só o celular, via `CELULAR_ARVORE` / `CELULAR_HIBRIDA`).

Portanto **`TIPOS_REDE` pode ser uma lista com um tipo por enlace**. É assim que a atribuição por agente funciona.

## Solução

### Pelo Streamlit (estrela e anel)

Na aba **Configuração**, depois de escolher o pool de tecnologias, use a seção de **atribuição por agente** (limite de **20 linhas visíveis** na interface; os demais seguem a distribuição cíclica). A interface monta a lista completa e a envia em `TIPOS_REDE`.

### Pela CLI (`menu.py`)

Após o pool, responda `s` a *"Definir tecnologia por agente (opcional)?"*. Para cada agente digite `0` (auto) ou o número da tecnologia do pool. Se **nenhum** agente for fixado, o menu devolve só o pool (cíclico).

### Diretamente nas variáveis de ambiente

Uma lista com **um tipo por enlace**, na ordem em que os enlaces são gerados:

```bash
# Estrela com 5 periféricos: P1=fibra, P2=2G, P3..P5=4G
TOPOLOGY=estrela NUM_PERIFERICOS=5 \
TIPOS_REDE=Link_Wired,Link_2G,Link_4G,Link_4G,Link_4G \
docker compose up --build --abort-on-container-exit --exit-code-from mosaik_master
```

!!! tip "Dois tipos alternados"
    `TIPOS_REDE=Link_5G,Link_2G` alterna 5G e 2G em todos os enlaces.

## Nomes aceitos

Os nomes são os **canais do `Profiles.ned`**:

| Rótulo | `TIPOS_REDE` |
| :--- | :--- |
| Cabeada | `Link_Wired` |
| 5G | `Link_5G` |
| Wireless | `Link_Wireless` |
| 4G | `Link_4G` |
| 2G | `Link_2G` |

(Nos menus só estes cinco são oferecidos. Os canais `Fibra`, `Celular*`, `RFMesh` e `PLC` podem ser usados via `TIPOS_REDE`, mas pertencem às topologias árvore/híbrida.)


---

## Guias Relacionados

* **Referência:** [Perfis de canal](../reference/perfis-de-canal.md) · [Variáveis de ambiente](../reference/variaveis-ambiente.md)
* **Guia:** [Adicionar um perfil de canal](adicionar-perfil-de-canal.md)
