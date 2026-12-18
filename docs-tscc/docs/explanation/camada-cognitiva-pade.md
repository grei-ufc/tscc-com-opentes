# Camada Cognitiva: PADE e FIPA-ACL

A camada cognitiva é onde vivem os **agentes**: entidades autônomas que percebem mensagens, decidem e respondem. No projeto ela é implementada com o **PADE** (*Python Agent Development Framework*), que segue o padrão **FIPA-ACL** e roda sobre o *reactor* do **Twisted**.

## FIPA-ACL

Uma mensagem ACL é um envelope com:

| Campo | Exemplo no projeto | Significado |
| :--- | :--- | :--- |
| `performative` | `REQUEST`, `INFORM`, `PROPOSE`, `CONFIRM` | A **intenção** do emissor |
| `sender` | `AgenteCentral@0.0.0.0:5678` | AID do emissor (`nome@host:porta`) |
| `receivers` | `["AgenteP_1@0.0.0.0:5679", …]` | Um ou mais AIDs |
| `content` | `"Status? t=3"` ou JSON | Conteúdo |
| `ontology` | `telemetria_rede`, `malha_restrita`, … | Vocabulário/assunto; **aqui também é o filtro de roteamento** |
| `conversation_id` | `poll-t3` | Correlaciona perguntas e respostas |

## A ideia central

O PADE original envia mensagens por sockets TCP entre agentes. Na co-simulação isso seria um canal **ideal**. Por isso, projeto propõe a plataforma **IRIS** como um meio alternativo e substitui esse caminho: cada agente sobrescreve `send()` e, se a mensagem pertence a uma das **ontologias da simulação**, em vez de enviá-la pela rede do PADE ela é serializada em JSON e **acumulada em `self.val_out`**, que o Mosaik coletará em `get_data()`.

```python
def send(self, message):
    if isinstance(message, ACLMessage) and message.ontology == 'telemetria_rede':
        novo_json = acl_to_json(message)
        self.val_out = (self.val_out + "|||" + novo_json) if self.val_out else novo_json
    else:
        super().send(message)      # tráfego de sistema do PADE segue normal
```

Isso separa dois planos:

| Plano | Tráfego | Caminho |
| :--- | :--- | :--- |
| **Data plane** | Mensagens das ontologias da simulação | `val_out` → Mosaik → **OMNeT++** → `val_in` |
| **Control plane** | AMS, *sniffer* e mensagens internas do PADE | Rede normal do PADE |

!!! note "Por que `system_behaviours.clear()`?"
    Em `pade_star.py`, `pade_anel.py` e nos scripts pade no geral, é feito uma limpeza nos comportamentos de sistema antes de chamar `super().on_start()`, isso evita *timers* assíncronos de parede que escapariam do controle de tempo do Mosaik.

## O agente *master* e o `MosaikSim`

Apenas **um agente por simulação** instancia `MosaikSim(MosaikCon)` — o servidor da API do Mosaik. Ele atende todos os agentes do processo:

```mermaid
flowchart TB
    MK["Mosaik<br/>connect pade:5678"] <--> MS["MosaikSim<br/>(agente master, porta 5678)"]
    MS -- "ACTIVE_AGENTS[eid]" --> A1["agente 1"]
    MS --> A2["agente 2"]
    MS --> AN["agente N"]
```

* `ACTIVE_AGENTS` é um dicionário global `localname → agente`, preenchido em `on_start()`.
* `create()` apenas devolve `{'eid': agent_id, 'type': model}`: os agentes já existem.
* `step()` injeta `val_in`, executa a lógica e retorna `time + 1`.
* `get_data()` devolve `val_out` e o **zera**; devolve **sempre** string (mesmo vazia) para o OMNeT++ nunca receber `null` e falhar em C++.

| Topologia | Agente *master* | Porta |
| :--- | :--- | :--- |
| Estrela | `AgenteCentral` | 5678 |
| Anel | `agente_1` | 5678 |
| Árvore | `raiz` | 5678 |
| Híbrida | `cco` | 5678 |


## Comportamento por topologia

=== "Estrela (`pade_star.py`)"

    * `AgenteCentral` faz **broadcast** `REQUEST` (ontologia `telemetria_rede`, conversa `poll-t{t}`) para todos os periféricos **a cada passo**.
    * Cada `AgenteP_i` que recebe o `REQUEST` responde `INFORM` (`"Status OK: AgenteP_i"`) imediatamente (entra no `val_out` do **mesmo** passo).
    * A central loga `Confirmação de …` quando recebe os `INFORM`.

=== "Anel (`pade_anel.py`)"

    * Cada `agente_i` envia `INFORM` (ontologia `malha_restrita`, `sync-t{t}`) para os **dois vizinhos** adjacentes (anterior e próximo).
    * `agente_1` é o *master*, servindo apenas para padronização em relação às demais topologias.

=== "Árvore (`pade_arvore.py`)"

    * **Medidores** enviam telemetria (`PROPOSE`, ontologia `arvore_telemetria`) **direto à raiz** — o OMNeT++ roteia em multi-salto.
    * **Raiz** conta leituras por passo e, a cada 5 passos, envia `REQUEST` (*poll*) a **todos** os medidores; medidores respondem `CONFIRM`.
    * **Nós interiores** enviam *heartbeat* `INFORM` (`arvore_restrita`) aos vizinhos diretos.

=== "Híbrida (`pade_hibrida.py`)"

    * Mesma lógica da árvore, com o **CCO** no lugar da raiz e ontologias `hibrida_telemetria` / `hibrida_restrita`.
    * Reconstrói a topologia com a **mesma semente** do `scenario.py` (veja [Reprodutibilidade](reprodutibilidade-cosim.md)).

## Mapeamento de identidades PADE ↔ OMNeT++

O nó de rede tem nome como `agent_central`, `agent_p_3`, `raiz`, `med0_1_2`. O agente PADE tem AID como `AgenteP_3@0.0.0.0:5681`. O `AgentNode.cc` converte em `mapPadeToOmnet()`:

| AID PADE (`localname`) | Nó OMNeT++ |
| :--- | :--- |
| `AgenteCentral` | `agent_central` |
| `AgenteP_<i>` | `agent_p_<i>` |
| qualquer outro (`agente_3`, `raiz`, `med1_0_2`…) | **o mesmo nome** |


## Limitações assumidas

* Todos os agentes rodam no **mesmo processo**; a "rede" entre eles é simulada, não física.
* A lógica dos agentes é **didática** (poll/telemetria/heartbeat). Para algoritmos reais (negociação, consenso), veja [Programar o comportamento dos agentes](../how-to/comportamento-agentes-pade.md).

---

## Veja também

* **Anterior:** [Sincronismo lock-step](sincronismo-lockstep.md) · **Próximo:** [Física de rede no OMNeT++](fisica-de-rede.md)
* **Referência:** [API dos agentes PADE](../reference/api-pade.md)
