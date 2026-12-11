# Trabalho Pratico 2 - EDPAA - 2026/2 - Parte 2 - Questao 2.2
# Aluno: Fabio Cipriano Soave
# Matricula: 2025230364

"""Ordenacao e escrita dos caminhos minimos"""

def _custo_apresentado(caminhos, vertice):
    """Apresenta zero para o vertice inalcancavel sem alterar o TAD"""
    if not caminhos.alcancavel(vertice):
        return 0.0
    return caminhos.distancia(vertice)


def _formatar_caminho(grafo, caminhos, vertice):
    """Formata somente o caminho solicitado"""
    caminho = caminhos.reconstruir(vertice)
    if caminho is None:
        return grafo.nome(vertice)
    if vertice == caminhos.origem():
        nome = grafo.nome(vertice)
        return nome + " <- " + nome
    return " <- ".join(grafo.nome(no) for no in caminho)


def escrever_saida(caminho_arquivo, grafo, caminhos, exclusivo=False):
    """Escreve uma linha por vertice na ordem dos custos apresentados"""
    quantidade = grafo.quantidade_vertices()
    if quantidade != caminhos.quantidade_vertices():
        raise ValueError("Grafo e caminhos devem possuir a mesma quantidade de vertices.")

    # Ordena pelos custos sem arredondar e desempata pelos nomes completos
    destinos = sorted(range(quantidade),
                      key=lambda vertice: (_custo_apresentado(caminhos, vertice), grafo.nome(vertice)))
    with open(caminho_arquivo, 'x' if exclusivo else 'w', encoding="utf-8", newline="\n") as arquivo:
        for vertice in destinos:
            # Reconstrui e formata somente o caminho da linha atual
            texto_caminho = _formatar_caminho(grafo, caminhos, vertice)
            custo = _custo_apresentado(caminhos, vertice)
            linha = ("SHORTEST PATH TO {}: {} (Distance: {:.2f})\n"
                     .format(grafo.nome(vertice), texto_caminho, custo))
            arquivo.write(linha)
