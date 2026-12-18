# Como Alterar o Número de Passos da Simulação

## Problema

O `README.md` do projeto lista uma variável `SIM_STEPS` (padrão 20), mas mudá-la não altera a duração da co-simulação.

## Diagnóstico

No `scenario.py` a duração está **fixa no código**:

```python
if __name__ == '__main__':
    world = mosaik.World(sim_config)
    create_scenario(world)
    world.run(until=20)          # ← 20 passos (t = 0 … 19)
```

`SIM_STEPS` só é lida pelo **emulador de testes** (`tests/omnet_zmq_emulator.py`), para limitar o número de passos que ele atende. O `docker-compose.yml` também não a repassa aos containers.

## Solução

### Passo 1: Ler `SIM_STEPS` no `scenario.py`

```python title="mosaik-dir/scenario.py"
SIM_STEPS = int(os.environ.get('SIM_STEPS', 20))
# …
if __name__ == '__main__':
    world = mosaik.World(sim_config)
    create_scenario(world)
    world.run(until=SIM_STEPS)
```

### Passo 2: Repassar a variável ao container

```yaml title="docker-compose.yml"
  mosaik_master:
    environment:
      - SIM_STEPS=${SIM_STEPS:-20}
      # … demais variáveis
```

### Passo 3: Executar

```bash
SIM_STEPS=60 TOPOLOGY=anel NUM_PERIFERICOS=6 docker compose up --build \
  --abort-on-container-exit --exit-code-from mosaik_master
```

## O que muda com mais passos

* O `results.csv` cresce **linearmente** com passos × nós × atributos (9 atributos por nó e passo).
* Mais passos significam mais eventos no OMNeT++ (`sim-time-limit = 1000s` no `omnetpp.ini` — com resolução de 1 s, **no máximo ~1000 passos**).
* Em topologias multi-salto, o *poll* da raiz/CCO a cada 5 passos (`tempo % 5 == 0`) ocorre mais vezes.

!!! warning "Limite de `sim-time-limit`"
    Com `world.run(until=N)` e `time_resolution=1.0`, o tempo simulado do OMNeT++ chega a $N$ segundos. Se $N>1000$, aumente `sim-time-limit` em `omnet-dir/omnetpp.ini`.

## Verificação

```bash
python3 -c "import pandas as pd; print(pd.read_csv('mosaik-dir/results.csv').Tempo.max())"
```

Deve imprimir `SIM_STEPS - 1`.

---

## Guias Relacionados

* 💡 **Conceito:** [Sincronismo lock-step](../explanation/sincronismo-lockstep.md)
* 📖 **Referência:** [Variáveis de ambiente](../reference/variaveis-ambiente.md) · [Discrepâncias conhecidas](../reference/discrepancias-conhecidas.md)
