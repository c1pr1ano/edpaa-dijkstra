# Trabalho Pratico 2 - EDPAA - 2026/2 - Parte 1
# Aluno: Fabio Cipriano Soave
# Matricula: 2025230364

"""Testes da execucao real e do fluxo do programa principal"""

import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from p1.caminhos_minimos import CaminhosMinimos
from p1.grafo import Grafo
from p1.trab2 import main


class BaseTrab2(unittest.TestCase):
    """Prepara entradas e saidas temporarias sem alterar os originais"""

    def setUp(self):
        self.temporario = TemporaryDirectory(prefix='edpaa_trab2_')
        self.addCleanup(self.temporario.cleanup)
        self.raiz = Path(self.temporario.name)
        self.projeto = Path(__file__).resolve().parents[1]
        self.script = self.projeto / 'p1' / 'trab2.py'
        self.entrada = self.raiz / 'entrada.txt'
        self.saida = self.raiz / 'saida.txt'
        self.entrada.write_bytes(b'node_0\nnode_0, 2\nnode_1, 0\n')

    def executar(self, argumentos, diretorio=None, script=None):
        """Executa um processo pequeno sem entrada pelo terminal"""
        ambiente = os.environ.copy()
        ambiente['PYTHONDONTWRITEBYTECODE'] = '1'
        return subprocess.run([sys.executable, str(self.script if script is None else script)] +
                              [str(argumento) for argumento in argumentos],
                              cwd=self.raiz if diretorio is None else diretorio,
                              env=ambiente, stdin=subprocess.DEVNULL,
                              capture_output=True, timeout=15)

    def conferir_processo(self, resultado, codigo):
        """Confere o codigo de retorno e o silencio do processo"""
        self.assertEqual(resultado.returncode, codigo, resultado.stderr)
        self.assertEqual(resultado.stdout, b'')
        self.assertEqual(resultado.stderr, b'')

    def conferir_saida_simples(self):
        self.assertEqual(self.saida.read_bytes(),
                         b'SHORTEST PATH TO node_0: node_0 <- node_0 (Distance: 0.00)\n'
                         b'SHORTEST PATH TO node_1: node_1 <- node_0 (Distance: 2.00)\n')


