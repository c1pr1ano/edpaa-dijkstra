Trabalho Pratico 2 - EDPAA - 2026/2 - Parte 2 - Questao 2.1
Parte 2 - Questão 2.1 – Definição do caminho de custo mínimo

Aluno: Fabio Cipriano Soave
Matrícula: 2025230364

1. OBJETIVO

A questão consiste em adaptar o algoritmo de Dijkstra desenvolvido na Parte 1
para selecionar, entre os caminhos de mesmo custo mínimo, aquele que possui
a menor quantidade de vértices. O custo continua sendo o critério principal
de seleção, enquanto a quantidade de vértices é utilizada como desempate.

2. SOLUÇÃO IMPLEMENTADA

A implementação utiliza como base a solução da Parte 1, preservando a
representação compacta do grafo e a heap binária mínima indexada como
estruturas da execução convencional.

O TAD CaminhosMinimos recebeu um vetor adicional para armazenar a quantidade
de vértices do caminho até cada destino. A origem é inicializada com custo
zero e quantidade igual a um. A cada relaxamento, a quantidade do novo
caminho corresponde à quantidade do caminho até o predecessor acrescida de
uma unidade.

Um caminho é atualizado quando:

  - o novo custo é inferior ao custo armazenado; ou
  - os custos são iguais e o novo caminho possui menos vértices.

As prioridades dos candidatos passam a ser representadas pelo par
(distância, quantidade de vértices). Tanto a seleção linear quanto a heap
consideram a distância como primeiro critério e a quantidade como segundo.
Quando ambos são iguais, a extração utiliza o identificador do vértice como
critério complementar. O predecessor é preservado em caso de empate completo.

Em aritmética exata, a comparação lexicográfica das prioridades permite
aplicar a estratégia gulosa de Dijkstra ao novo critério. A solução mantém
um único registro de caminho por vértice, sem armazenar todos os percursos
alternativos. O formato e a ordenação da saída da Parte 1 são preservados.

3. LOCALIZAÇÃO DA IMPLEMENTAÇÃO

Arquivo: caminhos_minimos.py
  Linha 13  – CaminhosMinimos.__init__: inicialização das quantidades.
  Linha 64  – quantidade_no_caminho: consulta da quantidade de vértices.
  Linha 69  – atualizar: atualização do custo, predecessor e quantidade.

Arquivo: candidatos.py
  Linha 10  – _validar_prioridade: validação da prioridade composta.
  Linha 42  – Candidatos.oferecer_ou_melhorar: atualização da prioridade.
  Linha 58  – Candidatos.extrair_minimo: seleção linear do menor candidato.
  Linha 105 – CandidatosHeap.oferecer_ou_melhorar: atualização na heap.
  Linha 126 – CandidatosHeap.extrair_minimo: extração da menor prioridade.
  Linha 158 – CandidatosHeap.__menor: comparação das prioridades compostas.

Arquivo: dijkstra.py
  Linha 27  – _calcular: núcleo de Dijkstra com o novo critério de relaxamento.

4. ANÁLISE DE COMPLEXIDADE

Sejam V a quantidade de vértices e E a quantidade de arestas do grafo.
O armazenamento da quantidade de vértices exige espaço adicional O(V).
A consulta, a atualização e a comparação das prioridades compostas possuem
custo O(1), no modelo de análise adotado na Parte 1.

A alteração não modifica as complexidades assintóticas de Dijkstra:

  Seleção linear:           O(V² + E)
  Heap binária indexada:    O((V + E) log V)
  Espaço auxiliar:          O(V)
  Espaço total com o grafo: O(V + E)

A representação compacta continua reduzindo os custos de armazenamento
das arestas. O novo critério acrescenta operações de comparação e atualização,
mas não modifica a ordem de crescimento da solução.

5. AVALIAÇÃO DA SOLUÇÃO

Foram aprovados 125 testes automatizados, incluindo testes específicos do
novo critério e testes de regressão da leitura e representação do grafo.
A validação também incluiu a enumeração independente de caminhos simples em
120 grafos pequenos, com diferentes origens e as quatro configurações.

Para avaliar o impacto da alteração, comparou-se a execução convencional da
Parte 1 com a solução desta questão em Windows, utilizando Python 3.14.7.
Foram realizadas cinco repetições pareadas por caso, alternando a ordem das
execuções. Os valores apresentados correspondem às medianas.

Caso                  Parte 1 (s)   Questão 2.1 (s)   Variação
Pequeno 1                0,314153          0,317048      +0,92%
Pequeno 4                4,980281          5,120053      +2,81%
Sintético com empates    0,765504          0,798970      +4,37%

Caso                  Parte 1 (MiB)   Questão 2.1 (MiB)
Pequeno 1                    14,266              14,379
Pequeno 4                    27,422              27,488
Sintético com empates        14,457              14,434

As 30 execuções foram concluídas com sucesso. Os custos dos caminhos foram
preservados. No caso Pequeno 4, dez destinos passaram a apresentar caminhos
com menos vértices. No caso sintético, composto por 401 vértices e 500 arestas,
cem destinos passaram de caminhos com quatro para três vértices.

Os resultados indicam que o novo critério foi incorporado com pequenas
variações nos tempos e nos picos de memória dos casos avaliados. A variabilidade
entre as repetições impede atribuir essas diferenças exclusivamente à alteração.

6. EXECUÇÃO

Na pasta desta questão, execute:

    python trab2.py entrada.txt saida.txt

O programa utiliza somente a biblioteca padrão do Python, recebe os nomes
dos arquivos por argumentos e não solicita informações nem imprime mensagens
na execução convencional.