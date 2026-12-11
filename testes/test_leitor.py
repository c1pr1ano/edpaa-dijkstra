# Trabalho Pratico 2 - EDPAA - 2026/2 - Parte 1
# Aluno: Fabio Cipriano Soave
# Matricula: 2025230364

"""Testes da leitura e da construcao do grafo"""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from p1.leitor import (chave_vertice, classificar_peso, construir_grafo,
                       identificar_vertices, ler_entrada, ordenar_vertices)
from p1.grafo import Grafo


class TesteClassificacaoPesos(unittest.TestCase):
    """Confere a classificacao dos campos de pesos"""

    def test_inteiros_e_decimais_positivos(self):
        for campo, esperado in (("3", 3.0), ("2.75", 2.75), (".5", 0.5),
                                ("+4", 4.0), ("  1.2345  ", 1.2345), ("5.", 5.0)):
            with self.subTest(campo=campo):
                categoria, peso = classificar_peso(campo)
                self.assertEqual(categoria, "POSITIVO")
                self.assertEqual(peso, esperado)
                self.assertIsInstance(peso, float)

    def test_notacao_cientifica_e_limites_representaveis(self):
        for campo, esperado in (("1e-12", 1e-12), ("1E+300", 1e300),
                                ("5e-324", 5e-324)):
            with self.subTest(campo=campo):
                self.assertEqual(classificar_peso(campo), ("POSITIVO", esperado))

    def test_zeros_incluindo_sinal_e_expoente(self):
        for campo in ("0", "0.00", "-0.0", "+0", " 0 ", "0e-400"):
            with self.subTest(campo=campo):
                self.assertEqual(classificar_peso(campo), ("ZERO", 0.0))

    def test_bomba_separada_de_zero(self):
        for campo in ("bomba", " bomba ", "\tbomba\t"):
            with self.subTest(campo=campo):
                self.assertEqual(classificar_peso(campo), ("BOMBA", None))

    def test_rejeita_textos_desconhecidos_e_variantes_de_bomba(self):
        for campo in ("BOMBA", "Bomba", "bombas", "desconhecido", "", " ",
                      "1_000", "0x10", "1,5", "1 2", "١"):
            with self.subTest(campo=campo):
                with self.assertRaises(ValueError):
                    classificar_peso(campo)

    def test_rejeita_pesos_negativos(self):
        for campo in ("-1", "-0.1", "-1e-100"):
            with self.subTest(campo=campo):
                with self.assertRaises(ValueError):
                    classificar_peso(campo)

    def test_rejeita_nan_infinito_e_overflow(self):
        for campo in ("NaN", "nan", "inf", "+inf", "-inf", "Infinity", "1e309"):
            with self.subTest(campo=campo):
                with self.assertRaises(ValueError):
                    classificar_peso(campo)

    def test_rejeita_underflow_sem_confundir_com_zero(self):
        for campo in ("1e-400", "-1e-400", "0.0001e-999"):
            with self.subTest(campo=campo):
                with self.assertRaises(ValueError):
                    classificar_peso(campo)

    def test_rejeita_campos_nao_textuais(self):
        for campo in (None, 2, 2.0, True, [], b"bomba"):
            with self.subTest(campo=campo):
                with self.assertRaises(TypeError):
                    classificar_peso(campo)


