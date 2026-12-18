# Como Executar com `docker compose` (sem menu)

Os menus apenas montam variáveis de ambiente e chamam o `docker compose`. Você pode fazer o mesmo **diretamente** — útil para *scripts*, CI e experimentos em lote.

## Problema

Você quer disparar uma simulação sem Streamlit nem CLI interativa, com parâmetros definidos em um script.

## Solução

### 1. Limpar resíduos de rodadas anteriores

Os menus fazem isto antes de cada execução; faça você também:

```bash
rm -f omnet-dir/DynamicNetwork.ned
rm -f mosaik-dir/grafico_*.svg mosaik-dir/grafico_*.png
```

!!! info "Por que remover o `.ned`?"
    O container `omnet_sim` **espera** o arquivo `DynamicNetwork.ned` aparecer para iniciar (`while [ ! -f … ]`). Se um arquivo antigo existir, o OMNeT++ começaria com a rede da rodada anterior. O comando do serviço já faz `rm -f` ao iniciar, mas o `scenario.py` só o recria depois que o Mosaik sobe — remova também no host para evitar corrida.

### 2. Subir com variáveis de ambiente

=== "Estrela"

    ```bash
    TOPOLOGY=estrela NUM_PERIFERICOS=10 \
    TIPOS_REDE=Link_Wired,Link_5G,Link_4G \
    docker compose up --build --force-recreate \
      --abort-on-container-exit --exit-code-from mosaik_master
    ```

=== "Anel"

    ```bash
    TOPOLOGY=anel NUM_PERIFERICOS=8 \
    TIPOS_REDE=Link_Wired,Link_Wireless,Link_2G \
    docker compose up --build --force-recreate \
      --abort-on-container-exit --exit-code-from mosaik_master
    ```

=== "Árvore"

    ```bash
    TOPOLOGY=arvore ARVORE_FANOUT=3,2,4 CELULAR_ARVORE=4g \
    docker compose up --build --force-recreate \
      --abort-on-container-exit --exit-code-from mosaik_master
    ```

=== "Híbrida"

    ```bash
    TOPOLOGY=hibrida SUBESTACOES=3 CONCENTRADORES=3 MEDIDORES_CLUSTER=5 \
    CELULAR_HIBRIDA=4g SEMENTE_HIBRIDA=42 \
    docker compose up --build --force-recreate \
      --abort-on-container-exit --exit-code-from mosaik_master
    ```

=== "Windows (PowerShell)"

    ```powershell
    $env:TOPOLOGY="estrela"; $env:NUM_PERIFERICOS="10"
    docker compose up --build --force-recreate `
      --abort-on-container-exit --exit-code-from mosaik_master
    ```

Para uma lista completa de variáveis, veja [Variáveis de ambiente](../reference/variaveis-ambiente.md).

### 3. Entender as *flags*

| Flag | Efeito |
| :--- | :--- |
| `--build` | Reconstrói as imagens se os Dockerfiles mudaram |
| `--force-recreate` | Recria os containers (evita reaproveitar estado) |
| `--abort-on-container-exit` | Quando **qualquer** container sai, derruba os outros |
| `--exit-code-from mosaik_master` | O código de saída do comando é o do Mosaik (0 = sucesso) |

### 4. Acompanhar logs de um serviço

Em outro terminal:

```bash
docker compose logs -f mosaik_master    # orquestrador: STEP/ACK
docker compose logs -f omnet_sim        # compilação e simulação C++
docker compose logs -f pade             # agentes
```

### 5. Executar em segundo plano

```bash
docker compose up -d --build
docker compose logs -f mosaik_master
```

!!! warning "Sem `--abort-on-container-exit`"
    Em modo *detached* os containers `pade` e `omnet_sim` **continuam rodando** depois que o Mosaik termina. Derrube com `docker compose down`.

### 6. Parar e limpar

```bash
docker compose down
```

### 7. Coletar resultados

Os artefatos aparecem no **host** (volumes montados):

| Arquivo | Onde |
| :--- | :--- |
| `results.csv`, `grafico_*.svg` | `mosaik-dir/` |
| `DynamicNetwork.ned`, `posicoes.json`, `links.json`, `config.json` | `omnet-dir/` |
| Logs PADE (`messages.csv`, `events.csv`…) | `pade-dir/pade_agents/logs/` |

### 8. Lote de experimentos (exemplo)

```bash
for n in 5 10 20 40; do
  rm -f omnet-dir/DynamicNetwork.ned
  TOPOLOGY=anel NUM_PERIFERICOS=$n docker compose up --build --force-recreate \
    --abort-on-container-exit --exit-code-from mosaik_master || break
  mkdir -p resultados/anel_$n
  cp mosaik-dir/results.csv mosaik-dir/grafico_*.svg omnet-dir/*.json resultados/anel_$n/
  docker compose down
done
```

---

## Guias Relacionados

* **Tutorial:** [Simulação pelo terminal (CLI)](../tutorials/simulacao-via-terminal.md)
* **Reprodutibilidade:** [Reproduzir um experimento](reproduzir-experimento.md)
* **Referência:** [Docker Compose e Dockerfiles](../reference/docker-compose-dockerfiles.md)
