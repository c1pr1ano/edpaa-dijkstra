# Trabalho Pratico 2 - EDPAA - 2026/2 - Parte 1
# Aluno: Fabio Cipriano Soave
# Matricula: 2025230364

"""Testes das operacoes publicas de CaminhosMinimos"""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import unittest

from p1.caminhos_minimos import CaminhosMinimos


class TesteInicializacao(unittest.TestCase):
    """Confere os valores iniciais e as posicoes da origem"""

    def test_um_unico_vertice(self):
        caminhos = CaminhosMinimos(1, 0)
        self.assertEqual(caminhos.quantidade_vertices(), 1)
        self.assertEqual(caminhos.origem(), 0)
        self.assertEqual(caminhos.distancia(0), 0.0)
        self.assertIsNone(caminhos.predecessor(0))
        self.assertFalse(caminhos.finalizado(0))
        self.assertTrue(caminhos.alcancavel(0))

    def test_origem_na_primeira_intermediaria_e_ultima_posicao(self):
        for origem in (0, 2, 4):
            with self.subTest(origem=origem):
                caminhos = CaminhosMinimos(5, origem)
                self.assertEqual(caminhos.quantidade_vertices(), 5)
                self.assertEqual(caminhos.origem(), origem)
                for vertice in range(5):
                    esperado = 0.0 if vertice == origem else float("inf")
                    self.assertEqual(caminhos.distancia(vertice), esperado)
                    self.assertEqual(caminhos.distancia_pendente(vertice), esperado)
                    self.assertIsNone(caminhos.predecessor(vertice))
                    self.assertFalse(caminhos.finalizado(vertice))
                    self.assertEqual(caminhos.alcancavel(vertice), vertice == origem)


class TesteAtualizacoes(unittest.TestCase):
    """Confere o armazenamento sem aplicar regras de relaxamento"""

    def test_atualiza_distancia_e_predecessor(self):
        caminhos = CaminhosMinimos(3, 0)
        self.assertIsNone(caminhos.atualizar(2, 7, 0))
        self.assertEqual(caminhos.distancia(2), 7.0)
        self.assertIsInstance(caminhos.distancia(2), float)
        self.assertEqual(caminhos.predecessor(2), 0)

    def test_atualizacoes_sucessivas_aceitam_custos_menores_iguais_e_maiores(self):
        caminhos = CaminhosMinimos(4, 0)
        for distancia, predecessor in ((8, 0), (3, 1), (3, 2), (12, 0)):
            with self.subTest(distancia=distancia, predecessor=predecessor):
                caminhos.atualizar(3, distancia, predecessor)
                self.assertEqual(caminhos.distancia(3), distancia)
                self.assertEqual(caminhos.predecessor(3), predecessor)

    def test_preserva_decimais_e_limites_representaveis(self):
        caminhos = CaminhosMinimos(2, 0)
        for distancia in (1.23456789, 1e-12, 5e-324, 1e300, float.fromhex('0x1.fffffffffffffp+1023')):
            with self.subTest(distancia=distancia):
                caminhos.atualizar(1, distancia, 0)
                self.assertEqual(caminhos.distancia(1), distancia)
                self.assertTrue(caminhos.alcancavel(1))

    def test_aceita_distancia_zero_e_predecessor_indefinido(self):
        caminhos = CaminhosMinimos(2, 0)
        caminhos.atualizar(1, 0, None)
        self.assertEqual(caminhos.distancia(1), 0.0)
        self.assertIsNone(caminhos.predecessor(1))
        self.assertTrue(caminhos.alcancavel(1))

    def test_atualizacao_nao_modifica_os_demais_vertices(self):
        caminhos = CaminhosMinimos(3, 0)
        caminhos.atualizar(1, 2.5, 0)
        caminhos.atualizar(2, 9.75, 1)
        caminhos.atualizar(1, 4.5, 2)
        self.assertEqual(caminhos.distancia(0), 0.0)
        self.assertIsNone(caminhos.predecessor(0))
        self.assertEqual(caminhos.distancia(2), 9.75)
        self.assertEqual(caminhos.predecessor(2), 1)
        self.assertEqual(caminhos.origem(), 0)
        self.assertEqual(caminhos.quantidade_vertices(), 3)

    def test_atualizacao_valida_da_origem_preserva_seu_estado(self):
        caminhos = CaminhosMinimos(2, 0)
        caminhos.atualizar(0, 0, None)
        self.assertEqual(caminhos.distancia(0), 0.0)
        self.assertIsNone(caminhos.predecessor(0))
        self.assertEqual(caminhos.reconstruir(0), [0])


