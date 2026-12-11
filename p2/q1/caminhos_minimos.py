# Trabalho Pratico 2 - EDPAA - 2026/2 - Parte 2 - Questao 2.1
# Aluno: Fabio Cipriano Soave
# Matricula: 2025230364

"""Armazenamento dos custos e das quantidades e dos predecessores"""

from math import isfinite


class CaminhosMinimos:
    """Guarda as informacoes dos caminhos a partir de uma origem"""

    def __init__(self, quantidade_vertices, origem):
        """Inicializa as informacoes para os identificadores do grafo"""
        if isinstance(quantidade_vertices, bool) or not isinstance(quantidade_vertices, int):
            raise TypeError("A quantidade de vertices deve ser um inteiro.")
        if quantidade_vertices <= 0:
            raise ValueError("Deve existir pelo menos um vertice.")
        if isinstance(origem, bool) or not isinstance(origem, int):
            raise TypeError("A origem deve ser um identificador inteiro.")
        if origem < 0 or origem >= quantidade_vertices:
            raise IndexError("Identificador da origem fora dos limites.")

        self.__origem = origem
        # Inicializa somente a origem com distancia zero
        self.__distancias = [float("inf")] * quantidade_vertices
        self.__distancias[origem] = 0.0
        self.__quantidades = [None] * quantidade_vertices
        self.__quantidades[origem] = 1
        self.__predecessores = [None] * quantidade_vertices
        self.__finalizados = [False] * quantidade_vertices

    def origem(self):
        """Retorna o identificador da origem"""
        return self.__origem

    def quantidade_vertices(self):
        """Retorna a quantidade de vertices"""
        return len(self.__distancias)

    def distancia(self, vertice):
        """Retorna a distancia armazenada para o vertice"""
        self.__validar_vertice(vertice)
        return self.__distancias[vertice]

    def distancia_pendente(self, vertice):
        """Retorna a distancia ou None quando finalizado"""
        if isinstance(vertice, bool) or not isinstance(vertice, int):
            raise TypeError("O identificador do vertice deve ser inteiro.")

        if vertice < 0 or vertice >= len(self.__distancias):
            raise IndexError("Identificador de vertice fora dos limites.")

        if self.__finalizados[vertice]:
            return None

        return self.__distancias[vertice]

    def predecessor(self, vertice):
        """Retorna o predecessor ou None quando estiver indefinido"""
        self.__validar_vertice(vertice)
        return self.__predecessores[vertice]

    def quantidade_no_caminho(self, vertice):
        """Retorna a quantidade de vertices ou None se inalcancavel"""
        self.__validar_vertice(vertice)
        return self.__quantidades[vertice]

    def atualizar(self, vertice, distancia, predecessor, quantidade):
        """Armazena as informacoes sem decidir o relaxamento"""
        self.__validar_vertice(vertice)
        if predecessor is not None:
            self.__validar_vertice(predecessor)
        if type(distancia) is not float:
            if isinstance(distancia, bool) or not isinstance(distancia, (int, float)):
                raise TypeError("A distancia deve ser um int ou float exceto bool.")
            try:
                distancia = float(distancia)
            except OverflowError as erro:
                raise ValueError("A distancia deve ser representavel como float finito.") from erro
        if not isfinite(distancia) or distancia < 0:
            raise ValueError("A distancia deve ser finita e nao negativa.")
        if vertice == self.__origem and (distancia != 0 or predecessor is not None):
            raise ValueError("A origem deve manter distancia zero e predecessor None.")
        if isinstance(quantidade, bool) or not isinstance(quantidade, int):
            raise TypeError("A quantidade do caminho deve ser um inteiro.")
        if quantidade <= 0:
            raise ValueError("A quantidade do caminho deve ser positiva.")
        if vertice == self.__origem and quantidade != 1:
            raise ValueError("O caminho da origem deve conter somente a origem.")

        # Impede a alteracao de vertices finalizados
        if self.__finalizados[vertice]:
            raise ValueError("O vertice ja foi finalizado.")

        # Altera as informacoes somente apos validar os argumentos
        self.__distancias[vertice] = distancia
        self.__predecessores[vertice] = predecessor
        self.__quantidades[vertice] = quantidade

    def finalizar(self, vertice):
        """Marca o vertice como finalizado"""
        self.__validar_vertice(vertice)
        self.__finalizados[vertice] = True

    def finalizado(self, vertice):
        """Informa se o vertice esta finalizado"""
        self.__validar_vertice(vertice)
        return self.__finalizados[vertice]

    def alcancavel(self, vertice):
        """Informa se o vertice possui distancia finita"""
        self.__validar_vertice(vertice)
        return isfinite(self.__distancias[vertice])

    def reconstruir(self, vertice):
        """Retorna o caminho do destino ate a origem ou None se inalcancavel"""
        self.__validar_vertice(vertice)
        if not isfinite(self.__distancias[vertice]):
            return None

        caminho = []
        visitados = set()
        atual = vertice
        while True:
            # Interrompe cadeias que repetem um vertice
            if atual in visitados:
                raise ValueError("Ciclo na cadeia de predecessores.")
            if not isfinite(self.__distancias[atual]):
                raise ValueError("A cadeia passa por um vertice inalcancavel.")
            visitados.add(atual)
            caminho.append(atual)
            if atual == self.__origem:
                return caminho

            # Segue os predecessores sem usar recursividade
            atual = self.__predecessores[atual]
            if atual is None:
                raise ValueError("A cadeia de predecessores nao chega a origem.")

    def __validar_vertice(self, vertice):
        """Verifica o tipo e os limites do identificador"""
        if isinstance(vertice, bool) or not isinstance(vertice, int):
            raise TypeError("O identificador do vertice deve ser inteiro.")
        if vertice < 0 or vertice >= len(self.__distancias):
            raise IndexError("Identificador de vertice fora dos limites.")