class TesteOrdenacaoVertices(unittest.TestCase):
    """Confere a ordem dos nomes com referencias explicitas"""

    def test_ordena_sufixos_numericamente(self):
        self.assertEqual(ordenar_vertices(["node_10", "node_2", "node_1"]),
                         ["node_1", "node_2", "node_10"])

    def test_ordena_primeiro_por_prefixo(self):
        self.assertEqual(ordenar_vertices(["b_2", "a_10", "b_1", "a_2"]),
                         ["a_2", "a_10", "b_1", "b_2"])

    def test_usa_ultimo_sublinhado(self):
        self.assertEqual(chave_vertice("posto_azul_12"),
                         ("posto_azul", 12, "posto_azul_12"))

    def test_nao_modifica_lista_recebida(self):
        nomes = ["node_2", "node_1"]
        ordenados = ordenar_vertices(nomes)
        self.assertEqual(nomes, ["node_2", "node_1"])
        self.assertEqual(ordenados, ["node_1", "node_2"])

    def test_desempata_zeros_a_esquerda_por_nome_completo(self):
        self.assertEqual(ordenar_vertices(["node_1", "node_01", "node_0"]),
                         ["node_0", "node_01", "node_1"])

    def test_prefixos_sensiveis_a_maiusculas(self):
        self.assertEqual(ordenar_vertices(["node_1", "Node_2"]),
                         ["Node_2", "node_1"])

    def test_rejeita_gramatica_de_nome_invalida(self):
        for nome in ("node", "_0", "node_", "node_-1", "node_1.5", "node_1x", "node_١"):
            with self.subTest(nome=nome):
                with self.assertRaises(ValueError):
                    chave_vertice(nome)

    def test_rejeita_nome_nao_textual(self):
        with self.assertRaises(TypeError):
            chave_vertice(1)


class BaseArquivoTemporario(unittest.TestCase):
    """Prepara arquivos temporarios separados para cada teste"""

    def setUp(self):
        # Remove os arquivos temporarios ao terminar cada teste
        self.temporario = TemporaryDirectory(prefix="edpaa_leitor_")
        self.addCleanup(self.temporario.cleanup)
        self.caminho = Path(self.temporario.name) / "entrada com acento á.txt"

    def escrever(self, texto):
        """Grava os dados em UTF-8 preservando as quebras de linha do teste"""
        self.caminho.write_bytes(texto.encode("utf-8"))
        return self.caminho

    def conferir(self, grafo, nomes, adjacencias):
        """Confere os nomes e cada aresta pela interface publica"""
        self.assertEqual(grafo.quantidade_vertices(), len(nomes))
        self.assertEqual([grafo.nome(i) for i in range(len(nomes))], nomes)
        self.assertEqual(grafo.quantidade_arestas(), sum(map(len, adjacencias)))
        for indice, esperadas in enumerate(adjacencias):
            self.assertEqual(list(grafo.adjacentes(indice)), esperadas)