class TesteEstadoVertices(unittest.TestCase):
    """Confere finalizacao e alcance como informacoes separadas"""

    def test_finalizar_e_idempotente_e_nao_modifica_os_demais(self):
        caminhos = CaminhosMinimos(3, 0)
        self.assertIsNone(caminhos.finalizar(1))
        self.assertIsNone(caminhos.finalizar(1))
        self.assertTrue(caminhos.finalizado(1))
        self.assertFalse(caminhos.finalizado(0))
        self.assertFalse(caminhos.finalizado(2))
        self.assertEqual(caminhos.distancia(1), float("inf"))
        self.assertIsNone(caminhos.predecessor(1))
        self.assertFalse(caminhos.alcancavel(1))
        self.assertIsNone(caminhos.distancia_pendente(1))
        self.assertEqual(caminhos.distancia_pendente(0), 0.0)
        self.assertEqual(caminhos.distancia_pendente(2), float('inf'))

    def test_atualizar_nao_finaliza_e_nao_desfaz_finalizacao(self):
        caminhos = CaminhosMinimos(3, 0)
        caminhos.atualizar(1, 8, 0)
        self.assertEqual(caminhos.distancia_pendente(1), 8.0)
        self.assertFalse(caminhos.finalizado(1))
        caminhos.finalizar(1)
        with self.assertRaisesRegex(ValueError, "vertice ja foi finalizado"):
            caminhos.atualizar(1, 4, 2)
        self.assertTrue(caminhos.finalizado(1))
        self.assertEqual(caminhos.distancia(1), 8.0)
        self.assertEqual(caminhos.predecessor(1), 0)

        self.assertIsNone(caminhos.distancia_pendente(1))

    def test_distancia_finita_identifica_alcance_sem_finalizacao(self):
        caminhos = CaminhosMinimos(3, 1)
        self.assertTrue(caminhos.alcancavel(1))
        self.assertFalse(caminhos.alcancavel(0))
        self.assertFalse(caminhos.alcancavel(2))
        caminhos.atualizar(2, 2, 1)
        self.assertTrue(caminhos.alcancavel(2))
        self.assertFalse(caminhos.finalizado(2))
        self.assertFalse(caminhos.alcancavel(0))


