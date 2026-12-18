# Como Criar uma Nova Topologia

Adicionar uma topologia toca **quatro** componentes que precisam concordar nos **IDs dos nós**. Exemplo: topologia **barramento** (`barramento`): `N` agentes em linha, cada um ligado ao próximo.

## Problema

Você quer simular uma topologia que não está implementada.

## Visão geral do que precisa ser feito

```mermaid
flowchart LR
    A["1. scenario.py<br/>nós + enlaces + .ned"] --> B["2. pade_&lt;topo&gt;.py<br/>agentes (mesmos IDs)"]
    B --> C["3. docker-compose.yml<br/>despacho do script PADE"]
    C --> D["4. plot_results_&lt;topo&gt;.py<br/>dashboards"]
    D --> E["5. menus<br/>(opcional)"]
```

## Solução

### Passo 1: Gerar nós e enlaces no `scenario.py`

Crie uma função `_montar_<topologia>` e registre-a em `create_scenario`:

```python
def _montar_barramento(world, omnet_sim, pade_sim, monitor):
    n = NUM_PERIFERICOS
    agentes_info = [{'id': f'no_{i}', 'x': 100.0 + i * 120.0, 'y': 500.0,
                     'tipo': 'Barramento', 'camada': 'barramento'}
                    for i in range(1, n + 1)]
    links = [{'origem': f'no_{i}', 'destino': f'no_{i+1}',
              'tipo': TIPOS_REDE[(i - 1) % len(TIPOS_REDE)]}
             for i in range(1, n)]

    _persistir_mapa_e_config(agentes_info, links=links)   # posicoes/config/links.json
    gerar_topologia_ned(agentes_info, links)              # DynamicNetwork.ned
    _conectar_agentes_mosaik(world, omnet_sim, pade_sim, monitor, agentes_info)
```

```python
# em create_scenario():
elif TOPOLOGY == 'barramento':
    _montar_barramento(world, omnet_sim, pade_sim, monitor)
```

!!! important "Contrato com o OMNeT++"
    * `id` deve ser um identificador NED válido (letras, dígitos, `_`).
    * `x` e `y` em metros: definem atraso e perda espaciais.
    * O grafo deve ser **conexo** para que a BFS ache rotas.
    * `_conectar_agentes_mosaik` cria, para cada nó, a entidade PADE (`PadeAgent(agent_id=id)`), a entidade OMNeT++ (`AgentNode(node_type='AgentNode', eid=id)`) e as três conexões padrão.

### Passo 2: Criar o script PADE

Copie `pade_anel.py` como `pade_barramento.py` e ajuste:

* `_gerar_config_rede()` → devolve `{nome: {'port': PORTA_BASE+i, 'vizinhos': [...]}}` com **os mesmos nomes** `no_1..no_N`;
* o agente *master* (aquele que instancia `MosaikSim`) deve ficar na **porta 5678** (`PORTA_BASE`), pois é a que o Mosaik conecta (`pade:5678`);
* a ontologia usada em `send()` precisa ser a mesma que o `agir()` define.

### Passo 3: Despachar no `docker-compose.yml`

No `command` do serviço `pade`:

```yaml
elif [ "$$TOPOLOGY" = "barramento" ]; then
  python3 pade_barramento.py;
```

### Passo 4: Dashboard

Copie `plot_results_anel.py` → `plot_results_barramento.py` e ajuste mapa/rótulos. Depois registre no fim do `scenario.py`:

```python
elif TOPOLOGY == 'barramento':
    import plot_results_barramento as plotter
    _rodar_plot(plotter, 'gerar_graficos')
```

!!! tip "Aproveite o plotador multi-salto"
    Para topologias com roteamento multi-salto copie `plot_results_arvore.py`: ele atribui a tecnologia pelo **último salto** e agrega por **papel** (função `_papel`).

### Passo 5: Menus (opcional)

Acrescente a entrada em `TOPOLOGIAS` (`menu.py`/`menu-streamlit.py`), a lógica de dimensionamento e as variáveis de ambiente, e a posição dos nós no preview (`_posicoes`, `_links_preview` no Streamlit).

## Checklist de verificação

- [ ] `omnet-dir/posicoes.json` tem `N` itens e `links.json` tem os enlaces esperados.
- [ ] Os `id`s do `.ned` = `localname` dos AIDs PADE.
- [ ] Grafo conexo.
- [ ] O agente *master* roda na porta 5678.
- [ ] O script de plotagem foi despachado e gerou `grafico_*.svg`.

---

## Guias Relacionados

* 💡 **Conceito:** [Topologias e Smart Grids](../explanation/topologias-smart-grid.md) · [Camada cognitiva](../explanation/camada-cognitiva-pade.md)
* 🛠️ **Guia:** [Programar o comportamento dos agentes](comportamento-agentes-pade.md)
* 📖 **Referência:** [API do scenario](../reference/api-mosaik.md)
