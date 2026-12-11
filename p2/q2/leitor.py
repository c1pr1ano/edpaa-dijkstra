# Trabalho Pratico 2 - EDPAA - 2026/2 - Parte 2 - Questao 2.2
# Aluno: Fabio Cipriano Soave
# Matricula: 2025230364

"""Leitura da entrada e construcao do grafo"""

from math import isfinite
import re

# Permite importar o leitor pela raiz ou pela pasta da questao
if __package__:
    from .grafo import Grafo
else:
    from grafo import Grafo


def chave_vertice(nome):
    """Retorna a chave com prefixo e sufixo numerico e nome completo"""
    if not isinstance(nome, str):
        raise TypeError("O nome do vertice deve ser uma string.")
    # Separa o numero pelo ultimo sublinhado
    prefixo, separador, sufixo = nome.rpartition("_")
    if not separador or not prefixo.strip() or not sufixo:
        raise ValueError("Nome de vertice invalido: {!r}.".format(nome))
    if any(caractere not in "0123456789" for caractere in sufixo):
        raise ValueError("Sufixo numerico invalido no vertice {!r}.".format(nome))
    return prefixo, int(sufixo), nome


def ordenar_vertices(nomes_vertices):
    """Ordena uma copia dos nomes pelo prefixo e numero"""
    return sorted(nomes_vertices, key=chave_vertice)


def identificar_vertices(caminho_entrada):
    """Retorna a origem e os nomes na ordem do arquivo"""
    nomes = []
    nomes_encontrados = set()
    with open(caminho_entrada, "r", encoding="utf-8-sig") as entrada:
        # Le o vertice de origem
        primeira_linha = entrada.readline()
        if not primeira_linha:
            raise ValueError("O arquivo de entrada esta vazio.")
        origem = primeira_linha.strip()
        if not origem:
            raise ValueError("A primeira linha deve informar o vertice de origem.")

        for numero_linha, linha in enumerate(entrada, 2):
            # Identifica o nome sem separar os pesos
            posicao_virgula = linha.find(",")
            nome = linha[:posicao_virgula].strip() if posicao_virgula >= 0 else linha.strip()
            if not nome:
                raise ValueError("Linha {}: nome de vertice ausente.".format(numero_linha))
            if nome in nomes_encontrados:
                raise ValueError("Linha {}: vertice repetido {!r}.".format(numero_linha, nome))
            nomes_encontrados.add(nome)
            nomes.append(nome)

    if not nomes:
        raise ValueError("A entrada deve descrever pelo menos um vertice.")
    if origem not in nomes_encontrados:
        raise ValueError("O vertice de origem {!r} nao existe no grafo.".format(origem))
    return origem, nomes


def _reconhecer_peso():
    """Prepara a expressao usada durante a leitura dos pesos"""
    return re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?").fullmatch


def classificar_peso(campo):
    """Retorna a categoria e o peso ou rejeita o campo invalido"""
    peso = _interpretar_peso(campo, _reconhecer_peso())
    if peso is None:
        return "BOMBA", None
    if peso == 0:
        return "ZERO", 0.0
    return "POSITIVO", peso


def _interpretar_peso(campo, reconhecer):
    """Retorna o peso ou None para bomba"""
    if not isinstance(campo, str):
        raise TypeError("O campo de peso deve ser uma string.")
    texto = campo.strip()
    # Mantem bomba em uma categoria separada de zero
    if texto == "bomba":
        return None

    # Reconhece decimais comuns antes de consultar a expressao regular
    if not (texto.isascii() and texto.replace(".", "", 1).isdecimal()):
        if reconhecer(texto) is None:
            raise ValueError("Campo de peso invalido: {!r}.".format(texto))
    peso = float(texto)
    if not isfinite(peso) or peso < 0:
        raise ValueError("O peso deve ser finito e nao negativo: {!r}.".format(texto))
    if peso == 0:
        # Impede que um peso pequeno demais seja confundido com zero
        mantissa = texto.lower().split("e", 1)[0]
        if any(caractere in "123456789" for caractere in mantissa):
            raise ValueError("Peso pequeno demais para float: {!r}.".format(texto))
        return 0.0
    return peso


def construir_grafo(caminho_entrada, nomes_ordenados, origem_esperada, compacto=False):
    """Constroi o grafo usando a ordem canonica dos vertices"""
    grafo = Grafo(nomes_ordenados, compacto)
    return _preencher_grafo(caminho_entrada, origem_esperada, grafo)


def _arestas_da_linha(campos, origem, identificadores, reconhecer, numero_linha, grafo):
    """Produz somente as arestas positivas sem deslocar as colunas"""
    for posicao in range(1, len(campos)):
        try:
            peso = _interpretar_peso(campos[posicao], reconhecer)
        except ValueError as erro:
            destino = identificadores[posicao - 1 if posicao <= origem else posicao]
            raise ValueError("Linha {}, campo de peso {} ({} -> {}): {}"
                             .format(numero_linha, posicao, grafo.nome(origem),
                                     grafo.nome(destino), erro)) from erro
        if peso is not None and peso > 0:
            # Associa a coluna ao destino pulando a diagonal
            destino = identificadores[posicao - 1 if posicao <= origem else posicao]
            yield destino, peso


def _preencher_grafo(caminho_entrada, origem_esperada, grafo):
    """Preenche o grafo preservando cada coluna da entrada"""
    quantidade = grafo.quantidade_vertices()
    vertices_lidos = set()
    # Reutiliza os identificadores e a expressao entre as linhas
    identificadores = list(range(quantidade))
    reconhecer = _reconhecer_peso()
    with open(caminho_entrada, "r", encoding="utf-8-sig") as entrada:
        if entrada.readline().strip() != origem_esperada:
            raise ValueError("A origem mudou entre as duas passagens de leitura.")
        for numero_linha, linha in enumerate(entrada, 2):
            campos = linha.split(",")
            if len(campos) != quantidade:
                raise ValueError("Linha {}: esperados {} pesos, recebidos {}."
                                 .format(numero_linha, quantidade - 1, len(campos) - 1))
            nome = campos[0].strip()
            try:
                origem = grafo.indice(nome)
            except KeyError as erro:
                raise ValueError("Linha {}: vertice desconhecido {!r}."
                                 .format(numero_linha, nome)) from erro
            if origem in vertices_lidos:
                raise ValueError("Linha {}: vertice repetido {!r}.".format(numero_linha, nome))
            vertices_lidos.add(origem)

            # Entrega cada linha ao grafo sem montar outra lista
            arestas = _arestas_da_linha(campos, origem, identificadores,
                                       reconhecer, numero_linha, grafo)
            grafo.adicionar_arestas(origem, arestas)

    if len(vertices_lidos) != quantidade:
        raise ValueError("A lista de vertices mudou entre as passagens de leitura.")
    return grafo


def ler_entrada(caminho_entrada, compacto=False):
    """Retorna o grafo e o identificador da origem"""
    nome_origem, nomes = identificar_vertices(caminho_entrada)
    nomes_ordenados = ordenar_vertices(nomes)
    grafo = construir_grafo(caminho_entrada, nomes_ordenados, nome_origem, compacto)
    return grafo, grafo.indice(nome_origem)