class TesteReconstrucao(unittest.TestCase):
    """Confere caminhos iterativos e cadeias invalidas"""

    def test_caminho_da_origem_contem_somente_a_origem(self):
        caminhos = CaminhosMinimos(3, 1)
        self.assertEqual(caminhos.reconstruir(1), [1])

    def test_caminho_direto(self):
        caminhos = CaminhosMinimos(3, 1)
        caminhos.atualizar(2, 2.75, 1)
        self.assertEqual(caminhos.reconstruir(2), [2, 1])

    def test_caminho_com_um_intermediario(self):
        caminhos = CaminhosMinimos(4, 3)
        caminhos.atualizar(1, 2, 3)
        caminhos.atualizar(0, 5, 1)
        self.assertEqual(caminhos.reconstruir(0), [0, 1, 3])

    def test_caminho_com_multiplos_intermediarios(self):
        caminhos = CaminhosMinimos(6, 4)
        for vertice, distancia, predecessor in ((2, 1, 4), (0, 2, 2), (5, 3, 0), (1, 4, 5)):
            caminhos.atualizar(vertice, distancia, predecessor)
        self.assertEqual(caminhos.reconstruir(1), [1, 5, 0, 2, 4])

    def test_caminhos_compartilham_predecessores(self):
        caminhos = CaminhosMinimos(4, 0)
        caminhos.atualizar(1, 2, 0)
        caminhos.atualizar(2, 3, 1)
        caminhos.atualizar(3, 4, 1)
        self.assertEqual(caminhos.reconstruir(2), [2, 1, 0])
        self.assertEqual(caminhos.reconstruir(3), [3, 1, 0])

    def test_reconstrucao_usa_o_predecessor_atual(self):
        caminhos = CaminhosMinimos(4, 0)
        caminhos.atualizar(1, 1, 0)
        caminhos.atualizar(2, 2, 0)
        caminhos.atualizar(3, 8, 1)
        self.assertEqual(caminhos.reconstruir(3), [3, 1, 0])
        caminhos.atualizar(3, 4, 2)
        self.assertEqual(caminhos.reconstruir(3), [3, 2, 0])

    def test_inalcancavel_retorna_none(self):
        caminhos = CaminhosMinimos(2, 0)
        self.assertIsNone(caminhos.reconstruir(1))

    def test_cadeia_com_predecessor_ausente(self):
        caminhos = CaminhosMinimos(3, 0)
        caminhos.atualizar(1, 2, None)
        caminhos.atualizar(2, 3, 1)
        with self.assertRaisesRegex(ValueError, "nao chega a origem"):
            caminhos.reconstruir(2)

    def test_cadeia_passa_por_vertice_inalcancavel(self):
        caminhos = CaminhosMinimos(3, 0)
        caminhos.atualizar(2, 3, 1)
        with self.assertRaisesRegex(ValueError, "vertice inalcancavel"):
            caminhos.reconstruir(2)

    def test_ciclos_no_proprio_vertice_e_em_cadeias(self):
        for predecessores in ((1,), (2, 1), (2, 3, 1)):
            with self.subTest(predecessores=predecessores):
                caminhos = CaminhosMinimos(5, 0)
                for vertice, predecessor in enumerate(predecessores, 1):
                    caminhos.atualizar(vertice, vertice, predecessor)
                caminhos.atualizar(4, 9, 1)
                with self.assertRaisesRegex(ValueError, "Ciclo"):
                    caminhos.reconstruir(4)

    def test_caminho_longo_sem_recursividade(self):
        # Usa apenas uma cadeia linear sem construir um grafo
        quantidade = 3000
        caminhos = CaminhosMinimos(quantidade, 0)
        for vertice in range(1, quantidade):
            caminhos.atualizar(vertice, vertice, vertice - 1)
        self.assertEqual(caminhos.reconstruir(quantidade - 1),
                         list(range(quantidade - 1, -1, -1)))