class TesteExecucaoTrab2(BaseTrab2):
    """Confere a chamada convencional em diferentes ambientes de diretorio"""

    def test_argumentos_validos_e_saida_correta(self):
        antes = self.entrada.read_bytes()
        resultado = self.executar([self.entrada, self.saida])
        self.conferir_processo(resultado, 0)
        self.conferir_saida_simples()
        self.assertEqual(self.entrada.read_bytes(), antes)
        self.assertEqual(sorted(p.name for p in self.raiz.iterdir()), ['entrada.txt', 'saida.txt'])

    def test_execucao_da_pasta_p1_e_da_raiz_do_projeto(self):
        for diretorio, script in ((self.projeto / 'p1', 'trab2.py'),
                                   (self.projeto, 'p1/trab2.py')):
            with self.subTest(diretorio=diretorio):
                self.conferir_processo(self.executar([self.entrada, self.saida], diretorio, script), 0)
                self.conferir_saida_simples()

    def test_caminhos_relativos_a_partir_de_outro_diretorio(self):
        self.conferir_processo(self.executar(['entrada.txt', 'saida.txt']), 0)
        self.conferir_saida_simples()

    def test_caminhos_com_espacos_e_acentos(self):
        pasta = self.raiz / 'diretório com espaços'
        pasta.mkdir()
        entrada = pasta / 'entrada com acentuação.txt'
        saida = pasta / 'saída final.txt'
        entrada.write_bytes(self.entrada.read_bytes())
        antes = entrada.read_bytes()
        self.conferir_processo(self.executar([entrada, saida]), 0)
        self.assertEqual(saida.read_bytes(),
                         b'SHORTEST PATH TO node_0: node_0 <- node_0 (Distance: 0.00)\n'
                         b'SHORTEST PATH TO node_1: node_1 <- node_0 (Distance: 2.00)\n')
        self.assertEqual(entrada.read_bytes(), antes)

    def test_crlf_e_ausencia_de_quebra_final(self):
        for dados in (b'node_0\r\nnode_0, 2\r\nnode_1, 0\r\n',
                      b'node_0\nnode_0, 2\nnode_1, 0'):
            with self.subTest(dados=dados):
                self.entrada.write_bytes(dados)
                self.conferir_processo(self.executar([self.entrada, self.saida]), 0)
                self.conferir_saida_simples()
                self.assertEqual(self.entrada.read_bytes(), dados)

    def test_execucao_somente_com_os_arquivos_da_pasta_p1(self):
        pasta = self.raiz / 'p1 isolado'
        pasta.mkdir()
        # Copia apenas os fontes operacionais para uma pasta temporaria
        for arquivo in (self.projeto / 'p1').glob('*.py'):
            shutil.copy2(arquivo, pasta / arquivo.name)
        self.conferir_processo(self.executar([self.entrada, self.saida], pasta, 'trab2.py'), 0)
        self.conferir_saida_simples()

        # Usa o nome do CSV somente na copia isolada do projeto
        destino = self.raiz / 'resultados.csv'
        for anterior in (None, b'conteudo anterior'):
            if anterior is not None:
                destino.write_bytes(anterior)
            self.conferir_processo(self.executar([self.entrada, destino], pasta, 'trab2.py'), 0)
            self.assertEqual(destino.read_bytes(), self.saida.read_bytes())

    def test_saida_existente_pode_ser_substituida(self):
        self.saida.write_bytes(b'resultado anterior')
        self.conferir_processo(self.executar([self.entrada, self.saida]), 0)
        self.conferir_saida_simples()


class TesteErrosTrab2(BaseTrab2):
    """Confere falhas esperadas sem sobrescrever a entrada"""

    def test_argumentos_ausentes_ou_em_quantidade_incorreta(self):
        for argumentos in ([], [self.entrada], [self.entrada, self.saida, 'extra']):
            with self.subTest(argumentos=argumentos):
                self.conferir_processo(self.executar(argumentos), 2)
                self.assertFalse(self.saida.exists())

    def test_entrada_inexistente(self):
        self.conferir_processo(self.executar([self.raiz / 'ausente.txt', self.saida]), 1)
        self.assertFalse(self.saida.exists())

    def test_entrada_invalida_preserva_saida_anterior(self):
        for dados in (b'', b'node_0\nnode_0, BOMBA\nnode_1, 0\n',
                      b'node_0\nnode_0, -1\nnode_1, 0\n', b'node_0\nnode_0, \xff\nnode_1, 0\n'):
            with self.subTest(dados=dados):
                self.entrada.write_bytes(dados)
                self.saida.write_bytes(b'anterior')
                self.conferir_processo(self.executar([self.entrada, self.saida]), 1)
                self.assertEqual(self.saida.read_bytes(), b'anterior')
                self.assertEqual(self.entrada.read_bytes(), dados)

    def test_diretorio_como_entrada_gera_falha_de_leitura(self):
        self.conferir_processo(self.executar([self.raiz, self.saida]), 1)
        self.assertFalse(self.saida.exists())

    def test_diretorio_como_saida_gera_falha_de_escrita(self):
        antes = self.entrada.read_bytes()
        self.conferir_processo(self.executar([self.entrada, self.raiz]), 1)
        self.assertEqual(self.entrada.read_bytes(), antes)

    def test_entrada_e_saida_iguais_ou_normalizadas(self):
        pasta = self.raiz / 'subpasta'
        pasta.mkdir()
        antes = self.entrada.read_bytes()
        for saida in (self.entrada, pasta / '..' / 'entrada.txt'):
            with self.subTest(saida=saida):
                self.conferir_processo(self.executar([self.entrada, saida]), 2)
                self.assertEqual(self.entrada.read_bytes(), antes)

    def test_hard_link_para_a_entrada_e_rejeitado(self):
        antes = self.entrada.read_bytes()
        os.link(self.entrada, self.saida)
        self.conferir_processo(self.executar([self.entrada, self.saida]), 2)
        self.assertEqual(self.entrada.read_bytes(), antes)
        self.assertEqual(self.saida.read_bytes(), antes)

    def test_overflow_de_dijkstra_gera_falha_sem_alterar_arquivos(self):
        dados = b'node_0\nnode_0, 1e308, 0\nnode_1, 0, 1e308\nnode_2, 0, 0\n'
        self.entrada.write_bytes(dados)
        self.saida.write_bytes(b'anterior')
        self.conferir_processo(self.executar([self.entrada, self.saida]), 1)
        self.assertEqual(self.entrada.read_bytes(), dados)
        self.assertEqual(self.saida.read_bytes(), b'anterior')


