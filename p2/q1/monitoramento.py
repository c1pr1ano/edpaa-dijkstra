# Trabalho Pratico 2 - EDPAA - 2026/2 - Parte 2 - Questao 2.1
# Aluno: Fabio Cipriano Soave
# Matricula: 2025230364

"""Medicao das etapas e registro acumulativo dos resultados"""

import csv
from io import StringIO
from pathlib import Path
import platform
from time import perf_counter


def colunas_resultados():
    """Retorna as colunas do arquivo acumulativo"""
    return (
        'caso_teste versao algoritmo representacao '
        'tamanho_entrada_bytes vertices arestas densidade_pct pico_memoria_mib '
        'tempo_leitura_s tempo_ordenacao_s tempo_construcao_s tempo_dijkstra_s '
        'tempo_saida_s tempo_total_s limite_s status observacao'
    ).split()


def caminho_resultados():
    """Localiza o CSV pela pasta do modulo sem depender do comando"""
    return Path(__file__).resolve().parents[1] / 'resultados.csv'


def criar_registro(versao, entrada):
    """Prepara um registro sem preencher medidas indisponiveis"""
    registro = dict.fromkeys(colunas_resultados())
    registro.update(caso_teste=Path(entrada).name, versao=versao,
                    algoritmo='heap' if versao in ('V2', 'V4') else 'linear',
                    representacao='compacta' if versao in ('V3', 'V4') else 'convencional',
                    limite_s=300, status='falha')
    try:
        registro['tamanho_entrada_bytes'] = Path(entrada).stat().st_size
    except OSError:
        pass
    return registro


def escrever_registro(arquivo, registro, cabecalho=True):
    """Escreve um registro com virgula decimal sem arredondar medidas"""
    escritor = csv.DictWriter(arquivo, fieldnames=colunas_resultados(), delimiter=';')
    if cabecalho:
        escritor.writeheader()
    valores = {nome: repr(valor).replace('.', ',') if isinstance(valor, float) else valor
               for nome, valor in registro.items()}
    escritor.writerow(valores)


def ler_registro(texto):
    """Confere o registro enviado pelo subprocesso"""
    leitor = csv.DictReader(StringIO(texto), delimiter=';')
    if leitor.fieldnames != colunas_resultados():
        raise ValueError('Cabecalho do subprocesso invalido')
    registros = list(leitor)
    if len(registros) != 1 or set(registros[0]) != set(colunas_resultados()):
        raise ValueError('Registro do subprocesso invalido')
    if any(valor is None for valor in registros[0].values()):
        raise ValueError('Registro incompleto do subprocesso')
    return registros[0]


def registrar_resultado(registro):
    """Acrescenta uma linha sem substituir os resultados anteriores"""
    caminho = caminho_resultados()
    vazio = not caminho.exists() or caminho.stat().st_size == 0
    if not vazio:
        with caminho.open('r', encoding='utf-8-sig', newline='') as arquivo:
            if next(csv.reader(arquivo, delimiter=';'), None) != colunas_resultados():
                raise ValueError('O CSV existente possui um cabecalho diferente')
    with caminho.open('a', encoding='utf-8-sig', newline='') as arquivo:
        escrever_registro(arquivo, registro, cabecalho=vazio)
        arquivo.flush()


