# Como Reproduzir um Experimento

Receita para **repetir** uma simulação (sua ou de um colega) e obter o mesmo cenário — e para entender o que **não** é determinístico hoje.

## Problema

Você publicou um resultado e precisa garantir que outra pessoa chegue ao mesmo cenário.

## Solução

### 1. Registrar a configuração

Salve as variáveis em um arquivo versionado:

```bash title="experimentos/hibrida-42.env"
TOPOLOGY=hibrida
SUBESTACOES=3
CONCENTRADORES=3
MEDIDORES_CLUSTER=5
CELULAR_HIBRIDA=4g
SEMENTE_HIBRIDA=42
```

### 2. Executar a partir do arquivo

```bash
set -a; source experimentos/hibrida-42.env; set +a
rm -f omnet-dir/DynamicNetwork.ned
docker compose up --build --force-recreate \
  --abort-on-container-exit --exit-code-from mosaik_master
```

Alternativa: `docker compose --env-file experimentos/hibrida-42.env up …` (o `docker-compose.yml` usa `${VAR:-padrão}`).

### 3. Arquivar os artefatos

```bash
d=resultados/hibrida-42; mkdir -p $d
cp omnet-dir/{config,links,posicoes}.json omnet-dir/DynamicNetwork.ned $d/
cp mosaik-dir/results.csv mosaik-dir/grafico_*.svg $d/
git rev-parse HEAD > $d/commit.txt
```

### 4. Verificar o determinismo da topologia

```bash
sha256sum omnet-dir/posicoes.json omnet-dir/links.json
```

Em **híbrida/anel/árvore**, os hashes devem ser idênticos entre execuções com os mesmos parâmetros.

### 5. (Opcional) Fixar o ruído de rede no C++

A semente do RNG de jitter/perda espacial só chega ao OMNeT++ se a variável existir **no ambiente do container**. Adicione ao serviço `omnet_sim` do `docker-compose.yml`:

```yaml
  omnet_sim:
    environment:
      - RANDOM_SEED=${RANDOM_SEED:-}
```

e execute com `RANDOM_SEED=123 docker compose up …`. Cada nó usa `RANDOM_SEED + getId()`.

## O que ainda não é reprodutível

| Fonte | Situação | Contorno |
| :--- | :--- | :--- |
| Posições dos periféricos na **estrela** | `random.uniform` sem semente | Inserir `random.seed(int(os.environ.get('RANDOM_SEED', 0)))` no topo de `scenario.py`, ou gerar `posicoes.json` fixo |
| Atrasos `truncnormal`/`exponential` dos canais `Link_*` | Sementes do kernel OMNeT++ | Definir `seed-set` / `num-rngs` no `omnetpp.ini` |
| Versões de `pandas`, `matplotlib`, `numpy`, `pade-agents`, `cppzmq` | Sem *pin* | Fixar em `Dockerfile`/`docker-compose.yml` |

!!! info "Explicação"
    Mais contexto em [Reprodutibilidade na co-simulação](../explanation/reprodutibilidade-cosim.md).

---

## Guias Relacionados

* **Guia:** [Executar com docker compose](executar-docker-compose.md)
* **Referência:** [Variáveis de ambiente](../reference/variaveis-ambiente.md)
