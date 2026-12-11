
# Algoritmo de Dijkstra

Implementação do algoritmo de Dijkstra em Python para determinação de caminhos de custo mínimo em grafos ponderados, com análise de complexidade e avaliação experimental de diferentes estruturas de dados.

Trabalho Prático 2 (T2), desenvolvido no contexto da disciplina Estruturas de Dados e Introdução a Projeto e Análise de Algoritmos (EDPAA), no semestre 2026/2, do Programa de Pós-Graduação em Informática (PPGI) da Universidade Federal do Espírito Santo (UFES).

**Professor:** Profº Luis Antonio de Souza Junior

**Autor:** Fábio Cipriano Soave.

## Parte 1 — Implementação e análise de desempenho

A primeira parte apresenta quatro configurações do algoritmo de Dijkstra, combinando diferentes estratégias de seleção de candidatos e representações do grafo.

| Versão | Seleção de candidatos | Representação do grafo |
|---|---|---|
| V1 | Seleção linear | Convencional |
| V2 | Min-heap indexada | Convencional |
| V3 | Seleção linear | Compacta |
| V4 | Min-heap indexada | Compacta |

A representação convencional utiliza listas de tuplas, enquanto a representação compacta utiliza vetores da biblioteca array do Python.

A execução convencional utiliza a versão V4. O modo experimental permite comparar as quatro configurações em processos independentes.

### Complexidade computacional

| Estratégia | Complexidade temporal |
|---|---|
| Seleção linear | O(V² + E) |
| Heap binária indexada | O((V + E) log V) |

O armazenamento do grafo possui complexidade espacial O(V + E), enquanto as estruturas auxiliares de Dijkstra utilizam espaço O(V).

## Parte 2 — Extensões do algoritmo

A segunda parte apresenta três implementações independentes, desenvolvidas a partir da solução da Parte 1.

| Questão | Descrição |
|---|---|
| 2.1 | Seleção do caminho com menor quantidade de vértices entre caminhos de mesmo custo. |
| 2.2 | Ordenação dos caminhos pelo custo e, em caso de empate, pelo nome do vértice de destino. |
| 2.3 | Implementação de Dijkstra utilizando uma max-heap binária indexada. |

Cada questão possui documentação própria, contendo a descrição da solução, a análise de complexidade e os resultados experimentais.

## Tecnologias utilizadas

- Python 3
- Biblioteca array
- Biblioteca unittest
- Biblioteca subprocess
- Biblioteca csv

O projeto utiliza somente bibliotecas da biblioteca padrão do Python, não sendo necessária a instalação de dependências externas.

## Estrutura do projeto

- `p1/`: implementação da Parte 1 e modo experimental.
- `p2/q1/`: seleção de caminhos com menor quantidade de vértices.
- `p2/q2/`: ordenação lexicográfica dos destinos.
- `p2/q3/`: implementação com max-heap indexada.
- `grafos_teste/`: arquivos de entrada para execução.
- `testes/`: testes automatizados da Parte 1.
- `docs/`: relatório acadêmico.
- `resultados.csv`: resultados das avaliações experimentais.

## Como executar

Todos os comandos devem ser executados a partir da raiz do projeto.

### Parte 1 — Execução convencional

```bash
python p1/trab2.py grafos_teste/caso_teste_muito_pequeno_1.txt saida.txt
```

### Parte 1 — Execução experimental

```bash
python p1/trab2.py grafos_teste/caso_teste_muito_pequeno_1.txt saida.txt --experimental
```

O modo experimental executa sequencialmente as quatro versões e gera os seguintes arquivos:

- `saida_v1.txt`
- `saida_v2.txt`
- `saida_v3.txt`
- `saida_v4.txt`

As métricas de tempo e memória são acrescentadas ao arquivo `resultados.csv`.

Os arquivos de saída experimentais não podem existir antes da execução.

### Parte 2 — Questão 2.1

```bash
python p2/q1/trab2.py grafos_teste/caso_teste_muito_pequeno_1.txt saida_q1.txt
```

### Parte 2 — Questão 2.2

```bash
python p2/q2/trab2.py grafos_teste/caso_teste_muito_pequeno_1.txt saida_q2.txt
```

### Parte 2 — Questão 2.3

```bash
python p2/q3/trab2.py grafos_teste/caso_teste_muito_pequeno_1.txt saida_q3.txt
```

## Testes

Para executar a suíte de testes automatizados da Parte 1:

```bash
python -m unittest discover -s testes -v
```

Os testes contemplam a representação dos grafos, a leitura dos arquivos, as estruturas de candidatos, o cálculo dos caminhos mínimos, a geração das saídas e o modo experimental.

## Resultados experimentais

As avaliações consideram:

- Tempo de leitura da entrada.
- Tempo de ordenação dos vértices.
- Tempo de construção do grafo.
- Tempo de execução de Dijkstra.
- Tempo de geração da saída.
- Tempo total de processamento.
- Pico de consumo de memória.

Os resultados originais estão disponíveis no arquivo `resultados.csv`. A documentação complementar das questões está disponível nos respectivos diretórios.

## Observações

Os arquivos de teste de maior tamanho não foram incluídos neste repositório devido às limitações de armazenamento por arquivo do GitHub.

Projeto desenvolvido para fins acadêmicos e educacionais.