class TesteFluxoTrab2(BaseTrab2):
    """Confere a coordenacao das etapas sem ocultar erros de programacao"""

    def test_fluxo_chama_cada_etapa_uma_unica_vez(self):
        grafo = Grafo(['node_0'])
        caminhos = CaminhosMinimos(1, 0)
        with patch('p1.trab2.ler_entrada', return_value=(grafo, 0)) as leitor, \
                patch('p1.trab2.dijkstra_heap', return_value=caminhos) as algoritmo, \
                patch('p1.trab2.escrever_saida') as escritor:
            self.assertEqual(main([str(self.entrada), str(self.saida)]), 0)
        leitor.assert_called_once_with(self.entrada, compacto=True)
        algoritmo.assert_called_once_with(grafo, 0)
        escritor.assert_called_once_with(self.saida, grafo, caminhos)

    def test_falha_de_permissao_na_leitura_e_tratada(self):
        with patch('p1.trab2.ler_entrada', side_effect=PermissionError('Leitura negada')):
            self.assertEqual(main([str(self.entrada), str(self.saida)]), 1)
        self.assertFalse(self.saida.exists())

    def test_erro_de_programacao_nao_e_ocultado(self):
        with patch('p1.trab2.dijkstra_heap', side_effect=RuntimeError('Erro interno')):
            with self.assertRaises(RuntimeError):
                main([str(self.entrada), str(self.saida)])
        self.assertFalse(self.saida.exists())


class TesteOficiaisTrab2(BaseTrab2):
    """Confere o texto completo dos dois casos oficiais muito pequenos"""

    def test_caso_muito_pequeno_1(self):
        arquivo = self.projeto / 'grafos_teste' / 'caso_teste_muito_pequeno_1.txt'
        antes = arquivo.read_bytes()
        self.conferir_processo(self.executar([arquivo, self.saida]), 0)
        self.assertEqual(self.saida.read_text(encoding='utf-8'),
                         'SHORTEST PATH TO node_0: node_0 <- node_0 (Distance: 0.00)\n'
                         'SHORTEST PATH TO node_3: node_3 <- node_0 (Distance: 5.00)\n'
                         'SHORTEST PATH TO node_1: node_1 <- node_3 <- node_0 (Distance: 8.00)\n'
                         'SHORTEST PATH TO node_2: node_2 <- node_3 <- node_0 (Distance: 8.00)\n'
                         'SHORTEST PATH TO node_4: node_4 <- node_2 <- node_3 <- node_0 (Distance: 12.00)\n')
        self.assertEqual(arquivo.read_bytes(), antes)

    def test_caso_muito_pequeno_2(self):
        arquivo = self.projeto / 'grafos_teste' / 'caso_teste_muito_pequeno_2.txt'
        antes = arquivo.read_bytes()
        self.conferir_processo(self.executar([arquivo, self.saida]), 0)
        self.assertEqual(self.saida.read_text(encoding='utf-8'),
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
