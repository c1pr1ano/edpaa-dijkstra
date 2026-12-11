# Trabalho Pratico 2 - EDPAA - 2026/2 - Parte 1
# Aluno: Fabio Cipriano Soave
# Matricula: 2025230364

"""Testes de Dijkstra com referencias fixas e Bellman-Ford"""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from math import isclose, isfinite
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from p1.caminhos_minimos import CaminhosMinimos
from p1.dijkstra import dijkstra, dijkstra_heap
from p1.grafo import Grafo
from p1.leitor import ler_entrada


def bellman_ford(quantidade_vertices, arestas, origem):
    """Calcula uma referencia usando uma lista independente de arestas"""
    distancias = [float("inf")] * quantidade_vertices
    predecessores = [None] * quantidade_vertices
    distancias[origem] = 0.0
    for _ in range(quantidade_vertices - 1):
        mudou = False
        # Percorre todas as arestas sem selecionar candidatos
        for inicio, fim, peso in arestas:
            if isfinite(distancias[inicio]):
                nova = distancias[inicio] + peso
                if nova < distancias[fim]:
                    distancias[fim] = nova
                    predecessores[fim] = inicio
                    mudou = True
        if not mudou:
            break
    return distancias, predecessores


def criar_grafo(quantidade, arestas, compacto=False):
    """Monta um grafo a partir dos dados de referencia do teste"""
    grafo = Grafo(["node_{}".format(i) for i in range(quantidade)], compacto)
    for inicio, fim, peso in arestas:
        grafo.adicionar_aresta(inicio, fim, peso)
    return grafo


def estado_grafo(grafo):
    """Registra o estado pela interface publica para conferir a preservacao"""
    return (grafo.quantidade_arestas(),
            [grafo.nome(i) for i in range(grafo.quantidade_vertices())],
            [list(grafo.adjacentes(i)) for i in range(grafo.quantidade_vertices())])


class BaseDijkstra(unittest.TestCase):
    """Reune verificacoes de resultados e propriedades dos caminhos"""

    def conferir_propriedades(self, caminhos, origem, quantidade, arestas):
        """Confere os caminhos contra as arestas de referencia"""
        self.assertIsInstance(caminhos, CaminhosMinimos)
        self.assertEqual(caminhos.origem(), origem)
        self.assertEqual(caminhos.quantidade_vertices(), quantidade)
        self.assertEqual(caminhos.distancia(origem), 0.0)
        self.assertIsNone(caminhos.predecessor(origem))
        pesos = {}
        for inicio, fim, peso in arestas:
            chave = (inicio, fim)
            pesos[chave] = min(pesos.get(chave, float("inf")), peso)

        for destino in range(quantidade):
            distancia = caminhos.distancia(destino)
            alcancavel = isfinite(distancia)
            self.assertEqual(caminhos.alcancavel(destino), alcancavel)
            self.assertEqual(caminhos.finalizado(destino), alcancavel)
            caminho = caminhos.reconstruir(destino)
            if not alcancavel:
                self.assertEqual(distancia, float("inf"))
                self.assertIsNone(caminhos.predecessor(destino))
                self.assertIsNone(caminho)
                continue

            self.assertEqual(caminho[0], destino)
            self.assertEqual(caminho[-1], origem)
            self.assertEqual(len(caminho), len(set(caminho)))
            soma = 0.0
            # Soma as arestas na ordem da origem para o destino
            for posicao in range(len(caminho) - 1, 0, -1):
                inicio, fim = caminho[posicao], caminho[posicao - 1]
                self.assertIn((inicio, fim), pesos)
                self.assertEqual(caminhos.predecessor(fim), inicio)
                soma += pesos[(inicio, fim)]
            self.assertTrue(isclose(soma, distancia, rel_tol=1e-12, abs_tol=0.0))

        # Verifica a desigualdade de otimalidade em cada aresta alcancavel
        for inicio, fim, peso in arestas:
            if caminhos.alcancavel(inicio):
                limite = caminhos.distancia(inicio) + peso
                distancia = caminhos.distancia(fim)
                self.assertTrue(distancia <= limite or
                                isclose(distancia, limite, rel_tol=1e-12, abs_tol=0.0))

    def conferir_custos_referencia(self, caminhos, referencia):
        """Compara custos finitos sem aproximar a alcancabilidade"""
        for vertice, esperado in enumerate(referencia):
            self.assertEqual(caminhos.alcancavel(vertice), isfinite(esperado))
            if isfinite(esperado):
                self.assertTrue(isclose(caminhos.distancia(vertice), esperado,
                                        rel_tol=1e-12, abs_tol=0.0))
            else:
                self.assertEqual(caminhos.distancia(vertice), float("inf"))

    def executar_caso(self, quantidade, arestas, origem, esperados):
        """Confere custos e predecessores e caminhos fixos"""
        for compacto in (False, True):
            grafo = criar_grafo(quantidade, arestas, compacto)
            antes = estado_grafo(grafo)
            for algoritmo in (dijkstra, dijkstra_heap):
                with self.subTest(compacto=compacto, algoritmo=algoritmo.__name__):
                    caminhos = algoritmo(grafo, origem)
                    for vertice, (distancia, predecessor, caminho) in enumerate(esperados):
                        self.assertEqual(caminhos.distancia(vertice), distancia)
                        self.assertEqual(caminhos.predecessor(vertice), predecessor)
                        self.assertEqual(caminhos.reconstruir(vertice), caminho)
                    self.conferir_propriedades(caminhos, origem, quantidade, arestas)
                    self.assertEqual(estado_grafo(grafo), antes)
        return caminhos


