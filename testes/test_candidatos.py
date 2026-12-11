# Trabalho Pratico 2 - EDPAA - 2026/2 - Parte 1
# Aluno: Fabio Cipriano Soave
# Matricula: 2025230364

"""Testes da selecao linear e das prioridades dos candidatos"""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from random import Random
import unittest

from p1.candidatos import Candidatos, CandidatosHeap


class TesteInicializacaoCandidatos(unittest.TestCase):
    """Confere a estrutura inicialmente vazia"""

    def test_capacidade_unitaria_ou_multiplos_vertices(self):
        for quantidade_vertices in (1, 9):
            with self.subTest(quantidade_vertices=quantidade_vertices):
                candidatos = Candidatos(quantidade_vertices)
                self.assertTrue(candidatos.vazio())
                self.assertEqual(candidatos.quantidade(), 0)
                self.assertIsNone(candidatos.extrair_minimo())
                self.assertIsNone(candidatos.extrair_minimo())
                self.assertTrue(candidatos.vazio())
                self.assertEqual(candidatos.quantidade(), 0)


class TesteInsercaoCandidatos(unittest.TestCase):
    """Confere a insercao e os valores de prioridade aceitos"""

    def test_insere_e_retira_um_candidato(self):
        candidatos = Candidatos(1)
        self.assertTrue(candidatos.oferecer_ou_melhorar(0, 7))
        self.assertFalse(candidatos.vazio())
        self.assertEqual(candidatos.quantidade(), 1)
        resultado = candidatos.extrair_minimo()
        self.assertEqual(resultado, (0, 7.0))
        self.assertIsInstance(resultado[1], float)
        self.assertTrue(candidatos.vazio())
        self.assertEqual(candidatos.quantidade(), 0)

    def test_insere_multiplos_em_diferentes_ordens(self):
        entradas = ((0, 9.5), (2, 4.25), (5, 7.75))
        for ordem in ((0, 1, 2), (2, 1, 0), (1, 2, 0)):
            with self.subTest(ordem=ordem):
                candidatos = Candidatos(6)
                for quantidade, posicao in enumerate(ordem, 1):
                    self.assertTrue(candidatos.oferecer_ou_melhorar(*entradas[posicao]))
                    self.assertEqual(candidatos.quantidade(), quantidade)
                esperados = [(2, 4.25), (5, 7.75), (0, 9.5)]
                self.assertEqual([candidatos.extrair_minimo() for _ in range(3)], esperados)

    def test_zero_decimais_e_limites_representaveis(self):
        for distancia in (0, -0.0, 1.23456789, 5e-324, 1e-12, 1e300,
                          float.fromhex('0x1.fffffffffffffp+1023')):
            with self.subTest(distancia=distancia):
                candidatos = Candidatos(2)
                self.assertTrue(candidatos.oferecer_ou_melhorar(1, distancia))
                self.assertEqual(candidatos.extrair_minimo(), (1, float(distancia)))


class TesteMelhoriaCandidatos(unittest.TestCase):
    """Confere reducoes sem duplicar candidatos ou aumentar prioridades"""

    def test_reducao_altera_o_proximo_candidato(self):
        candidatos = Candidatos(3)
        candidatos.oferecer_ou_melhorar(0, 10)
        candidatos.oferecer_ou_melhorar(2, 6)
        self.assertTrue(candidatos.oferecer_ou_melhorar(0, 4))
        self.assertEqual(candidatos.quantidade(), 2)
        self.assertEqual(candidatos.extrair_minimo(), (0, 4.0))
        self.assertEqual(candidatos.extrair_minimo(), (2, 6.0))

    def test_reducoes_sucessivas_nao_criam_duplicatas(self):
        candidatos = Candidatos(2)
        for distancia in (99, 31, 5, 0):
            self.assertTrue(candidatos.oferecer_ou_melhorar(1, distancia))
            self.assertEqual(candidatos.quantidade(), 1)
        self.assertEqual(candidatos.extrair_minimo(), (1, 0.0))
        self.assertIsNone(candidatos.extrair_minimo())
        self.assertEqual(candidatos.quantidade(), 0)

    def test_prioridade_igual_ou_maior_nao_altera_o_candidato(self):
        candidatos = Candidatos(3)
        candidatos.oferecer_ou_melhorar(0, 6)
        candidatos.oferecer_ou_melhorar(2, 9)
        for distancia in (6, 7, 100):
            with self.subTest(distancia=distancia):
                self.assertFalse(candidatos.oferecer_ou_melhorar(0, distancia))
                self.assertEqual(candidatos.quantidade(), 2)
        self.assertEqual(candidatos.extrair_minimo(), (0, 6.0))
        self.assertEqual(candidatos.extrair_minimo(), (2, 9.0))

    def test_melhoria_preserva_prioridades_dos_demais(self):
        candidatos = Candidatos(3)
        for vertice, distancia in ((0, 9), (1, 7), (2, 8)):
            candidatos.oferecer_ou_melhorar(vertice, distancia)
        candidatos.oferecer_ou_melhorar(2, 3)
        self.assertEqual([candidatos.extrair_minimo() for _ in range(3)],
                         [(2, 3.0), (1, 7.0), (0, 9.0)])


