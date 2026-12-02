"""
cosim: montagem da rede de comunicação que o OMNeT++ simula.

  topologias  a rede sobre o caso (nós, posições e enlaces) e os canais da tese
  radio       modelo de propagação da tese (Friis, Pister-Hack, PER)
  ned         escrita do DynamicNetwork.ned
  ieee13      `python -m cosim.ieee13`: a rede do modo de consulta

Roda dentro do contêiner do OMNeT++, antes da compilação. Só depende da
biblioteca padrão do Python.
"""
