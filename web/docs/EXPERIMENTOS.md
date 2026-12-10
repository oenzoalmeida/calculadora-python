# Experimentos do NumeriLab (resultados medidos)

Gerado por `experimentos/rodar_experimentos.py`. Cada número abaixo foi medido na execução
indicada em *Ambiente*; as referências são calculadas com mpmath em 60 dígitos, escritas à
mão no próprio script. Reprodução: `pip install -r requirements-dev.txt && python experimentos/rodar_experimentos.py`.

## Ambiente

| Item | Valor |
| --- | --- |
| Data (UTC) | 2026-12-10T16:32:56Z |
| Python | 3.13.18 |
| Plataforma | Linux-7.3.4-x86_64-with-glibc2.35 |
| Processador | x86_64 |
| mpmath | 1.4.1 |
| NumPy / SciPy / Hypothesis (validação) | 2.2.6 / 1.15.3 / 6.168.5 |
| Precisão do mpmath | 60 dígitos |

## 1. Lagrange e Newton: mesmo polinômio, arredondamentos diferentes

As duas formas interpolam o **mesmo** polinômio (unicidade). O que muda é a ordem das operações e,
portanto, o arredondamento. Medimos |P_L(x) - P_N(x)| (diferença entre as formas) e o erro de cada
uma contra o valor exato (mpmath) em funções e nós variados. Conclusão esperada: nenhuma forma
domina a outra em geral; os custos diferem (O(n²) por avaliação em Lagrange; O(n²) uma vez + O(n)
em Newton).

| Caso | Erro máx. Lagrange | Erro máx. Newton | Diferença máx. L − N | Pontos em que cada um foi melhor | Operações (1 avaliação) |
| --- | --- | --- | --- | --- | --- |
| Runge 1/(1+25x²), nós igualmente espaçados, n=15 | 7.192e+00 | 7.192e+00 | 9.481e-13 | 211×161 | 855 vs 357 |
| Runge 1/(1+25x²), nós de Chebyshev, n=15 | 4.660e-02 | 4.660e-02 | 2.462e-13 | 149×222 | 855 vs 357 |
| exp(x), nós igualmente espaçados em [0, 3], n=12 | 8.167e-09 | 8.167e-09 | 6.040e-14 | 154×176 | 540 vs 231 |
| exp(x), nós igualmente espaçados em [0, 3], n=25 | 1.310e-10 | 7.600e-12 | 1.255e-10 | 24×318 | 2425 vs 972 |
| abs(x) em [-1, 1], nós igualmente espaçados, n=21 | 9.519e+01 | 9.519e+01 | 3.230e-10 | 191×184 | 1701 vs 690 |

A contagem mostra pontos favoráveis a ambas as formas nesta amostra. O maior erro frente a f pode
ser de aproximação, não de arredondamento. A diferença de custo teórica, porém, é
sistemática: A etapa de Horner tem custo O(n), mas a API atual refaz a tabela a cada chamada.

## 2. Ordens de convergência observadas (raízes)

Erro real |x_k − r| com r de referência (mpmath); a ordem observada usa os três últimos erros acima
de 1e-15, antes do piso do arredondamento.

| Problema | Bisseção it. | Ordem | Newton it. | Ordem | Secante it. | Ordem |
| --- | --- | --- | --- | --- | --- | --- |
| x² − 2 (raiz simples) | 48 | linear (razão média 0.51) | 6 | 2.00 | 7 | 1.67 |
| x³ − x − 2 (raiz simples) | 47 | linear (razão média 0.56) | 5 | 2.00 | 6 | 1.77 |
| (x − 1)² (raiz dupla) | sem-mudanca-de-sinal | - | 48 | 1.00 | 67 | 0.99 |

Ordens teóricas (sob as hipóteses de web/docs/FUNDAMENTACAO.md): 1, 2 e ≈1,618. Para a bisseção
mostramos a razão média de redução do erro na faixa intermediária (acima de 1e-8): o erro da
bisseção não é monotônico ponto a ponto, então a “Ordem” pontual seria ruído. Na raiz dupla, Newton
perde a ordem quadrática (observado ≈1) e a bisseção nem é aplicável se não houver mudança de sinal.

