# Trabalho Pratico 2 - EDPAA - 2026/2 - Parte 1
# Aluno: Fabio Cipriano Soave
# Matricula: 2025230364

"""Testes das operacoes publicas do grafo"""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from random import Random
import unittest

from p1.grafo import Grafo


class TesteConstrucaoGrafo(unittest.TestCase):
    """Confere os vertices e a criacao do grafo"""

    def test_um_vertice_sem_arestas(self):
        grafo = Grafo(["node_0"])
        self.assertEqual(grafo.quantidade_vertices(), 1)
        self.assertEqual(grafo.quantidade_arestas(), 0)
        self.assertEqual(grafo.nome(0), "node_0")
        self.assertEqual(grafo.indice("node_0"), 0)
        self.assertEqual(list(grafo.adjacentes(0)), [])

    def test_preserva_ordem_recebida_sem_ordenar_sufixos(self):
        nomes = ["node_10", "node_2", "node_0"]
        grafo = Grafo(nomes)
        self.assertEqual([grafo.nome(i) for i in range(3)], nomes)
        for indice, nome in enumerate(nomes):
            self.assertEqual(grafo.indice(nome), indice)

    def test_preserva_nomes_sem_normalizar(self):
        nomes = ["Posto Á", "Node_2", "node_2", " node_3 "]
        grafo = Grafo(nomes)
        self.assertEqual([grafo.nome(i) for i in range(4)], nomes)
        with self.assertRaises(KeyError):
            grafo.indice("node_3")

    def test_aceita_tupla_de_nomes(self):
        grafo = Grafo(("a", "b"))
        self.assertEqual(grafo.quantidade_vertices(), 2)
        self.assertEqual(grafo.nome(1), "b")

    def test_aceita_iteravel_de_uso_unico(self):
        grafo = Grafo("node_{}".format(i) for i in range(3))
        self.assertEqual([grafo.nome(i) for i in range(3)],
                         ["node_0", "node_1", "node_2"])

    def test_copia_colecao_de_nomes(self):
        nomes = ["a", "b"]
        grafo = Grafo(nomes)
        # Altera a lista recebida para conferir a copia
        nomes[0] = "alterado"
        nomes.append("c")
        self.assertEqual(grafo.quantidade_vertices(), 2)
        self.assertEqual(grafo.nome(0), "a")
        self.assertEqual(grafo.indice("a"), 0)
        with self.assertRaises(KeyError):
            grafo.indice("alterado")

    def test_rejeita_colecao_vazia(self):
        for nomes in ([], (), iter(())):
            with self.subTest(nomes=nomes):
                with self.assertRaises(ValueError):
                    Grafo(nomes)

    def test_rejeita_colecao_de_tipo_invalido(self):
        for nomes in (None, 3, True, "node_0", b"node_0"):
            with self.subTest(nomes=nomes):
                with self.assertRaises(TypeError):
                    Grafo(nomes)

    def test_rejeita_nomes_nao_textuais(self):
        for nome in (None, 1, 1.5, True, [], b"a"):
            with self.subTest(nome=nome):
                with self.assertRaises(TypeError):
                    Grafo(["valido", nome])

    def test_rejeita_nomes_vazios_ou_em_branco(self):
        for nome in ("", " ", "\t\n"):
            with self.subTest(nome=nome):
                with self.assertRaises(ValueError):
                    Grafo(["valido", nome])

    def test_rejeita_nomes_repetidos(self):
        with self.assertRaises(ValueError):
            Grafo(["node_0", "node_1", "node_0"])

    def test_identificadores_maiores_que_256(self):
        grafo = Grafo("node_{}".format(i) for i in range(300))
        self.assertEqual(grafo.nome(299), "node_299")
        self.assertEqual(grafo.indice("node_299"), 299)


