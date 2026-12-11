# Trabalho Pratico 2 - EDPAA - 2026/2 - Parte 1
# Aluno: Fabio Cipriano Soave
# Matricula: 2025230364

"""Testes pequenos do modo experimental e do registro CSV"""

from contextlib import redirect_stdout
import csv
import hashlib
from io import StringIO
from pathlib import Path
from shutil import copy2
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from p1.monitoramento import (colunas_resultados, criar_registro, executar_medido,
                              ler_registro, pico_memoria, registrar_resultado)
from p1.trab2 import main


class TesteRegistros(unittest.TestCase):
    """Confere valores reais e limites da coleta"""

    def test_csv_acumula_com_bom_e_preserva_zero_e_indisponivel(self):
        with TemporaryDirectory() as pasta:
            destino = Path(pasta) / 'resultados.csv'
            destino.touch()
            registro = criar_registro('V1', Path(pasta) / 'ausente.txt')
            self.assertIsNone(registro['tamanho_entrada_bytes'])
            registro.update(arestas=0, tempo_total_s=0.12345678901234566,
                            observacao='Teste com acento \u00e1 e separador; preservado')
            with patch('p1.monitoramento.caminho_resultados', return_value=destino):
                registrar_resultado(registro)
                antes = destino.read_bytes()
                outro = criar_registro('V2', 'ausente.txt')
                registrar_resultado(outro)
            dados = destino.read_bytes()
            self.assertTrue(dados.startswith(antes))
            self.assertTrue(dados.startswith(b'\xef\xbb\xbf'))
            self.assertEqual(dados.count(b'\xef\xbb\xbf'), 1)
            self.assertEqual(dados.count(b'caso_teste;versao;algoritmo;representacao;'), 1)
            with destino.open(encoding='utf-8-sig', newline='') as arquivo:
                leitor = csv.DictReader(arquivo, delimiter=';')
                self.assertEqual(leitor.fieldnames, (
                    'caso_teste versao algoritmo representacao '
                    'tamanho_entrada_bytes vertices arestas densidade_pct pico_memoria_mib '
                    'tempo_leitura_s tempo_ordenacao_s tempo_construcao_s tempo_dijkstra_s '
                    'tempo_saida_s tempo_total_s limite_s status observacao').split())
                linhas = list(leitor)
            self.assertEqual(len(linhas), 2)
            self.assertEqual(linhas[0]['arestas'], '0')
            self.assertEqual(linhas[0]['tamanho_entrada_bytes'], '')
            self.assertEqual(linhas[0]['tempo_total_s'], repr(registro['tempo_total_s']).replace('.', ','))
            self.assertEqual(linhas[0]['observacao'], registro['observacao'])
            self.assertEqual([linha['versao'] for linha in linhas], ['V1', 'V2'])
            self.assertTrue(all(campo not in linhas[0]
                                for campo in ('id_execucao', 'data_hora', 'revisao')))
            destino.write_bytes(b'cabecalho antigo\n')
            with patch('p1.monitoramento.caminho_resultados', return_value=destino):
                with self.assertRaises(ValueError):
                    registrar_resultado(registro)
            self.assertEqual(destino.read_bytes(), b'cabecalho antigo\n')

    def test_medicao_somente_nas_fronteiras_das_quatro_configuracoes(self):
        projeto = Path(__file__).resolve().parents[1]
        entrada = projeto / 'grafos_teste/caso_teste_muito_pequeno_1.txt'
        with TemporaryDirectory() as pasta:
            for numero in range(1, 5):
                with self.subTest(versao=numero):
                    with patch('p1.monitoramento.perf_counter', side_effect=range(12)) as relogio:
                        codigo, registro = executar_medido(entrada, Path(pasta) / f'v{numero}.txt', f'V{numero}')
                    self.assertEqual(codigo, 0)
                    self.assertEqual(relogio.call_count, 12)
                    self.assertNotIn('revisao', registro)
                    self.assertEqual(registro['vertices'], 5)
                    self.assertEqual(registro['arestas'], 9)
                    self.assertEqual(registro['densidade_pct'], 45.0)
                    for etapa in ('leitura', 'ordenacao', 'construcao', 'dijkstra', 'saida'):
                        self.assertEqual(registro[f'tempo_{etapa}_s'], 1)
                    self.assertEqual(registro['tempo_total_s'], 11)
                    self.assertEqual(registro['status'], 'sucesso')
                    self.assertEqual(registro['algoritmo'], 'heap' if numero in (2, 4) else 'linear')
                    self.assertEqual(registro['representacao'], 'compacta' if numero in (3, 4) else 'convencional')

    def test_rss_do_proprio_processo_quando_disponivel(self):
        pico, metodo = pico_memoria()
        self.assertTrue(metodo)
        if pico is not None:
            self.assertGreater(pico, 0)


