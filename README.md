# tscc-com-opentes: a rede de comunicação do OpenTES

Branch `integration-tscc`, a versão deste repositório que entra na co-simulação
[co-simulation-opentes](https://github.com/grei-ufc/co-simulation-opentes) como
submódulo em `teams/tscc-com-opentes`. Ela guarda só o que o mercado transativo
sobre a IEEE 13 barras usa. As demais topologias e canais, a co-simulação
passo a passo com agentes de teste, as interfaces (Streamlit e terminal), os
painéis, os testes e o artigo continuam na branch `main`.

[Grupo de Redes Elétricas Inteligentes (GREI), UFC](https://github.com/grei-ufc)

## O papel no projeto

```mermaid
flowchart LR
    A[agentes PADE<br/>TTESO] -- msg_out --> C[omnet_consulta.py<br/>simulador Mosaik de comunicação]
    C -- relatórios, msg_in --> A
    C <-- ZeroMQ --> O[OMNeT++<br/>ServidorConsulta, laço próprio]
    subgraph M[laço único do Mosaik]
        A
        C
    end
```

O simulador de comunicação, `mosaik-dir/omnet_consulta.py`, fica no laço do
Mosaik. Cada agente da rede é uma entidade dele, ligada à entidade do agente no
simulador PADE. As mensagens chegam em `msg_in`, e para cada uma ele consulta o
OMNeT++ sobre o atraso, os saltos e a perda, e devolve um relatório em
`msg_out`.

O OMNeT++ fica fora do laço, em processo próprio (`omnet-dir/ServidorConsulta.cc`,
`consulta.ini`), e se comunica apenas com o simulador de comunicação, por
ZeroMQ. Cada consulta injeta um pacote no `AgentNode` de origem, e a simulação o
leva pelos nós, filas e canais da topologia.

Como a negociação do mercado acontece dentro de um passo de 15 min, o laço entre
os agentes e a rede se repete no mesmo instante do Mosaik, uma leva de mensagens
por iteração (grupo e conexão `weak` no cenário).

## O que há aqui

```
omnet-dir/
  Dockerfile                    imagem do OMNeT++ 6.0 com ZeroMQ
  AgentNode.cc/.ned             o nó: filas, canais, roteamento, perda
  ExtensaoOpenTES.h             canais da tese, roteamento por ETX, nomes por arquivo
  ServidorConsulta.cc/.h/.ned   o lado OMNeT++ da consulta por mensagem
  AgentPacket.msg, _m.cc, _m.h  o pacote
  Profiles.ned                  os 7 canais (2 do modelo da tese e 5 de taxa fixa)
  consulta.ini                  a configuração da simulação
cosim/
  topologias.py                 montagem da rede sobre o caso (montar_ieee13)
  radio.py                      modelo de propagação da tese (Friis, Pister-Hack, PER)
  ned.py                        escrita do DynamicNetwork.ned
  ieee13.py                     python -m cosim.ieee13: a rede da co-simulação
mosaik-dir/
  Dockerfile, requirements.txt  imagem do simulador de comunicação
  omnet_consulta.py             o simulador Mosaik de comunicação
docs/INTEGRACAO_OPENTES.md      contrato com a co-simulação
```

## Canais e topologia

`python -m cosim.ieee13` monta a IEEE 13 com as posições do `nodes_xy.csv` do
caso. Na co-simulação, as variáveis do `docker-compose.yaml` escolhem o canal,
a topologia e a subestação.

| Variável | Valores |
|---|---|
| `TSCC_CANAL` | `Link_6TiSCH_TSCH` (padrão) e `Link_WiSUN_FAN`, o modelo da tese; `RFMesh`, `PLC`, `Link_4G`, `Link_5G` e `Link_Wired`, de taxa fixa |
| `TSCC_TOPOLOGIA` | `malha` (padrão; enlaces pelo modelo de rádio da tese) ou `estrela` |
| `TSCC_SUBESTACAO` | `radio` (padrão) ou `cabo`, para concentrador, DSO e mercado |
| `TISCH_CELLS`, `TISCH_RATE_BPS` | *cells* por enlace no TSCH e taxa do Wi-SUN FAN |

## Rodar

Na co-simulação, o `./run.sh market` da raiz sobe os contêineres `omnet` e
`comunicacao`, e fora dela o OMNeT++ pode ser montado e executado isolado com os
comandos abaixo.

```bash
python3 -m cosim.ieee13 --posicoes nodes_xy.csv --canal Link_6TiSCH_TSCH \
    --topologia malha --subestacao radio --ned omnet-dir/DynamicNetwork.ned
cd omnet-dir && opp_makemake -f --deep -o sim_exec -lzmq && make
./sim_exec -u Cmdenv -f consulta.ini      # espera consultas na porta 5556
```

## Autoria

A rede de comunicação, os canais e as topologias são da equipe TSCC do OpenTES.
O modo de consulta, os canais da tese e o simulador de comunicação no laço do
Mosaik vieram da integração do OpenTES (TTESO), a partir do servidor 6TiSCH do
`co-simulation-opentes`.
