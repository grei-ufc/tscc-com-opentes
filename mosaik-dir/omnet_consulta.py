"""
Simulador Mosaik da rede de comunicação, por mensagem (OpenTES).

É o simulador de comunicação que entra no laço do Mosaik junto com os demais
simuladores da co-simulação. O OMNeT++ roda em processo e laço próprios
(`omnet-dir/ServidorConsulta.cc`, `consulta.ini`) e só conversa com este
simulador, por ZeroMQ.

    agentes (PADE) --msg_out--> Comunicacao (este) --ZMQ--> OMNeT++
    agentes (PADE) <--msg_in--- Comunicacao (este) <--ZMQ--

Uma entidade `No` por agente da rede, com o nome do agente e o nó dele na
topologia do OMNeT++. A cada passo, o simulador recebe em `msg_in` as mensagens
que os agentes enviaram, pergunta ao OMNeT++ o atraso, os saltos e se cada uma
se perde, e devolve em `msg_out` um relatório por mensagem: no nó de destino
quando ela é entregue, no nó de origem quando ela se perde. Todo envio volta
como relatório, então o simulador dos agentes é sempre acordado de novo.

No mercado transativo a negociação inteira acontece dentro de um passo de
15 min do Mosaik. Por isso o laço entre os agentes e este simulador é um laço no
mesmo instante (`world.group()` e conexão `weak` no cenário): cada iteração é
uma leva de mensagens, e o atraso de cada uma é o tempo simulado pelo OMNeT++.

Mensagem (de `msg_in`):   {"id", "de", "para", "bytes", "tipo"}
Relatório (em `msg_out`): {"id", "entregue", "atraso", "saltos"}

Variáveis de ambiente: OMNET_HOST (padrão `omnet`), OMNET_PORT (5556),
OMNET_STARTUP_TIMEOUT_S (180), OMNET_TIMEOUT_MS (120000).
"""

import os
import time

import mosaik_api_v3 as mosaik_api
import zmq

META = {
    'api_version': '3.0',
    'type': 'event-based',
    'models': {
        'No': {
            'public': True,
            # agente: nome do agente PADE ligado a este nó; no: nome do nó na
            # topologia do OMNeT++ (o do nodes_xy.csv do caso, por exemplo "611").
            'params': ['agente', 'no'],
            'attrs': ['msg_in', 'msg_out', 'enviadas', 'perdidas'],
        },
    },
}


