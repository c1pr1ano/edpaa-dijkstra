
# Parte 2 — Questão 2.1: Definição do caminho de custo mínimo

**Trabalho Prático 2 — EDPAA — 2026/2**

**Autor:** Fábio Cipriano Soave

## 1. Objetivo

A questão consiste em adaptar o algoritmo de Dijkstra desenvolvido na Parte 1 para selecionar, entre os caminhos de mesmo custo mínimo, aquele que possui a menor quantidade de vértices.

O custo continua sendo o critério principal de seleção, enquanto a quantidade de vértices é utilizada como desempate.

## 2. Solução implementada

A implementação utiliza como base a solução da Parte 1, preservando a representação compacta do grafo e a heap binária mínima indexada como estruturas da execução convencional.

O TAD `CaminhosMinimos` recebeu um vetor adicional para armazenar a quantidade de vértices do caminho até cada destino. A origem é inicializada com custo zero e quantidade igual a um. A cada relaxamento, a quantidade do novo caminho corresponde à quantidade do caminho até o predecessor acrescida de uma unidade.

Um caminho é atualizado quando:

- O novo custo é inferior ao custo armazenado; ou
- Os custos são iguais e o novo caminho possui menos vértices.

As prioridades dos candidatos passam a ser representadas pelo par `(distância, quantidade de vértices)`.

Tanto a seleção linear quanto a heap consideram a distância como primeiro critério e a quantidade como segundo. Quando ambos são iguais, a extração utiliza o identificador do vértice como critério complementar. O predecessor é preservado em caso de empate completo.

Em aritmética exata, a comparação lexicográfica das prioridades permite aplicar a estratégia gulosa de Dijkstra ao novo critério.

A solução mantém um único registro de caminho por vértice, sem armazenar todos os percursos alternativos. O formato e a ordenação da saída da Parte 1 são preservados.

## 3. Localização da implementação

### caminhos_minimos.py

| Linha | Método | Descrição |
|---|---|---|
| 13 | `CaminhosMinimos.__init__` | Inicialização das quantidades. |
| 64 | `quantidade_no_caminho` | Consulta da quantidade de vértices. |
| 69 | `atualizar` | Atualização do custo, predecessor e quantidade. |

### candidatos.py

| Linha | Método | Descrição |
|---|---|---|
| 10 | `_validar_prioridade` | Validação da prioridade composta. |
| 42 | `Candidatos.oferecer_ou_melhorar` | Atualização da prioridade. |
| 58 | `Candidatos.extrair_minimo` | Seleção linear do menor candidato. |
| 105 | `CandidatosHeap.oferecer_ou_melhorar` | Atualização na heap. |
| 126 | `CandidatosHeap.extrair_minimo` | Extração da menor prioridade. |
| 158 | `CandidatosHeap.__menor` | Comparação das prioridades compostas. |

### dijkstra.py

| Linha | Método | Descrição |
|---|---|---|
| 27 | `_calcular` | Núcleo de Dijkstra com o novo critério de relaxamento. |

## 4. Análise de complexidade

Sejam:

- **V:** quantidade de vértices do grafo.
- **E:** quantidade de arestas do grafo.

O armazenamento da quantidade de vértices exige espaço adicional O(V). A consulta, a atualização e a comparação das prioridades compostas possuem custo O(1), no modelo de análise adotado na Parte 1.

A alteração não modifica as complexidades assintóticas de Dijkstra:

| Estratégia ou recurso | Complexidade |
|---|---|
| Seleção linear | O(V² + E) |
| Heap binária indexada | O((V + E) log V) |
| Espaço auxiliar | O(V) |
| Espaço total com o grafo | O(V + E) |

A representação compacta continua reduzindo os custos de armazenamento das arestas. O novo critério acrescenta operações de comparação e atualização, mas não modifica a ordem de crescimento da solução.

## 5. Avaliação da solução

### 5.1. Testes automatizados

Foram aprovados 125 testes automatizados, incluindo testes específicos do novo critério e testes de regressão da leitura e representação do grafo.

A validação também incluiu a enumeração independente de caminhos simples em 120 grafos pequenos, com diferentes origens e as quatro configurações.

### 5.2. Avaliação experimental

Para avaliar o impacto da alteração, comparou-se a execução convencional da Parte 1 com a solução desta questão em Windows, utilizando Python 3.14.7.

Foram realizadas cinco repetições pareadas por caso, alternando a ordem das execuções. Os valores apresentados correspondem às medianas.

#### Tempo de execução

| Caso | Parte 1 (s) | Questão 2.1 (s) | Variação |
|---|---:|---:|---:|
| Pequeno 1 | 0,314153 | 0,317048 | +0,92% |
| Pequeno 4 | 4,980281 | 5,120053 | +2,81% |
| Sintético com empates | 0,765504 | 0,798970 | +4,37% |

#### Pico de consumo de memória

| Caso | Parte 1 (MiB) | Questão 2.1 (MiB) |
|---|---:|---:|
| Pequeno 1 | 14,266 | 14,379 |
| Pequeno 4 | 27,422 | 27,488 |
| Sintético com empates | 14,457 | 14,434 |

### 5.3. Resultados

As 30 execuções foram concluídas com sucesso. Os custos dos caminhos foram preservados.

- **Pequeno 4:** dez destinos passaram a apresentar caminhos com menos vértices.
- **Sintético com empates:** em um grafo composto por 401 vértices e 500 arestas, cem destinos passaram de caminhos com quatro para três vértices.

Os resultados indicam que o novo critério foi incorporado com pequenas variações nos tempos e nos picos de memória dos casos avaliados.

A variabilidade entre as repetições impede atribuir essas diferenças exclusivamente à alteração.

## 6. Execução

Na pasta desta questão, execute:

```bash
python trab2.py entrada.txt saida.txt
```

Alternativamente, a partir da raiz do repositório:

```bash
python p2/q1/trab2.py grafos_teste/caso_teste_muito_pequeno_1.txt saida_q1.txt
```

O programa utiliza somente a biblioteca padrão do Python, recebe os nomes dos arquivos por argumentos e não solicita informações nem imprime mensagens na execução convencional.

---
