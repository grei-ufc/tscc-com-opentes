# API Python — Agentes PADE (`pade-dir/pade_agents/`)

Um script por topologia. Conceitos: [Camada cognitiva](../explanation/camada-cognitiva-pade.md).

## Visão geral

| Script | Classe do agente | Master | Ontologias interceptadas |
| :--- | :--- | :--- | :--- |
| `pade_star.py` | `AgenteFIPA` | `AgenteCentral` | `telemetria_rede` |
| `pade_malha.py` | `AgenteMalhaFIPA` | `AgenteCentral` | `telemetria_rede` |
| `pade_anel.py` | `AgenteAnelFIPA` | `agente_1` | `malha_restrita` |
| `pade_arvore.py` | `AgenteArvoreFIPA` | `raiz` | `arvore_telemetria`, `arvore_restrita` |
| `pade_hibrida.py` | `AgenteHibridaFIPA` | `cco` | `hibrida_telemetria`, `hibrida_restrita` |

Todos definem: `acl_to_json`, `json_to_acl`, uma subclasse de `MosaikCon` (`MosaikSim`) com `create/step/get_data`, e o agente com `send` (interceptação), `agir`/`disparar_broadcast`, `receber_mensagem_da_rede` e `react`.

## Árvore: papéis e comportamento

| Papel | Prefixo | Ação por passo |
| :--- | :--- | :--- |
| Medidor | `med…` | Envia leitura `PROPOSE` (`arvore_telemetria`) à raiz; responde `CONFIRM` ao *poll* |
| Raiz | `raiz` | Conta leituras; a cada 5 passos envia *poll* `REQUEST` a todos os medidores |
| Interior | `sub…`, `con…` | *Heartbeat* `INFORM` (`arvore_restrita`) aos vizinhos diretos |

`_gerar_config_arvore(fanout_str)` produz `{nome: {'port', 'vizinhos', 'papel'}}` com a **mesma numeração** do `scenario.py`.

## Portas

* Primeiro agente (master): `PORTA_BASE` = `PADE_PORT` (5678) e os demais sequenciais.
* AMS: `AMS_PORT` (8000). Em árvore/híbrida a porta do AMS é fixa.

## `pade_arvore`

::: pade_arvore

## `pade_hibrida`

::: pade_hibrida

## `pade_star`

::: pade_star

---

## Veja também

* 🛠️ [Programar o comportamento dos agentes](../how-to/comportamento-agentes-pade.md)
