# Glossário

| Termo | Definição |
| :--- | :--- |
| **ACL** | *Agent Communication Language* (FIPA): formato de mensagens entre agentes |
| **AID** | *Agent Identifier* (`nome@host:porta`) |
| **AMI** | *Advanced Metering Infrastructure*: infraestrutura de medição inteligente |
| **AMS** | *Agent Management System* do PADE |
| **BER** | *Bit Error Rate*: taxa de erro de bit (aqui, modelada espacialmente) |
| **BFS** | Busca em largura; usada para o roteamento estático |
| **Broadcast** | Envio a vários destinatários; aqui, N pacotes unicast |
| **CCO** | Centro de Controle (*Control Center Operations*); raiz da topologia híbrida |
| **Co-simulação** | Execução acoplada de simuladores de domínios diferentes |
| **Concentrador (`con`)** | Nó que agrega medidores (DCU) |
| **CMDENV** | Interface de linha de comando do OMNeT++ (`-u Cmdenv`) |
| **DynamicNetwork.ned** | Rede OMNeT++ gerada pelo `scenario.py` |
| **Fan-out** | Nº de filhos por nível na árvore (`3,2,4`) |
| **FIPA** | Foundation for Intelligent Physical Agents: padrões de agentes |
| **IEC 61850** | Norma de comunicação para subestações |
| **Jitter** | Variação de latência entre pacotes consecutivos |
| **Lock-step** | Avanço sincronizado em passos iguais |
| **Mosaik** | Framework de co-simulação (API v3) |
| **MosaikCon** | Driver do PADE que expõe a API do Mosaik |
| **NED** | Linguagem de descrição de topologia do OMNeT++ |
| **OMNeT++** | Simulador de eventos discretos (C++) |
| **Ontologia** | Campo ACL que aqui também decide se a mensagem vai ao OMNeT++ |
| **PADE** | Python Agent Development Framework |
| **PDR** | *Packet Delivery Ratio*: razão de entrega |
| **PER** | *Packet Error Rate*: probabilidade de pacote com erro |
| **PLC** | *Power Line Communication* |
| **Poll** | Pergunta periódica da raiz/central (`REQUEST`) |
| **RF mesh** | Malha de rádio (Wi-SUN / IEEE 802.15.4g) |
| **REQ/REP** | Padrão ZeroMQ de requisição/resposta alternadas |
| **`time_resolution`** | Segundos simulados por passo do Mosaik (padrão 1,0) |
| **`time_shifted`** | Conexão Mosaik cujo dado chega no passo seguinte |
| **`val_in` / `val_out`** | Atributos de entrada/saída com as mensagens (`\|\|\|`) |
| **ZeroMQ (ZMQ)** | Biblioteca de mensageria usada na ponte Mosaik↔OMNeT++ |