class TesteExperimental(unittest.TestCase):
    """Confere processos independentes e preservacao dos resultados"""

    def setUp(self):
        self.temporario = TemporaryDirectory(prefix='edpaa_experimental_')
        self.addCleanup(self.temporario.cleanup)
        self.pasta = Path(self.temporario.name)
        self.entrada = self.pasta / 'entrada.txt'
        self.entrada.write_bytes(b'node_0\nnode_0, 2\nnode_1, 0\n')
        self.saida = self.pasta / 'saida.txt'
        self.csv = self.pasta / 'resultados.csv'
        self.local_csv = patch('p1.monitoramento.caminho_resultados', return_value=self.csv)
        self.local_csv.start()
        self.addCleanup(self.local_csv.stop)

    def registros(self):
        """Le somente os registros desta execucao de teste"""
        with self.csv.open(encoding='utf-8-sig', newline='') as arquivo:
            return list(csv.DictReader(arquivo, delimiter=';'))

    def test_dois_oficiais_nas_quatro_versoes(self):
        projeto = Path(__file__).resolve().parents[1]
        hashes = ('234943aca005d5783c00d76089994037f749a516a666218de12714f5f1e6885a',
                  '2a06ed61a681b51319c3fab66c056e21fc3d4dbb00c1d67c1730d566abc8782b')
        executar_real = subprocess.run
        for caso, esperado in enumerate(hashes, 1):
            entrada = projeto / f'grafos_teste/caso_teste_muito_pequeno_{caso}.txt'
            antes = entrada.read_bytes()
            with patch('p1.trab2.subprocess.run', wraps=executar_real) as processos:
                self.assertEqual(main([str(entrada), str(self.pasta / f'caso{caso}.txt'), '--experimental']), 0)
            self.assertEqual([c.args[0][-1] for c in processos.call_args_list], ['V1', 'V2', 'V3', 'V4'])
            self.assertTrue(all(c.kwargs['timeout'] == 300 for c in processos.call_args_list))
            for versao in range(1, 5):
                saida = self.pasta / f'caso{caso}_v{versao}.txt'
                self.assertEqual(hashlib.sha256(saida.read_bytes()).hexdigest(), esperado)
                self.assertFalse(saida.with_suffix('.log.txt').exists())
            self.assertEqual(entrada.read_bytes(), antes)
        linhas = self.registros()
        self.assertEqual(len(linhas), 8)
        self.assertEqual([r['versao'] for r in linhas], ['V1', 'V2', 'V3', 'V4'] * 2)
        self.assertTrue(all(r['status'] == 'sucesso' for r in linhas))

    def test_convencional_nao_coleta_nem_cria_arquivos_auxiliares(self):
        with patch('p1.trab2._monitoramento', side_effect=AssertionError('Coleta indevida')), \
                patch('p1.monitoramento.perf_counter') as relogio, \
                patch('p1.monitoramento.registrar_resultado') as registrar:
            self.assertEqual(main([str(self.entrada), str(self.saida)]), 0)
        relogio.assert_not_called()
        registrar.assert_not_called()
        self.assertEqual(sorted(p.name for p in self.pasta.iterdir()), ['entrada.txt', 'saida.txt'])

    def test_cli_experimental_e_silenciosa_e_independe_do_diretorio(self):
        projeto = Path(__file__).resolve().parents[1]
        copia = self.pasta / 'projeto' / 'p1'
        copia.mkdir(parents=True)
        for fonte in (projeto / 'p1').glob('*.py'):
            copy2(fonte, copia / fonte.name)
        processo = subprocess.run([sys.executable, '-B', str(copia / 'trab2.py'),
                                  str(self.entrada), str(self.saida), '--experimental'],
                                 cwd=self.pasta, capture_output=True, timeout=15)
        self.assertEqual(processo.returncode, 0, processo.stderr)
        self.assertEqual(processo.stdout, b'')
        self.assertEqual(processo.stderr, b'')
        csv_correto = copia.parent / 'resultados.csv'
        self.assertTrue(csv_correto.is_file())
        self.assertFalse(self.csv.exists())
        with csv_correto.open(encoding='utf-8-sig', newline='') as arquivo:
            self.assertEqual(len(list(csv.DictReader(arquivo, delimiter=';'))), 4)

    def test_destinos_existentes_ou_entrada_nao_sao_sobrescritos(self):
        anterior = self.pasta / 'saida_v2.txt'
        anterior.write_bytes(b'anterior')
        with patch('p1.trab2.subprocess.run') as processos:
            self.assertEqual(main([str(self.entrada), str(self.saida), '--experimental']), 2)
            processos.assert_not_called()
        self.assertEqual(anterior.read_bytes(), b'anterior')
        self.assertFalse((self.pasta / 'saida_v1.txt').exists())
        self.assertFalse(self.csv.exists())
        antes = self.entrada.read_bytes()
        self.assertEqual(main([str(self.entrada), str(self.entrada), '--experimental']), 2)
        self.assertEqual(self.entrada.read_bytes(), antes)

        # Preserva o CSV no coordenador e no subprocesso experimental
        self.csv.write_bytes(b'csv anterior')
        with patch('p1.trab2.subprocess.run') as processos:
            self.assertEqual(main([str(self.entrada), str(self.csv), '--experimental']), 2)
            self.assertEqual(main([str(self.entrada), str(self.csv), '--versao', 'V1']), 2)
            processos.assert_not_called()
        self.assertEqual(self.csv.read_bytes(), b'csv anterior')

    def test_falha_intermediaria_preserva_sucessos_e_continua(self):
        executar_real = subprocess.run

        def executar_ou_falhar(comando, **opcoes):
            anteriores = int(comando[-1][1:]) - 1
            self.assertEqual(len(self.registros()) if self.csv.exists() else 0, anteriores)
            if comando[-1] == 'V2':
                return subprocess.CompletedProcess(comando, 7, stdout='', stderr='')
            return executar_real(comando, **opcoes)

        with patch('p1.trab2.subprocess.run', side_effect=executar_ou_falhar):
            self.assertEqual(main([str(self.entrada), str(self.saida), '--experimental']), 1)
        linhas = self.registros()
        self.assertEqual([r['status'] for r in linhas], ['sucesso', 'falha', 'sucesso', 'sucesso'])
        self.assertIn('Retorno 7', linhas[1]['observacao'])
        self.assertEqual(linhas[1]['pico_memoria_mib'], '')
        self.assertEqual(linhas[1]['tempo_total_s'], '')
        for versao in (1, 3, 4):
            self.assertTrue((self.pasta / f'saida_v{versao}.txt').is_file())

    def test_timeout_registra_metricas_indisponiveis(self):
        with patch('p1.trab2.subprocess.run', side_effect=subprocess.TimeoutExpired('teste', 300)) as executar:
            self.assertEqual(main([str(self.entrada), str(self.saida), '--experimental']), 1)
        self.assertEqual(executar.call_count, 4)
        for registro in self.registros():
            self.assertEqual(registro['status'], 'timeout')
            self.assertEqual(registro['limite_s'], '300')
            for campo in ('tempo_total_s', 'pico_memoria_mib', 'vertices', 'arestas',
                          'tempo_leitura_s', 'tempo_dijkstra_s', 'tempo_saida_s'):
                self.assertEqual(registro[campo], '')
        self.assertFalse(list(self.pasta.glob('saida*')))

    def test_falha_do_leitor_preserva_medidas_disponiveis_sem_csv_no_filho(self):
        self.entrada.write_bytes(b'node_0\nnode_0, outro\nnode_1, 0\n')
        protocolo = StringIO()
        with redirect_stdout(protocolo):
            self.assertEqual(main([str(self.entrada), str(self.saida), '--versao', 'V1']), 1)
        registro = ler_registro(protocolo.getvalue())
        self.assertEqual(registro['status'], 'falha')
        self.assertIn('ValueError', registro['observacao'])
        self.assertEqual(registro['vertices'], '2')
        self.assertNotEqual(registro['tempo_construcao_s'], '')
        self.assertEqual(registro['tempo_dijkstra_s'], '')
        self.assertEqual(registro['arestas'], '')
        self.assertFalse(self.saida.exists())
        self.assertFalse(self.csv.exists())


if __name__ == '__main__':
    unittest.main()
