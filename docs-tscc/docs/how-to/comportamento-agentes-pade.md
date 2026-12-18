# Como Programar o Comportamento dos Agentes PADE

Os agentes atuais são didáticos (poll, telemetria, *heartbeat*). Este guia mostra como trocar a lógica por **a sua** (negociação, consenso, controle distribuído) mantendo a integração com o OMNeT++.

## Problema

Você quer que os agentes executem um algoritmo próprio e que **todas** as mensagens dele passem pela rede simulada.

## Solução

### Passo 1: Escolha o ponto de entrada

| Gancho | Quando é chamado | Uso |
| :--- | :--- | :--- |
| `agir(tempo)` (anel/malha/árvore/híbrida) | **Uma vez por passo**, para todos os agentes, depois da injeção de `val_in` | Ações periódicas |
| `disparar_broadcast(tempo)` (estrela) | Uma vez por passo, só na central | Poll centralizado |
| `receber_mensagem_da_rede(json)` → `react(msg)` | **Para cada mensagem entregue** neste passo | Reações |

### Passo 2: Defina a ontologia da sua simulação

Só mensagens cuja `ontology` esteja na lista interceptada por `send()` vão ao OMNeT++:

```python
ONT_NEGOCIACAO = 'negociacao_energia'

def send(self, message):
    if isinstance(message, ACLMessage) and message.ontology in (ONT_NEGOCIACAO,):
        js = acl_to_json(message)
        self.val_out = (self.val_out + '|||' + js) if self.val_out else js
    else:
        super().send(message)
```

### Passo 3: Enviar mensagens

Use os helpers existentes (`_montar_msg` em árvore/híbrida) ou monte manualmente, **sempre com AIDs `nome@0.0.0.0:porta`** cujo `nome` coincida com o nó no `.ned`:

```python
msg = ACLMessage(ACLMessage.PROPOSE)
msg.set_sender(self.aid)
msg.add_receiver(AID(name=f'vizinho_3@0.0.0.0:{CONFIG_REDE["vizinho_3"]["port"]}'))
msg.set_ontology(ONT_NEGOCIACAO)
msg.set_conversation_id(f'neg-{self.aid.localname}-t{tempo}')
msg.set_content(json.dumps({'preco': 0.42, 'kwh': 3.5}))
self.send(msg)
```

### Passo 4: Reagir

```python
def react(self, message):
    if message is None or message.ontology != ONT_NEGOCIACAO:
        return
    dados = json.loads(message.content)
    if message.performative == ACLMessage.PROPOSE:
        resp = message.create_reply()
        resp.set_performative(ACLMessage.ACCEPT_PROPOSAL)
        resp.set_sender(self.aid)
        resp.set_content(json.dumps({'ok': True}))
        self.send(resp)              # vai para val_out do passo corrente
    super().react(message)
```

## Regras que não podem ser quebradas

!!! danger "Contrato com a co-simulação"
    1. **Nunca use `call_later`, timers ou `sleep`** para enviar: o envio deve ser síncrono em `val_out` dentro do passo (`pade_star.py` e `pade_malha.py` removeram os `call_later` por esse motivo).
    2. **Sempre devolva string** em `get_data()` (mesmo `''`).
    3. **Não inclua `|||`** no conteúdo — é o separador de mensagens.
    4. O JSON de cada mensagem precisa começar com `{` e terminar com `}`; senão será descartado.
    5. O agente *master* (que cria `MosaikSim`) não pode ser removido.
    6. Sem estado dependente do relógio de parede: use o `tempo` do passo.

## Entenda o atraso que você vai observar

Uma mensagem enviada em `t` só pode ser tratada em `t+1` pelo destino; a resposta, em `t+2` pelo emissor, no melhor caso. Projete protocolos com **timeouts em passos**, não em segundos reais. Em canais lentos, a resposta pode chegar vários passos depois — ou nunca (perda).

## Registro de eventos do PADE

O PADE grava CSVs em `pade-dir/pade_agents/logs/` (`events.csv`, `messages.csv`, `agents.csv`, `sessions.csv`) para depuração do plano de controle.

---

## Guias Relacionados

* 💡 **Conceito:** [Camada cognitiva: PADE e FIPA-ACL](../explanation/camada-cognitiva-pade.md) · [Sincronismo lock-step](../explanation/sincronismo-lockstep.md)
* 📖 **Referência:** [API dos agentes PADE](../reference/api-pade.md)