class TesteArestasGrafo(unittest.TestCase):
    """Confere os pesos e a direcao das arestas"""

    def test_grafo_inicia_sem_arestas_em_todos_os_vertices(self):
        grafo = Grafo(["a", "b", "c"])
        self.assertEqual(grafo.quantidade_arestas(), 0)
        for indice in range(3):
            self.assertEqual(list(grafo.adjacentes(indice)), [])

    def test_adicao_nao_cria_aresta_inversa(self):
        grafo = Grafo(["a", "b", "isolado"])
        self.assertIsNone(grafo.adicionar_aresta(0, 1, 2.5))
        self.assertEqual(list(grafo.adjacentes(0)), [(1, 2.5)])
        self.assertEqual(list(grafo.adjacentes(1)), [])
        self.assertEqual(list(grafo.adjacentes(2)), [])
        self.assertEqual(grafo.quantidade_arestas(), 1)

    def test_arestas_reciprocas_podem_ter_pesos_diferentes(self):
        grafo = Grafo(["a", "b"])
        grafo.adicionar_aresta(0, 1, 2)
        grafo.adicionar_aresta(1, 0, 7)
        self.assertEqual(list(grafo.adjacentes(0)), [(1, 2.0)])
        self.assertEqual(list(grafo.adjacentes(1)), [(0, 7.0)])
        self.assertEqual(grafo.quantidade_arestas(), 2)

    def test_preserva_ordem_de_insercao_dos_vizinhos(self):
        grafo = Grafo(["a", "b", "c", "d"])
        grafo.adicionar_aresta(0, 3, 3)
        grafo.adicionar_aresta(0, 1, 1)
        grafo.adicionar_aresta(0, 2, 2)
        self.assertEqual(list(grafo.adjacentes(0)),
                         [(3, 3.0), (1, 1.0), (2, 2.0)])

    def test_cada_insercao_e_contada_sem_eliminar_duplicatas(self):
        grafo = Grafo(["a", "b"])
        grafo.adicionar_aresta(0, 1, 2)
        grafo.adicionar_aresta(0, 1, 2)
        self.assertEqual(list(grafo.adjacentes(0)), [(1, 2.0), (1, 2.0)])
        self.assertEqual(grafo.quantidade_arestas(), 2)

    def test_converte_inteiro_para_float(self):
        grafo = Grafo(["a", "b"])
        grafo.adicionar_aresta(0, 1, 7)
        destino, peso = next(grafo.adjacentes(0))
        self.assertEqual(destino, 1)
        self.assertEqual(peso, 7.0)
        self.assertIsInstance(peso, float)

    def test_nao_arredonda_peso_para_duas_casas(self):
        grafo = Grafo(["a", "b"])
        grafo.adicionar_aresta(0, 1, 1.23456789)
        self.assertEqual(list(grafo.adjacentes(0)), [(1, 1.23456789)])

    def test_aceita_pesos_positivos_muito_pequenos_e_grandes(self):
        for peso in (5e-324, 1e-12, 1e300):
            with self.subTest(peso=peso):
                grafo = Grafo(["a", "b"])
                grafo.adicionar_aresta(0, 1, peso)
                self.assertEqual(list(grafo.adjacentes(0)), [(1, peso)])

    def test_aceita_pesos_iguais_em_arestas_distintas(self):
        grafo = Grafo(["a", "b", "c"])
        grafo.adicionar_aresta(0, 1, 4)
        grafo.adicionar_aresta(0, 2, 4)
        self.assertEqual(list(grafo.adjacentes(0)), [(1, 4.0), (2, 4.0)])

    def test_instancias_nao_compartilham_estado(self):
        primeiro = Grafo(["a", "b"])
        segundo = Grafo(["a", "b"])
        primeiro.adicionar_aresta(0, 1, 5)
        self.assertEqual(segundo.quantidade_arestas(), 0)
        self.assertEqual(list(segundo.adjacentes(0)), [])