## 3. Ordens de integração e o papel das hipóteses

| Integrando | Erro trap. (n=256) | Ordem obs. | Erro Simpson (n=256) | Ordem obs. |
| --- | --- | --- | --- | --- |
| exp(x) em [0, 1] (C^∞) | 2.185e-06 | 2.00 | 2.222e-12 | 4.00 |
| sen(x) em [0, π] (C^∞) | 2.510e-05 | 2.00 | 2.520e-10 | 4.00 |
| √x em [0, 1] (derivada → ∞ em 0) | 5.012e-05 | 1.49 | 1.982e-05 | 1.50 |
| abs(x − 0,3) em [0, 1] (bico em 0,3) | 2.441e-06 | 2.58 | 1.628e-06 | 2.00 |

Nos integrandos suaves as ordens observadas batem com as teóricas (2 e 4). Em √x e |x − 0,3| as
hipóteses (f ∈ C² / C⁴) falham e as estimativas podem mudar: a ordem teórica não vale fora das
hipóteses, e o experimento mostra isso.

## 4. Condicionamento: resíduo pequeno não é erro pequeno

| Matriz | cond∞ | Resíduo relativo | Erro relativo na solução | Avisos |
| --- | --- | --- | --- | --- |
| Hilbert 4×4 | 2.837e+04 | 9.449e-18 | 4.247e-14 | nenhum |
| Hilbert 6×6 | 2.907e+07 | 3.683e-18 | 2.465e-11 | nenhum |
| Hilbert 8×8 | 3.387e+10 | 4.643e-18 | 1.010e-08 | mal-condicionada |
| Hilbert 10×10 | 3.535e+13 | 2.129e-18 | 1.143e-05 | mal-condicionada |

O resíduo relativo fica na casa de 1e-18 em todos os tamanhos, mas o erro relativo da solução cresce
com o condicionamento, como prevê a cota ‖Δx‖/‖x‖ ≲ cond(A)·(‖Δb‖/‖b‖ + ‖ΔA‖/‖A‖). O resolvedor
sinaliza `mal-condicionada` a partir de cond∞ > 1e8.

## 5. Gauss-Seidel: quando converge e quando não

| Sistema | Diagonal dominante | Convergiu | Iterações | Erro vs mpmath | Parada |
| --- | --- | --- | --- | --- | --- |
| Dominante 4×4 | sim | sim | 14 | 3.553e-14 | tolerancia-passo |
| Simétrica definida positiva 3×3 | sim | sim | 21 | 4.295e-13 | tolerancia-passo |
| Sem dominância [[1, 2], [3, 1]] | não | não (divergiu) | - | - | divergencia |

## 6. Avaliador de expressões: erro em ULP contra mpmath

| Expressão (200 pontos aleatórios em [0,1; 3], semente 42) | Pior distância em ULP |
| --- | --- |
| sin(x)*cos(x) | 2 |
| exp(x) | 0 |
| atan(x) | 0 |
| ln(x)+x | 4 |
| x^2-2 | 195 |
| sin(x)^2+cos(x)^2 | 2 |


Distâncias maiores aparecem onde há cancelamento (ex.: x² − 2 quando x ≈ √2): a subtração
amplifica o erro de arredondamento das operações anteriores. É comportamento esperado, não defeito
de implementação; a tabela do teste de referência (tests/casos-numerilab.json) usa tolerância por caso.
## 7. Desempenho (medição, não demonstração)

Tempos desta máquina e desta execução. Servem para detectar regressões grosseiras, não para
concluir superioridade de algoritmos.

| Caso | Mediana (ms) | Mínimo (ms) | Máximo (ms) |
| --- | --- | --- | --- |
| Bisseção, tol 1e-14 | 0.093 | 0.092 | 0.100 |
| Newton, tol 1e-14 | 0.029 | 0.027 | 0.038 |
| Simpson, n = 20 000 | 50.858 | 50.627 | 51.609 |
| Gauss 30×30 (dominante) | 3.528 | 3.453 | 3.668 |

Método: 2 aquecimentos, 25 repetições, `time.perf_counter`.
