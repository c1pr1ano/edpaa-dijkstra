# Trabalho Pratico 2 - EDPAA - 2026/2 - Parte 2 - Questao 2.1
# Aluno: Fabio Cipriano Soave
# Matricula: 2025230364

"""Calculo dos caminhos minimos com selecao linear ou heap"""

from math import isfinite

if __package__:
    from .caminhos_minimos import CaminhosMinimos
    from .candidatos import Candidatos, CandidatosHeap
else:
    from caminhos_minimos import CaminhosMinimos
    from candidatos import Candidatos, CandidatosHeap


def dijkstra(grafo, origem):
    """Calcula os caminhos usando selecao linear"""
    return _calcular(grafo, origem, Candidatos)


def dijkstra_heap(grafo, origem):
    """Calcula os caminhos usando heap minima"""
    return _calcular(grafo, origem, CandidatosHeap)


def _calcular(grafo, origem, tipo_candidatos):
    """Compartilha a inicializacao e os relaxamentos"""
    quantidade_vertices = grafo.quantidade_vertices()
    caminhos = CaminhosMinimos(quantidade_vertices, origem)
    candidatos = tipo_candidatos(quantidade_vertices)
    candidatos.oferecer_ou_melhorar(origem, 0.0, 1)
    destinos_com_overflow = set()

    while not candidatos.vazio():
        # Seleciona pelo custo e pela quantidade de vertices
        vertice, distancia, quantidade = candidatos.extrair_minimo()
        caminhos.finalizar(vertice)
        nova_quantidade = quantidade + 1
        for destino, peso in grafo.adjacentes(vertice):
            distancia_atual = caminhos.distancia_pendente(destino)
            if distancia_atual is None:
                continue
            nova_distancia = distancia + peso
            if not isfinite(nova_distancia):
                # Aguarda outra rota com custo representavel
                destinos_com_overflow.add(destino)
                continue

            # Melhora o custo ou reduz a quantidade em caso de empate
            if (nova_distancia < distancia_atual or
                    (nova_distancia == distancia_atual and
                     nova_quantidade < caminhos.quantidade_no_caminho(destino))):
                caminhos.atualizar(destino, nova_distancia, vertice, nova_quantidade)
                candidatos.oferecer_ou_melhorar(destino, nova_distancia, nova_quantidade)

    # Separa custo fora do limite de vertice inalcancavel
    for destino in destinos_com_overflow:
        if not caminhos.alcancavel(destino):
            raise OverflowError("O custo minimo de um vertice alcancavel excede o limite finito de float.")
    return caminhos