class TesteValidacaoGrafo(unittest.TestCase):
    """Confere as rejeicoes sem alterar o grafo"""

    def setUp(self):
        """Cria um grafo separado para cada teste"""
        self.grafo = Grafo(["a", "b", "c"])
        self.grafo.adicionar_aresta(0, 1, 3)

    def conferir_estado_preservado(self):
        """Confere as arestas e o contador apos uma rejeicao"""
        self.assertEqual(self.grafo.quantidade_arestas(), 1)
        self.assertEqual(list(self.grafo.adjacentes(0)), [(1, 3.0)])
        self.assertEqual(list(self.grafo.adjacentes(1)), [])
        self.assertEqual(list(self.grafo.adjacentes(2)), [])

    def test_rejeita_indices_fora_dos_limites_em_todas_as_operacoes(self):
        for indice in (-1, -3, 3, 100):
            with self.subTest(indice=indice):
                with self.assertRaises(IndexError):
                    self.grafo.nome(indice)
                with self.assertRaises(IndexError):
                    self.grafo.adjacentes(indice)
                with self.assertRaises(IndexError):
                    self.grafo.adicionar_aresta(indice, 1, 2)
                with self.assertRaises(IndexError):
                    self.grafo.adicionar_aresta(0, indice, 2)
                self.conferir_estado_preservado()

    def test_rejeita_indices_de_tipo_invalido_em_todas_as_operacoes(self):
        for indice in (None, "0", 0.0, True, False, []):
            with self.subTest(indice=indice):
                with self.assertRaises(TypeError):
                    self.grafo.nome(indice)
                with self.assertRaises(TypeError):
                    self.grafo.adjacentes(indice)
                with self.assertRaises(TypeError):
                    self.grafo.adicionar_aresta(indice, 1, 2)
                with self.assertRaises(TypeError):
                    self.grafo.adicionar_aresta(0, indice, 2)
                self.conferir_estado_preservado()

    def test_consulta_nome_inexistente(self):
        for nome in ("inexistente", "", "A"):
            with self.subTest(nome=nome):
                with self.assertRaises(KeyError):
                    self.grafo.indice(nome)

    def test_consulta_nome_nao_textual(self):
        for nome in (None, 0, True, []):
            with self.subTest(nome=nome):
                with self.assertRaises(TypeError):
                    self.grafo.indice(nome)

    def test_rejeita_lacos(self):
        for indice in range(3):
            with self.subTest(indice=indice):
                with self.assertRaises(ValueError):
                    self.grafo.adicionar_aresta(indice, indice, 2)
                self.conferir_estado_preservado()

    def test_rejeita_pesos_zero_ou_negativos(self):
        for peso in (0, 0.0, -0.0, -1, -1.5):
            with self.subTest(peso=peso):
                with self.assertRaises(ValueError):
                    self.grafo.adicionar_aresta(0, 2, peso)
                self.conferir_estado_preservado()

    def test_rejeita_pesos_nao_finitos(self):
        for peso in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(peso=peso):
                with self.assertRaises(ValueError):
                    self.grafo.adicionar_aresta(0, 2, peso)
                self.conferir_estado_preservado()

    def test_rejeita_inteiro_que_nao_cabe_em_float(self):
        with self.assertRaises(ValueError):
            self.grafo.adicionar_aresta(0, 2, 10 ** 400)
        self.conferir_estado_preservado()

    def test_rejeita_pesos_de_tipos_invalidos_sem_interpretar_bomba(self):
        for peso in (True, False, "2.5", "bomba", None, [], 1 + 2j):
            with self.subTest(peso=peso):
                with self.assertRaises(TypeError):
                    self.grafo.adicionar_aresta(0, 2, peso)
                self.conferir_estado_preservado()


