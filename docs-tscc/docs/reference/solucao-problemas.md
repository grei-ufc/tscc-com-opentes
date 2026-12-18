# Solução de Problemas (FAQ)

## Execução

??? question "O `docker compose` falha com `unknown shorthand flag` ou `docker: 'compose' is not a docker command`"
    Você está com o Compose v1 ou sem o plugin. Instale o **Compose v2** (`docker compose version`). Veja [Instalar os pré-requisitos](../how-to/instalar-prerequisitos.md).

??? question "A primeira execução demora muito"
    Download da imagem do OMNeT++, instalação de pacotes, compilação C++ e `pip install` no `mosaik_master`. Rode `docker compose build` antes. Cada subida recompila o C++ (`make` é incremental, mas o container é recriado).

??? question "`Aguardando DynamicNetwork.ned...` nunca termina"
    O `scenario.py` ainda não gerou a rede: ele roda no `mosaik_master` (veja `docker compose logs mosaik_master`). Causas: erro de Python/variável inválida, falha no `pip install` (sem internet) ou container derrubado.

??? question "`OMNeT++ não respondeu em tcp://…:5555`"
    Veja [Depurar a co-simulação](../how-to/depurar-cosimulacao.md#2-erros-tipicos-e-causas). Dentro do Docker, `OMNET_HOST` deve ser `omnet_sim`.

??? question "Porta 5678 em uso"
    Outro processo (ou execução anterior) ocupa a porta mapeada. `docker compose down` e verifique `lsof -i :5678`.

??? question "A simulação terminou mas não há gráficos"
    Veja o final do log do `mosaik_master`: o plotador pode ter falhado (por exemplo, `results.csv` vazio). Confira `omnet-dir/links.json` e `config.json`.

??? question "Os gráficos mostram a topologia anterior"
    O Streamlit só limpa `grafico_*`; se a rodada falhou antes do plot, os arquivos antigos podem ter sido removidos mas o `results.csv` é do passado. Execute `rm mosaik-dir/results.csv` e repita.

## Resultados

??? question "`packets_received` é zero na topologia árvore/híbrida"
    Verifique se o `localname` dos agentes PADE coincide com os `id`s do `.ned`, e se o grafo é conexo. Na híbrida, `SEMENTE_HIBRIDA` precisa ser a mesma no `scenario.py` e no `pade_hibrida.py` (ambos leem a variável de ambiente).

??? question "Há mais `sent` do que `received` — é perda?"
    Em parte: `sent` conta tentativas, inclusive as descartadas por *overflow*, e pacotes ainda em trânsito no último passo. Veja a conservação em [Lendo os dashboards](../tutorials/lendo-os-dashboards.md).

??? question "A latência de 2G é altíssima e instável"
    Esperado: `exponential(200 ms)` com 15 % de PER e 250 kbps; o jitter e a fila agravam.

??? question "Por que a resposta de um agente só aparece 2 passos depois?"
    Lock-step: envio em `t`, entrega vista em `t+1`, resposta vista em `t+2`. Veja [Sincronismo](../explanation/sincronismo-lockstep.md).

## Desenvolvimento

??? question "Mudei o C++ e nada mudou"
    Use `docker compose up --build --force-recreate`. O `./omnet-dir` é volume: confirme que editou o arquivo certo e que o `make` não mostrou erro.

??? question "Mensagem de um agente nunca chega ao OMNeT++"
    A `ontology` precisa estar na lista interceptada por `send()` do script da topologia; caso contrário o PADE a envia pela rede dele.

??? question "Erro em `get_data` / `null` no C++"
    O PADE deve devolver **sempre string** (mesmo `''`) em `val_out`.

??? question "Os testes não passam na minha máquina"
    Veja [Suíte de testes](testes.md#estado-observado).

---

## Veja também

* 🛠️ [Depurar a co-simulação](../how-to/depurar-cosimulacao.md) · 📖 [Discrepâncias conhecidas](discrepancias-conhecidas.md)
