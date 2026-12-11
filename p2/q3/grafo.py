# Trabalho Pratico 2 - EDPAA - 2026/2 - Parte 2 - Questao 2.3
# Aluno: Fabio Cipriano Soave
# Matricula: 2025230364

"""Representacoes convencional e compacta do grafo"""

from array import array
from math import isfinite


class Grafo:
    """Guarda os vertices e as arestas direcionadas de pesos positivos"""

    def __init__(self, nomes_vertices, compacto=False):
        """Cria um grafo sem arestas com os nomes recebidos"""
        if isinstance(nomes_vertices, (str, bytes)):
            raise TypeError("Forneca uma colecao de nomes, nao uma string isolada.")
        if not isinstance(compacto, bool):
            raise TypeError("A escolha da representacao deve ser booleana.")

        # Copia os nomes para proteger a ordem dos vertices
        self.__nomes = list(nomes_vertices)
        if not self.__nomes:
            raise ValueError("O grafo deve possuir pelo menos um vertice.")

        # Associa cada nome ao seu identificador
        self.__indices = {}
        for indice, nome in enumerate(self.__nomes):
            if not isinstance(nome, str):
                raise TypeError("Cada nome de vertice deve ser uma string.")
            if not nome.strip():
                raise ValueError("O nome de um vertice nao pode ser vazio.")
            if nome in self.__indices:
                raise ValueError("Os nomes dos vertices devem ser distintos.")
            self.__indices[nome] = indice

        # Cria uma lista de arestas separada para cada vertice
        self.__compacto = compacto
        if compacto:
            self.__adjacencias = [(array('I'), array('d')) for _ in self.__nomes]
        else:
            self.__adjacencias = [[] for _ in self.__nomes]
        self.__quantidade_arestas = 0

    def quantidade_vertices(self):
        """Retorna o numero de vertices"""
        return len(self.__nomes)

    def quantidade_arestas(self):
        """Retorna o numero de arestas inseridas"""
        return self.__quantidade_arestas

    def nome(self, indice):
        """Retorna o nome do vertice pelo identificador"""
        self.__validar_indice(indice)
        return self.__nomes[indice]

    def indice(self, nome):
        """Retorna o identificador do vertice pelo nome"""
        if not isinstance(nome, str):
            raise TypeError("O nome consultado deve ser uma string.")
        return self.__indices[nome]

    def adicionar_aresta(self, origem, destino, peso):
        """Adiciona uma aresta da origem para o destino"""
        self.adicionar_arestas(origem, ((destino, peso),))

    def adicionar_arestas(self, origem, arestas):
        """Insere uma linha de arestas e preserva o prefixo valido"""
        self.__validar_indice(origem)
        adjacencias = self.__adjacencias[origem]
        adicionadas = 0
        try:
            if self.__compacto:
                destinos, pesos = adjacencias
                for destino, peso in arestas:
                    peso = self.__validar_aresta(origem, destino, peso)
                    destinos.append(destino)
                    try:
                        pesos.append(peso)
                    except MemoryError:
                        destinos.pop()
                        raise
                    adicionadas += 1
            else:
                for destino, peso in arestas:
                    peso = self.__validar_aresta(origem, destino, peso)
                    adjacencias.append((destino, peso))
                    adicionadas += 1
        finally:
            # Conta somente as arestas que foram armazenadas
            self.__quantidade_arestas += adicionadas

    def __validar_aresta(self, origem, destino, peso):
        # Valida o identificador do destino
        if isinstance(destino, bool) or not isinstance(destino, int):
            raise TypeError("O identificador de um vertice deve ser inteiro.")

        if destino < 0 or destino >= len(self.__nomes):
            raise IndexError("Identificador de vertice fora dos limites.")

        if origem == destino:
            raise ValueError("O modelo do trabalho nao possui lacos.")
        if type(peso) is not float:
            if isinstance(peso, bool) or not isinstance(peso, (int, float)):
                raise TypeError("O peso deve ser um int ou float, exceto bool.")
            try:
                peso = float(peso)
            except OverflowError as erro:
                raise ValueError("O peso deve ser representavel como float finito.") from erro
        if not isfinite(peso) or peso <= 0:
            raise ValueError("O peso deve ser finito e estritamente positivo.")
        return peso

    def adjacentes(self, indice):
        """Retorna um iterador das arestas de saida sem copiar a lista"""
        self.__validar_indice(indice)
        if self.__compacto:
            destinos, pesos = self.__adjacencias[indice]
            return zip(destinos, pesos)
        return iter(self.__adjacencias[indice])

    def __validar_indice(self, indice):
        """Verifica o tipo e os limites do identificador"""
        if isinstance(indice, bool) or not isinstance(indice, int):
            raise TypeError("O identificador de um vertice deve ser inteiro.")
        if indice < 0 or indice >= len(self.__nomes):
            raise IndexError("Identificador de vertice fora dos limites.")
