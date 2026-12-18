# Scripts Legados

Arquivos mantidos no repositório de fases anteriores. **Não** fazem parte do fluxo atual (`scenario.py` + `pade_<topologia>.py`).

| Arquivo | O que era | Observação |
| :--- | :--- | :--- |
| `mosaik-dir/first.py` | Primeiro cenário de dois nós | `sim_config` igual; funções de NED próprias |
| `mosaik-dir/star.py` | Cenário estrela dedicado | Substituído por `scenario.py` |
| `mosaik-dir/mosaik_anel.py` | Cenário anel dedicado | Substituído por `scenario.py` |
| `mosaik-dir/plot_results.py` | `gerar_dashboard_ponto_a_ponto()` | Painel executivo ponto-a-ponto (2 nós) |
| `pade-dir/pade_agents/pade_sim.py` | Agentes iniciais (comportamentos FIPA Request) | `CMD` padrão do `pade-dir/Dockerfile` |
| `pade-dir/pade_agents/agent_example_1_mosaik_updated.py` | Exemplo de integração PADE–Mosaik | Referência didática |
| `omnet-dir/Network.ned` | `CoSimulationNetwork` estática | Rede de exemplo; a atual é `DynamicNetwork` |

!!! note
    Podem ser úteis como material de estudo, mas dependem dos mesmos volumes e nomes de serviço (`pade:5678`, `/omnet-dir/`).