class TesteExtracaoCandidatos(unittest.TestCase):
    """Confere a retirada e a reinsercao explicita dos candidatos"""

    def test_extracoes_sucessivas_em_ordem_crescente_ate_esvaziar(self):
        candidatos = Candidatos(8)
        for vertice, distancia in ((7, 8), (1, 0), (4, 3.5), (0, 2)):
            candidatos.oferecer_ou_melhorar(vertice, distancia)
        esperados = [(1, 0.0), (0, 2.0), (4, 3.5), (7, 8.0)]
        for restantes, esperado in zip((3, 2, 1, 0), esperados):
            self.assertEqual(candidatos.extrair_minimo(), esperado)
            self.assertEqual(candidatos.quantidade(), restantes)
            self.assertEqual(candidatos.vazio(), restantes == 0)
        self.assertIsNone(candidatos.extrair_minimo())

    def test_retirado_nao_reaparece_ao_inserir_outros_vertices(self):
        candidatos = Candidatos(3)
        candidatos.oferecer_ou_melhorar(1, 0)
        self.assertEqual(candidatos.extrair_minimo(), (1, 0.0))
        candidatos.oferecer_ou_melhorar(2, 9)
        candidatos.oferecer_ou_melhorar(0, 8)
        self.assertEqual(candidatos.extrair_minimo(), (0, 8.0))
        self.assertEqual(candidatos.extrair_minimo(), (2, 9.0))
        self.assertIsNone(candidatos.extrair_minimo())

    def test_reinsere_retirado_com_prioridade_menor_igual_ou_maior(self):
        for distancia in (1, 3, 7):
            with self.subTest(distancia=distancia):
                candidatos = Candidatos(2)
                candidatos.oferecer_ou_melhorar(0, 3)
                candidatos.oferecer_ou_melhorar(1, 9)
                self.assertEqual(candidatos.extrair_minimo(), (0, 3.0))
                self.assertEqual(candidatos.quantidade(), 1)
                self.assertTrue(candidatos.oferecer_ou_melhorar(0, distancia))
                self.assertEqual(candidatos.quantidade(), 2)
                self.assertEqual(candidatos.extrair_minimo(), (0, float(distancia)))
                self.assertEqual(candidatos.extrair_minimo(), (1, 9.0))
                self.assertTrue(candidatos.vazio())


class TesteEmpatesCandidatos(unittest.TestCase):
    """Confere o desempate pelo menor identificador"""

    def test_dois_ou_varios_empatados_independem_da_ordem_de_insercao(self):
        for ordem in ((4, 1), (1, 4), (4, 3, 2, 1, 0), (2, 0, 4, 1, 3)):
            with self.subTest(ordem=ordem):
                candidatos = Candidatos(5)
                for vertice in ordem:
                    candidatos.oferecer_ou_melhorar(vertice, 2.5)
                esperados = [(vertice, 2.5) for vertice in sorted(ordem)]
                self.assertEqual([candidatos.extrair_minimo() for _ in ordem], esperados)

    def test_empate_criado_por_melhoria(self):
        candidatos = Candidatos(5)
        for vertice, distancia in ((4, 3), (2, 8), (0, 9)):
            candidatos.oferecer_ou_melhorar(vertice, distancia)
        candidatos.oferecer_ou_melhorar(2, 3)
        candidatos.oferecer_ou_melhorar(0, 3)
        self.assertEqual([candidatos.extrair_minimo() for _ in range(3)],
                         [(0, 3.0), (2, 3.0), (4, 3.0)])