class TesteLeituraValida(BaseArquivoTemporario):
    def test_representacoes_e_filtragem_preservam_as_colunas(self):
        texto = 'node_0\nnode_2, 20, 21\nnode_0, bomba, 2\nnode_1, 0, 12\n'
        for compacto in (False, True):
            with self.subTest(compacto=compacto):
                caminho = self.escrever(texto)
                grafo, origem = ler_entrada(caminho, compacto)
                self.assertEqual(origem, 0)
                self.conferir(grafo, ['node_0', 'node_1', 'node_2'],
                              [[(2, 2.0)], [(2, 12.0)], [(0, 20.0), (1, 21.0)]])

    def test_falha_preserva_somente_o_prefixo_valido(self):
        caminho = self.escrever('node_0\nnode_0, 2, outro\nnode_1, 0, 0\nnode_2, 0, 0\n')
        for compacto in (False, True):
            grafo = Grafo(['node_0', 'node_1', 'node_2'], compacto)
            with patch('p1.leitor.Grafo', return_value=grafo):
                with self.assertRaisesRegex(ValueError, 'campo de peso 2'):
                    ler_entrada(caminho, compacto)
            self.assertEqual(grafo.quantidade_arestas(), 1)
            self.assertEqual(list(grafo.adjacentes(0)), [(1, 2.0)])

    def test_um_vertice_sem_colunas_de_pesos(self):
        grafo, origem = ler_entrada(self.escrever("node_0\nnode_0\n"))
        self.conferir(grafo, ["node_0"], [[]])
        self.assertEqual(origem, 0)

    def test_grafo_sem_arestas(self):
        grafo, origem = ler_entrada(self.escrever("node_1\nnode_0, 0\nnode_1, 0\n"))
        self.conferir(grafo, ["node_0", "node_1"], [[], []])
        self.assertEqual(origem, 1)

    def test_conectado_e_assimetrico_sem_bomba(self):
        texto = "node_2\nnode_0, 1, 2\nnode_1, 3, 4\nnode_2, 5, 6\n"
        grafo, origem = ler_entrada(self.escrever(texto))
        self.conferir(grafo, ["node_0", "node_1", "node_2"],
                      [[(1, 1.0), (2, 2.0)], [(0, 3.0), (2, 4.0)], [(0, 5.0), (1, 6.0)]])
        self.assertEqual(origem, 2)

    def test_unica_bomba_nao_cria_aresta_inversa(self):
        texto = "node_0\nnode_0, bomba\nnode_1, 8\n"
        grafo, _ = ler_entrada(self.escrever(texto))
        self.conferir(grafo, ["node_0", "node_1"], [[], [(0, 8.0)]])

    def test_bombas_espelhadas_em_grafo_simetrico(self):
        texto = "node_0\nnode_0, bomba, 2\nnode_1, bomba, 4\nnode_2, 2, 4\n"
        grafo, _ = ler_entrada(self.escrever(texto))
        self.conferir(grafo, ["node_0", "node_1", "node_2"],
                      [[(2, 2.0)], [(2, 4.0)], [(0, 2.0), (1, 4.0)]])

    def test_bomba_na_primeira_e_ultima_coluna_e_consecutivas(self):
        texto = ("node_2\nnode_0, bomba, 2, bomba\nnode_1, 5, bomba, 7\n"
                 "node_2, bomba, bomba, 9\nnode_3, 11, 0, 13\n")
        grafo, origem = ler_entrada(self.escrever(texto))
        self.conferir(grafo, ["node_0", "node_1", "node_2", "node_3"],
                      [[(2, 2.0)], [(0, 5.0), (3, 7.0)], [(3, 9.0)], [(0, 11.0), (2, 13.0)]])
        self.assertEqual(origem, 2)

    def test_linhas_somente_com_zeros_e_bombas(self):
        texto = "node_1\nnode_0, 0, bomba\nnode_1, bomba, 0\nnode_2, 0, bomba\n"
        grafo, origem = ler_entrada(self.escrever(texto))
        self.conferir(grafo, ["node_0", "node_1", "node_2"], [[], [], []])
        self.assertEqual(origem, 1)

    def test_linhas_desordenadas_e_diagonal_ausente(self):
        texto = "node_1\nnode_2, 20, 21\nnode_0, 1, 2\nnode_1, 10, 12\n"
        grafo, origem = ler_entrada(self.escrever(texto))
        self.conferir(grafo, ["node_0", "node_1", "node_2"],
                      [[(1, 1.0), (2, 2.0)], [(0, 10.0), (2, 12.0)], [(0, 20.0), (1, 21.0)]])
        self.assertEqual(origem, 1)

    def test_prefixos_distintos_com_linhas_desordenadas(self):
        texto = ("b_1\nb_2, 30, 31, 32\na_10, 10, 12, 13\n"
                 "b_1, 20, 21, 23\na_2, 1, 2, 3\n")
        grafo, origem = ler_entrada(self.escrever(texto))
        self.conferir(grafo, ["a_2", "a_10", "b_1", "b_2"],
                      [[(1, 1.0), (2, 2.0), (3, 3.0)],
                       [(0, 10.0), (2, 12.0), (3, 13.0)],
                       [(0, 20.0), (1, 21.0), (3, 23.0)],
                       [(0, 30.0), (1, 31.0), (2, 32.0)]])
        self.assertEqual(origem, 2)

    def test_doze_vertices_contra_matriz_numerica_independente(self):
        # Usa pesos distintos para detectar trocas de destino
        nomes = ["node_{}".format(i) for i in range(12)]
        matriz = [[100 * i + j + 1 for j in range(12)] for i in range(12)]
        # Mantem as linhas fora da ordem dos nomes
        ordem_linhas = [10, 2, 11, 0, 9, 1, 8, 3, 7, 4, 6, 5]
        linhas = ["node_10"]
        for i in ordem_linhas:
            pesos = [str(matriz[i][j]) for j in range(12) if i != j]
            linhas.append(", ".join([nomes[i]] + pesos))
        grafo, origem = ler_entrada(self.escrever("\n".join(linhas)))
        esperadas = [[(j, float(matriz[i][j])) for j in range(12) if i != j]
                     for i in range(12)]
        self.conferir(grafo, nomes, esperadas)
        self.assertEqual(origem, 10)

    def test_sufixo_nao_e_identificador_interno(self):
        texto = "node_10\nnode_10, 7\nnode_2, 3\n"
        grafo, origem = ler_entrada(self.escrever(texto))
        self.conferir(grafo, ["node_2", "node_10"], [[(1, 3.0)], [(0, 7.0)]])
        self.assertEqual(origem, 1)

    def test_pesos_muito_pequenos_e_muito_grandes(self):
        texto = "node_0\nnode_0, 1e-12\nnode_1, 1e300\n"
        grafo, _ = ler_entrada(self.escrever(texto))
        self.conferir(grafo, ["node_0", "node_1"], [[(1, 1e-12)], [(0, 1e300)]])

    def test_pesos_decimais_nao_sao_arredondados(self):
        grafo, _ = ler_entrada(self.escrever("node_0\nnode_0, 1.234567\nnode_1, 2\n"))
        self.conferir(grafo, ["node_0", "node_1"], [[(1, 1.234567)], [(0, 2.0)]])

    def test_espacos_adicionais_e_prefixo_acentuado(self):
        texto = "  posto_á_1  \n posto_á_0 ,  2.5  \n posto_á_1 , bomba  \n"
        grafo, origem = ler_entrada(self.escrever(texto))
        self.conferir(grafo, ["posto_á_0", "posto_á_1"], [[(1, 2.5)], []])
        self.assertEqual(origem, 1)

    def test_lf_crlf_e_ausencia_de_quebra_final(self):
        for terminador in ("\n", "\r\n"):
            for quebra_final in (False, True):
                with self.subTest(terminador=terminador, quebra_final=quebra_final):
                    texto = terminador.join(["node_0", "node_0, 2", "node_1, 0"])
                    if quebra_final:
                        texto += terminador
                    grafo, _ = ler_entrada(self.escrever(texto))
                    self.conferir(grafo, ["node_0", "node_1"], [[(1, 2.0)], []])

    def test_utf8_com_bom(self):
        grafo, _ = ler_entrada(self.escrever("\ufeffnode_0\nnode_0\n"))
        self.conferir(grafo, ["node_0"], [[]])

    def test_preserva_bytes_do_arquivo(self):
        caminho = self.escrever("node_0\r\nnode_0, bomba\r\nnode_1, 0")
        # Compara os bytes antes e depois da leitura
        antes = caminho.read_bytes()
        ler_entrada(caminho)
        self.assertEqual(caminho.read_bytes(), antes)

    def test_api_nao_imprime_mensagens(self):
        caminho = self.escrever("node_0\nnode_0, bomba\nnode_1, 2\n")
        saida, erros = StringIO(), StringIO()
        # Confere que o leitor nao imprime mensagens
        with redirect_stdout(saida), redirect_stderr(erros):
            ler_entrada(caminho)
        self.assertEqual(saida.getvalue(), "")
        self.assertEqual(erros.getvalue(), "")


