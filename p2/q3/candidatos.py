# Trabalho Pratico 2 - EDPAA - 2026/2 - Parte 2 - Questao 2.3
# Aluno: Fabio Cipriano Soave
# Matricula: 2025230364

"""Selecao linear e max heap binaria indexada de candidatos"""

from math import isfinite


def _validar_prioridade(distancia):
    """Converte uma prioridade valida para float"""
    if type(distancia) is not float:
        if isinstance(distancia, bool) or not isinstance(distancia, (int, float)):
            raise TypeError("A prioridade deve ser um int ou float exceto bool.")
        try:
            distancia = float(distancia)
        except OverflowError as erro:
            raise ValueError("A prioridade deve ser representavel como float finito.") from erro
    if not isfinite(distancia) or distancia < 0:
        raise ValueError("A prioridade deve ser finita e nao negativa.")
    return distancia


class Candidatos:
    """Guarda os candidatos ativos e suas prioridades"""

    def __init__(self, quantidade_vertices):
        """Cria a estrutura sem candidatos ativos"""
        if isinstance(quantidade_vertices, bool) or not isinstance(quantidade_vertices, int):
            raise TypeError("A quantidade de vertices deve ser um inteiro.")
        if quantidade_vertices <= 0:
            raise ValueError("Deve existir pelo menos um vertice.")

        # None indica que o vertice nao esta entre os candidatos
        self.__prioridades = [None] * quantidade_vertices
        self.__quantidade = 0

    def oferecer_ou_melhorar(self, vertice, distancia):
        """Retorna True quando insere ou melhora a prioridade"""
        self.__validar_vertice(vertice)
        distancia = _validar_prioridade(distancia)

        prioridade_atual = self.__prioridades[vertice]
        if prioridade_atual is None:
            # Ativa o vertice sem criar entradas duplicadas
            self.__prioridades[vertice] = distancia
            self.__quantidade += 1
            return True
        if distancia < prioridade_atual:
            self.__prioridades[vertice] = distancia
            return True
        return False

    def extrair_minimo(self):
        """Retorna o par vertice e prioridade ou None se estiver vazio"""
        if self.__quantidade == 0:
            return None

        menor_vertice = None
        menor_distancia = None
        # Percorre os identificadores em ordem crescente para desempatar
        for vertice, distancia in enumerate(self.__prioridades):
            if distancia is not None and (menor_vertice is None or distancia < menor_distancia):
                menor_vertice = vertice
                menor_distancia = distancia

        # Desativa o candidato sem deslocar os demais elementos
        self.__prioridades[menor_vertice] = None
        self.__quantidade -= 1
        return menor_vertice, menor_distancia

    def vazio(self):
        """Informa se nao existem candidatos ativos"""
        return self.__quantidade == 0

    def quantidade(self):
        """Retorna a quantidade de candidatos ativos"""
        return self.__quantidade

    def __validar_vertice(self, vertice):
        """Verifica o tipo e os limites do identificador"""
        if isinstance(vertice, bool) or not isinstance(vertice, int):
            raise TypeError("O identificador do vertice deve ser inteiro.")
        if vertice < 0 or vertice >= len(self.__prioridades):
            raise IndexError("Identificador de vertice fora dos limites.")


class CandidatosHeap:
    """Mantem uma unica entrada por vertice na max heap"""

    def __init__(self, quantidade_vertices):
        """Cria a heap e os vetores de prioridades e posicoes"""
        if isinstance(quantidade_vertices, bool) or not isinstance(quantidade_vertices, int):
            raise TypeError("A quantidade de vertices deve ser um inteiro.")
        if quantidade_vertices <= 0:
            raise ValueError("Deve existir pelo menos um vertice.")
        self.__heap = []
        self.__prioridades = [None] * quantidade_vertices
        self.__posicoes = [-1] * quantidade_vertices

    def oferecer_ou_melhorar(self, vertice, distancia):
        """Insere ou aumenta a prioridade invertida sem duplicar o vertice"""
        self.__validar_vertice(vertice)
        # Uma distancia menor recebe uma prioridade maior
        prioridade = -_validar_prioridade(distancia)
        posicao = self.__posicoes[vertice]
        if posicao >= 0 and prioridade <= self.__prioridades[vertice]:
            return False
        self.__prioridades[vertice] = prioridade
        if posicao < 0:
            posicao = len(self.__heap)
            self.__posicoes[vertice] = posicao
            self.__heap.append(vertice)
        # Sobe ate restaurar a prioridade do pai
        while posicao > 0:
            pai = (posicao - 1) // 2
            if not self.__maior(self.__heap[posicao], self.__heap[pai]):
                break
            self.__trocar(posicao, pai)
            posicao = pai
        return True

    def extrair_minimo(self):
        """Retira a maior prioridade e devolve a menor distancia real"""
        if not self.__heap:
            return None
        vertice = self.__heap[0]
        # Desfaz a inversao antes de devolver a distancia
        distancia = -self.__prioridades[vertice]
        ultimo = self.__heap.pop()
        self.__posicoes[vertice] = -1
        self.__prioridades[vertice] = None
        if self.__heap:
            self.__heap[0] = ultimo
            self.__posicoes[ultimo] = 0
            posicao = 0
            while 2 * posicao + 1 < len(self.__heap):
                filho = 2 * posicao + 1
                direito = filho + 1
                if direito < len(self.__heap) and self.__maior(self.__heap[direito], self.__heap[filho]):
                    filho = direito
                if not self.__maior(self.__heap[filho], self.__heap[posicao]):
                    break
                self.__trocar(posicao, filho)
                posicao = filho
        return vertice, distancia

    def vazio(self):
        """Informa se nao existem candidatos"""
        return not self.__heap

    def quantidade(self):
        """Retorna a quantidade de candidatos"""
        return len(self.__heap)

    def __maior(self, primeiro, segundo):
        prioridade_primeiro = self.__prioridades[primeiro]
        prioridade_segundo = self.__prioridades[segundo]
        return (prioridade_primeiro > prioridade_segundo or
                (prioridade_primeiro == prioridade_segundo and primeiro < segundo))

    def __trocar(self, primeira, segunda):
        heap = self.__heap
        posicoes = self.__posicoes

        a = heap[primeira]
        b = heap[segunda]

        heap[primeira] = b
        heap[segunda] = a

        posicoes[a] = segunda
        posicoes[b] = primeira

    def __validar_vertice(self, vertice):
        if isinstance(vertice, bool) or not isinstance(vertice, int):
            raise TypeError("O identificador do vertice deve ser inteiro.")
        if vertice < 0 or vertice >= len(self.__prioridades):
            raise IndexError("Identificador de vertice fora dos limites.")