class TesteRobustezCandidatos(unittest.TestCase):
    """Confere entradas invalidas e preservacao pela interface publica"""

    def conferir_rejeicao(self, vertice, distancia, erro):
        """Confere todos os candidatos apos rejeitar uma oferta"""
        candidatos = Candidatos(3)
        candidatos.oferecer_ou_melhorar(0, 4)
        candidatos.oferecer_ou_melhorar(2, 9)
        with self.assertRaises(erro):
            candidatos.oferecer_ou_melhorar(vertice, distancia)
        self.assertEqual(candidatos.quantidade(), 2)
        self.assertFalse(candidatos.vazio())
        self.assertEqual(candidatos.extrair_minimo(), (0, 4.0))
        self.assertEqual(candidatos.extrair_minimo(), (2, 9.0))
        self.assertIsNone(candidatos.extrair_minimo())

    def test_capacidade_invalida(self):
        for valores, erro in (((0, -1), ValueError),
                              ((None, "3", 3.0, True, False, []), TypeError)):
            for quantidade in valores:
                with self.subTest(quantidade=quantidade):
                    with self.assertRaises(erro):
                        Candidatos(quantidade)

    def test_identificadores_invalidos(self):
        for valores, erro in (((-1, -3, 3, 10), IndexError),
                              ((None, "0", 0.0, True, False, []), TypeError)):
            for vertice in valores:
                with self.subTest(vertice=vertice):
                    self.conferir_rejeicao(vertice, 1, erro)

    def test_prioridades_negativas_nao_finitas_ou_grandes_demais(self):
        for distancia in (-1, -1e-300, float("nan"), float("inf"), float("-inf"), 10 ** 400):
            for vertice in (0, 1):
                with self.subTest(distancia=distancia, vertice=vertice):
                    self.conferir_rejeicao(vertice, distancia, ValueError)

    def test_prioridades_com_tipos_invalidos(self):
        for distancia in (None, "2.5", True, False, [], 1 + 2j):
            for vertice in (0, 1):
                with self.subTest(distancia=distancia, vertice=vertice):
                    self.conferir_rejeicao(vertice, distancia, TypeError)

    def test_instancias_nao_compartilham_informacoes(self):
        primeiros = Candidatos(3)
        segundos = Candidatos(3)
        primeiros.oferecer_ou_melhorar(1, 7)
        segundos.oferecer_ou_melhorar(1, 9)
        primeiros.oferecer_ou_melhorar(1, 2)
        self.assertEqual(primeiros.extrair_minimo(), (1, 2.0))
        self.assertTrue(primeiros.vazio())
        self.assertFalse(segundos.vazio())
        self.assertEqual(segundos.quantidade(), 1)
        self.assertEqual(segundos.extrair_minimo(), (1, 9.0))

    def test_retorno_imutavel_nao_expoe_a_estrutura(self):
        candidatos = Candidatos(3)
        candidatos.oferecer_ou_melhorar(0, 1)
        candidatos.oferecer_ou_melhorar(2, 9)
        resultado = candidatos.extrair_minimo()
        self.assertIsInstance(resultado, tuple)
        with self.assertRaises(TypeError):
            resultado[1] = 100
        self.assertEqual(candidatos.quantidade(), 1)
        candidatos.oferecer_ou_melhorar(0, 4)
        self.assertEqual(resultado, (0, 1.0))
        self.assertEqual(candidatos.extrair_minimo(), (0, 4.0))
        self.assertEqual(candidatos.extrair_minimo(), (2, 9.0))

    def test_operacoes_nao_imprimem_mensagens(self):
        saida, erros = StringIO(), StringIO()
        # Captura mensagens durante as operacoes e rejeicoes
        with redirect_stdout(saida), redirect_stderr(erros):
            candidatos = Candidatos(2)
            candidatos.vazio()
            candidatos.quantidade()
            candidatos.oferecer_ou_melhorar(1, 7)
            candidatos.oferecer_ou_melhorar(1, 2)
            candidatos.extrair_minimo()
            candidatos.extrair_minimo()
            try:
                candidatos.oferecer_ou_melhorar(0, -1)
            except ValueError:
                pass
        self.assertEqual(saida.getvalue(), "")
        self.assertEqual(erros.getvalue(), "")