class OmnetConsulta(mosaik_api.Simulator):
    def __init__(self):
        super().__init__(META)
        self.contexto = zmq.Context()
        self.socket = None
        self.host = None
        self.port = None
        self.timeout_ms = int(os.environ.get('OMNET_TIMEOUT_MS', 120000))
        self.startup_timeout_s = float(os.environ.get('OMNET_STARTUP_TIMEOUT_S', 180))
        self.nos = {}          # eid -> (agente, no)
        self.eid_do_agente = {}
        self.saida = {}        # eid -> relatórios do passo corrente
        self.contagem = {}     # eid -> [enviadas, perdidas]

    # ── ZeroMQ com o OMNeT++ ─────────────────────────────────────────────
    def _novo_socket(self, timeout_ms):
        s = self.contexto.socket(zmq.REQ)
        s.setsockopt(zmq.LINGER, 0)
        s.setsockopt(zmq.RCVTIMEO, timeout_ms)
        s.setsockopt(zmq.SNDTIMEO, timeout_ms)
        s.connect(f'tcp://{self.host}:{self.port}')
        return s

    def _conectar(self):
        """Espera o OMNeT++ responder ao `info`, com um socket novo a cada tentativa."""
        inicio = time.time()
        while time.time() - inicio < self.startup_timeout_s:
            s = self._novo_socket(2000)
            try:
                s.send_json({'action': 'info'})
                info = s.recv_json()
                s.setsockopt(zmq.RCVTIMEO, self.timeout_ms)
                s.setsockopt(zmq.SNDTIMEO, self.timeout_ms)
                self.socket = s
                print(f"[comunicacao] OMNeT++ em tcp://{self.host}:{self.port}: "
                      f"{info.get('nodes')} nos, {info.get('links')} enlaces, PER medio "
                      f"{info.get('mean_link_per', 0):.4f}, {info.get('mean_hops', 0):.2f} "
                      f"saltos em media, {info.get('unreachable_pairs')} pares sem rota",
                      flush=True)
                return
            except zmq.ZMQError:
                s.close(linger=0)
                time.sleep(0.5)
        raise RuntimeError(f"OMNeT++ nao respondeu em tcp://{self.host}:{self.port} "
                           f"durante {self.startup_timeout_s:.0f} s")

    def _rota(self, de, para, n_bytes):
        try:
            self.socket.send_json({'action': 'route', 'src': de, 'dst': para,
                                   'bytes': int(n_bytes)})
            return self.socket.recv_json()
        except zmq.Again:
            raise RuntimeError(f"OMNeT++ nao respondeu em {self.timeout_ms} ms "
                               f"(tcp://{self.host}:{self.port})") from None

    # ── API do Mosaik ────────────────────────────────────────────────────
    def init(self, sid, time_resolution=1.0, host=None, port=None):
        self.host = host or os.environ.get('OMNET_HOST', 'omnet')
        self.port = int(port or os.environ.get('OMNET_PORT', 5556))
        return self.meta

    def create(self, num, model, agente=None, no=None):
        if num != 1 or agente is None or no is None:
            raise ValueError("crie um No por vez, com `agente` e `no`")
        eid = f'no_{agente}'
        self.nos[eid] = (agente, str(no))
        self.eid_do_agente[agente] = eid
        self.contagem[eid] = [0, 0]
        return [{'eid': eid, 'type': model}]

    def setup_done(self):
        self._conectar()

    def step(self, time, inputs, max_advance):
        self.saida = {}
        mensagens = []
        for eid, attrs in inputs.items():
            for lista in attrs.get('msg_in', {}).values():
                for m in lista or []:
                    mensagens.append((eid, m))
        # Uma consulta por vez, na ordem em que os agentes enviaram: o OMNeT++
        # avança o próprio relógio pelo atraso de cada mensagem.
        for eid_origem, m in sorted(mensagens, key=lambda x: x[1]['id']):
            no_origem = self.nos[eid_origem][1]
            eid_destino = self.eid_do_agente.get(m['para'])
            self.contagem[eid_origem][0] += 1
            if eid_destino is None:
                # Destino sem nó na rede: entregue sem atraso, como no OMNeT++.
                self.saida.setdefault(eid_origem, []).append(
                    {'id': m['id'], 'entregue': True, 'atraso': 0.0, 'saltos': 0})
                continue
            r = self._rota(no_origem, self.nos[eid_destino][1], m.get('bytes', 0))
            relatorio = {'id': m['id'], 'entregue': not r.get('dropped', False),
                         'atraso': float(r.get('delay', 0.0)), 'saltos': int(r.get('hops', 0))}
            if relatorio['entregue']:
                self.saida.setdefault(eid_destino, []).append(relatorio)
            else:
                self.contagem[eid_origem][1] += 1
                self.saida.setdefault(eid_origem, []).append(relatorio)
        return None

    def get_data(self, outputs):
        dados = {}
        for eid, attrs in outputs.items():
            dados[eid] = {}
            for attr in attrs:
                if attr == 'msg_out':
                    if eid in self.saida:
                        dados[eid][attr] = self.saida[eid]
                elif attr == 'enviadas':
                    dados[eid][attr] = self.contagem[eid][0]
                elif attr == 'perdidas':
                    dados[eid][attr] = self.contagem[eid][1]
        return dados

    def finalize(self):
        if self.socket is not None:
            self.socket.close(linger=0)


if __name__ == '__main__':
    mosaik_api.start_simulation(OmnetConsulta())
