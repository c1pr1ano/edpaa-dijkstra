
# Parte 2 — Questão 2.3: Dijkstra com max-heap indexada

**Trabalho Prático 2 — EDPAA — 2026/2**

**Autor:** Fábio Cipriano Soave

## 1. Objetivo

A questão consiste em utilizar uma max-heap binária indexada no algoritmo de Dijkstra, mantendo o cálculo de caminhos de custo mínimo desenvolvido na Parte 1.

A execução convencional preserva a representação compacta do grafo e utiliza obrigatoriamente a max-heap.

## 2. Solução implementada

A solução mantém os três TADs da Parte 1: `Grafo`, `Candidatos` e `CaminhosMinimos`.

A alteração está concentrada na implementação de `CandidatosHeap`, que passa a armazenar a prioridade `p = -d` para uma distância acumulada real `d`. Consequentemente, uma distância menor corresponde a uma prioridade maior.

As comparações e a escolha dos filhos foram adaptadas para uma max-heap. O pai possui prioridade maior ou igual à de seus filhos. Quando duas prioridades são iguais, o menor identificador de vértice tem precedência, preservando o desempate utilizado na Parte 1.

O vetor de posições identifica em O(1) a localização de cada candidato.

As operações da estrutura funcionam da seguinte forma:

- Uma melhoria de distância aumenta a prioridade interna e faz o candidato subir na heap.
- Na extração, a raiz é substituída pelo último elemento e desce mediante trocas com o filho de maior prioridade.
- Cada troca atualiza as posições dos dois vértices.
- A estrutura mantém uma única entrada por candidato.
- O valor `-1` indica posições inativas.

A transformação está encapsulada no TAD:

- `oferecer_ou_melhorar`: recebe a distância real, valida o argumento e armazena seu negativo.
- `extrair_minimo`: remove a raiz da max-heap e desfaz a inversão antes de devolver a distância ao algoritmo.

O núcleo compartilhado de Dijkstra permanece inalterado. O TAD `CaminhosMinimos` continua armazenando distâncias reais e os pesos do grafo não são negados.

Os tratamentos de entrada inválida, overflow e vértices inalcançáveis foram preservados, assim como os predecessores e o formato da saída.

### 2.1. Equivalência entre min-heap e max-heap

A inversão de sinal é exata para os valores `float` finitos admitidos pela fila e inverte a relação de ordem:

```text
Se d1 < d2, então -d1 > -d2.
```

Assim, a raiz da max-heap corresponde ao mesmo candidato que seria extraído da min-heap da Parte 1.

O desempate idêntico preserva também a sequência de relaxamentos e a escolha dos predecessores.

## 3. Localização da implementação

### candidatos.py

| Linha | Método ou elemento | Descrição |
|---|---|---|
| 88 | `CandidatosHeap` | Implementação da max-heap indexada. |
| 101 | `oferecer_ou_melhorar` | Inversão da prioridade e subida. |
| 123 | `extrair_minimo` | Remoção da raiz e restauração por descida. |
| 156 | `__maior` | Comparação das prioridades e desempate. |
| 162 | `__trocar` | Atualização da heap e do vetor de posições. |

### dijkstra.py

| Linha | Método | Descrição |
|---|---|---|
| 22 | `dijkstra_heap` | Integração com o TAD de candidatos desta questão. |
| 27 | `_calcular` | Núcleo compartilhado preservado da Parte 1. |

### trab2.py

| Linha | Método ou elemento | Descrição |
|---|---|---|
| 5 | Comentários | Estratégia adotada e impacto no desempenho. |
| 109 | `main` | Execução convencional com grafo compacto e max-heap. |

## 4. Análise de complexidade

Sejam:

- **V:** quantidade de vértices do grafo.
- **E:** quantidade de arestas do grafo.

A consulta de posição e a inversão de sinal possuem custo O(1). As operações de inserção, melhoria e extração conservam custo O(log V), no modelo usual de análise com vetores dinâmicos amortizados.

| Operação ou recurso | Complexidade |
|---|---|
| Consulta de posição | O(1) |
| Inversão de sinal | O(1) |
| Inserção na heap | O(log V) |
| Melhoria de prioridade | O(log V) |
| Extração da raiz | O(log V) |
| Dijkstra com heap indexada | O((V + E) log V) |
| Espaço auxiliar | O(V) |
| Espaço total com o grafo | O(V + E) |

