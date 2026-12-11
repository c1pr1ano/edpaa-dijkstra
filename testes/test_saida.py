# Trabalho Pratico 2 - EDPAA - 2026/2 - Parte 1
# Aluno: Fabio Cipriano Soave
# Matricula: 2025230364

"""Testes exatos do arquivo de saida e da apresentacao dos caminhos"""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from p1.caminhos_minimos import CaminhosMinimos
from p1.dijkstra import dijkstra
from p1.grafo import Grafo
from p1.leitor import ler_entrada
from p1.saida import _formatar_caminho, escrever_saida


class BaseSaida(unittest.TestCase):
    """Prepara uma saida temporaria para cada teste"""

    def setUp(self):
        self.temporario = TemporaryDirectory(prefix='edpaa_saida_')
        self.addCleanup(self.temporario.cleanup)
        self.arquivo = Path(self.temporario.name) / 'saida.txt'

    def conferir(self, grafo, caminhos, esperado):
        """Compara os bytes e confere a preservacao dos TADs"""
        quantidade = grafo.quantidade_vertices()
        antes_grafo = ([grafo.nome(i) for i in range(quantidade)],
                       [list(grafo.adjacentes(i)) for i in range(quantidade)],
                       grafo.quantidade_arestas())
        antes_caminhos = [(caminhos.distancia(i), caminhos.predecessor(i),
                           caminhos.finalizado(i)) for i in range(quantidade)]
        self.assertIsNone(escrever_saida(self.arquivo, grafo, caminhos))
        dados = self.arquivo.read_bytes()
        self.assertEqual(dados, esperado.encode('utf-8'))
        self.assertFalse(dados.startswith(b'\xef\xbb\xbf'))
        self.assertNotIn(b'\r', dados)
        self.assertTrue(dados.endswith(b'\n'))
        for linha in dados.splitlines():
            self.assertEqual(linha, linha.rstrip())
        self.assertEqual(([grafo.nome(i) for i in range(quantidade)],
                          [list(grafo.adjacentes(i)) for i in range(quantidade)],
                          grafo.quantidade_arestas()), antes_grafo)
        self.assertEqual([(caminhos.distancia(i), caminhos.predecessor(i),
                           caminhos.finalizado(i)) for i in range(quantidade)], antes_caminhos)