class TesteLeituraInvalida(BaseArquivoTemporario):
    def test_arquivo_vazio(self):
        with self.assertRaisesRegex(ValueError, "vazio"):
            ler_entrada(self.escrever(""))

    def test_arquivo_inexistente(self):
        with self.assertRaises(FileNotFoundError):
            ler_entrada(self.caminho)

    def test_origem_vazia(self):
        with self.assertRaises(ValueError):
            ler_entrada(self.escrever("  \nnode_0\n"))

    def test_sem_vertices(self):
        with self.assertRaises(ValueError):
            ler_entrada(self.escrever("node_0\n"))

    def test_origem_inexistente(self):
        with self.assertRaisesRegex(ValueError, "origem"):
            ler_entrada(self.escrever("node_9\nnode_0, 1\nnode_1, 2\n"))

    def test_vertices_duplicados_mesmo_com_espacos(self):
        with self.assertRaisesRegex(ValueError, "repetido"):
            ler_entrada(self.escrever("node_0\nnode_0, 1\n node_0 , 2\n"))

    def test_quantidade_incorreta_de_pesos(self):
        for linha in ("node_0", "node_0, 1, 2", "node_0, 1,", "node_0, 0, 1"):
            with self.subTest(linha=linha):
                with self.assertRaisesRegex(ValueError, "esperados 1 pesos"):
                    ler_entrada(self.escrever("node_0\n" + linha + "\nnode_1, 2\n"))

    def test_diagonal_explicita_nao_e_aceita(self):
        with self.assertRaises(ValueError):
            ler_entrada(self.escrever("node_0\nnode_0, 0, 1\nnode_1, 2, 0\n"))

    def test_linha_vazia_ou_nome_ausente(self):
        for texto in ("node_0\nnode_0\n\n", "node_0\n, 1\nnode_0, 2\n"):
            with self.subTest(texto=texto):
                with self.assertRaises(ValueError):
                    ler_entrada(self.escrever(texto))

    def test_gramatica_invalida_do_vertice(self):
        with self.assertRaises(ValueError):
            ler_entrada(self.escrever("sem_sufixo\nsem_sufixo\n"))

    def test_pesos_invalidos_e_contexto_do_erro(self):
        for campo in ("-1", "NaN", "inf", "-Infinity", "1e309", "outro", "BOMBA", ""):
            with self.subTest(campo=campo):
                caminho = self.escrever("node_0\nnode_0, " + campo + "\nnode_1, 0\n")
                with self.assertRaisesRegex(ValueError, r"Linha 2, campo de peso 1 .*node_0 -> node_1"):
                    ler_entrada(caminho)

    def test_encoding_invalido(self):
        self.caminho.write_bytes(b"node_0\nnode_0, \xff\nnode_1, 0\n")
        with self.assertRaises(UnicodeDecodeError):
            ler_entrada(self.caminho)


