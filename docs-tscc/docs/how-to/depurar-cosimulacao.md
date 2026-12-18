# Como Depurar a Co-Simulação

Mapa de diagnóstico: **em qual fase a execução parou** e o que olhar em cada uma.

## Problema

A simulação não termina, trava, ou termina sem gráficos.

## Solução

### 1. Descubra a fase pelo log

```bash
docker compose logs --no-color mosaik_master | tail -50
docker compose logs --no-color omnet_sim   | tail -50
docker compose logs --no-color pade        | tail -50
```

| Fase | Sinal esperado | Onde |
| :--- | :--- | :--- |
| Instalação no Mosaik | `pip install pandas matplotlib plotly kaleido` conclui | `mosaik_master` |
| Compilação C++ | `make` sem erro | `omnet_sim` |
| Espera da rede | `Aguardando DynamicNetwork.ned...` | `omnet_sim` |
| Rede gerada | `↳ DynamicNetwork.ned gerado.` | `mosaik_master` |
| Início OMNeT++ | `Rede encontrada! Iniciando simulacao...` | `omnet_sim` |
| Handshake | `[MOSAIK] OMNeT++ respondeu em tcp://omnet_sim:5555` | `mosaik_master` |
| Passos | `[MOSAIK] ---> STEP t=N` / `<--- STEP t=N ACK` | `mosaik_master` |
| Gráficos | `Gerando gráficos da simulação...` / `Salvo: …` | `mosaik_master` |

### 2. Erros típicos e causas

??? failure "`OMNeT++ não respondeu em tcp://…:5555 durante 180 s`"
    O wrapper esgotou `OMNET_STARTUP_TIMEOUT_S`. Verifique: (1) o container `omnet_sim` subiu e imprimiu `Rede encontrada!` sem erro de compilação; (2) dentro do Docker o host é `omnet_sim`, **não** `127.0.0.1` (`OMNET_HOST`); (3) a porta 5555 é a do `MosaikBridge.cc` (está fixa em `socket.bind("tcp://*:5555")`). Em PCs lentos, aumente `OMNET_STARTUP_TIMEOUT_S`.

??? failure "`OMNeT++ não respondeu ao STEP t=… em 30000 ms`"
    O processo C++ travou ou encerrou no meio da simulação (por exemplo, exceção ou `sim-time-limit`). Veja o fim do log de `omnet_sim`. Aumente `OMNET_TIMEOUT_MS` se os passos forem naturalmente lentos (muitos nós).

??? failure "`Could not connect to "pade:5678"`"
    O Mosaik não alcançou o PADE. Confirme que o serviço `pade` está de pé (`docker compose ps`) e que o script PADE correto iniciou (veja a primeira linha do log: `Topologia ANEL -> pade_anel.py`). Fora do Docker o nome `pade` **não resolve** — o `scenario.py` fixa `'PadeSim': {'connect': 'pade:5678'}`.

??? failure "`DESSINCRONIZAÇÃO: Mosaik t=…, OMNeT++ confirmou mosaik_step=…`"
    Não deveria ocorrer (REQ/REP bloqueante). Se ocorrer, há um *bug* no `MosaikBridge.cc` ou uma versão antiga do binário `sim_exec` (a imagem compilou código antigo). Rode `docker compose down` e `--build --force-recreate`.

??? failure "Gráficos vazios por tecnologia"
    O `links.json` é de **outra topologia** (arquivo velho). O `scenario.py` o recria a cada rodada (ou o remove se não há enlaces), mas se o volume estiver com permissão errada isso falha. Confira `omnet-dir/links.json` e `omnet-dir/config.json`.

??? failure "Erro de compilação do `DynamicNetwork.ned`"
    Tipo de canal inexistente em `TIPOS_REDE` ou nome de nó inválido. Veja o log do `omnet_sim` (o `make` já passou; o erro é na *carga* da rede) e compare com `Profiles.ned`.

??? failure "Pacotes não chegam (`packets_received` = 0)"
    Verifique se o **localname** dos agentes PADE corresponde aos **ids do nó** no `.ned` (veja [Camada cognitiva](../explanation/camada-cognitiva-pade.md)), e se o destino tem **rota** (nó conectado ao grafo). Mensagens sem rota são ignoradas silenciosamente.

### 3. Inspecione os artefatos

```bash
jq length omnet-dir/posicoes.json        # nº de nós
jq length omnet-dir/links.json           # nº de enlaces
cat omnet-dir/config.json
head mosaik-dir/results.csv
tail -n 30 pade-dir/pade_agents/logs/events.csv
```

Um grafo desconexo no `links.json` é causa comum de "sem rota". Use um teste rápido:

```python
import json, networkx as nx
L = json.load(open('omnet-dir/links.json')); P = json.load(open('omnet-dir/posicoes.json'))
G = nx.Graph(); G.add_nodes_from(p['id'] for p in P)
G.add_edges_from((l['origem'], l['destino']) for l in L)
print(nx.is_connected(G), nx.number_connected_components(G))
```

### 4. Aumente a verbosidade

O `OmnetAdapter` já imprime cada `CONNECT`, `CREATE` e `STEP` (JSON completo). Para menos ruído em simulações grandes, comente os `print(...)` em `step()` — o JSON de um passo com centenas de nós é enorme.

### 5. Rode sem Docker usando o emulador

Para depurar a lógica Python (PADE/Mosaik/plot) sem compilar o C++, use o emulador ZMQ. Veja [Rodar testes e usar o emulador](rodar-testes-emulador.md).

### 6. Reinicialização completa

```bash
docker compose down --remove-orphans
rm -f omnet-dir/DynamicNetwork.ned mosaik-dir/results.csv mosaik-dir/grafico_*
docker compose build --no-cache
```

---

## Guias Relacionados

* 📖 **Referência:** [FAQ de solução de problemas](../reference/solucao-problemas.md) · [Protocolo ZeroMQ](../reference/protocolo-zmq.md)
* 💡 **Conceito:** [Sincronismo lock-step](../explanation/sincronismo-lockstep.md)