A max-heap não modifica a ordem de crescimento da solução. A transformação acrescenta negações de `float` e pode alterar fatores constantes de tempo e memória, sem representar uma melhoria assintótica.

A representação compacta das arestas e a reconstrução dos caminhos sob demanda permanecem iguais às da Parte 1.

## 5. Avaliação da solução

### 5.1. Testes automatizados

Foram aprovados 237 testes automatizados.

| Categoria | Quantidade |
|---|---:|
| Testes de regressão da Parte 1 | 226 |
| Testes específicos da max-heap | 11 |
| **Total** | **237** |

As verificações estruturais incluíram:

- Inserções e melhorias de prioridade.
- Subidas e descidas na heap.
- Empates e reinserções.
- 6.000 operações aleatórias.
- Verificação da propriedade de max-heap.
- Consistência do vetor de posições.
- Ausência de candidatos duplicados.

A validação incluiu zeros com sinal, valores subnormais e o maior `float` finito.

Os testes de regressão verificaram precisão numérica, overflow, vértices inalcançáveis, execução silenciosa e comparação independente com Bellman-Ford.

Também foram comparados exatamente os custos, predecessores e percursos com a Parte 1 em grafos pequenos com diferentes origens.

### 5.2. Avaliação experimental

Para avaliar o desempenho, compararam-se a min-heap da Parte 1 e a max-heap desta questão com a mesma representação compacta.

Foram realizadas cinco repetições pareadas por cenário, alternando a ordem, em subprocessos independentes. O ambiente utilizado foi Windows com Python 3.14.7 de 64 bits.

O tempo de Dijkstra foi medido após a preparação do grafo, sem incluir leitura, construção, validação dos resultados ou geração da saída.

O pico de memória corresponde ao processo experimental completo e foi obtido pelo `PeakWorkingSetSize` do Windows.

#### Cenários avaliados

| Caso | Vértices | Arestas |
|---|---:|---:|
| Pequeno 1 | 100 | 9.396 |
| Pequeno 4 | 1.000 | 950.992 |
| Sintético | 3.000 | 14.486 |

O cenário sintético inclui ciclos, melhorias sucessivas de prioridade e 100 vértices inalcançáveis. Sua construção ocorre diretamente em memória para separar o processamento do custo da entrada.

As tabelas a seguir apresentam as medianas das cinco repetições.

#### Tempo de execução

| Caso | Parte 1 (s) | Questão 2.3 (s) | Variação de tempo |
|---|---:|---:|---:|
| Pequeno 1 | 0,007931 | 0,015400 | +94,18% |
| Pequeno 4 | 0,858775 | 0,849128 | -1,12% |
| Sintético | 0,087451 | 0,104127 | +19,07% |

#### Pico de consumo de memória

| Caso | Parte 1 (MiB) | Questão 2.3 (MiB) |
|---|---:|---:|
| Pequeno 1 | 22,563 | 22,543 |
| Pequeno 4 | 35,551 | 35,797 |
| Sintético | 24,793 | 24,898 |

### 5.3. Resultados

As 30 execuções experimentais foram concluídas sem falhas ou timeout.

Os estados dos caminhos coincidiram exatamente em todos os pares e as saídas dos cenários oficiais foram idênticas byte a byte. Os dois casos oficiais muito pequenos também foram verificados pela suíte automatizada.

Não foi observada vantagem uniforme da max-heap. Houve pequena redução da mediana no Pequeno 4 e aumentos nos demais cenários.

A variabilidade foi relevante. No caso Pequeno 1, por exemplo, foram observados os seguintes intervalos de tempo:

| Implementação | Tempo mínimo (s) | Tempo máximo (s) |
|---|---:|---:|
| Parte 1 | 0,007203 | 0,017696 |
| Questão 2.3 | 0,006118 | 0,017979 |

Esses resultados não permitem atribuir as diferenças exclusivamente à inversão de sinal.

Os picos de memória permaneceram próximos, sem evidência de vantagem sistemática de uma das estruturas.

## 6. Execução

Na pasta desta questão, execute:

```bash
python trab2.py entrada.txt saida.txt
```

Alternativamente, a partir da raiz do repositório:

```bash
python p2/q3/trab2.py grafos_teste/caso_teste_muito_pequeno_1.txt saida_q3.txt
```

---
