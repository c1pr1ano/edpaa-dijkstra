# Trabalho Pratico 2 - EDPAA - 2026/2 - Parte 2 - Questao 2.1
# Aluno: Fabio Cipriano Soave
# Matricula: 2025230364

"""Selecao linear e heap binaria indexada de candidatos"""

from math import isfinite


def _validar_prioridade(distancia, quantidade):
    """Retorna a prioridade com custo e quantidade de vertices"""
    if type(distancia) is not float:
        if isinstance(distancia, bool) or not isinstance(distancia, (int, float)):
            raise TypeError("A prioridade deve ser um int ou float exceto bool.")
        try:
            distancia = float(distancia)
        except OverflowError as erro:
            raise ValueError("A prioridade deve ser representavel como float finito.") from erro
    if not isfinite(distancia) or distancia < 0:
        raise ValueError("A prioridade deve ser finita e nao negativa.")
    if isinstance(quantidade, bool) or not isinstance(quantidade, int):
        raise TypeError("A quantidade do caminho deve ser um inteiro.")
    if quantidade <= 0:
        raise ValueError("A quantidade do caminho deve ser positiva.")
    return distancia, quantidade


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

    def oferecer_ou_melhorar(self, vertice, distancia, quantidade):
        """Retorna True quando insere ou melhora a prioridade"""
        self.__validar_vertice(vertice)
        prioridade = _validar_prioridade(distancia, quantidade)

        prioridade_atual = self.__prioridades[vertice]
        if prioridade_atual is None:
            # Ativa o vertice sem criar entradas duplicadas
            self.__prioridades[vertice] = prioridade
            self.__quantidade += 1
            return True
        if prioridade < prioridade_atual:
            self.__prioridades[vertice] = prioridade
            return True
        return False

    def extrair_minimo(self):
        """Retorna vertice e custo e quantidade ou None se vazio"""
        if self.__quantidade == 0:
            return None

        menor_vertice = None
        menor_prioridade = None
        # Percorre os identificadores em ordem crescente para desempatar
        for vertice, prioridade in enumerate(self.__prioridades):
            if prioridade is not None and (menor_vertice is None or prioridade < menor_prioridade):
                menor_vertice = vertice
                menor_prioridade = prioridade

        # Desativa o candidato sem deslocar os demais elementos
        self.__prioridades[menor_vertice] = None
        self.__quantidade -= 1
        return menor_vertice, menor_prioridade[0], menor_prioridade[1]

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
    """Mantem uma unica entrada por vertice na heap minima"""

    def __init__(self, quantidade_vertices):
        """Cria a heap e os vetores de prioridades e posicoes"""
        if isinstance(quantidade_vertices, bool) or not isinstance(quantidade_vertices, int):
            raise TypeError("A quantidade de vertices deve ser um inteiro.")
        if quantidade_vertices <= 0:
            raise ValueError("Deve existir pelo menos um vertice.")
        self.__heap = []
        self.__prioridades = [None] * quantidade_vertices
        self.__posicoes = [-1] * quantidade_vertices

    def oferecer_ou_melhorar(self, vertice, distancia, quantidade):
        """Insere ou reduz a prioridade sem duplicar o vertice"""
        self.__validar_vertice(vertice)
        prioridade = _validar_prioridade(distancia, quantidade)
        posicao = self.__posicoes[vertice]
        if posicao >= 0 and prioridade >= self.__prioridades[vertice]:
            return False
        self.__prioridades[vertice] = prioridade
        if posicao < 0:
            posicao = len(self.__heap)
            self.__posicoes[vertice] = posicao
            self.__heap.append(vertice)
        # Sobe ate restaurar a prioridade do pai
        while posicao > 0:
            pai = (posicao - 1) // 2
            if not self.__menor(self.__heap[posicao], self.__heap[pai]):
                break
            self.__trocar(posicao, pai)
            posicao = pai
        return True

    def extrair_minimo(self):
        """Retira a raiz e restaura a heap"""
        if not self.__heap:
            return None
        vertice = self.__heap[0]
        prioridade = self.__prioridades[vertice]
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
                if direito < len(self.__heap) and self.__menor(self.__heap[direito], self.__heap[filho]):
                    filho = direito
                if not self.__menor(self.__heap[filho], self.__heap[posicao]):
                    break
                self.__trocar(posicao, filho)
                posicao = filho
        return vertice, prioridade[0], prioridade[1]

    def vazio(self):
        """Informa se nao existem candidatos"""
        return not self.__heap

    def quantidade(self):
        """Retorna a quantidade de candidatos"""
        return len(self.__heap)

    def __menor(self, primeiro, segundo):
        prioridade_primeiro = self.__prioridades[primeiro]
        prioridade_segundo = self.__prioridades[segundo]
        return (prioridade_primeiro < prioridade_segundo or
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