class TesteEncapsulamentoERegressao(unittest.TestCase):
    """Confere o encapsulamento e compara referencias independentes"""

    def test_representacoes_equivalentes_sem_expor_vetores(self):
        grafos = [Grafo(['a', 'b', 'c'], compacto=c) for c in (False, True)]
        for grafo in grafos:
            self.assertIsNone(grafo.adicionar_arestas(0, iter([(2, 1e-300), (1, 2.5), (1, 4)])))
            grafo.adicionar_arestas(2, [(0, 1e300)])
            grafo.adicionar_arestas(1, [])
            self.assertEqual(grafo.quantidade_arestas(), 4)
            for origem in range(3):
                self.assertEqual(list(grafo.adjacentes(origem)),
                                 list(grafos[0].adjacentes(origem)))
            par = next(grafo.adjacentes(0))
            self.assertIsInstance(par, tuple)
            with self.assertRaises(TypeError):
                par[0] = 1
            copia = list(grafo.adjacentes(0))
            copia.clear()
            self.assertEqual(len(list(grafo.adjacentes(0))), 3)

    def test_compacto_preserva_estado_apos_rejeicoes(self):
        for compacto in (False, True):
            for origem, destino, peso, erro in (
                    (-1, 1, 2, IndexError), (0, 2, 2, IndexError), (0, 0, 2, ValueError),
                    (0, 1, 0, ValueError), (0, 1, float('nan'), ValueError),
                    (True, 1, 2, TypeError), (0, False, 2, TypeError),
                    (0, 1, True, TypeError), (0, 1, 'bomba', TypeError),
                    (0, 1, 10 ** 400, ValueError)):
                with self.subTest(compacto=compacto, origem=origem, destino=destino, peso=peso):
                    grafo = Grafo(['a', 'b'], compacto)
                    grafo.adicionar_aresta(0, 1, 3)
                    with self.assertRaises(erro):
                        grafo.adicionar_arestas(origem, [(destino, peso)])
                    self.assertEqual(list(grafo.adjacentes(0)), [(1, 3.0)])
                    self.assertEqual(grafo.quantidade_arestas(), 1)

            def arestas_interrompidas():
                yield 1, 2.5
                raise RuntimeError('Falha ao produzir a linha')

            grafo = Grafo(['a', 'b'], compacto)
            with self.assertRaises(RuntimeError):
                grafo.adicionar_arestas(0, arestas_interrompidas())
            self.assertEqual(grafo.quantidade_arestas(), 1)
            self.assertEqual(list(grafo.adjacentes(0)), [(1, 2.5)])
            with self.assertRaises(ValueError):
                grafo.adicionar_arestas(0, [(1, 4), (1, -1)])
            self.assertEqual(grafo.quantidade_arestas(), 2)
            self.assertEqual(list(grafo.adjacentes(0)), [(1, 2.5), (1, 4.0)])

    def test_alterar_lista_coletada_nao_altera_adjacencias(self):
        grafo = Grafo(["a", "b"])
        grafo.adicionar_aresta(0, 1, 2)
        copia = list(grafo.adjacentes(0))
        copia.clear()
        copia.append((0, 99.0))
        self.assertEqual(list(grafo.adjacentes(0)), [(1, 2.0)])
        self.assertEqual(grafo.quantidade_arestas(), 1)

    def test_pares_retornados_sao_imutaveis(self):
        grafo = Grafo(["a", "b"])
        grafo.adicionar_aresta(0, 1, 2)
        par = next(grafo.adjacentes(0))
        with self.assertRaises(TypeError):
            par[1] = 99.0
        self.assertEqual(list(grafo.adjacentes(0)), [(1, 2.0)])

    def test_consultas_criam_iteradores_independentes(self):
        grafo = Grafo(["a", "b", "c"])
        grafo.adicionar_aresta(0, 1, 2)
        grafo.adicionar_aresta(0, 2, 3)
        primeiro = grafo.adjacentes(0)
        segundo = grafo.adjacentes(0)
        self.assertIs(iter(primeiro), primeiro)
        self.assertEqual(next(primeiro), (1, 2.0))
        self.assertEqual(list(segundo), [(1, 2.0), (2, 3.0)])
        self.assertEqual(list(primeiro), [(2, 3.0)])

    def test_exemplo_da_especificacao_sem_ler_arquivo(self):
        # Usa as nove arestas do exemplo como referencia
        grafo = Grafo(["node_0", "node_1", "node_2", "node_3", "node_4"])
        esperadas = [
            [(1, 10.0), (3, 5.0)],
            [(2, 1.0), (3, 2.0)],
            [(4, 4.0)],
            [(1, 3.0), (2, 3.0)],
            [(0, 7.0), (2, 6.0)],
        ]
        for origem, arestas in enumerate(esperadas):
            for destino, peso in arestas:
                grafo.adicionar_aresta(origem, destino, peso)
        self.assertEqual(grafo.quantidade_arestas(), 9)
        for origem, arestas in enumerate(esperadas):
            self.assertEqual(list(grafo.adjacentes(origem)), arestas)

    def test_grafo_completo_pequeno_com_matriz_de_referencia(self):
        quantidade = 8
        grafo = Grafo("node_{}".format(i) for i in range(quantidade))
        for origem in range(quantidade):
            for destino in range(quantidade):
                if origem != destino:
                    grafo.adicionar_aresta(origem, destino, origem + destino + 1)
        self.assertEqual(grafo.quantidade_arestas(), quantidade * (quantidade - 1))
        for origem in range(quantidade):
            esperadas = [(destino, float(origem + destino + 1))
                         for destino in range(quantidade) if destino != origem]
            self.assertEqual(list(grafo.adjacentes(origem)), esperadas)

    def test_construcao_reproduzivel_contra_matriz_independente(self):
        # Usa uma matriz independente como referencia
        aleatorio = Random(20262)
        quantidade = 12
        matriz = [[None for _ in range(quantidade)] for _ in range(quantidade)]
        arestas = []
        for origem in range(quantidade):
            for destino in range(quantidade):
                if origem != destino and aleatorio.random() < 0.35:
                    peso = aleatorio.randint(1, 99) / 10
                    matriz[origem][destino] = peso
                    arestas.append((origem, destino, peso))

        # Embaralha as arestas antes da insercao
        aleatorio.shuffle(arestas)
        grafo = Grafo("node_{}".format(i) for i in range(quantidade))
        for origem, destino, peso in arestas:
            grafo.adicionar_aresta(origem, destino, peso)

        self.assertEqual(grafo.quantidade_arestas(), len(arestas))
        for origem in range(quantidade):
            esperadas = [(destino, peso)
                         for destino, peso in enumerate(matriz[origem])
                         if peso is not None]
            self.assertEqual(sorted(grafo.adjacentes(origem)), esperadas)

    def test_operacoes_nao_imprimem_mensagens(self):
        saida = StringIO()
        erros = StringIO()
        # Captura mensagens para conferir a execucao silenciosa
        with redirect_stdout(saida), redirect_stderr(erros):
            grafo = Grafo(["a", "b"])
            grafo.adicionar_aresta(0, 1, 2)
            grafo.quantidade_vertices()
            grafo.quantidade_arestas()
            grafo.nome(0)
            grafo.indice("a")
            list(grafo.adjacentes(0))
            try:
                grafo.adicionar_aresta(0, 1, "bomba")
            except TypeError:
                pass
        self.assertEqual(saida.getvalue(), "")
        self.assertEqual(erros.getvalue(), "")


if __name__ == "__main__":
    unittest.main()