def pico_memoria():
    """Consulta o pico RSS do proprio processo em bytes"""
    try:
        sistema = platform.system()
        if sistema == 'Windows':
            import ctypes
            from ctypes import wintypes

            class Memoria(ctypes.Structure):
                """Recebe os campos exigidos pela API do Windows"""

                _fields_ = [('cb', wintypes.DWORD), ('falhas_pagina', wintypes.DWORD),
                            ('pico_rss', ctypes.c_size_t), ('rss', ctypes.c_size_t),
                            ('pico_paginado', ctypes.c_size_t), ('paginado', ctypes.c_size_t),
                            ('pico_nao_paginado', ctypes.c_size_t), ('nao_paginado', ctypes.c_size_t),
                            ('commit', ctypes.c_size_t), ('pico_commit', ctypes.c_size_t)]

            kernel = ctypes.WinDLL('kernel32', use_last_error=True)
            kernel.GetCurrentProcess.restype = wintypes.HANDLE
            consultar = ctypes.WinDLL('psapi', use_last_error=True).GetProcessMemoryInfo
            consultar.argtypes = [wintypes.HANDLE, ctypes.POINTER(Memoria), wintypes.DWORD]
            consultar.restype = wintypes.BOOL
            dados = Memoria()
            dados.cb = ctypes.sizeof(dados)
            if not consultar(kernel.GetCurrentProcess(), ctypes.byref(dados), dados.cb):
                raise OSError('Consulta de RSS indisponivel')
            return dados.pico_rss, 'Windows PeakWorkingSetSize'
        if sistema in ('Linux', 'Darwin'):
            import resource
            fator = 1024 if sistema == 'Linux' else 1
            return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * fator, 'resource RUSAGE_SELF'
    except (OSError, ImportError, AttributeError) as erro:
        return None, str(erro)
    return None, 'RSS indisponivel neste sistema'



def _medir(registro, campo, operacao, *argumentos, **opcoes):
    """Mede uma etapa inteira inclusive quando ocorre uma falha"""
    inicio = perf_counter()
    try:
        return operacao(*argumentos, **opcoes)
    finally:
        registro[campo] = perf_counter() - inicio


def executar_medido(entrada, saida, versao):
    """Mede uma abordagem no proprio subprocesso"""
    if __package__:
        from .leitor import identificar_vertices, ordenar_vertices, construir_grafo
        from .dijkstra import dijkstra, dijkstra_heap
        from .saida import escrever_saida
    else:
        from leitor import identificar_vertices, ordenar_vertices, construir_grafo
        from dijkstra import dijkstra, dijkstra_heap
        from saida import escrever_saida

    registro = criar_registro(versao, entrada)
    inicio = perf_counter()
    codigo = 1
    try:
        nome_origem, nomes = _medir(registro, 'tempo_leitura_s', identificar_vertices, entrada)
        nomes = _medir(registro, 'tempo_ordenacao_s', ordenar_vertices, nomes)
        registro['vertices'] = len(nomes)
        grafo = _medir(registro, 'tempo_construcao_s', construir_grafo,
                       entrada, nomes, nome_origem, versao in ('V3', 'V4'))
        registro['arestas'] = grafo.quantidade_arestas()
        possiveis = len(nomes) * (len(nomes) - 1)
        registro['densidade_pct'] = 100 * registro['arestas'] / possiveis if possiveis else 0.0
        algoritmo = dijkstra_heap if versao in ('V2', 'V4') else dijkstra
        caminhos = _medir(registro, 'tempo_dijkstra_s', algoritmo, grafo, grafo.indice(nome_origem))
        _medir(registro, 'tempo_saida_s', escrever_saida, saida, grafo, caminhos, exclusivo=True)
        registro['status'] = 'sucesso'
        codigo = 0
    except Exception as erro:
        registro['observacao'] = f'{type(erro).__name__}: {erro}'
    finally:
        registro['tempo_total_s'] = perf_counter() - inicio
        pico, metodo = pico_memoria()
        if pico is not None:
            registro['pico_memoria_mib'] = pico / (1024 * 1024)
        notas = ('Tempos medidos por etapas sem contadores internos | '
                 'Construcao inclui segunda leitura e classificacao e insercao | '
                 'Saida inclui ordenacao e reconstrucao e escrita | '
                 'Total exclui inicio e termino do processo e registro CSV | Memoria: ' + metodo)
        registro['observacao'] = (registro['observacao'] + ' | ' if registro['observacao'] else '') + notas
    return codigo, registro
