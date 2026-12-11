# Estabilidade e precisão

Python e JavaScript usam ponto flutuante binário de 64 bits. A tabela compartilhada `tests/casos-numerilab.json` contém referências mpmath a 60 dígitos e critérios por caso. Para grandezas contínuas, usam-se limites absolutos e relativos ou ULP quando apropriado. Classificações e outros resultados discretos são comparados exatamente. NumPy, SciPy e mpmath são referências de teste, não dependências de execução do núcleo.

| Situação | Resposta |
| --- | --- |
| Divisão por zero no avaliador; secante quase horizontal; diagonal nula em Gauss-Seidel | `divisao-por-zero`, `secante-horizontal`, `diagonal-nula` |
| Bisseção ou quadratura com intervalo invertido | `intervalo-invalido` |
| Bisseção sem raiz na extremidade ou mudança de sinal | `sem-mudanca-de-sinal` |
| Polo ou valor não finito em ponto amostrado | erro de domínio ou `nao-finito`; resíduo anômalo pode gerar `possivel-descontinuidade` |
| Derivada de Newton quase nula | `derivada-nula` |
| Singularidade ou mau condicionamento | classificação pelo posto; inversão recusada com `singular`; avisos `decisao-de-posto-depende-da-tolerancia`, `mal-condicionada`, `singular-numericamente` ou `residuo-da-inversa-alto`, conforme o caso |
| Ciclo ou divergência | `ciclo-detectado` em Newton, `divergencia` se a iteração deixa de ser finita ou excede o limite de norma |
| Limite calculado sem atingir tolerância | `convergiu=false`, `motivo=max-iter`, aviso `limite-de-iteracoes` |
| Passo pequeno mas resíduo grande | aviso `passo-pequeno-residuo-grande` |
| Overflow, underflow ou subnormal no avaliador | `overflow`, `underflow`, `underflow-zero` ou `underflow-subnormal`, conforme a etapa |
| Nós repetidos ou muito próximos | `pontos-repetidos` ou aviso `nos-quase-repetidos` |
| Derivação com h não positivo ou esquema desconhecido | `parametro-invalido` |
| Diferença finita com erro de truncamento alto | aviso `erro-de-truncamento-alto` (central) ou `erro-de-truncamento-o-h` (unilaterais) |
| Simpson com número ímpar de subintervalos | `parametro-invalido` |

Bisseção limita a meia largura do intervalo. Newton e secante usam `tol × max(1, |x|)`, Gauss-Seidel usa a norma infinita do vetor na mesma escala. A falsa posição para por resíduo (`|f(c)| ≤ tol × maior |f| inicial`) ou por meia-largura; resíduo pequeno não implica erro pequeno perto de raízes múltiplas. O passo h da derivação numérica equilibra truncamento e cancelamento; a estimativa de Richardson é empírica. Passo pequeno não implica resíduo pequeno. Uma mudança de sinal sozinha não certifica continuidade, e a amostragem não detecta toda singularidade. O erro de quadratura por refinamento e a ordem estimada deixam de ser confiáveis quando falham as hipóteses de suavidade. O erro em ULP é mais sensível perto de zero, por exemplo após cancelamento.