class TesteFasesLeitor(BaseArquivoTemporario):
    def test_identificacao_nao_converte_pesos(self):
        caminho = self.escrever("node_1\nnode_1, desconhecido\nnode_0, 3\n")
        self.assertEqual(identificar_vertices(caminho), ("node_1", ["node_1", "node_0"]))

    def test_fases_publicas_produzem_grafo_correto(self):
        caminho = self.escrever("node_1\nnode_1, 5\nnode_0, bomba\n")
        origem, nomes = identificar_vertices(caminho)
        grafo = construir_grafo(caminho, ordenar_vertices(nomes), origem)
        self.conferir(grafo, ["node_0", "node_1"], [[], [(0, 5.0)]])

    def test_detecta_origem_modificada_entre_passagens(self):
        caminho = self.escrever("node_0\nnode_0\n")
        with self.assertRaisesRegex(ValueError, "origem mudou"):
            construir_grafo(caminho, ["node_0"], "node_1")

    def test_detecta_vertice_ausente_na_segunda_passagem(self):
        caminho = self.escrever("node_0\nnode_0, 2\n")
        with self.assertRaisesRegex(ValueError, "vertices mudou"):
            construir_grafo(caminho, ["node_0", "node_1"], "node_0")

    def test_detecta_vertice_desconhecido_na_segunda_passagem(self):
        caminho = self.escrever("node_0\nnode_9, 2\nnode_1, 0\n")
        with self.assertRaisesRegex(ValueError, "desconhecido"):
            construir_grafo(caminho, ["node_0", "node_1"], "node_0")

    def test_detecta_repeticao_na_segunda_passagem(self):
        caminho = self.escrever("node_0\nnode_0, 2\nnode_0, 0\n")
        with self.assertRaisesRegex(ValueError, "repetido"):
            construir_grafo(caminho, ["node_0", "node_1"], "node_0")

    def test_duas_passagens_sequenciais_sem_read_ou_readlines(self):
        class SomenteLinhas(StringIO):
            def read(self, *args, **kwargs):
                raise AssertionError("O leitor nao deve ler o arquivo inteiro.")

            def readlines(self, *args, **kwargs):
                raise AssertionError("O leitor nao deve acumular todas as linhas.")

        texto = "node_0\nnode_0, bomba\nnode_1, 3\n"
        # Simula duas aberturas sem permitir a leitura do arquivo inteiro
        with patch("p1.leitor.open", side_effect=[SomenteLinhas(texto), SomenteLinhas(texto)]) as abrir:
            grafo, _ = ler_entrada("entrada_simulada.txt")
        self.assertEqual(abrir.call_count, 2)
        for chamada in abrir.call_args_list:
            self.assertEqual(chamada.args[1], "r")
        self.conferir(grafo, ["node_0", "node_1"], [[], [(0, 3.0)]])