class TesteDijkstraFuncional(BaseDijkstra):
    """Confere grafos pequenos com resultados calculados previamente"""

    def test_vertice_unico(self):
        self.executar_caso(1, [], 0, [(0.0, None, [0])])

    def test_dois_vertices_com_aresta_em_uma_direcao(self):
        arestas = [(0, 1, 2.5)]
        self.executar_caso(2, arestas, 0, [(0.0, None, [0]), (2.5, 0, [1, 0])])
        self.executar_caso(2, arestas, 1, [(float("inf"), None, None), (0.0, None, [1])])

    def test_sem_arestas_com_origem_intermediaria(self):
        self.executar_caso(4, [], 2, [(float("inf"), None, None),
                                     (float("inf"), None, None),
                                     (0.0, None, [2]), (float("inf"), None, None)])

    def test_dois_vertices_desconectados(self):
        self.executar_caso(2, [], 0, [(0.0, None, [0]), (float("inf"), None, None)])

    def test_componentes_desconectados_e_origem_isolada(self):
        arestas = [(0, 1, 2), (1, 2, 3), (4, 3, 1)]
        self.executar_caso(6, arestas, 0, [(0.0, None, [0]), (2.0, 0, [1, 0]),
                                         (5.0, 1, [2, 1, 0]),
                                         (float("inf"), None, None),
                                         (float("inf"), None, None),
                                         (float("inf"), None, None)])
        esperados = [(float("inf"), None, None)] * 5 + [(0.0, None, [5])]
        self.executar_caso(6, arestas, 5, esperados)

    def test_grafo_completamente_conectado(self):
        arestas = [(i, j, 1 + abs(i - j)) for i in range(4) for j in range(4) if i != j]
        self.executar_caso(4, arestas, 2, [(3.0, 2, [0, 2]), (2.0, 2, [1, 2]),
                                         (0.0, None, [2]), (2.0, 2, [3, 2])])

    def test_direcionado_assimetrico_com_ciclos(self):
        arestas = [(0, 1, 8), (0, 2, 2), (2, 1, 1), (1, 2, 7), (1, 3, 2), (3, 0, 4)]
        self.executar_caso(4, arestas, 0, [(0.0, None, [0]), (3.0, 2, [1, 2, 0]),
                                         (2.0, 0, [2, 0]), (5.0, 1, [3, 1, 2, 0])])

    def test_grafo_simetrico(self):
        arestas = [(0, 1, 2), (1, 0, 2), (1, 2, 3), (2, 1, 3),
                   (0, 2, 8), (2, 0, 8), (2, 3, 1), (3, 2, 1)]
        self.executar_caso(4, arestas, 0, [(0.0, None, [0]), (2.0, 0, [1, 0]),
                                         (5.0, 1, [2, 1, 0]), (6.0, 2, [3, 2, 1, 0])])

    def test_caminhos_direto_e_indireto_de_menor_custo(self):
        arestas = [(0, 1, 3), (0, 2, 9), (1, 2, 2), (0, 3, 4), (1, 3, 5)]
        self.executar_caso(4, arestas, 0, [(0.0, None, [0]), (3.0, 0, [1, 0]),
                                         (5.0, 1, [2, 1, 0]), (4.0, 0, [3, 0])])

    def test_multiplas_melhorias_sucessivas(self):
        arestas = [(0, 4, 50), (0, 1, 1), (0, 2, 2), (0, 3, 3),
                   (1, 4, 30), (2, 4, 20), (3, 4, 5)]
        self.executar_caso(5, arestas, 0, [(0.0, None, [0]), (1.0, 0, [1, 0]),
                                         (2.0, 0, [2, 0]), (3.0, 0, [3, 0]),
                                         (8.0, 3, [4, 3, 0])])

    def test_intermediarios_e_predecessores_compartilhados(self):
        arestas = [(3, 1, 1), (1, 4, 2), (4, 0, 3), (4, 2, 4), (0, 6, 1)]
        self.executar_caso(7, arestas, 3, [(6.0, 4, [0, 4, 1, 3]), (1.0, 3, [1, 3]),
                                         (7.0, 4, [2, 4, 1, 3]), (0.0, None, [3]),
                                         (3.0, 1, [4, 1, 3]), (float("inf"), None, None),
                                         (7.0, 0, [6, 0, 4, 1, 3])])

    def test_decimais_sem_arredondamento_ou_tolerancia_no_algoritmo(self):
        self.executar_caso(3, [(0, 2, 0.3), (0, 1, 0.1), (1, 2, 0.2)], 0,
                           [(0.0, None, [0]), (0.1, 0, [1, 0]), (0.3, 0, [2, 0])])
        self.executar_caso(3, [(0, 2, 0.37500000000000006), (0, 1, 0.125), (1, 2, 0.25)], 0,
                           [(0.0, None, [0]), (0.125, 0, [1, 0]), (0.375, 1, [2, 1, 0])])

    def test_pesos_muito_pequenos_e_grandes(self):
        for peso in (5e-324, 1e-300, 1e300):
            with self.subTest(peso=peso):
                self.executar_caso(3, [(0, 1, peso), (1, 2, peso), (0, 2, 3 * peso)], 0,
                                   [(0.0, None, [0]), (peso, 0, [1, 0]),
                                    (2 * peso, 1, [2, 1, 0])])

    def test_arestas_paralelas_permitidas_pelo_grafo(self):
        self.executar_caso(3, [(0, 1, 9), (0, 1, 2), (1, 2, 3), (0, 2, 7)], 0,
                           [(0.0, None, [0]), (2.0, 0, [1, 0]), (5.0, 1, [2, 1, 0])])


