# Contrato de integração: TSCC (`tscc-com-opentes`) no OpenTES

Este documento descreve o que a branch `integration-tscc` entrega à co-simulação
do mercado transativo sobre a IEEE 13 barras (`co-simulation-opentes`), onde
entra como submódulo em `teams/tscc-com-opentes/`.

O TSCC fornece a rede de comunicação em duas partes. O simulador Mosaik de
comunicação entra no laço do Mosaik junto com os demais simuladores, e o OMNeT++
roda em processo e laço próprios e se comunica apenas com o simulador de
comunicação, por ZeroMQ.

---

## 1. Arquitetura

```
             laço único do Mosaik (cenário teams/mosaik-opentes)
   ┌───────────────────────────────────────────────────────────────┐
   │  PadeMarket (TTESO) ──msg_out──▶ Comunicacao (TSCC)           │
   │        ▲                              │                       │
   │        └──────msg_in (weak)───────────┘                       │
   │  DSS e ElecCollector (TSRE)                                   │
   └──────────────────────────────────────│────────────────────────┘
                                          │ ZeroMQ (REQ/REP)
                                 OMNeT++ (ServidorConsulta), laço próprio
```

| Componente | Caminho | Contêiner | Papel |
|---|---|---|---|
| Simulador de comunicação | `mosaik-dir/omnet_consulta.py` | `comunicacao` | simulador Mosaik (event-based): recebe as mensagens dos agentes e devolve os relatórios |
| Imagem do simulador | `mosaik-dir/Dockerfile`, `requirements.txt` | `comunicacao` | Python 3.12, `mosaik-api-v3`, `pyzmq` |
| OMNeT++ | `omnet-dir/ServidorConsulta.cc/.h/.ned`, `consulta.ini` | `omnet` | servidor ZeroMQ por mensagem |
| Nó da rede | `omnet-dir/AgentNode.cc/.ned`, `ExtensaoOpenTES.h` | `omnet` | filas, canais, roteamento por ETX, perda |
| Canais | `omnet-dir/Profiles.ned` | `omnet` | 7 canais: 6TiSCH com TSCH e Wi-SUN FAN (modelo da tese), RF Mesh, PLC, 4G, 5G e cabo |
| Topologia | `cosim/` (`python -m cosim.ieee13`) | `omnet` | gera o `DynamicNetwork.ned` antes da compilação |
| Imagem do OMNeT++ | `omnet-dir/Dockerfile` | `omnet` | OMNeT++ 6.0 com ZeroMQ |

---

## 2. O simulador de comunicação no laço do Mosaik

`OmnetConsulta` (`mosaik-dir/omnet_consulta.py`), API Mosaik 3, tipo
`event-based`, com uma entidade `No` por agente que usa o meio de comunicação.

| Parâmetro | Exemplo | Significado |
|---|---|---|
| `agente` | `prosumer611` | nome do agente PADE ligado a este nó |
| `no` | `611` | nome do nó na topologia do OMNeT++ (o do `nodes_xy.csv` do caso) |

| Atributo | Sentido | Conteúdo |
|---|---|---|
| `msg_in` | entrada | mensagens enviadas pelo agente: `{"id", "de", "para", "bytes", "tipo"}` |
| `msg_out` | saída | relatórios: `{"id", "entregue", "atraso", "saltos"}`, no nó de destino quando a mensagem é entregue, no de origem quando se perde |
| `enviadas`, `perdidas` | saída | contadores do nó |

A cada passo, o simulador consulta o OMNeT++ uma vez por mensagem, na ordem de
envio, e devolve um relatório por mensagem. Todo envio volta como relatório, e
por isso o simulador dos agentes é sempre acordado de novo.

No cenário, o simulador dos agentes e o de comunicação são iniciados num
`world.group()`, e a volta (`No.msg_out` → `AgenteRede.msg_in`) é uma conexão
`weak`. Assim o laço se repete no mesmo instante do Mosaik, e a negociação do
dia seguinte, com cerca de 3.000 mensagens, acontece dentro do passo de 15 min,
uma leva de mensagens por iteração. O OpenDSS e o coletor só recebem o resultado
final de cada instante. O atraso de cada mensagem é o tempo simulado pelo
OMNeT++ e entra na contabilidade dos ciclos do mercado e no traço de mensagens,
sem espera em relógio real.

---

## 3. O OMNeT++: consulta por mensagem

```bash
python -m cosim.ieee13 --posicoes nodes_xy.csv --canal Link_6TiSCH_TSCH \
    --topologia malha --subestacao radio --ned omnet-dir/DynamicNetwork.ned
cd omnet-dir && ./sim_exec -u Cmdenv -f consulta.ini
```

| Pedido | Resposta |
|---|---|
| `{"action": "route", "src": "611", "dst": "0", "bytes": 656}` | `{"status": "ok", "dropped": false, "delay": 24.19, "hops": 2, "frames": 6}` |
| `{"action": "info"}` | nós, enlaces, PER médio, saltos médios e pares sem rota |
| `{"action": "stop"}` | encerra a simulação |