class TesteArquivosProfessor(unittest.TestCase):
    """Confere os dois casos oficiais muito pequenos"""

    def test_caso_muito_pequeno_1(self):
        caminho = Path(__file__).resolve().parents[1] / "grafos_teste" / "caso_teste_muito_pequeno_1.txt"
        grafo, origem = ler_entrada(caminho)
        esperadas = [[(1, 10.0), (3, 5.0)], [(2, 1.0), (3, 2.0)], [(4, 4.0)],
                     [(1, 3.0), (2, 3.0)], [(0, 7.0), (2, 6.0)]]
        self.assertEqual(origem, 0)
        self.assertEqual(grafo.quantidade_vertices(), 5)
        self.assertEqual(grafo.quantidade_arestas(), 9)
        for i, arestas in enumerate(esperadas):
            self.assertEqual(grafo.nome(i), "node_{}".format(i))
            self.assertEqual(list(grafo.adjacentes(i)), arestas)

    def test_caso_muito_pequeno_2(self):
        caminho = Path(__file__).resolve().parents[1] / "grafos_teste" / "caso_teste_muito_pequeno_2.txt"
        grafo, origem = ler_entrada(caminho)
        esperadas = [
            [(1, 4.0), (7, 8.0)], [(0, 4.0), (2, 8.0), (7, 11.0)],
            [(1, 8.0), (3, 7.0), (5, 4.0), (8, 2.0)], [(2, 7.0), (4, 9.0), (5, 14.0)],
            [(3, 9.0), (5, 10.0)], [(2, 4.0), (3, 14.0), (4, 10.0), (6, 2.0)],
            [(5, 2.0), (7, 1.0), (8, 6.0)], [(0, 8.0), (1, 11.0), (6, 1.0), (8, 7.0)],
            [(2, 2.0), (6, 6.0), (7, 7.0)],
        ]
        self.assertEqual(origem, 0)
        self.assertEqual(grafo.quantidade_vertices(), 9)
        self.assertEqual(grafo.quantidade_arestas(), 28)
        for i, arestas in enumerate(esperadas):
            self.assertEqual(grafo.nome(i), "node_{}".format(i))
            self.assertEqual(list(grafo.adjacentes(i)), arestas)


if __name__ == "__main__":
    unittest.main()
