Trabalho Pratico 2 - EDPAA - 2026/2 - Parte 2 - Questao 2.3
Parte 2 - Questão 2.3 — Dijkstra com max-heap indexada

1. OBJETIVO

A questão consiste em utilizar uma max-heap binária indexada no algoritmo
de Dijkstra, mantendo o cálculo de caminhos de custo mínimo desenvolvido
na Parte 1. A execução convencional preserva a representação compacta do
grafo e utiliza obrigatoriamente a max-heap.

2. SOLUÇÃO IMPLEMENTADA

A solução mantém os três TADs da Parte 1: Grafo, Candidatos e CaminhosMinimos.
A alteração está concentrada na implementação de CandidatosHeap, que passa
a armazenar a prioridade p = -d para uma distância acumulada real d.
Consequentemente, uma distância menor corresponde a uma prioridade maior.

As comparações e a escolha dos filhos foram adaptadas para uma max-heap.
O pai possui prioridade maior ou igual à de seus filhos. Quando duas
prioridades são iguais, o menor identificador de vértice tem precedência,
preservando o desempate utilizado na Parte 1.

O vetor de posições identifica em O(1) a localização de cada candidato.
Uma melhoria de distância aumenta a prioridade interna e faz o candidato
subir na heap. Na extração, a raiz é substituída pelo último elemento e
desce mediante trocas com o filho de maior prioridade. Cada troca atualiza
as posições dos dois vértices. A estrutura mantém uma única entrada por
candidato e usa -1 para indicar posições inativas.

A transformação está encapsulada no TAD. A operação oferecer_ou_melhorar
recebe a distância real, valida o argumento e armazena seu negativo.
A operação extrair_minimo remove a raiz da max-heap e desfaz a inversão
antes de devolver a distância ao algoritmo.

O núcleo compartilhado de Dijkstra permanece inalterado. CaminhosMinimos
continua armazenando distâncias reais e os pesos do grafo não são negados.
Os tratamentos de entrada inválida, overflow e vértices inalcançáveis foram
preservados, assim como os predecessores e o formato da saída.

A inversão de sinal é exata para os valores float finitos admitidos pela
fila e inverte a relação de ordem. Se d1 < d2, então -d1 > -d2.
Assim, a raiz da max-heap corresponde ao mesmo candidato que seria extraído
da min-heap da Parte 1. O desempate idêntico preserva também a sequência de
relaxamentos e a escolha dos predecessores.

3. LOCALIZAÇÃO DA IMPLEMENTAÇÃO

Arquivo: candidatos.py
  Linha 88  — CandidatosHeap: implementação da max-heap indexada.
  Linha 101 — oferecer_ou_melhorar: inversão da prioridade e subida.
  Linha 123 — extrair_minimo: remoção da raiz e restauração por descida.
  Linha 156 — __maior: comparação das prioridades e desempate.
  Linha 162 — __trocar: atualização da heap e do vetor de posições.

Arquivo: dijkstra.py
  Linha 22  — dijkstra_heap: integração com o TAD de candidatos desta questão.
  Linha 27  — _calcular: núcleo compartilhado preservado da Parte 1.

Arquivo: trab2.py
  Linha 5   — comentários sobre a estratégia e seu impacto no desempenho.
  Linha 109 — main: execução convencional com grafo compacto e max-heap.

4. ANÁLISE DE COMPLEXIDADE

Sejam V a quantidade de vértices e E a quantidade de arestas do grafo.
A consulta de posição e a inversão de sinal possuem custo O(1). As operações
de inserção, melhoria e extração conservam custo O(log V), no modelo usual
de análise com vetores dinâmicos amortizados.

  Dijkstra com heap indexada: O((V + E) log V)
  Espaço auxiliar:           O(V)
  Espaço total com o grafo:  O(V + E)

A max-heap não modifica a ordem de crescimento da solução. A transformação
acrescenta negações de float e pode alterar fatores constantes de tempo e
memória, sem representar uma melhoria assintótica. A representação compacta
das arestas e a reconstrução dos caminhos sob demanda permanecem iguais às
da Parte 1.

5. AVALIAÇÃO DA SOLUÇÃO

Foram aprovados 237 testes automatizados: 226 testes de regressão da Parte 1
e 11 testes específicos da max-heap. As verificações estruturais incluíram
inserções, melhorias, subidas, descidas, empates, reinserções e 6.000 operações
aleatórias. Após as operações, foram conferidas a propriedade de max-heap,
a consistência das posições e a ausência de candidatos duplicados.

A validação incluiu zeros com sinal, valores subnormais e o maior float
finito. Os testes de regressão verificaram precisão numérica, overflow,
vértices inalcançáveis, execução silenciosa e comparação independente com
Bellman-Ford. Também foram comparados exatamente os custos, predecessores
e percursos com a Parte 1 em grafos pequenos com diferentes origens.

Para avaliar o desempenho, compararam-se a min-heap da Parte 1 e a max-heap
desta questão com a mesma representação compacta. Foram realizadas cinco
repetições pareadas por cenário, alternando a ordem, em subprocessos
independentes. O ambiente utilizado foi Windows com Python 3.14.7 de 64 bits.

O tempo de Dijkstra foi medido após a preparação do grafo, sem incluir
leitura, construção, validação dos resultados ou geração da saída. O pico
de memória corresponde ao processo experimental completo e foi obtido pelo
PeakWorkingSetSize do Windows.

Os cenários oficiais Pequeno 1 e Pequeno 4 possuem, respectivamente,
100 vértices e 9.396 arestas, e 1.000 vértices e 950.992 arestas. O cenário
sintético possui 3.000 vértices e 14.486 arestas, incluindo ciclos, melhorias
sucessivas de prioridade e 100 vértices inalcançáveis. Sua construção ocorre
diretamente em memória para separar o processamento do custo da entrada.

As tabelas apresentam as medianas das cinco repetições.

Caso                  Parte 1 (s)   Questão 2.3 (s)   Variação de tempo
Pequeno 1                0,007931          0,015400             +94,18%
Pequeno 4                0,858775          0,849128              -1,12%
Sintético                0,087451          0,104127             +19,07%

Caso                  Parte 1 (MiB)   Questão 2.3 (MiB)
Pequeno 1                    22,563              22,543
Pequeno 4                    35,551              35,797
Sintético                    24,793              24,898

As 30 execuções experimentais foram concluídas sem falhas ou timeout.
Os estados dos caminhos coincidiram exatamente em todos os pares e as
saídas dos cenários oficiais foram idênticas byte a byte. Os dois casos
oficiais muito pequenos também foram verificados pela suíte automatizada.

Não foi observada vantagem uniforme da max-heap. Houve pequena redução da
mediana no Pequeno 4 e aumentos nos demais cenários. A variabilidade foi
relevante: no Pequeno 1, por exemplo, os tempos ficaram entre 0,007203 e
0,017696 segundo na Parte 1 e entre 0,006118 e 0,017979 segundo nesta questão.
Esses resultados não permitem atribuir as diferenças exclusivamente à
inversão de sinal. Os picos de memória permaneceram próximos, sem evidência
de vantagem sistemática de uma das estruturas.

6. EXECUÇÃO

Na pasta desta questão, execute:

    python trab2.py entrada.txt saida.txt