class TesteEmpatesDijkstra(BaseDijkstra):
    """Confere os criterios aprovados para a Parte 1"""

    def test_candidatos_empatados_sao_selecionados_pelo_identificador(self):
        arestas = [(0, 2, 1), (0, 1, 1), (2, 3, 1), (1, 3, 1)]
        self.executar_caso(4, arestas, 0, [(0.0, None, [0]), (1.0, 0, [1, 0]),
                                         (1.0, 0, [2, 0]), (2.0, 1, [3, 1, 0])])

    def test_empate_preserva_caminho_anterior_mesmo_com_mais_vertices(self):
        arestas = [(0, 1, 1), (1, 2, 1), (2, 4, 4), (0, 3, 4), (3, 4, 2)]
        self.executar_caso(5, arestas, 0, [(0.0, None, [0]), (1.0, 0, [1, 0]),
                                         (2.0, 1, [2, 1, 0]), (4.0, 0, [3, 0]),
                                         (6.0, 2, [4, 2, 1, 0])])


class TesteIntegracaoERobustezDijkstra(BaseDijkstra):
    """Confere estados independentes e contratos durante o processamento"""

    def test_origens_invalidas_nao_modificam_o_grafo(self):
        grafo = criar_grafo(2, [(0, 1, 2)])
        antes = estado_grafo(grafo)
        for valores, erro in (((-1, 2), IndexError), ((None, True, False, 0.0, "0", []), TypeError)):
            for origem in valores:
                with self.subTest(origem=origem):
                    with self.assertRaises(erro):
                        dijkstra(grafo, origem)
                    self.assertEqual(estado_grafo(grafo), antes)

    def test_execucoes_repetidas_e_diferentes_origens_sao_independentes(self):
        arestas = [(0, 1, 2), (1, 2, 3), (2, 0, 4)]
        grafo = criar_grafo(4, arestas)
        antes = estado_grafo(grafo)
        resultados = [dijkstra(grafo, origem) for origem in (0, 0, 2, 1)]
        custos = ([0.0, 2.0, 5.0], [0.0, 2.0, 5.0], [4.0, 6.0, 0.0], [7.0, 0.0, 3.0])
        for caminhos, origem, esperados in zip(resultados, (0, 0, 2, 1), custos):
            self.assertEqual([caminhos.distancia(i) for i in range(3)], esperados)
            self.conferir_propriedades(caminhos, origem, 4, arestas)
        self.assertIsNot(resultados[0], resultados[1])
        with self.assertRaisesRegex(ValueError, "vertice ja foi finalizado"):
            resultados[0].atualizar(1, 99, None)
        self.assertEqual(resultados[0].distancia(1), 2.0)
        self.assertEqual(resultados[0].predecessor(1), 0)
        self.assertTrue(resultados[0].finalizado(1))

        # Altera o vertice isolado para conferir a independencia dos resultados
        resultados[0].atualizar(3, 99, 0)
        resultados[0].finalizar(3)
        self.assertEqual(resultados[0].distancia(3), 99.0)
        self.assertEqual(resultados[0].predecessor(3), 0)
        self.assertTrue(resultados[0].finalizado(3))
        for caminhos in resultados[1:]:
            self.assertEqual(caminhos.distancia(3), float('inf'))
            self.assertIsNone(caminhos.predecessor(3))
            self.assertFalse(caminhos.finalizado(3))
        self.assertEqual(resultados[1].reconstruir(1), [1, 0])
        self.assertEqual(resultados[2].reconstruir(1), [1, 0, 2])
        self.assertEqual(estado_grafo(grafo), antes)

    def test_finaliza_uma_vez_e_atualiza_somente_antes_da_finalizacao(self):
        arestas = [(0, 4, 50), (0, 1, 1), (0, 2, 2), (0, 3, 3),
                   (1, 4, 30), (2, 4, 20), (3, 4, 5), (4, 0, 1), (4, 1, 1)]
        grafo = criar_grafo(6, arestas)
        finalizacoes = []
        melhorias = []
        finalizar_original = CaminhosMinimos.finalizar
        atualizar_original = CaminhosMinimos.atualizar

        def finalizar_verificado(caminhos, vertice):
            self.assertFalse(caminhos.finalizado(vertice))
            self.assertTrue(caminhos.alcancavel(vertice))
            finalizacoes.append(vertice)
            return finalizar_original(caminhos, vertice)

        def atualizar_verificado(caminhos, vertice, distancia, predecessor):
            self.assertFalse(caminhos.finalizado(vertice))
            self.assertLess(distancia, caminhos.distancia(vertice))
            if vertice == 4:
                melhorias.append(distancia)
            return atualizar_original(caminhos, vertice, distancia, predecessor)

        # Observa as operacoes publicas sem adicionar instrumentacao ao algoritmo
        with patch('p1.dijkstra.CaminhosMinimos.finalizar', new=finalizar_verificado), \
                patch('p1.dijkstra.CaminhosMinimos.atualizar', new=atualizar_verificado):
            caminhos = dijkstra(grafo, 0)
        self.assertEqual(finalizacoes, [0, 1, 2, 3, 4])
        self.assertEqual(melhorias, [50.0, 31.0, 22.0, 8.0])
        self.conferir_propriedades(caminhos, 0, 6, arestas)

    def test_operacao_silenciosa(self):
        grafo = criar_grafo(3, [(0, 1, 2), (1, 2, 3)])
        saida, erros = StringIO(), StringIO()
        with redirect_stdout(saida), redirect_stderr(erros):
            caminhos = dijkstra(grafo, 0)
        self.assertEqual(saida.getvalue(), "")
        self.assertEqual(erros.getvalue(), "")
        self.assertEqual(caminhos.reconstruir(2), [2, 1, 0])

    def test_overflow_sem_rota_representavel_gera_erro_explicito(self):
        for arestas in ([(0, 1, 1e308), (1, 2, 1e308)],
                        [(0, 1, 1e308), (1, 2, 1e308), (2, 3, 1)]):
            for compacto in (False, True):
                grafo = criar_grafo(5, arestas, compacto)
                antes = estado_grafo(grafo)
                for algoritmo in (dijkstra, dijkstra_heap):
                    with self.subTest(arestas=arestas, compacto=compacto, algoritmo=algoritmo.__name__):
                        with self.assertRaisesRegex(OverflowError, "limite finito"):
                            algoritmo(grafo, 0)
                        self.assertEqual(estado_grafo(grafo), antes)

    def test_overflow_alternativo_preserva_caminhos_representaveis(self):
        maximo = float.fromhex('0x1.fffffffffffffp+1023')
        casos = (
            ([(0, 1, 1e308), (0, 2, 1.1e308), (1, 2, 1e308)],
             [(0.0, None, [0]), (1e308, 0, [1, 0]), (1.1e308, 0, [2, 0]),
              (float('inf'), None, None), (float('inf'), None, None)]),
            ([(0, 1, 1e308), (0, 2, 1.1e308), (1, 3, 1e308), (2, 3, 1e307)],
             [(0.0, None, [0]), (1e308, 0, [1, 0]), (1.1e308, 0, [2, 0]),
              (1.1e308 + 1e307, 2, [3, 2, 0]), (float('inf'), None, None)]),
            ([(0, 1, maximo), (0, 2, maximo), (1, 2, maximo)],
             [(0.0, None, [0]), (maximo, 0, [1, 0]), (maximo, 0, [2, 0]),
              (float('inf'), None, None), (float('inf'), None, None)]),
        )
        for arestas, esperados in casos:
            with self.subTest(arestas=arestas):
                self.executar_caso(5, arestas, 0, esperados)

    def test_leitor_filtra_bomba_sem_deslocar_colunas_dos_caminhos(self):
        texto = ("node_0\nnode_2, bomba, 0, 3\nnode_0, 2, bomba, 0\n"
                 "node_3, 0, 0, 0\nnode_1, 0, 4, bomba\n")
        with TemporaryDirectory(prefix='edpaa_dijkstra_') as temporario:
            arquivo = Path(temporario) / 'entrada.txt'
            arquivo.write_bytes(texto.encode('utf-8'))
            antes = arquivo.read_bytes()
            grafo, origem = ler_entrada(arquivo)
            caminhos = dijkstra(grafo, origem)
            self.assertEqual(arquivo.read_bytes(), antes)
        self.assertEqual([caminhos.distancia(i) for i in range(4)], [0.0, 2.0, 6.0, 9.0])
        self.assertEqual(caminhos.reconstruir(3), [3, 2, 1, 0])
        self.conferir_propriedades(caminhos, 0, 4, [(0, 1, 2), (1, 2, 4), (2, 3, 3)])


