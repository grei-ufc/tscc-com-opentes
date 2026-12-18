# Discrepâncias Conhecidas

Diferenças entre `README.md`, menus, testes e o **código** (revisadas por leitura do código-fonte; a suíte de testes foi executada em ambiente local). Útil como lista de correções para o repositório.

| # | Tema | O que diz a documentação/README | O que o código faz | Sugestão |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `SIM_STEPS` | Variável configurável (padrão 20) | `scenario.py` fixa `world.run(until=20)`; só o emulador lê `SIM_STEPS` | [Alterar o número de passos](../how-to/alterar-numero-de-passos.md) |
| 2 | `RANDOM_SEED` | Semente global injetada | Só o C++/emulador a leem; o compose **não** a repassa a `omnet_sim`; `scenario.py` não a usa | Adicionar `environment` ao `omnet_sim` e `random.seed` no `scenario.py` |
| 3 | Malha no compose | `pade_malha.py` | `TOPOLOGY=malha` cai em `pade_star.py` | [Simular a malha](../how-to/simular-malha-completa.md) |
| 4 | Malha no menu | Listada | `menu.py` e Streamlit oferecem 4 topologias (sem malha) | Adicionar a opção |
| 5 | Malha: nº de nós | "N total" | `scenario.py` cria $N+1$; `pade_malha.py` cria $N$ | Alinhar (opção A ou B do guia) |
| 6 | Plotador da malha | `plot_results_malha.py` | `scenario.py` usa `plot_results_star` para malha | Adicionar ramo no despacho |
| 7 | Formato dos gráficos | PNG | Estrela/anel/árvore/híbrida geram **SVG** (malha: PNG) | Atualizar README e testes |
| 8 | Wireless nos menus | 100 Mbps · ~15 ms · 3 % | `Profiles.ned`: 300 Mbps · ~2 ms · 0,1 % | Corrigir rótulos |
| 9 | Teste C++ | Valida a física | Mocks sem `cComponentType`/`getArrivalGate`/`getIndex`; falha ao compilar | Estender os mocks |
| 10 | Testes E2E | Rodam sem Docker | `scenario.py` fixa `pade:5678` e `/omnet-dir/` | Ler `PADE_HOST`/`PADE_PORT`/`OMNET_DIR` no `scenario.py` |
| 11 | Testes × topologias | — | Sem testes de árvore/híbrida; emulador é *single-hop* | Estender emulador com BFS |
| 12 | Mosaik `Dockerfile` | `COPY` só do wrapper | O restante vem do volume `./mosaik-dir:/app` | Documentado; sem ação |
| 13 | `kaleido`/`plotly` | — | Instalados a cada subida do `mosaik_master`; sem uso nos scripts SVG | Remover do `command` para acelerar |
| 14 | `Collector.META` | — | Não lista `packets_forwarded`, mas o `scenario.py` o conecta (funciona via `any_inputs`) | Adicionar ao `attrs` |
| 15 | `packets_sent` | "enviados" | Conta tentativas, inclusive descartadas por *overflow* | Documentado em [Física de rede](../explanation/fisica-de-rede.md) |
| 16 | Wrapper `stop` | — | C++ aceita `stop`; o adaptador não o envia | Opcional |

!!! tip "Ajude a corrigir"
    Cada linha pode virar uma *issue*/PR. Ao resolver, atualize também esta tabela.