class TesteRobustezEEncapsulamento(unittest.TestCase):
    """Confere rejeicoes e preservacao das informacoes pela interface publica"""

    def setUp(self):
        self.caminhos = CaminhosMinimos(3, 0)
        self.caminhos.atualizar(1, 2.5, 0)
        self.caminhos.finalizar(1)

    def conferir_estado(self):
        """Confere o estado apos uma operacao rejeitada"""
        self.assertEqual(self.caminhos.origem(), 0)
        self.assertEqual(self.caminhos.quantidade_vertices(), 3)
        esperados = [(0.0, None, False), (2.5, 0, True), (float("inf"), None, False)]
        for vertice, (distancia, predecessor, finalizado) in enumerate(esperados):
            self.assertEqual(self.caminhos.distancia(vertice), distancia)
            self.assertEqual(self.caminhos.predecessor(vertice), predecessor)
            self.assertEqual(self.caminhos.finalizado(vertice), finalizado)

    def test_quantidade_invalida(self):
        for quantidade in (0, -1):
            with self.subTest(quantidade=quantidade):
                with self.assertRaises(ValueError):
                    CaminhosMinimos(quantidade, 0)
        for quantidade in (None, "3", 3.0, True, False, []):
            with self.subTest(quantidade=quantidade):
                with self.assertRaises(TypeError):
                    CaminhosMinimos(quantidade, 0)

    def test_origem_invalida(self):
        for origem in (-1, 3):
            with self.subTest(origem=origem):
                with self.assertRaises(IndexError):
                    CaminhosMinimos(3, origem)
        for origem in (None, "0", 0.0, True, False, []):
            with self.subTest(origem=origem):
                with self.assertRaises(TypeError):
                    CaminhosMinimos(3, origem)

    def test_indices_invalidos_em_todas_as_operacoes(self):
        operacoes = (self.caminhos.distancia, self.caminhos.distancia_pendente,
                     self.caminhos.predecessor,
                     self.caminhos.finalizar, self.caminhos.finalizado,
                     self.caminhos.alcancavel, self.caminhos.reconstruir,
                     lambda vertice: self.caminhos.atualizar(vertice, 3, 0))
        for valores, erro in (((-1, -3, 3, 50), IndexError),
                              ((None, "0", 0.0, True, False, []), TypeError)):
            for vertice in valores:
                for operacao in operacoes:
                    with self.subTest(vertice=vertice, operacao=operacao):
                        with self.assertRaises(erro):
                            operacao(vertice)
                        self.conferir_estado()

    def test_predecessores_invalidos_preservam_distancia(self):
        for valores, erro in (((-1, 3, 50), IndexError),
                              (("0", 0.0, True, False, []), TypeError)):
            for predecessor in valores:
                with self.subTest(predecessor=predecessor):
                    with self.assertRaises(erro):
                        self.caminhos.atualizar(1, 9, predecessor)
                    self.conferir_estado()

    def test_distancias_invalidas_preservam_predecessor(self):
        for valores, erro in (((-1, -1e-300, float("nan"), float("inf"),
                                float("-inf"), 10 ** 400), ValueError),
                              ((None, "2.5", True, False, [], 1 + 2j), TypeError)):
            for distancia in valores:
                with self.subTest(distancia=distancia):
                    with self.assertRaises(erro):
                        self.caminhos.atualizar(1, distancia, 2)
                    self.conferir_estado()

    def test_rejeita_alteracao_dos_invariantes_da_origem(self):
        for distancia, predecessor in ((1, None), (0, 1), (0, 0)):
            with self.subTest(distancia=distancia, predecessor=predecessor):
                with self.assertRaises(ValueError):
                    self.caminhos.atualizar(0, distancia, predecessor)
                self.conferir_estado()

    def test_instancias_nao_compartilham_informacoes(self):
        outros = CaminhosMinimos(3, 2)
        outros.atualizar(0, 7, 2)
        outros.finalizar(0)
        self.conferir_estado()
        self.assertEqual(outros.distancia(1), float("inf"))
        self.assertIsNone(outros.predecessor(1))
        self.assertFalse(outros.finalizado(1))
        self.assertEqual(outros.reconstruir(0), [0, 2])

    def test_alterar_caminho_retornado_nao_modifica_o_tad(self):
        caminho = self.caminhos.reconstruir(1)
        caminho.clear()
        caminho.append(99)
        self.assertEqual(self.caminhos.reconstruir(1), [1, 0])
        self.conferir_estado()

    def test_reconstrucoes_nao_alteram_estado_mesmo_com_cadeia_invalida(self):
        self.assertEqual(self.caminhos.reconstruir(1), [1, 0])
        self.conferir_estado()
        self.caminhos.atualizar(2, 7, 2)
        for _ in range(2):
            with self.assertRaises(ValueError):
                self.caminhos.reconstruir(2)
        self.assertEqual(self.caminhos.distancia(2), 7.0)
        self.assertEqual(self.caminhos.predecessor(2), 2)
        self.assertFalse(self.caminhos.finalizado(2))
        self.assertEqual(self.caminhos.reconstruir(1), [1, 0])

    def test_operacoes_nao_imprimem_mensagens(self):
        saida, erros = StringIO(), StringIO()
        # Captura mensagens durante as consultas e alteracoes
        with redirect_stdout(saida), redirect_stderr(erros):
            self.caminhos.origem()
            self.caminhos.quantidade_vertices()
            self.caminhos.distancia(1)
            self.caminhos.predecessor(1)
            self.caminhos.finalizado(1)
            self.caminhos.alcancavel(1)
            self.caminhos.atualizar(2, 4, 1)
            self.caminhos.finalizar(2)
            self.caminhos.reconstruir(2)
            try:
                self.caminhos.atualizar(2, -1, 1)
            except ValueError:
                pass
        self.assertEqual(saida.getvalue(), "")
        self.assertEqual(erros.getvalue(), "")


if __name__ == "__main__":
    unittest.main()