class TesteOficiaisDijkstra(BaseDijkstra):
    """Confere somente os dois arquivos oficiais muito pequenos"""

    def test_caso_muito_pequeno_1(self):
        arquivo = Path(__file__).resolve().parents[1] / 'grafos_teste' / 'caso_teste_muito_pequeno_1.txt'
        grafo, origem = ler_entrada(arquivo)
        arestas = [(0, 1, 10), (0, 3, 5), (1, 2, 1), (1, 3, 2), (2, 4, 4),
                   (3, 1, 3), (3, 2, 3), (4, 0, 7), (4, 2, 6)]
        referencia, _ = bellman_ford(5, arestas, 0)
        self.assertEqual(referencia, [0.0, 8.0, 8.0, 5.0, 12.0])
        antes = estado_grafo(grafo)
        caminhos = dijkstra(grafo, origem)
        esperados = [(0.0, None, [0]), (8.0, 3, [1, 3, 0]), (8.0, 3, [2, 3, 0]),
                     (5.0, 0, [3, 0]), (12.0, 2, [4, 2, 3, 0])]
        for vertice, (custo, predecessor, caminho) in enumerate(esperados):
            self.assertEqual(caminhos.distancia(vertice), custo)
            self.assertEqual(caminhos.predecessor(vertice), predecessor)
            self.assertEqual(caminhos.reconstruir(vertice), caminho)
        self.conferir_custos_referencia(caminhos, referencia)
        self.conferir_propriedades(caminhos, 0, 5, arestas)
        self.assertEqual(estado_grafo(grafo), antes)

    def test_caso_muito_pequeno_2_com_referencia_independente(self):
        arquivo = Path(__file__).resolve().parents[1] / 'grafos_teste' / 'caso_teste_muito_pequeno_2.txt'
        grafo, origem = ler_entrada(arquivo)
        # Descreve as arestas manualmente sem consultar as adjacencias do leitor
        arestas = [(0, 1, 4), (0, 7, 8), (1, 0, 4), (1, 2, 8), (1, 7, 11),
                   (2, 1, 8), (2, 3, 7), (2, 5, 4), (2, 8, 2),
                   (3, 2, 7), (3, 4, 9), (3, 5, 14), (4, 3, 9), (4, 5, 10),
                   (5, 2, 4), (5, 3, 14), (5, 4, 10), (5, 6, 2),
                   (6, 5, 2), (6, 7, 1), (6, 8, 6),
                   (7, 0, 8), (7, 1, 11), (7, 6, 1), (7, 8, 7),
                   (8, 2, 2), (8, 6, 6), (8, 7, 7)]
        referencia, predecessores = bellman_ford(9, arestas, 0)
        self.assertEqual(referencia, [0.0, 4.0, 12.0, 19.0, 21.0, 11.0, 9.0, 8.0, 14.0])
        self.assertEqual(predecessores, [None, 0, 1, 2, 5, 6, 7, 0, 2])
        antes = estado_grafo(grafo)
        caminhos = dijkstra(grafo, origem)
        esperados = [[0], [1, 0], [2, 1, 0], [3, 2, 1, 0],
                     [4, 5, 6, 7, 0], [5, 6, 7, 0], [6, 7, 0], [7, 0], [8, 2, 1, 0]]
        for vertice, caminho in enumerate(esperados):
            self.assertEqual(caminhos.reconstruir(vertice), caminho)
            self.assertEqual(caminhos.predecessor(vertice), predecessores[vertice])
        self.conferir_custos_referencia(caminhos, referencia)
        self.conferir_propriedades(caminhos, 0, 9, arestas)
        self.assertEqual(estado_grafo(grafo), antes)


