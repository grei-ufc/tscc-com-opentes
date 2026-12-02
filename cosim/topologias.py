"""
cosim.topologias: Montagem da rede de comunicação sobre o caso elétrico.

`montar_ieee13` devolve uma `Rede` (nós com posição, enlaces com o canal NED e
o levantamento de rádio), sem efeitos colaterais. As posições vêm do
`nodes_xy.csv` do caso, gerado pelo TSRE.

Reprodutibilidade: com a mesma semente, a função devolve exatamente a mesma
rede (listas em ordem determinística; nunca se itera um set).
"""

import csv
import random
from dataclasses import dataclass, field

from cosim import radio as _radio

__all__ = ['CANAIS_TESE', 'Rede', 'ler_posicoes', 'montar_ieee13']

# Canais cujo atraso e perda por salto vêm do MAC do rádio (ExtensaoOpenTES.h).
CANAIS_TESE = ('Link_6TiSCH_TSCH', 'Link_WiSUN_FAN')


@dataclass
class Rede:
    nos: list                                   # [{'id', 'x', 'y', 'tipo', 'camada', 'nome'}]
    links: list                                 # [{'origem', 'destino', 'tipo', 'params'?}]
    # Levantamento de rádio dos pares de nós (formato tisch_links.csv), quando a
    # rede usa o modelo de rádio da tese.
    levantamento: list = field(default_factory=list, compare=False, repr=False)


def _link(origem, destino, tipo):
    return {'origem': origem, 'destino': destino, 'tipo': tipo}


def ler_posicoes(caminho, central='0'):
    """Nós a partir do `nodes_xy.csv` do caso (colunas node, x_m, y_m).

    O nó se chama agent_<nome em minúsculas>: "611" -> agent_611, "DSO" ->
    agent_dso. O `central` (o concentrador da subestação), o DSO e o Market
    formam a camada de controle.
    """
    nos = []
    with open(caminho, newline='', encoding='utf-8') as f:
        for r in csv.DictReader(f):
            nome = r['node'].strip()
            controle = nome == central or nome.lower() in ('dso', 'market')
            nos.append({'id': 'agent_' + nome.lower(), 'x': float(r['x_m']), 'y': float(r['y_m']),
                        'tipo': 'Central' if nome == central else 'Periferico',
                        'camada': 'controle' if controle else 'periferico', 'nome': nome})
    return nos


def _params_canal(tipo, per, radio, cells):
    """Parâmetros NED do enlace nos canais da tese (o PER sai do modelo de rádio)."""
    if tipo not in CANAIS_TESE:
        return None
    params = {'per_enlace': f'{per:g}'}
    if tipo == 'Link_6TiSCH_TSCH' and cells:
        params['cells'] = str(int(cells))
    if tipo == 'Link_WiSUN_FAN':
        params['taxa_bps'] = f'{radio.taxa_bps:g}'
    return params


def montar_ieee13(tipos_rede, posicoes, topologia='malha', subestacao='radio',
                  enlaces=None, radio=None, semente=0, cells=None, central='0'):
    """Rede de comunicação sobre o caso: concentrador, DSO, mercado e as barras.

    tipos_rede : canais de Profiles.ned; vários se alternam entre os enlaces.
    posicoes   : `nodes_xy.csv` do caso (colunas node, x_m, y_m). Qualquer caso
                 com esse arquivo serve, não só o IEEE 13.
    topologia  : 'malha', em que os enlaces são os pares com PER abaixo do
                 limiar no modelo de rádio da tese (cosim/radio.py), com
                 roteamento multissalto; ou 'estrela', cada barra ligada direto
                 ao concentrador.
    subestacao : 'radio' (concentrador, DSO e mercado também pelo rádio, como
                 na tese) ou 'cabo' (os três por Link_Wired).
    enlaces    : `tisch_links.csv` de uma execução anterior, para repetir a
                 mesma topologia de rádio e os mesmos PER; sem ele, o
                 levantamento é sorteado com a `semente`.
    radio      : cosim.radio.Radio (frequência, potência, taxa do Wi-SUN...).
    cells      : cells por slotframe do Link_6TiSCH_TSCH.
    central    : nome do concentrador no `nodes_xy.csv`.
    """
    if topologia not in ('estrela', 'malha'):
        raise ValueError(f"topologia desconhecida: {topologia!r} (estrela ou malha)")
    if subestacao not in ('cabo', 'radio'):
        raise ValueError(f"subestacao desconhecida: {subestacao!r} (cabo ou radio)")
    canais = list(tipos_rede)
    if not canais:
        raise ValueError('nenhum canal informado')
    radio = radio or _radio.Radio()
    nos = ler_posicoes(posicoes, central)
    hub = 'agent_' + central.lower()
    controle = {n['id'] for n in nos if n['camada'] == 'controle'}
    barras = [n for n in nos if n['camada'] == 'periferico']

    # Estrela: os pares são impostos pela topologia. Malha: saem do rádio.
    estrela = [(hub, c) for c in sorted(controle - {hub}, key=[n['id'] for n in nos].index)]
    estrela += [(hub, b['id']) for b in barras]
    usa_radio = topologia == 'malha' or any(c in CANAIS_TESE for c in canais)
    per = {}
    pares = estrela
    levantamento = []
    if usa_radio:
        if enlaces:
            levantamento = _radio.ler_enlaces(enlaces, [dict(n) for n in nos])
        else:
            levantamento = _radio.levantar_enlaces(
                [dict(n) for n in nos], radio, random.Random(semente),
                impostos=estrela if topologia == 'estrela' else None)
        per = {frozenset((r['id_i'], r['id_j'])): r['per'] for r in levantamento}
        if topologia == 'malha':
            pares = [(r['id_i'], r['id_j']) for r in levantamento if r['adjacent']]

    links, k = [], 0
    for a, b in pares:
        if subestacao == 'cabo' and a in controle and b in controle:
            links.append(_link(a, b, 'Link_Wired'))
            continue
        if topologia == 'estrela' and b in controle:
            tipo = canais[0]          # subestação por rádio, na estrela
        else:
            tipo = canais[k % len(canais)]
            k += 1
        link = _link(a, b, tipo)
        params = _params_canal(tipo, per.get(frozenset((a, b)), 0.0), radio, cells)
        if params:
            link['params'] = params
        links.append(link)

    return Rede(nos=nos, links=links, levantamento=levantamento)