Cada consulta injeta um `AgentPacket` no `AgentNode` de origem, e a simulação o
leva pelos nós, filas e canais até a entrega ou o descarte. Os nomes aceitos são
o do módulo (`agent_611`) ou o do caso (`611`, `DSO`). O `consulta.ini` usa
roteamento por ETX da mensagem e propagação de 3,336 ns/m nos meios não guiados.

---

## 4. Topologia IEEE 13 (`cosim.topologias.montar_ieee13`)

Os 18 nós vêm do `nodes_xy.csv` do caso, que traz o concentrador (`0`), o DSO e
o mercado na subestação e as 15 barras. O nome `611` vira `agent_611`, e `DSO`
vira `agent_dso`. Como as posições vêm desse arquivo, outro caso do TSRE com o
seu `nodes_xy.csv` usa a mesma montagem.

| Opção | Valores | O que faz |
|---|---|---|
| `topologia` | `estrela`, `malha` (padrão na co-simulação) | na malha, os enlaces são os pares com PER abaixo de 0,5 no modelo de rádio da tese, com rotas de vários saltos |
| `subestacao` | `cabo`, `radio` (padrão na co-simulação) | concentrador, DSO e mercado por `Link_Wired`, ou pelo rádio, como na tese |
| `enlaces` | um `tisch_links.csv` | repete a topologia de rádio e os PER de uma execução anterior; sem ele, o levantamento é sorteado com a `semente` |
| `radio` | `cosim.radio.Radio(...)` | frequência, potência, ganhos e taxa do Wi-SUN (a sensibilidade sobe 10 log10(R / 50 kbps)) |
| `cells` | inteiro | cells por slotframe do `Link_6TiSCH_TSCH` |

---

## 5. Canais do modelo da tese

`Link_6TiSCH_TSCH` e `Link_WiSUN_FAN` reproduzem a rede LPWA de Melo (2022,
seção 6.1.5). Neles, o atraso e a perda de cada salto vêm do MAC do rádio,
calculados no `AgentNode`.

- No TSCH, cada *cell* leva um quadro de 127 B, há `cells` *cells* por
  *slotframe* de 4,04 s, a mensagem é fragmentada e cada quadro tem até 3
  retentativas. A perda de um fragmento implica a perda da mensagem.
- No Wi-SUN FAN, o acesso é por CSMA/CA não sincronizado, com quadro de até
  1280 B, recuo, tempo no ar, reversão, ACK e LIFS. A taxa (50, 150 ou 300 kbps)
  entra pelo parâmetro `taxa_bps` do enlace.

O PER de cada enlace (`per_enlace`) sai de `cosim/radio.py`.

## 6. Canais de taxa fixa

`RFMesh`, `PLC`, `Link_4G`, `Link_5G` e `Link_Wired` seguem o modelo próprio do
`AgentNode`, com a taxa, o atraso e o PER declarados no `Profiles.ned`, a perda
pela distância e uma fila de 5 pacotes por porta. O `Link_Wired` também liga
concentrador, DSO e mercado quando a subestação é por cabo.

---

## 7. Conferência

As 2.978 mensagens reais de um dia de mercado, enviadas ao servidor 6TiSCH de
referência do `co-simulation-opentes` (`Tisch.cc`) e a este OMNeT++, com a
mesma topologia de rádio:

| Canal | Servidor | Perdas | Atraso mediano | Mensagens ≥ 20 kB (mediana) | Saltos médios |
|---|---|---:|---:|---:|---:|
| 6TiSCH | `Tisch.cc` | 0 | 4,21 s | 388,5 s | 1,461 |
| 6TiSCH | TSCC, `Link_6TiSCH_TSCH` | 0 | 4,20 s | 388,1 s | 1,461 |
| Wi-SUN FAN 50 kbps | `Tisch.cc` | 0 | 0,433 s | 4,37 s | 1,461 |
| Wi-SUN FAN 50 kbps | TSCC, `Link_WiSUN_FAN` | 0 | 0,433 s | 4,37 s | 1,461 |

Com a rede no laço do Mosaik, o mercado converge nas mesmas 42 rodadas, com o
ciclo 3 entre 472 e 541 s de rede (contra 474 a 541 s com o servidor da tese) e
o mesmo resultado elétrico.

---

## 8. O que fica na `main`

Continuam na branch `main` deste repositório a co-simulação passo a passo do
TSCC (`MosaikBridge`, `omnetpp.ini`, `scenario.py` e agentes de teste por
topologia), as topologias genéricas estrela, malha, anel, árvore e híbrida com
seus painéis e canais (fibra, celular 2G a 5G, Wi-Fi), os canais `Link_6TiSCH` e
`Link_WiSUN` de taxa fixa, as interfaces Streamlit e de terminal, o emulador, os
testes, o CI e o artigo. A branch de integração guarda só o que a co-simulação
do OpenTES usa.