class TesteReferenciaBellmanFord(BaseDijkstra):
    """Compara pequenas instancias com outro algoritmo e verifica propriedades"""

    def test_trezentos_grafos_com_tres_origens_cada(self):
        for semente, divisor in ((2025230364, 1), (20262, 10)):
            aleatorio = Random(semente)
            for densidade in (0.0, 0.1, 0.4, 0.9, 1.0):
                for repeticao in range(30):
                    quantidade = aleatorio.randint(3, 12)
                    arestas = [(i, j, aleatorio.randint(1, 100) / divisor)
                               for i in range(quantidade) for j in range(quantidade)
                               if i != j and aleatorio.random() < densidade]
                    aleatorio.shuffle(arestas)
                    for origem in (0, quantidade // 2, quantidade - 1):
                        referencia, _ = bellman_ford(quantidade, arestas, origem)
                        caminhos_referencia = None
                        for compacto in (False, True):
                            grafo = criar_grafo(quantidade, arestas, compacto)
                            antes = estado_grafo(grafo)
                            for algoritmo in (dijkstra, dijkstra_heap):
                                with self.subTest(semente=semente, densidade=densidade,
                                                  repeticao=repeticao, origem=origem,
                                                  compacto=compacto, algoritmo=algoritmo.__name__):
                                    caminhos = algoritmo(grafo, origem)
                                    self.conferir_custos_referencia(caminhos, referencia)
                                    self.conferir_propriedades(caminhos, origem, quantidade, arestas)
                                    reconstruidos = [caminhos.reconstruir(v) for v in range(quantidade)]
                                    if caminhos_referencia is None:
                                        caminhos_referencia = reconstruidos
                                    self.assertEqual(reconstruidos, caminhos_referencia)
                                    self.assertEqual(estado_grafo(grafo), antes)


if __name__ == "__main__":
    unittest.main()