class TesteFormatoSaida(BaseSaida):
    """Confere caminhos e regras de apresentacao"""

    def test_vertice_unico_repete_a_origem(self):
        self.conferir(Grafo(['node_0']), CaminhosMinimos(1, 0),
                      'SHORTEST PATH TO node_0: node_0 <- node_0 (Distance: 0.00)\n')

    def test_caminhos_diretos_indiretos_e_predecessores_compartilhados(self):
        grafo = Grafo(['node_0', 'node_1', 'node_2', 'node_3'])
        caminhos = CaminhosMinimos(4, 0)
        for inicio, fim, peso in ((0, 1, 1.25), (1, 2, 1.5), (1, 3, 2.25)):
            grafo.adicionar_aresta(inicio, fim, peso)
            caminhos.atualizar(fim, 1.25 if fim == 1 else 1.25 + peso, inicio)
            caminhos.finalizar(fim)
        self.conferir(grafo, caminhos,
                      'SHORTEST PATH TO node_0: node_0 <- node_0 (Distance: 0.00)\n'
                      'SHORTEST PATH TO node_1: node_1 <- node_0 (Distance: 1.25)\n'
                      'SHORTEST PATH TO node_2: node_2 <- node_1 <- node_0 (Distance: 2.75)\n'
                      'SHORTEST PATH TO node_3: node_3 <- node_1 <- node_0 (Distance: 3.50)\n')

    def test_inalcancaveis_usam_zero_somente_na_apresentacao(self):
        grafo = Grafo(['node_0', 'node_1', 'node_2'])
        caminhos = CaminhosMinimos(3, 1)
        grafo.adicionar_aresta(1, 2, 4)
        caminhos.atualizar(2, 4, 1)
        self.conferir(grafo, caminhos,
                      'SHORTEST PATH TO node_0: node_0 (Distance: 0.00)\n'
                      'SHORTEST PATH TO node_1: node_1 <- node_1 (Distance: 0.00)\n'
                      'SHORTEST PATH TO node_2: node_2 <- node_1 (Distance: 4.00)\n')
        self.assertEqual(caminhos.distancia(0), float('inf'))
        self.assertIsNone(caminhos.reconstruir(0))

    def test_sem_arestas_com_origem_isolada_no_ultimo_identificador(self):
        self.conferir(Grafo(['node_0', 'node_1', 'node_2']), CaminhosMinimos(3, 2),
                      'SHORTEST PATH TO node_0: node_0 (Distance: 0.00)\n'
                      'SHORTEST PATH TO node_1: node_1 (Distance: 0.00)\n'
                      'SHORTEST PATH TO node_2: node_2 <- node_2 (Distance: 0.00)\n')

    def test_nomes_originais_em_utf8_sem_bom_e_com_lf(self):
        grafo = Grafo(['posto_á_0', 'posto_á_1'])
        grafo.adicionar_aresta(0, 1, 2)
        caminhos = CaminhosMinimos(2, 0)
        caminhos.atualizar(1, 2, 0)
        self.conferir(grafo, caminhos,
                      'SHORTEST PATH TO posto_á_0: posto_á_0 <- posto_á_0 (Distance: 0.00)\n'
                      'SHORTEST PATH TO posto_á_1: posto_á_1 <- posto_á_0 (Distance: 2.00)\n')

    def test_pesos_pequenos_e_grandes_com_duas_casas(self):
        grafo = Grafo(['node_0', 'node_1', 'node_2'])
        caminhos = CaminhosMinimos(3, 0)
        caminhos.atualizar(1, 1e-300, 0)
        caminhos.atualizar(2, 1e20, 0)
        self.conferir(grafo, caminhos,
                      'SHORTEST PATH TO node_0: node_0 <- node_0 (Distance: 0.00)\n'
                      'SHORTEST PATH TO node_1: node_1 <- node_0 (Distance: 0.00)\n'
                      'SHORTEST PATH TO node_2: node_2 <- node_0 '
                      '(Distance: 100000000000000000000.00)\n')

    def test_caminho_com_tres_mil_vertices_sem_escrever_todos_os_prefixos(self):
        # Isola a formatacao de um caminho longo sem gerar uma saida quadratica
        quantidade = 3000
        grafo = Grafo(['node_{}'.format(i) for i in range(quantidade)])
        caminhos = CaminhosMinimos(quantidade, 0)
        for vertice in range(1, quantidade):
            grafo.adicionar_aresta(vertice - 1, vertice, 1)
            caminhos.atualizar(vertice, vertice, vertice - 1)
        esperado = ' <- '.join('node_{}'.format(i) for i in range(quantidade - 1, -1, -1))
        self.assertEqual(_formatar_caminho(grafo, caminhos, quantidade - 1), esperado)

    def test_reconstroi_uma_vez_por_destino_e_nao_examina_arestas(self):
        grafo = Grafo(['node_0', 'node_1', 'node_2'])
        caminhos = CaminhosMinimos(3, 0)
        caminhos.atualizar(1, 1, 0)
        caminhos.atualizar(2, 2, 1)
        with patch.object(caminhos, 'reconstruir', wraps=caminhos.reconstruir) as reconstruir, \
                patch.object(grafo, 'adjacentes', side_effect=AssertionError('Arestas desnecessarias')):
            escrever_saida(self.arquivo, grafo, caminhos)
        self.assertEqual([chamada.args for chamada in reconstruir.call_args_list], [(0,), (1,), (2,)])

    def test_execucao_silenciosa(self):
        saida, erros = StringIO(), StringIO()
        with redirect_stdout(saida), redirect_stderr(erros):
            escrever_saida(self.arquivo, Grafo(['node_0']), CaminhosMinimos(1, 0))
        self.assertEqual(saida.getvalue(), '')
        self.assertEqual(erros.getvalue(), '')


class TesteOrdenacaoSaida(BaseSaida):
    """Confere custos sem arredondar e desempate pelos identificadores"""

    def test_empates_com_indices_superiores_a_nove(self):
        grafo = Grafo(['node_0', 'node_2', 'node_10'])
        caminhos = CaminhosMinimos(3, 0)
        caminhos.atualizar(2, 5, 0)
        caminhos.atualizar(1, 5, 0)
        self.conferir(grafo, caminhos,
                      'SHORTEST PATH TO node_0: node_0 <- node_0 (Distance: 0.00)\n'
                      'SHORTEST PATH TO node_2: node_2 <- node_0 (Distance: 5.00)\n'
                      'SHORTEST PATH TO node_10: node_10 <- node_0 (Distance: 5.00)\n')

    def test_prefixos_distintos_na_ordem_canonica(self):
        grafo = Grafo(['a_2', 'a_10', 'b_1'])
        caminhos = CaminhosMinimos(3, 2)
        self.conferir(grafo, caminhos,
                      'SHORTEST PATH TO a_2: a_2 (Distance: 0.00)\n'
                      'SHORTEST PATH TO a_10: a_10 (Distance: 0.00)\n'
                      'SHORTEST PATH TO b_1: b_1 <- b_1 (Distance: 0.00)\n')

    def test_ordena_antes_de_arredondar_custos_distintos(self):
        grafo = Grafo(['node_0', 'node_1', 'node_2'])
        caminhos = CaminhosMinimos(3, 0)
        caminhos.atualizar(1, 1.234, 0)
        caminhos.atualizar(2, 1.233, 0)
        self.conferir(grafo, caminhos,
                      'SHORTEST PATH TO node_0: node_0 <- node_0 (Distance: 0.00)\n'
                      'SHORTEST PATH TO node_2: node_2 <- node_0 (Distance: 1.23)\n'
                      'SHORTEST PATH TO node_1: node_1 <- node_0 (Distance: 1.23)\n')

    def test_inalcancavel_precede_custo_positivo_que_e_exibido_como_zero(self):
        grafo = Grafo(['node_0', 'node_1', 'node_2'])
        caminhos = CaminhosMinimos(3, 0)
        caminhos.atualizar(1, 0.001, 0)
        self.conferir(grafo, caminhos,
                      'SHORTEST PATH TO node_0: node_0 <- node_0 (Distance: 0.00)\n'
                      'SHORTEST PATH TO node_2: node_2 (Distance: 0.00)\n'
                      'SHORTEST PATH TO node_1: node_1 <- node_0 (Distance: 0.00)\n')


