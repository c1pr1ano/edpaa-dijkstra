# Trabalho Pratico 2 - EDPAA - 2026/2 - Parte 2 - Questao 2.2
# Aluno: Fabio Cipriano Soave
# Matricula: 2025230364

# Ordena os destinos pelo custo e depois pelo nome completo
# Usa comparacao lexicografica de strings sem ordenar os percursos
# Mantem sorted com tempo O(V log V) no pior caso
# Usa espaco auxiliar O(V)
# Comparacoes de nomes com tamanho K podem custar O(K)
# Consulta cada nome uma vez ao montar as chaves
# Empates comparam strings no lugar dos identificadores
# Implementacao em saida.py linha 25
# Ordenacao em saida.py linha 32

"""Execucao convencional ou comparacao sequencial das quatro abordagens"""

from pathlib import Path
import os
import subprocess
import sys

if __package__:
    from .dijkstra import dijkstra_heap
    from .leitor import ler_entrada
    from .saida import escrever_saida
else:
    from dijkstra import dijkstra_heap
    from leitor import ler_entrada
    from saida import escrever_saida


def _monitoramento():
    """Importa as ferramentas somente para o modo experimental"""
    if __package__:
        from . import monitoramento
    else:
        import monitoramento
    return monitoramento


def _executar_versao(entrada, saida, versao):
    """Envia as medidas ao coordenador sem gravar arquivos de log"""
    monitoramento = _monitoramento()
    if (saida.resolve() == monitoramento.caminho_resultados().resolve() or
            saida.exists() or saida.is_symlink()):
        return 2
    codigo, registro = monitoramento.executar_medido(entrada, saida, versao)
    monitoramento.escrever_registro(sys.stdout, registro)
    return codigo


def _executar_experimental(entrada, saida):
    """Executa uma abordagem por vez e salva cada registro imediatamente"""
    monitoramento = _monitoramento()
    destinos = [(versao, saida.with_name(f'{saida.stem}_{versao.lower()}{saida.suffix}'))
                for versao in ('V1', 'V2', 'V3', 'V4')]
    arquivos = [resultado.resolve() for _, resultado in destinos]
    csv = monitoramento.caminho_resultados().resolve()
    if len(set(arquivos)) != 4 or entrada.resolve() in arquivos:
        return 2
    if csv == entrada.resolve() or csv == saida.resolve() or csv in arquivos:
        return 2
    if any(resultado.exists() or resultado.is_symlink() for _, resultado in destinos):
        return 2
    if not saida.parent.is_dir():
        return 1

    ambiente = os.environ.copy()
    ambiente['PYTHONDONTWRITEBYTECODE'] = '1'
    ambiente['PYTHONIOENCODING'] = 'utf-8'
    ambiente.pop('PYTHONPATH', None)
    houve_falha = False
    for versao, resultado in destinos:
        registro = monitoramento.criar_registro(versao, entrada)
        try:
            processo = subprocess.run(
                [sys.executable, '-B', str(Path(__file__).resolve()), str(entrada.resolve()),
                 str(resultado.resolve()), '--versao', versao],
                env=ambiente, stdin=subprocess.DEVNULL, capture_output=True,
                text=True, encoding='utf-8', timeout=300)
            if not processo.stdout:
                raise ValueError(f'Retorno {processo.returncode} sem registro do subprocesso')
            recebido = monitoramento.ler_registro(processo.stdout)
            if recebido['versao'] != versao:
                raise ValueError('Identificacao do subprocesso invalida')
            if recebido['status'] not in ('sucesso', 'falha'):
                raise ValueError('Status do subprocesso invalido')
            registro.update(recebido)
            if processo.returncode != 0 or (registro['status'] == 'sucesso' and not resultado.is_file()):
                registro['status'] = 'falha'
                registro['observacao'] = f"Retorno {processo.returncode} | " + registro['observacao']
        except subprocess.TimeoutExpired:
            registro.update(status='timeout', observacao='Limite externo de 300 segundos excedido')
        except (OSError, ValueError) as erro:
            registro.update(status='falha', observacao=f'{type(erro).__name__}: {erro}')

        # Somente o coordenador acrescenta as linhas ao CSV
        monitoramento.registrar_resultado(registro)
        houve_falha = houve_falha or registro['status'] != 'sucesso'
    return 1 if houve_falha else 0


def main(argumentos=None):
    """Usa V4 convencional e aceita o modo experimental explicito"""
    if argumentos is None:
        argumentos = sys.argv[1:]
    if len(argumentos) < 2:
        return 2
    entrada, saida = Path(argumentos[0]), Path(argumentos[1])
    try:
        # Impede a sobrescrita da entrada
        if entrada.resolve() == saida.resolve():
            return 2
        if entrada.exists() and saida.exists() and entrada.samefile(saida):
            return 2
        if len(argumentos) == 3 and argumentos[2] == '--experimental':
            return _executar_experimental(entrada, saida)
        if len(argumentos) == 4 and argumentos[2] == '--versao' and argumentos[3] in ('V1', 'V2', 'V3', 'V4'):
            return _executar_versao(entrada, saida, argumentos[3])
        if len(argumentos) != 2:
            return 2

        # Le os dados e calcula todos os caminhos uma unica vez
        grafo, origem = ler_entrada(entrada, compacto=True)
        caminhos = dijkstra_heap(grafo, origem)
        escrever_saida(saida, grafo, caminhos)
    except (OSError, ValueError, OverflowError, MemoryError):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