class TesteReferenciaIndependenteCandidatos(unittest.TestCase):
    """Compara operacoes reproduziveis com um dicionario de referencia"""

    def test_heap_reducao_empates_reinsercao_e_rejeicoes(self):
        candidatos = CandidatosHeap(5)
        for vertice, distancia in ((4, 9), (2, 5), (1, 5), (0, 7)):
            candidatos.oferecer_ou_melhorar(vertice, distancia)
        self.assertTrue(candidatos.oferecer_ou_melhorar(4, 1))
        self.assertFalse(candidatos.oferecer_ou_melhorar(2, 6))
        for vertice, peso, erro in ((-1, 2, IndexError), (5, 2, IndexError),
                                    (True, 2, TypeError), (1, -1, ValueError),
                                    (1, float('nan'), ValueError), (1, '2', TypeError)):
            with self.subTest(vertice=vertice, peso=peso), self.assertRaises(erro):
                candidatos.oferecer_ou_melhorar(vertice, peso)
        self.assertEqual(candidatos.quantidade(), 4)
        self.assertEqual([candidatos.extrair_minimo() for _ in range(4)],
                         [(4, 1.0), (1, 5.0), (2, 5.0), (0, 7.0)])
        self.assertIsNone(candidatos.extrair_minimo())
        candidatos.oferecer_ou_melhorar(4, 8)
        self.assertEqual(candidatos.extrair_minimo(), (4, 8.0))
        self.assertTrue(candidatos.vazio())
        for quantidade, erro in ((0, ValueError), (True, TypeError)):
            with self.assertRaises(erro):
                CandidatosHeap(quantidade)

    def test_sequencias_aleatorias_contra_referencia(self):
        for tipo_candidatos in (Candidatos, CandidatosHeap):
            for semente, capacidade in ((2025230364, 1), (17, 11), (20262, 64)):
                with self.subTest(semente=semente, capacidade=capacidade):
                    aleatorio = Random(semente)
                    candidatos = tipo_candidatos(capacidade)
                    referencia = {}
                    for passo in range(400):
                        if aleatorio.random() < 0.65:
                            if referencia and aleatorio.random() < 0.7:
                                vertice = aleatorio.choice(list(referencia))
                                anterior = referencia[vertice]
                                distancia = aleatorio.choice((anterior, anterior / 2, anterior + 1.25))
                            else:
                                vertice = aleatorio.randrange(capacidade)
                                distancia = aleatorio.randint(0, 2000) / 16
                            mudou = vertice not in referencia or distancia < referencia[vertice]
                            referencia[vertice] = min(referencia.get(vertice, float("inf")), distancia)
                            self.assertEqual(candidatos.oferecer_ou_melhorar(vertice, distancia),
                                             mudou, (semente, passo))
                        else:
                            # Ordena apenas a referencia independente do teste
                            esperado = sorted(referencia.items(), key=lambda par: (par[1], par[0]))
                            if esperado:
                                extraido = esperado[0]
                                del referencia[extraido[0]]
                            else:
                                extraido = None
                            self.assertEqual(candidatos.extrair_minimo(), extraido, (semente, passo))
                        self.assertEqual(candidatos.quantidade(), len(referencia), (semente, passo))
                        self.assertEqual(candidatos.vazio(), not referencia, (semente, passo))

                    # Confere todos os candidatos que restaram
                    esperados = sorted(referencia.items(), key=lambda par: (par[1], par[0]))
                    for restantes, esperado in enumerate(esperados):
                        self.assertEqual(candidatos.extrair_minimo(), esperado)
                        self.assertEqual(candidatos.quantidade(), len(esperados) - restantes - 1)
                    self.assertTrue(candidatos.vazio())
                    self.assertIsNone(candidatos.extrair_minimo())


if __name__ == "__main__":
    unittest.main()