class TesteFalhasSaida(BaseSaida):
    """Confere a propagacao de falhas sem ocultar problemas"""

    def test_quantidades_incompativeis_nao_truncam_arquivo_existente(self):
        self.arquivo.write_bytes(b'anterior')
        with self.assertRaises(ValueError):
            escrever_saida(self.arquivo, Grafo(['node_0']), CaminhosMinimos(2, 0))
        self.assertEqual(self.arquivo.read_bytes(), b'anterior')

    def test_falha_de_escrita_e_propagada(self):
        with self.assertRaises(OSError):
            escrever_saida(Path(self.temporario.name), Grafo(['node_0']), CaminhosMinimos(1, 0))

    def test_cadeia_invalida_nao_e_transformada_em_inalcancavel(self):
        caminhos = CaminhosMinimos(2, 0)
        caminhos.atualizar(1, 2, None)
        with self.assertRaisesRegex(ValueError, 'nao chega a origem'):
            escrever_saida(self.arquivo, Grafo(['node_0', 'node_1']), caminhos)


class TesteOficiaisSaida(BaseSaida):
    """Compara os dois exemplos pequenos com textos independentes"""

    def test_caso_muito_pequeno_1(self):
        arquivo = Path(__file__).resolve().parents[1] / 'grafos_teste' / 'caso_teste_muito_pequeno_1.txt'
        antes = arquivo.read_bytes()
        grafo, origem = ler_entrada(arquivo)
        self.conferir(grafo, dijkstra(grafo, origem),
                      'SHORTEST PATH TO node_0: node_0 <- node_0 (Distance: 0.00)\n'
                      'SHORTEST PATH TO node_3: node_3 <- node_0 (Distance: 5.00)\n'
                      'SHORTEST PATH TO node_1: node_1 <- node_3 <- node_0 (Distance: 8.00)\n'
                      'SHORTEST PATH TO node_2: node_2 <- node_3 <- node_0 (Distance: 8.00)\n'
                      'SHORTEST PATH TO node_4: node_4 <- node_2 <- node_3 <- node_0 (Distance: 12.00)\n')
        self.assertEqual(arquivo.read_bytes(), antes)

    def test_caso_muito_pequeno_2(self):
        arquivo = Path(__file__).resolve().parents[1] / 'grafos_teste' / 'caso_teste_muito_pequeno_2.txt'
        antes = arquivo.read_bytes()
        grafo, origem = ler_entrada(arquivo)
        self.conferir(grafo, dijkstra(grafo, origem),
                      'SHORTEST PATH TO node_0: node_0 <- node_0 (Distance: 0.00)\n'
                      'SHORTEST PATH TO node_1: node_1 <- node_0 (Distance: 4.00)\n'
                      'SHORTEST PATH TO node_7: node_7 <- node_0 (Distance: 8.00)\n'
                      'SHORTEST PATH TO node_6: node_6 <- node_7 <- node_0 (Distance: 9.00)\n'
                      'SHORTEST PATH TO node_5: node_5 <- node_6 <- node_7 <- node_0 (Distance: 11.00)\n'
                      'SHORTEST PATH TO node_2: node_2 <- node_1 <- node_0 (Distance: 12.00)\n'
                      'SHORTEST PATH TO node_8: node_8 <- node_2 <- node_1 <- node_0 (Distance: 14.00)\n'
                      'SHORTEST PATH TO node_3: node_3 <- node_2 <- node_1 <- node_0 (Distance: 19.00)\n'
                      'SHORTEST PATH TO node_4: node_4 <- node_5 <- node_6 <- node_7 <- node_0 '
                      '(Distance: 21.00)\n')
        self.assertEqual(arquivo.read_bytes(), antes)


if __name__ == '__main__':
    unittest.main()
