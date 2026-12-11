
# Parte 2 — Questão 2.2: Ordenação dos caminhos mínimos

**Trabalho Prático 2 — EDPAA — 2026/2**

**Autor:** Fábio Cipriano Soave

## 1. Objetivo

A questão consiste em ordenar os caminhos mínimos pelo custo acumulado e, quando os custos forem iguais, pelo nome do vértice de destino em ordem lexicográfica.

A solução foi desenvolvida a partir da implementação da Parte 1, preservando o cálculo dos caminhos mínimos e as estruturas de dados utilizadas.

## 2. Solução implementada

Na Parte 1, os destinos eram ordenados pelo custo e, em caso de empate, pelo identificador inteiro do vértice, associado à ordenação textual e numérica dos nomes.

Nesta questão, o segundo critério foi substituído pelo nome completo do destino.

Foi mantida a função `sorted()` do Python, utilizando como chave uma tupla composta pelo custo apresentado, sem arredondamento, e pelo nome do destino, consultado pela interface pública do TAD `Grafo`.

Para destinos de mesmo custo, por exemplo, obtêm-se as seguintes ordens:

| Implementação | Ordem dos destinos |
|---|---|
| Parte 1 | `node_1`, `node_2`, `node_10`, `node_11` |
| Questão 2.2 | `node_1`, `node_10`, `node_11`, `node_2` |

O custo permanece como critério principal. Assim, um destino de custo `1.001` precede outro de custo `1.004`, independentemente dos nomes, embora ambos sejam escritos com duas casas decimais como `1.00`.

A convenção adotada na Parte 1 para vértices inalcançáveis foi mantida, utilizando custo zero para sua apresentação e ordenação. A distância interna permanece infinita.

A alteração não modifica os predecessores, os percursos reconstruídos ou o algoritmo de Dijkstra.

## 3. Localização da implementação

### saida.py

| Linha | Método ou elemento | Descrição |
|---|---|---|
| 25 | `escrever_saida()` | Início da função responsável pela geração da saída. |
| 32 | `sorted()` | Ordenação dos destinos. |
| 33 | Chave de ordenação | Chave composta pelo custo e nome do destino. |

### trab2.py

| Linha | Descrição |
|---|---|
| 5 | Comentários sobre a solução e seu desempenho. |

Os demais componentes preservam a lógica da Parte 1. A execução convencional utiliza a heap binária mínima indexada e a representação compacta das listas de adjacências.

## 4. Análise de complexidade

Sejam:

- **V:** quantidade de vértices do grafo.
- **E:** quantidade de arestas do grafo.
- **K:** comprimento máximo dos nomes dos vértices.
- **L:** soma das quantidades de vértices dos caminhos escritos.

A construção das chaves de ordenação exige uma consulta ao custo e ao nome de cada destino, com custo total O(V).

Considerando nomes de tamanho limitado, a ordenação apresenta complexidade temporal O(V log V) no pior caso e espaço auxiliar O(V).

Se K representa o comprimento máximo dos nomes, as comparações de strings podem exigir O(K), resultando no limite conservador O(K V log V).

| Operação ou recurso | Complexidade |
|---|---|
| Construção das chaves de ordenação | O(V) |
| Ordenação com nomes de tamanho limitado | O(V log V) |
| Ordenação considerando o comprimento dos nomes | O(K V log V) |
| Espaço auxiliar da ordenação | O(V) |
| Geração completa da saída | O(V log V + L) |

A complexidade da geração completa da saída considera a hipótese de tamanho limitado dos identificadores.

As complexidades do algoritmo de Dijkstra e da representação do grafo não foram alteradas.

## 5. Avaliação da solução

### 5.1. Testes automatizados

A validação realizada durante o desenvolvimento contemplou 199 testes automatizados, todos aprovados.

| Categoria | Quantidade |
|---|---:|
| Testes específicos da Questão 2.2 | 21 |
| Testes de regressão | 178 |
| **Total** | **199** |

Foram avaliados os seguintes cenários:

- Empates de custos.
- Nomes com diferentes prefixos e sufixos.
- Custos próximos.
- Vértices inalcançáveis.
- Preservação dos caminhos calculados.

### 5.2. Avaliação experimental

O impacto da alteração foi avaliado isoladamente na ordenação dos destinos, em ambiente Windows com Python 3.14.7 de 64 bits.

Foram realizadas nove repetições pareadas por cenário, alternando a ordem das abordagens e realizando aquecimento prévio.

A leitura, o cálculo dos caminhos mínimos e a geração do texto de saída não foram incluídos nas medições.

Os resultados correspondem às medianas dos tempos por ordenação.

#### Tempo de ordenação

| Caso | Parte 1 (ms) | Questão 2.2 (ms) | Aumento |
|---|---:|---:|---:|
| Pequeno 4 (1.000 vértices) | 2,740918 | 2,914889 | 6,35% |
| Muitos empates (10.000 vértices) | 23,416515 | 31,322770 | 33,76% |
| Custos mistos (10.000 vértices) | 34,343800 | 46,584790 | 35,64% |

### 5.3. Resultados

O aumento observado está associado aos seguintes fatores:

- Consulta adicional dos nomes dos vértices.
- Comparações de strings nos empates.
- Alteração da ordem dos elementos durante a classificação.

Esses fatores não foram avaliados separadamente.

Embora a ordenação tenha apresentado maior custo temporal nos cenários examinados, sua complexidade assintótica foi preservada para identificadores de tamanho limitado.

## 6. Execução

Na pasta desta questão, execute:

```bash
python trab2.py entrada.txt saida.txt
```

Alternativamente, a partir da raiz do repositório:

```bash
python p2/q2/trab2.py grafos_teste/caso_teste_muito_pequeno_1.txt saida_q2.txt
```

---
